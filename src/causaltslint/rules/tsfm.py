"""Experimental TSFM adapter-contract checks using explicit fake-adapter traces."""

from __future__ import annotations

from collections.abc import Mapping, Sequence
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
    "adapter_id",
    "model_id",
    "phase",
    "consumer_origin",
    "fold_id",
    "comparison_id",
    "context_length",
    "horizon",
    "declared_inputs",
    "consumed_inputs",
    "dropped_inputs",
}
_INPUT_FIELDS = {"variable", "role", "channel", "length"}
_DROPPED_INPUT_FIELDS = {"variable", "role", "channel", "reason"}
_ROLES = {"target", "past_observed", "known_future_covariate", "static"}
_CHANNELS = {"target_context", "past_covariate", "known_future_covariate", "static"}
_EXPECTED_CHANNELS = {
    "target": "target_context",
    "past_observed": "past_covariate",
    "known_future_covariate": "known_future_covariate",
    "static": "static",
}


def check_tsfm001(context: AuditContext) -> RuleResult:
    """Check role-to-channel consistency in an explicit adapter consumption trace.

    The rule only reads ``artifacts["adapter_consumption_trace"]``. It does
    not load a model, inspect attention, infer input provenance, or check a
    known-future variable's real-world availability.
    """
    raw_trace = context.artifacts.get("adapter_consumption_trace")
    if raw_trace is None:
        findings = [_insufficient("adapter_consumption_trace_missing")]
        return RuleResult(
            rule_id="TSFM001",
            status=AuditStatus.INSUFFICIENT_INPUT,
            findings=tuple(findings),
            missing_artifacts=("adapter_consumption_trace",),
            summary="TSFM001 could not inspect adapter consumption without a trace.",
        )
    try:
        trace = parse_artifact_envelope(raw_trace, expected_type=ArtifactType.ADAPTER_CONSUMPTION_TRACE)
    except ArtifactEnvelopeError as exc:
        findings = [_insufficient("invalid_artifact_envelope", {"error": str(exc)})]
        return RuleResult(
            rule_id="TSFM001",
            status=AuditStatus.INSUFFICIENT_INPUT,
            findings=tuple(findings),
            summary="TSFM001 received an invalid adapter-consumption envelope.",
        )
    if trace.coverage is ArtifactCoverage.NOT_APPLICABLE:
        if trace.records:
            findings = [_insufficient("not_applicable_requires_empty_records")]
            return RuleResult(
                rule_id="TSFM001",
                status=AuditStatus.INSUFFICIENT_INPUT,
                findings=tuple(findings),
                summary="TSFM001 received an invalid adapter-consumption envelope.",
            )
        return RuleResult(
            rule_id="TSFM001",
            status=AuditStatus.NOT_APPLICABLE,
            summary="The trace explicitly declares no applicable adapter invocation.",
        )
    findings = _check_records(trace.records)
    if trace.coverage is ArtifactCoverage.PARTIAL:
        findings.insert(0, _insufficient("adapter_consumption_trace_coverage_partial"))
    if any(finding.severity is Severity.ERROR for finding in findings):
        return RuleResult(
            rule_id="TSFM001",
            status=AuditStatus.FAIL,
            findings=tuple(findings),
            summary="TSFM001 found an invalid TSFM role-to-channel assignment.",
        )
    if findings:
        return RuleResult(
            rule_id="TSFM001",
            status=AuditStatus.INSUFFICIENT_INPUT,
            findings=tuple(findings),
            summary="TSFM001 received incomplete or invalid adapter-consumption evidence.",
        )
    return RuleResult(
        rule_id="TSFM001",
        status=AuditStatus.PASS,
        summary="Checked declared and consumed TSFM input roles against adapter channels.",
    )


