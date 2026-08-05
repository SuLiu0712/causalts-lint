"""Experimental preprocessing-fit checks based on explicit transform traces."""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from datetime import datetime
from typing import Any

from ..artifacts import (
    ArtifactCoverage,
    ArtifactEnvelopeError,
    ArtifactType,
    parse_artifact_envelope,
)
from ..audit import AuditContext, AuditStatus, Finding, RuleResult, Severity

_RECORD_FIELDS = {
    "record_id",
    "transform_id",
    "transform_type",
    "phase",
    "fold_id",
    "input_columns",
    "fit_start",
    "fit_end",
    "read_start",
    "read_end",
    "extensions",
}
_PHASES = {"train", "validation", "prediction"}


def check_fit001(context: AuditContext) -> RuleResult:
    """Check explicit transform-fit and reference-read ranges against boundaries.

    This rule consumes only the declared transform trace, the top-level spec
    cutoff, and a matching split training boundary when a record names a fold.
    It does not inspect pipeline source code or model inputs.
    """
    raw_trace = context.artifacts.get("transform_trace")
    if raw_trace is None:
        findings = [_insufficient("transform_trace_missing")]
        return RuleResult(
            rule_id="FIT001",
            status=AuditStatus.INSUFFICIENT_INPUT,
            findings=tuple(findings),
            missing_artifacts=("transform_trace",),
            summary="FIT001 could not inspect preprocessing boundaries without transform_trace.",
        )
    try:
        trace = parse_artifact_envelope(raw_trace, expected_type=ArtifactType.TRANSFORM_TRACE)
    except ArtifactEnvelopeError as exc:
        findings = [_insufficient("invalid_artifact_envelope", {"error": str(exc)})]
        return RuleResult(
            rule_id="FIT001",
            status=AuditStatus.INSUFFICIENT_INPUT,
            findings=tuple(findings),
            summary="FIT001 received an invalid transform-trace envelope.",
        )
    if trace.coverage is ArtifactCoverage.NOT_APPLICABLE:
        if trace.records:
            findings = [_insufficient("not_applicable_requires_empty_records")]
            return RuleResult(
                rule_id="FIT001",
                status=AuditStatus.INSUFFICIENT_INPUT,
                findings=tuple(findings),
                summary="FIT001 received an invalid transform-trace envelope.",
            )
        return RuleResult(
            rule_id="FIT001",
            status=AuditStatus.NOT_APPLICABLE,
            summary="The transform trace explicitly declares no learned or reference-based transform.",
        )
    findings = _check_fit001_records(context, trace.records)
    if trace.coverage is ArtifactCoverage.PARTIAL:
        findings.insert(0, _insufficient("transform_trace_coverage_partial"))
    if any(finding.severity is Severity.ERROR for finding in findings):
        return RuleResult(
            rule_id="FIT001",
            status=AuditStatus.FAIL,
            findings=tuple(findings),
            summary="FIT001 found a boundary violation despite incomplete transform-trace coverage.",
        )
    if any(finding.severity is Severity.INFO for finding in findings):
        return RuleResult(
            rule_id="FIT001",
            status=AuditStatus.INSUFFICIENT_INPUT,
            findings=tuple(findings),
            summary="FIT001 received incomplete or invalid transform-trace evidence.",
        )
    return RuleResult(
        rule_id="FIT001",
        status=AuditStatus.FAIL if findings else AuditStatus.PASS,
        findings=tuple(findings),
        summary="Checked transform fit and reference-read boundaries.",
    )


def _check_fit001_records(context: AuditContext, records: object) -> list[Finding]:
    """Preserve FIT001 record-level detection logic after envelope parsing."""
    if not isinstance(records, Sequence) or isinstance(records, (str, bytes)):
        return [_insufficient("invalid_transform_trace", {"field": "records"})]

    findings: list[Finding] = []
    for index, raw_record in enumerate(records):
        if not isinstance(raw_record, Mapping):
            findings.append(_invalid_record(index, "record_must_be_mapping"))
            continue
        findings.extend(_check_record(context, index, raw_record))
    return findings


