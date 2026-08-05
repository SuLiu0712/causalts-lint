"""Experimental future-information checks based on explicit input lineage."""

from __future__ import annotations

import re
from collections.abc import Mapping, Sequence
from datetime import datetime, timedelta
from typing import Any

from ..artifacts import (
    ArtifactCoverage,
    ArtifactEnvelopeError,
    ArtifactType,
    parse_artifact_envelope,
)
from ..audit import AuditContext, AuditStatus, Finding, RuleResult, Severity
from ..spec import VariableSpec

_RECORD_FIELDS = {
    "record_id",
    "variable",
    "consumer_origin",
    "source_time",
    "phase",
    "channel",
    "source_kind",
    "declared_lag",
    "sample_id",
    "entity_id",
    "model_id",
    "adapter_id",
    "extensions",
}
_PHASES = {"train", "validation", "prediction"}
_CHANNELS = {"target_context", "past_covariate", "known_future_covariate", "static"}
_SOURCE_KINDS = {"observed", "forecast", "calendar", "static", "derived"}
_FREQUENCY_UNITS = {"s": "seconds", "m": "minutes", "h": "hours", "d": "days", "w": "weeks"}


def check_future001(context: AuditContext) -> RuleResult:
    """Check explicit lineage for future target or past-observed inputs.

    The rule deliberately consumes only ``artifacts["input_lineage"]``.  It
    does not infer provenance from a final data table, use ``cutoff`` as a
    visibility boundary, or inspect hidden pipeline state.
    """
    raw_lineage = context.artifacts.get("input_lineage")
    if raw_lineage is None:
        findings = [_insufficient("input_lineage_missing")]
        return RuleResult(
            rule_id="FUTURE001",
            status=AuditStatus.INSUFFICIENT_INPUT,
            findings=tuple(findings),
            missing_artifacts=("input_lineage",),
            summary="FUTURE001 could not inspect model inputs without input_lineage.",
        )
    try:
        lineage = parse_artifact_envelope(raw_lineage, expected_type=ArtifactType.INPUT_LINEAGE)
    except ArtifactEnvelopeError as exc:
        findings = [_insufficient("invalid_artifact_envelope", {"error": str(exc)})]
        return RuleResult(
            rule_id="FUTURE001",
            status=AuditStatus.INSUFFICIENT_INPUT,
            findings=tuple(findings),
            summary="FUTURE001 received an invalid input-lineage envelope.",
        )
    if lineage.coverage is ArtifactCoverage.NOT_APPLICABLE:
        if lineage.records:
            findings = [_insufficient("not_applicable_requires_empty_records")]
            return RuleResult(
                rule_id="FUTURE001",
                status=AuditStatus.INSUFFICIENT_INPUT,
                findings=tuple(findings),
                summary="FUTURE001 received an invalid input-lineage envelope.",
            )
        return RuleResult(
            rule_id="FUTURE001",
            status=AuditStatus.NOT_APPLICABLE,
            summary="The input-lineage envelope explicitly declares no applicable model inputs.",
        )
    findings = _check_future001_records(context, lineage.records)
    if lineage.coverage is ArtifactCoverage.PARTIAL:
        findings.insert(0, _insufficient("input_lineage_coverage_partial"))
    if any(finding.severity is Severity.ERROR for finding in findings):
        return RuleResult(
            rule_id="FUTURE001",
            status=AuditStatus.FAIL,
            findings=tuple(findings),
            summary="FUTURE001 found a future-sensitive input despite incomplete lineage coverage.",
        )
    if any(finding.severity is Severity.INFO for finding in findings):
        return RuleResult(
            rule_id="FUTURE001",
            status=AuditStatus.INSUFFICIENT_INPUT,
            findings=tuple(findings),
            summary="FUTURE001 received incomplete or invalid input-lineage evidence.",
        )
    return RuleResult(
        rule_id="FUTURE001",
        status=AuditStatus.FAIL if findings else AuditStatus.PASS,
        findings=tuple(findings),
        summary="Checked explicit model-input lineage for future-sensitive sources.",
    )


def _check_future001_records(context: AuditContext, records: object) -> list[Finding]:
    """Preserve FUTURE001 record-level detection logic after envelope parsing."""
    if not isinstance(records, Sequence) or isinstance(records, (str, bytes)):
        return [_insufficient("input_lineage_records_must_be_list")]

    variables = {item.name: item for item in context.spec.variables}
    findings: list[Finding] = []
    for index, raw_record in enumerate(records):
        if not isinstance(raw_record, Mapping):
            findings.append(_invalid_record(index, "record_must_be_mapping"))
            continue
        findings.extend(_check_record(index, raw_record, variables, context.spec.time.frequency))
    return findings