def check_tsfm002(context: AuditContext) -> RuleResult:
    """Check declared, consumed, dropped, and length contracts in a fake-adapter trace.

    The rule only reads ``artifacts["adapter_consumption_trace"]``. It does
    not check role/channel consistency, model behavior, or data availability.
    """
    raw_trace = context.artifacts.get("adapter_consumption_trace")
    if raw_trace is None:
        findings = [_tsfm002_insufficient("adapter_consumption_trace_missing")]
        return RuleResult(
            rule_id="TSFM002",
            status=AuditStatus.INSUFFICIENT_INPUT,
            findings=tuple(findings),
            missing_artifacts=("adapter_consumption_trace",),
            summary="TSFM002 could not inspect model I/O without an adapter-consumption trace.",
        )
    try:
        trace = parse_artifact_envelope(raw_trace, expected_type=ArtifactType.ADAPTER_CONSUMPTION_TRACE)
    except ArtifactEnvelopeError as exc:
        findings = [_tsfm002_insufficient("invalid_artifact_envelope", {"error": str(exc)})]
        return RuleResult(
            rule_id="TSFM002",
            status=AuditStatus.INSUFFICIENT_INPUT,
            findings=tuple(findings),
            summary="TSFM002 received an invalid adapter-consumption envelope.",
        )
    if trace.coverage is ArtifactCoverage.NOT_APPLICABLE:
        if trace.records:
            findings = [_tsfm002_insufficient("not_applicable_requires_empty_records")]
            return RuleResult(
                rule_id="TSFM002",
                status=AuditStatus.INSUFFICIENT_INPUT,
                findings=tuple(findings),
                summary="TSFM002 received an invalid adapter-consumption envelope.",
            )
        return RuleResult(
            rule_id="TSFM002",
            status=AuditStatus.NOT_APPLICABLE,
            summary="The trace explicitly declares no applicable adapter invocation.",
        )
    findings = _check_tsfm002_records(trace.records)
    if trace.coverage is ArtifactCoverage.PARTIAL:
        findings.insert(0, _tsfm002_insufficient("adapter_consumption_trace_coverage_partial"))
    if any(finding.severity is Severity.ERROR for finding in findings):
        return RuleResult(
            rule_id="TSFM002",
            status=AuditStatus.FAIL,
            findings=tuple(findings),
            summary="TSFM002 found a declared-versus-consumed model I/O contract violation.",
        )
    if findings:
        return RuleResult(
            rule_id="TSFM002",
            status=AuditStatus.INSUFFICIENT_INPUT,
            findings=tuple(findings),
            summary="TSFM002 received incomplete or invalid adapter-consumption evidence.",
        )
    return RuleResult(
        rule_id="TSFM002",
        status=AuditStatus.PASS,
        summary="Checked declared, consumed, dropped, and length aspects of TSFM model I/O.",
    )


def check_tsfm003(context: AuditContext) -> RuleResult:
    """Check consumed-information-set parity for model calls in one comparison.

    The rule only reads ``artifacts["adapter_consumption_trace"]``. It does
    not evaluate performance, model internals, complexity, or prediction error.
    """
    raw_trace = context.artifacts.get("adapter_consumption_trace")
    if raw_trace is None:
        findings = [_tsfm003_insufficient("adapter_consumption_trace_missing")]
        return RuleResult(
            rule_id="TSFM003",
            status=AuditStatus.INSUFFICIENT_INPUT,
            findings=tuple(findings),
            missing_artifacts=("adapter_consumption_trace",),
            summary="TSFM003 could not compare model information sets without a trace.",
        )
    try:
        trace = parse_artifact_envelope(raw_trace, expected_type=ArtifactType.ADAPTER_CONSUMPTION_TRACE)
    except ArtifactEnvelopeError as exc:
        findings = [_tsfm003_insufficient("invalid_artifact_envelope", {"error": str(exc)})]
        return RuleResult(
            rule_id="TSFM003",
            status=AuditStatus.INSUFFICIENT_INPUT,
            findings=tuple(findings),
            summary="TSFM003 received an invalid adapter-consumption envelope.",
        )
    if trace.coverage is ArtifactCoverage.NOT_APPLICABLE:
        if trace.records:
            findings = [_tsfm003_insufficient("not_applicable_requires_empty_records")]
            return RuleResult(
                rule_id="TSFM003",
                status=AuditStatus.INSUFFICIENT_INPUT,
                findings=tuple(findings),
                summary="TSFM003 received an invalid adapter-consumption envelope.",
            )
        return RuleResult(
            rule_id="TSFM003",
            status=AuditStatus.NOT_APPLICABLE,
            summary="The trace explicitly declares no applicable model comparison.",
        )
    groups, findings = _parse_tsfm003_groups(trace.records)
    if trace.coverage is ArtifactCoverage.PARTIAL:
        findings.insert(0, _tsfm003_insufficient("adapter_consumption_trace_coverage_partial"))
    if not findings:
        findings.extend(_parity_findings(groups))
    if any(finding.severity is Severity.ERROR for finding in findings):
        return RuleResult(
            rule_id="TSFM003",
            status=AuditStatus.FAIL,
            findings=tuple(findings),
            summary="TSFM003 found models with non-equivalent consumed information sets.",
        )
    if findings:
        return RuleResult(
            rule_id="TSFM003",
            status=AuditStatus.INSUFFICIENT_INPUT,
            findings=tuple(findings),
            summary="TSFM003 received incomplete or invalid comparison evidence.",
        )
    if not any(len(group) >= 2 for group in groups.values()):
        return RuleResult(
            rule_id="TSFM003",
            status=AuditStatus.NOT_APPLICABLE,
            summary="No comparison_id contains two distinct model inputs to compare.",
        )
    return RuleResult(
        rule_id="TSFM003",
        status=AuditStatus.PASS,
        summary="Checked target, context, future, static, and horizon parity across compared models.",
    )