def _check_record(context: AuditContext, index: int, record: Mapping[str, Any]) -> list[Finding]:
    base = _base_evidence(index, record)
    unknown = sorted(str(key) for key in set(record) - _RECORD_FIELDS)
    if unknown:
        return [_invalid_record(index, "unknown_transform_trace_field", {"fields": unknown}, base)]

    required = {"record_id", "transform_id", "transform_type", "phase", "input_columns", "fit_start", "fit_end"}
    missing = sorted(required - set(record))
    if missing:
        return [_invalid_record(index, "missing_required_field", {"fields": missing}, base)]
    if not _non_empty_string(record["record_id"]):
        return [_invalid_record(index, "record_id_must_be_non_empty_string", {}, base)]
    if not _non_empty_string(record["transform_id"]):
        return [_invalid_record(index, "transform_id_must_be_non_empty_string", {}, base)]
    if not _non_empty_string(record["transform_type"]):
        return [_invalid_record(index, "transform_type_must_be_non_empty_string", {}, base)]
    if not isinstance(record["phase"], str) or record["phase"] not in _PHASES:
        return [_invalid_record(index, "invalid_phase", {"allowed": sorted(_PHASES)}, base)]
    if not _columns(record["input_columns"]):
        return [_invalid_record(index, "input_columns_must_be_non_empty_strings", {}, base)]

    has_read_start = "read_start" in record
    has_read_end = "read_end" in record
    if has_read_start != has_read_end:
        return [_invalid_record(index, "read_window_requires_start_and_end", {}, base)]
    try:
        fit_start = _timestamp(record["fit_start"])
        fit_end = _timestamp(record["fit_end"])
        read_start = _timestamp(record["read_start"]) if has_read_start else None
        read_end = _timestamp(record["read_end"]) if has_read_end else None
    except (TypeError, ValueError) as exc:
        return [_invalid_record(index, "invalid_timestamp", {"error": str(exc)}, base)]

    evidence = _base_evidence(index, record)
    evidence.update(
        {
            "fit_start": fit_start.isoformat(),
            "fit_end": fit_end.isoformat(),
            "read_start": None if read_start is None else read_start.isoformat(),
            "read_end": None if read_end is None else read_end.isoformat(),
        }
    )
    if fit_start > fit_end:
        return [_invalid_record(index, "fit_start_after_fit_end", {}, evidence)]
    if read_start is not None and read_end is not None and read_start > read_end:
        return [_invalid_record(index, "read_start_after_read_end", {}, evidence)]

    boundary = _resolve_boundary(context, record.get("fold_id"))
    if isinstance(boundary, str):
        return [_insufficient_record(evidence, boundary)]
    boundary_time, boundary_source = boundary
    evidence["boundary"] = boundary_time.isoformat()
    evidence["boundary_source"] = boundary_source
    if fit_end > boundary_time:
        evidence["reason"] = "fit_end_after_boundary"
        return [_error_finding(evidence, fit_end, "transform fit range exceeds its training boundary")]
    if read_end is not None and read_end > boundary_time:
        evidence["reason"] = "read_end_after_boundary"
        return [_error_finding(evidence, read_end, "transform reference read range exceeds its training boundary")]
    return []