def _check_record(
    index: int,
    record: Mapping[str, Any],
    variables: dict[str, VariableSpec],
    frequency: str,
) -> list[Finding]:
    unknown = sorted(str(key) for key in set(record) - _RECORD_FIELDS)
    base = _base_evidence(index, record)
    if unknown:
        return [_invalid_record(index, "unknown_lineage_field", {"fields": unknown}, base)]

    required = {"record_id", "variable", "consumer_origin", "source_time", "phase", "channel", "source_kind"}
    missing = sorted(required - set(record))
    if missing:
        return [_invalid_record(index, "missing_required_field", {"fields": missing}, base)]

    variable_name = record["variable"]
    phase = record["phase"]
    channel = record["channel"]
    source_kind = record["source_kind"]
    if not isinstance(variable_name, str) or not variable_name.strip():
        return [_invalid_record(index, "variable_must_be_non_empty_string", {}, base)]
    if variable_name not in variables:
        return [_invalid_record(index, "unknown_variable", {}, base)]
    if not isinstance(phase, str) or phase not in _PHASES:
        return [_invalid_record(index, "invalid_phase", {"allowed": sorted(_PHASES)}, base)]
    if not isinstance(channel, str) or channel not in _CHANNELS:
        return [_invalid_record(index, "invalid_channel", {"allowed": sorted(_CHANNELS)}, base)]
    if not isinstance(source_kind, str) or source_kind not in _SOURCE_KINDS:
        return [_invalid_record(index, "invalid_source_kind", {"allowed": sorted(_SOURCE_KINDS)}, base)]

    try:
        origin = _timestamp(record["consumer_origin"])
        source = None if record["source_time"] is None else _timestamp(record["source_time"])
    except (TypeError, ValueError) as exc:
        return [_invalid_record(index, "invalid_timestamp", {"error": str(exc)}, base)]

    if channel == "static":
        if source is not None or source_kind != "static":
            return [_invalid_record(index, "static_record_requires_null_source_time", {}, base)]
        return []
    if source is None:
        return [_invalid_record(index, "source_time_must_be_timestamp", {}, base)]

    try:
        effective_lag = _effective_lag(origin, source, frequency)
    except (TypeError, ValueError) as exc:
        return [_invalid_record(index, "invalid_frequency_or_lag", {"error": str(exc)}, base)]
    evidence = _base_evidence(index, record)
    evidence.update(
        {
            "origin": origin.isoformat(),
            "source_time": source.isoformat(),
            "effective_lag": effective_lag,
            "phase": phase,
            "channel": channel,
        }
    )
    variable = variables[variable_name]
    # Target and past-observed inputs are future-sensitive. Known-future
    # inputs are intentionally not rejected only because their timestamp is
    # after the origin; TIME002/TSFM rules own that contract.
    future_sensitive = variable.role == "target" or variable.tsfm_role == "past_observed"
    if source > origin and future_sensitive:
        evidence["reason"] = "source_time_after_origin"
        return [_future_finding(evidence)]

    declared_lag = record.get("declared_lag")
    if declared_lag is not None:
        if isinstance(declared_lag, bool) or not isinstance(declared_lag, int) or declared_lag < 0:
            evidence["reason"] = "declared_lag_invalid"
            return [_invalid_record(index, "declared_lag_invalid", {}, evidence)]
        if variable.allowed_lags and declared_lag not in variable.allowed_lags:
            evidence["reason"] = "declared_lag_not_allowed"
            evidence["allowed_lags"] = list(variable.allowed_lags)
            return [_future_finding(evidence, message="declared input lag is not allowed by the variable contract")]
    return []


def _future_finding(evidence: dict[str, Any], message: str = "model input contains future target or past-observed values") -> Finding:
    source_time = evidence.get("source_time")
    origin = evidence.get("origin")
    return Finding(
        rule_id="FUTURE001",
        severity=Severity.ERROR,
        message=message,
        evidence=evidence,
        affected_time_range=(source_time, origin) if source_time is not None and origin is not None else None,
        remediation="Remove the future source from the input lineage or correct its declared lag and input role.",
    )


def _insufficient(reason: str, extra: dict[str, Any] | None = None) -> Finding:
    evidence = _base_evidence(None, {})
    evidence["reason"] = "insufficient_input"
    evidence["detail"] = reason
    if extra:
        evidence.update(extra)
    return Finding(
        rule_id="FUTURE001",
        severity=Severity.INFO,
        message="input_lineage is insufficient for FUTURE001",
        evidence=evidence,
        affected_time_range=None,
        remediation="Provide a version 1 input_lineage artifact; this result is not a clean audit.",
    )


def _invalid_record(
    index: int,
    reason: str,
    extra: dict[str, Any] | None = None,
    evidence: dict[str, Any] | None = None,
) -> Finding:
    result = _base_evidence(index, {}) if evidence is None else dict(evidence)
    result["reason"] = "insufficient_input"
    result["detail"] = reason
    if extra:
        result.update(extra)
    return Finding(
        rule_id="FUTURE001",
        severity=Severity.INFO,
        message="input_lineage record is insufficient for FUTURE001",
        evidence=result,
        affected_time_range=None,
        remediation="Correct the input_lineage record before treating the audit as complete.",
    )


def _base_evidence(index: int | None, record: Mapping[str, Any]) -> dict[str, Any]:
    return {
        "variable": record.get("variable"),
        "origin": record.get("consumer_origin"),
        "source_time": record.get("source_time"),
        "effective_lag": None,
        "phase": record.get("phase"),
        "channel": record.get("channel"),
        "reason": None,
        "lineage_record_index": index,
    }


def _timestamp(value: Any) -> datetime:
    if isinstance(value, datetime):
        result = value
    else:
        result = datetime.fromisoformat(str(value).strip())
    if result.tzinfo is None:
        raise ValueError("timestamps must include timezone information")
    return result


def _effective_lag(origin: datetime, source: datetime, frequency: str) -> int | float:
    step = _frequency_delta(frequency).total_seconds()
    if step <= 0:
        raise ValueError("frequency must be positive")
    value = (origin - source).total_seconds() / step
    return int(value) if value.is_integer() else value


def _frequency_delta(frequency: str) -> timedelta:
    match = re.fullmatch(r"(\d+)\s*([smhdw])", frequency.strip().lower())
    if match is None:
        raise ValueError("frequency must use <integer><s|m|h|d|w>")
    amount, unit = int(match.group(1)), _FREQUENCY_UNITS[match.group(2)]
    return timedelta(**{unit: amount})