def _parse_tsfm003_groups(records: object) -> tuple[dict[str, list[dict[str, Any]]], list[Finding]]:
    if not isinstance(records, Sequence) or isinstance(records, (str, bytes)):
        return {}, [_tsfm003_insufficient("adapter_consumption_trace_records_must_be_list")]
    groups: dict[str, list[dict[str, Any]]] = {}
    findings: list[Finding] = []
    for index, raw_record in enumerate(records):
        parsed, record_findings = _parse_tsfm003_record(index, raw_record)
        findings.extend(record_findings)
        if parsed is not None:
            groups.setdefault(parsed["comparison_id"], []).append(parsed)
    return groups, findings


def _parse_tsfm003_record(index: int, raw_record: object) -> tuple[dict[str, Any] | None, list[Finding]]:
    if not isinstance(raw_record, Mapping):
        return None, [_tsfm003_insufficient("record_must_be_mapping", {"trace_record_index": index})]
    unknown = sorted(str(key) for key in set(raw_record) - _RECORD_FIELDS)
    if unknown:
        return None, [_tsfm003_insufficient("unknown_trace_record_field", {"fields": unknown, "trace_record_index": index})]
    required = {
        "record_id",
        "model_id",
        "consumer_origin",
        "comparison_id",
        "context_length",
        "horizon",
        "consumed_inputs",
    }
    missing = sorted(required - set(raw_record))
    if missing:
        return None, [_tsfm003_insufficient("missing_required_field", {"fields": missing, "trace_record_index": index})]
    if not all(_non_empty_string(raw_record[name]) for name in ("record_id", "model_id", "consumer_origin", "comparison_id")):
        return None, [_tsfm003_insufficient("required_string_field_invalid", {"trace_record_index": index})]
    if not _positive_int(raw_record["context_length"]) or not _positive_int(raw_record["horizon"]):
        return None, [_tsfm003_insufficient("context_length_or_horizon_invalid", {"trace_record_index": index})]
    consumed, input_findings = _parse_tsfm002_inputs(index, "consumed_inputs", raw_record["consumed_inputs"])
    if input_findings:
        return None, [_tsfm003_insufficient("invalid_consumed_inputs", {"source_findings": [item.evidence for item in input_findings]})]
    information_set = {
        "target": sorted(item["variable"] for item in consumed if item["role"] == "target"),
        "context_variables": sorted(item["variable"] for item in consumed if item["role"] == "past_observed"),
        "future_covariates": sorted(
            item["variable"] for item in consumed if item["role"] == "known_future_covariate"
        ),
        "static_variables": sorted(item["variable"] for item in consumed if item["role"] == "static"),
        "context_length": raw_record["context_length"],
        "horizon": raw_record["horizon"],
    }
    return {
        "comparison_id": raw_record["comparison_id"],
        "model_id": raw_record["model_id"],
        "record_id": raw_record["record_id"],
        "origin": raw_record["consumer_origin"],
        "information_set": information_set,
    }, []