def _resolve_boundary(context: AuditContext, fold_id: Any) -> tuple[datetime, str] | str:
    if fold_id is None:
        try:
            return _timestamp(context.spec.cutoff), "spec.cutoff"
        except (TypeError, ValueError):
            return "invalid_spec_cutoff"
    if not _non_empty_string(fold_id):
        return "invalid_fold_id"
    manifest = context.artifacts.get("splits")
    try:
        envelope = parse_artifact_envelope(manifest, expected_type=ArtifactType.SPLIT_MANIFEST)
    except ArtifactEnvelopeError:
        return "fold_boundary_unavailable"
    if envelope.coverage is not ArtifactCoverage.COMPLETE or not isinstance(envelope.records, Mapping):
        return "fold_boundary_unavailable"
    folds = envelope.records.get("folds")
    if not isinstance(folds, Sequence) or isinstance(folds, (str, bytes)):
        return "fold_boundary_unavailable"
    for fold in folds:
        if not isinstance(fold, Mapping) or fold.get("fold_id") != fold_id:
            continue
        train_window = fold.get("train_window")
        if not isinstance(train_window, Mapping):
            return "fold_boundary_unavailable"
        try:
            return _timestamp(train_window["end"]), "splits.folds[].train_window.end"
        except (KeyError, TypeError, ValueError):
            return "fold_boundary_unavailable"
    return "fold_boundary_unavailable"


def _error_finding(evidence: dict[str, Any], offending_end: datetime, message: str) -> Finding:
    return Finding(
        rule_id="FIT001",
        severity=Severity.ERROR,
        message=message,
        evidence=evidence,
        affected_time_range=(evidence["boundary"], offending_end.isoformat()),
        remediation="Fit and reference the transform using only observations at or before its training boundary.",
    )


def _insufficient(reason: str, extra: dict[str, Any] | None = None) -> Finding:
    evidence = _base_evidence(None, {})
    evidence["reason"] = "insufficient_input"
    evidence["detail"] = reason
    if extra:
        evidence.update(extra)
    return Finding(
        rule_id="FIT001",
        severity=Severity.INFO,
        message="transform_trace is insufficient for FIT001",
        evidence=evidence,
        affected_time_range=None,
        remediation="Provide a complete version 1 transform_trace and matching fold boundary when applicable.",
    )


def _invalid_record(
    index: int,
    detail: str,
    extra: dict[str, Any] | None = None,
    evidence: dict[str, Any] | None = None,
) -> Finding:
    result = _base_evidence(index, {}) if evidence is None else dict(evidence)
    result["reason"] = "invalid_transform_trace"
    result["detail"] = detail
    if extra:
        result.update(extra)
    return Finding(
        rule_id="FIT001",
        severity=Severity.INFO,
        message="transform_trace record is invalid for FIT001",
        evidence=result,
        affected_time_range=None,
        remediation="Correct the transform_trace record before treating the audit as complete.",
    )


def _insufficient_record(evidence: dict[str, Any], detail: str) -> Finding:
    result = dict(evidence)
    result["reason"] = "insufficient_input"
    result["detail"] = detail
    return Finding(
        rule_id="FIT001",
        severity=Severity.INFO,
        message="transform_trace is insufficient for FIT001",
        evidence=result,
        affected_time_range=None,
        remediation="Provide a complete version 1 transform_trace and matching fold boundary when applicable.",
    )


def _base_evidence(index: int | None, record: Mapping[str, Any]) -> dict[str, Any]:
    return {
        "record_id": record.get("record_id"),
        "transform_id": record.get("transform_id"),
        "transform_type": record.get("transform_type"),
        "phase": record.get("phase"),
        "fold_id": record.get("fold_id"),
        "input_columns": record.get("input_columns"),
        "fit_start": record.get("fit_start"),
        "fit_end": record.get("fit_end"),
        "read_start": record.get("read_start"),
        "read_end": record.get("read_end"),
        "boundary": None,
        "boundary_source": None,
        "reason": None,
        "transform_record_index": index,
    }


def _timestamp(value: Any) -> datetime:
    if isinstance(value, datetime):
        result = value
    else:
        result = datetime.fromisoformat(str(value).strip())
    if result.tzinfo is None:
        raise ValueError("timestamps must include timezone information")
    return result


def _non_empty_string(value: Any) -> bool:
    return isinstance(value, str) and bool(value.strip())


def _columns(value: Any) -> bool:
    return isinstance(value, list) and bool(value) and all(_non_empty_string(item) for item in value)