def _parity_findings(groups: dict[str, list[dict[str, Any]]]) -> list[Finding]:
    findings: list[Finding] = []
    for comparison_id, group in groups.items():
        models: dict[str, dict[str, Any]] = {}
        for record in group:
            model_id = record["model_id"]
            if model_id in models:
                findings.append(
                    _tsfm003_insufficient(
                        "duplicate_model_id_in_comparison",
                        {"comparison_id": comparison_id, "model_id": model_id},
                    )
                )
            else:
                models[model_id] = record
        if len(models) < 2:
            continue
        reference_model_id = min(models)
        reference = models[reference_model_id]
        for model_id, candidate in models.items():
            if model_id == reference_model_id:
                continue
            findings.extend(_compare_information_sets(comparison_id, reference, candidate))
    return findings


def _compare_information_sets(
    comparison_id: str, reference: dict[str, Any], candidate: dict[str, Any]
) -> list[Finding]:
    findings: list[Finding] = []
    reference_set = reference["information_set"]
    candidate_set = candidate["information_set"]
    set_fields = {
        "target": "target_set_mismatch",
        "context_variables": "context_variable_set_mismatch",
        "future_covariates": "future_covariate_set_mismatch",
        "static_variables": "static_variable_set_mismatch",
    }
    for field, reason in set_fields.items():
        reference_values = set(reference_set[field])
        candidate_values = set(candidate_set[field])
        if reference_values != candidate_values:
            findings.append(
                _tsfm003_finding(
                    reason,
                    {
                        "comparison_id": comparison_id,
                        "reference_model_id": reference["model_id"],
                        "model_id": candidate["model_id"],
                        "reference_record_id": reference["record_id"],
                        "record_id": candidate["record_id"],
                        "origin": candidate["origin"],
                        "information_set_component": field,
                        "missing_from_model": sorted(reference_values - candidate_values),
                        "extra_for_model": sorted(candidate_values - reference_values),
                    },
                    "compared models received different consumed variables",
                )
            )
    for field, reason in (("context_length", "context_length_mismatch"), ("horizon", "horizon_mismatch")):
        if reference_set[field] != candidate_set[field]:
            findings.append(
                _tsfm003_finding(
                    reason,
                    {
                        "comparison_id": comparison_id,
                        "reference_model_id": reference["model_id"],
                        "model_id": candidate["model_id"],
                        "reference_value": reference_set[field],
                        "model_value": candidate_set[field],
                    },
                    "compared models received different temporal input lengths",
                )
            )
    return findings


def _tsfm003_finding(reason: str, evidence: dict[str, Any], message: str) -> Finding:
    return Finding(
        rule_id="TSFM003",
        severity=Severity.ERROR,
        message=message,
        evidence={**evidence, "reason": reason},
        affected_time_range=None,
        remediation="Provide each compared model with the same declared consumed information set and horizon.",
    )


def _tsfm003_insufficient(detail: str, extra: dict[str, Any] | None = None) -> Finding:
    evidence: dict[str, Any] = {"reason": "insufficient_input", "detail": detail}
    if extra:
        evidence.update(extra)
    return Finding(
        rule_id="TSFM003",
        severity=Severity.INFO,
        message="adapter_consumption_trace is insufficient for TSFM003",
        evidence=evidence,
        affected_time_range=None,
        remediation="Provide complete paired model records with one comparison_id before treating parity as established.",
    )


def _check_tsfm002_records(records: object) -> list[Finding]:
    if not isinstance(records, Sequence) or isinstance(records, (str, bytes)):
        return [_tsfm002_insufficient("adapter_consumption_trace_records_must_be_list")]
    findings: list[Finding] = []
    for index, raw_record in enumerate(records):
        findings.extend(_check_tsfm002_record(index, raw_record))
    return findings


def _check_tsfm002_record(index: int, raw_record: object) -> list[Finding]:
    if not isinstance(raw_record, Mapping):
        return [_tsfm002_insufficient("record_must_be_mapping", {"trace_record_index": index})]
    unknown = sorted(str(key) for key in set(raw_record) - _RECORD_FIELDS)
    if unknown:
        return [_tsfm002_insufficient("unknown_trace_record_field", {"fields": unknown, "trace_record_index": index})]
    required = {
        "record_id",
        "adapter_id",
        "model_id",
        "phase",
        "consumer_origin",
        "context_length",
        "horizon",
        "declared_inputs",
        "consumed_inputs",
        "dropped_inputs",
    }
    missing = sorted(required - set(raw_record))
    if missing:
        return [_tsfm002_insufficient("missing_required_field", {"fields": missing, "trace_record_index": index})]
    if not all(_non_empty_string(raw_record[name]) for name in ("record_id", "adapter_id", "model_id", "phase", "consumer_origin")):
        return [_tsfm002_insufficient("required_string_field_invalid", {"trace_record_index": index})]
    if not _positive_int(raw_record["context_length"]) or not _positive_int(raw_record["horizon"]):
        return [_tsfm002_insufficient("context_length_or_horizon_invalid", {"trace_record_index": index})]

    declared, declared_findings = _parse_tsfm002_inputs(index, "declared_inputs", raw_record["declared_inputs"])
    consumed, consumed_findings = _parse_tsfm002_inputs(index, "consumed_inputs", raw_record["consumed_inputs"])
    dropped, dropped_findings = _parse_dropped_inputs(index, raw_record["dropped_inputs"])
    findings = declared_findings + consumed_findings + dropped_findings
    if findings:
        return findings

    record_evidence = {
        "trace_record_index": index,
        "record_id": raw_record["record_id"],
        "adapter_id": raw_record["adapter_id"],
        "model_id": raw_record["model_id"],
        "origin": raw_record["consumer_origin"],
        "context_length": raw_record["context_length"],
        "horizon": raw_record["horizon"],
    }
    declared_by_variable = {item["variable"]: item for item in declared}
    consumed_by_variable = {item["variable"]: item for item in consumed}
    dropped_by_variable = {item["variable"]: item for item in dropped}

    for variable, declared_input in declared_by_variable.items():
        if variable not in consumed_by_variable:
            findings.append(
                _tsfm002_finding(
                    "declared_input_not_consumed",
                    {
                        **record_evidence,
                        **declared_input,
                        "dropped_recorded": variable in dropped_by_variable,
                    },
                    "a declared TSFM input was not consumed by the adapter",
                )
            )
    for variable, dropped_input in dropped_by_variable.items():
        matching_declared_input = declared_by_variable.get(variable)
        if matching_declared_input is None:
            findings.append(
                _tsfm002_finding(
                    "dropped_input_not_declared",
                    {**record_evidence, **dropped_input},
                    "the adapter reports a dropped input that was never declared",
                )
            )
            continue
        if variable in consumed_by_variable:
            findings.append(
                _tsfm002_finding(
                    "dropped_input_still_consumed",
                    {**record_evidence, **dropped_input},
                    "the adapter reports an input as dropped and consumed in the same call",
                )
            )
        if (dropped_input["role"], dropped_input["channel"]) != (
            matching_declared_input["role"],
            matching_declared_input["channel"],
        ):
            findings.append(
                _tsfm002_finding(
                    "dropped_input_contract_mismatch",
                    {
                        **record_evidence,
                        "declared_input": matching_declared_input,
                        "dropped_input": dropped_input,
                    },
                    "the dropped-input record disagrees with the declared input contract",
                )
            )
    for consumed_input in consumed:
        expected_length = _expected_length(consumed_input["role"], raw_record["context_length"], raw_record["horizon"])
        if consumed_input["role"] == "known_future_covariate" and consumed_input["length"] < expected_length:
            findings.append(
                _tsfm002_finding(
                    "known_future_length_below_horizon",
                    {**record_evidence, **consumed_input, "expected_minimum_length": expected_length},
                    "known-future covariate length does not cover the declared horizon",
                )
            )
        elif consumed_input["role"] != "known_future_covariate" and consumed_input["length"] != expected_length:
            findings.append(
                _tsfm002_finding(
                    "input_length_mismatch",
                    {**record_evidence, **consumed_input, "expected_length": expected_length},
                    "consumed input length is incompatible with the declared context contract",
                )
            )
    return findings


def _parse_tsfm002_inputs(
    record_index: int, input_set: str, values: object
) -> tuple[list[dict[str, Any]], list[Finding]]:
    if not isinstance(values, list):
        return [], [_tsfm002_insufficient(f"{input_set}_must_be_list", {"trace_record_index": record_index})]
    parsed_inputs: list[dict[str, Any]] = []
    findings: list[Finding] = []
    for input_index, raw_input in enumerate(values):
        parsed = _parse_input(record_index, input_set, input_index, raw_input)
        if isinstance(parsed, Finding):
            findings.append(_tsfm002_insufficient("invalid_input", {"source_evidence": parsed.evidence}))
        else:
            parsed_inputs.append(parsed)
    return parsed_inputs, findings


def _parse_dropped_inputs(record_index: int, values: object) -> tuple[list[dict[str, Any]], list[Finding]]:
    if not isinstance(values, list):
        return [], [_tsfm002_insufficient("dropped_inputs_must_be_list", {"trace_record_index": record_index})]
    parsed_inputs: list[dict[str, Any]] = []
    findings: list[Finding] = []
    for input_index, raw_input in enumerate(values):
        base = {"trace_record_index": record_index, "dropped_input_index": input_index}
        if not isinstance(raw_input, Mapping):
            findings.append(_tsfm002_insufficient("dropped_input_must_be_mapping", base))
            continue
        unknown = sorted(str(key) for key in set(raw_input) - _DROPPED_INPUT_FIELDS)
        missing = sorted(_DROPPED_INPUT_FIELDS - set(raw_input))
        if unknown or missing:
            findings.append(
                _tsfm002_insufficient("invalid_dropped_input_fields", {**base, "unknown": unknown, "missing": missing})
            )
            continue
        variable, role, channel, reason = (
            raw_input["variable"],
            raw_input["role"],
            raw_input["channel"],
            raw_input["reason"],
        )
        if not _non_empty_string(variable) or not _non_empty_string(reason):
            findings.append(_tsfm002_insufficient("dropped_input_string_field_invalid", base))
            continue
        if not isinstance(role, str) or role not in _ROLES:
            findings.append(_tsfm002_insufficient("dropped_input_role_invalid", {**base, "role": role}))
            continue
        if not isinstance(channel, str) or channel not in _CHANNELS:
            findings.append(_tsfm002_insufficient("dropped_input_channel_invalid", {**base, "channel": channel}))
            continue
        parsed_inputs.append({**base, "variable": variable, "role": role, "channel": channel, "reason": reason})
    return parsed_inputs, findings


def _expected_length(role: str, context_length: int, horizon: int) -> int:
    if role in {"target", "past_observed"}:
        return context_length
    if role == "known_future_covariate":
        return horizon
    return 1


def _tsfm002_finding(reason: str, evidence: dict[str, Any], message: str) -> Finding:
    return Finding(
        rule_id="TSFM002",
        severity=Severity.ERROR,
        message=message,
        evidence={**evidence, "reason": reason},
        affected_time_range=None,
        remediation="Align declared inputs, consumed inputs, dropped-input records, and context/horizon lengths.",
    )


def _tsfm002_insufficient(detail: str, extra: dict[str, Any] | None = None) -> Finding:
    evidence: dict[str, Any] = {"reason": "insufficient_input", "detail": detail}
    if extra:
        evidence.update(extra)
    return Finding(
        rule_id="TSFM002",
        severity=Severity.INFO,
        message="adapter_consumption_trace is insufficient for TSFM002",
        evidence=evidence,
        affected_time_range=None,
        remediation="Provide a complete version 1 adapter_consumption_trace before treating the audit as complete.",
    )


def _check_records(records: object) -> list[Finding]:
    if not isinstance(records, Sequence) or isinstance(records, (str, bytes)):
        return [_insufficient("adapter_consumption_trace_records_must_be_list")]
    findings: list[Finding] = []
    for index, raw_record in enumerate(records):
        findings.extend(_check_record(index, raw_record))
    return findings


def _check_record(index: int, raw_record: object) -> list[Finding]:
    if not isinstance(raw_record, Mapping):
        return [_insufficient("record_must_be_mapping", {"trace_record_index": index})]
    unknown = sorted(str(key) for key in set(raw_record) - _RECORD_FIELDS)
    if unknown:
        return [_insufficient("unknown_trace_record_field", {"fields": unknown, "trace_record_index": index})]
    required = {
        "record_id",
        "adapter_id",
        "model_id",
        "phase",
        "consumer_origin",
        "context_length",
        "horizon",
        "declared_inputs",
        "consumed_inputs",
        "dropped_inputs",
    }
    missing = sorted(required - set(raw_record))
    if missing:
        return [_insufficient("missing_required_field", {"fields": missing, "trace_record_index": index})]
    if not all(_non_empty_string(raw_record[name]) for name in ("record_id", "adapter_id", "model_id", "phase", "consumer_origin")):
        return [_insufficient("required_string_field_invalid", {"trace_record_index": index})]
    if not _positive_int(raw_record["context_length"]) or not _positive_int(raw_record["horizon"]):
        return [_insufficient("context_length_or_horizon_invalid", {"trace_record_index": index})]
    if not isinstance(raw_record["dropped_inputs"], list):
        return [_insufficient("dropped_inputs_must_be_list", {"trace_record_index": index})]

    findings: list[Finding] = []
    for input_set in ("declared_inputs", "consumed_inputs"):
        values = raw_record[input_set]
        if not isinstance(values, list):
            findings.append(_insufficient(f"{input_set}_must_be_list", {"trace_record_index": index}))
            continue
        for input_index, raw_input in enumerate(values):
            parsed = _parse_input(index, input_set, input_index, raw_input)
            if isinstance(parsed, Finding):
                findings.append(parsed)
                continue
            findings.extend(_role_channel_findings(parsed))
    return findings


def _parse_input(
    record_index: int,
    input_set: str,
    input_index: int,
    raw_input: object,
) -> dict[str, Any] | Finding:
    base = {"trace_record_index": record_index, "input_set": input_set, "input_index": input_index}
    if not isinstance(raw_input, Mapping):
        return _insufficient("input_must_be_mapping", base)
    unknown = sorted(str(key) for key in set(raw_input) - _INPUT_FIELDS)
    if unknown:
        return _insufficient("unknown_input_field", {**base, "fields": unknown})
    missing = sorted(_INPUT_FIELDS - set(raw_input))
    if missing:
        return _insufficient("missing_input_field", {**base, "fields": missing})
    variable, role, channel, length = (
        raw_input["variable"],
        raw_input["role"],
        raw_input["channel"],
        raw_input["length"],
    )
    if not _non_empty_string(variable):
        return _insufficient("variable_must_be_non_empty_string", base)
    if not isinstance(role, str) or role not in _ROLES:
        return _insufficient("invalid_role", {**base, "role": role})
    if not isinstance(channel, str) or channel not in _CHANNELS:
        return _insufficient("invalid_channel", {**base, "channel": channel})
    if not _positive_int(length):
        return _insufficient("input_length_invalid", base)
    return {**base, "variable": variable, "role": role, "channel": channel, "length": length}


def _role_channel_findings(input_record: dict[str, Any]) -> list[Finding]:
    role = input_record["role"]
    channel = input_record["channel"]
    expected_channel = _EXPECTED_CHANNELS[role]
    if channel == expected_channel:
        return []
    reason = "role_channel_mismatch"
    if role == "past_observed" and channel == "known_future_covariate":
        reason = "past_observed_in_known_future_channel"
    elif role == "target" and channel == "known_future_covariate":
        reason = "target_in_known_future_channel"
    return [
        Finding(
            rule_id="TSFM001",
            severity=Severity.ERROR,
            message="TSFM input role is incompatible with the adapter channel",
            evidence={**input_record, "expected_channel": expected_channel, "reason": reason},
            affected_time_range=None,
            remediation="Send the variable through its role-compatible adapter channel or correct the trace declaration.",
        )
    ]


def _insufficient(detail: str, extra: dict[str, Any] | None = None) -> Finding:
    evidence: dict[str, Any] = {"reason": "insufficient_input", "detail": detail}
    if extra:
        evidence.update(extra)
    return Finding(
        rule_id="TSFM001",
        severity=Severity.INFO,
        message="adapter_consumption_trace is insufficient for TSFM001",
        evidence=evidence,
        affected_time_range=None,
        remediation="Provide a complete version 1 adapter_consumption_trace before treating the audit as complete.",
    )


def _non_empty_string(value: object) -> bool:
    return isinstance(value, str) and bool(value.strip())


def _positive_int(value: object) -> bool:
    return isinstance(value, int) and not isinstance(value, bool) and value > 0
