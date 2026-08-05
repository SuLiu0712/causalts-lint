"""Day 5 time-contract rule.

This is intentionally a basic consistency check, not a future-leakage engine.
"""

from __future__ import annotations

import re
from datetime import datetime, timedelta
from typing import Any

from ..audit import AuditContext, AuditStatus, Finding, RuleResult, Severity

_FREQUENCY_UNITS = {"s": "seconds", "m": "minutes", "h": "hours", "d": "days", "w": "weeks"}


def check_time_contract(context: AuditContext) -> RuleResult:
    """Check columns, cutoff ordering, and horizon coverage for tabular data.

    The function performs no I/O and does not infer leakage from correlations.
    With no data it abstains by returning no findings.
    """
    if context.data is None:
        return RuleResult(
            rule_id="TIME003",
            status=AuditStatus.INSUFFICIENT_INPUT,
            missing_artifacts=("data",),
            summary="TIME003 requires tabular data with declared time columns.",
        )
    findings = _check_time_contract_findings(context)
    return _result("TIME003", findings, "Checked basic time-contract consistency.")


def _check_time_contract_findings(context: AuditContext) -> list[Finding]:
    """Preserve the original TIME003 detection logic."""
    data: Any = context.data
    columns = {str(column) for column in getattr(data, "columns", ())}
    required = {context.spec.time.column, context.spec.prediction_time}
    missing = sorted(required - columns)
    if missing:
        return [_finding("missing_required_columns", {"missing_columns": missing})]

    try:
        observed = _timestamps(data[context.spec.time.column])
        predictions = _timestamps(data[context.spec.prediction_time])
        cutoff = _timestamp(context.spec.cutoff)
        step = _frequency_delta(context.spec.time.frequency)
    except (KeyError, TypeError, ValueError) as exc:
        return [
            _finding(
                "invalid_time_values",
                {"error": str(exc), "frequency": context.spec.time.frequency},
            )
        ]
    if not observed or not predictions:
        return [_finding("empty_time_columns", {"observed_count": len(observed), "prediction_count": len(predictions)})]

    try:
        observed_min, observed_max = min(observed), max(observed)
        prediction_min, prediction_max = min(predictions), max(predictions)
        if prediction_min <= cutoff:
            return [
                _finding(
                    "prediction_before_cutoff",
                    {
                        "prediction_min": prediction_min.isoformat(),
                        "cutoff": cutoff.isoformat(),
                    },
                    (prediction_min.isoformat(), cutoff.isoformat()),
                )
            ]
        required_end = prediction_max + step * context.spec.horizon
        if observed_min > prediction_min or observed_max < required_end:
            return [
                _finding(
                    "horizon_outside_time_range",
                    {
                        "observed_range": [observed_min.isoformat(), observed_max.isoformat()],
                        "prediction_range": [prediction_min.isoformat(), prediction_max.isoformat()],
                        "required_end": required_end.isoformat(),
                    },
                    (prediction_min.isoformat(), required_end.isoformat()),
                )
            ]
    except TypeError as exc:
        return [_finding("timezone_mismatch", {"error": str(exc)})]
    return []


def check_time002(context: AuditContext) -> RuleResult:
    """Check declared feature availability against each forecast origin.

    This checks only explicit availability declarations. It does not verify the
    real-world publication process and does not inspect model lineage traces.
    """
    if context.data is None:
        return RuleResult(
            rule_id="TIME002",
            status=AuditStatus.INSUFFICIENT_INPUT,
            missing_artifacts=("data",),
            summary="TIME002 requires tabular data with forecast origins and availability fields.",
        )
    findings = _check_time002_findings(context)
    return _result("TIME002", findings, "Checked declared feature availability at forecast origins.")


def _check_time002_findings(context: AuditContext) -> list[Finding]:
    """Preserve the original TIME002 detection logic."""
    data: Any = context.data
    columns = {str(column) for column in getattr(data, "columns", ())}
    origin_column = context.spec.prediction_time
    time_column = context.spec.time.column
    if origin_column not in columns:
        return []
    origins = list(data[origin_column])
    findings: list[Finding] = []
    for variable in context.spec.variables:
        if variable.available_at is not None:
            if variable.available_at not in columns:
                continue
            available_values = list(data[variable.available_at])
            for origin_value, available_value in zip(origins, available_values):
                findings.extend(
                    _availability_finding(
                        variable.name,
                        origin_value,
                        available_value,
                        "available_at_after_prediction_time",
                    )
                )
        elif variable.availability_lag is not None:
            if time_column not in columns:
                continue
            lag = _duration_delta(variable.availability_lag)
            event_values = list(data[time_column])
            for origin_value, event_value in zip(origins, event_values):
                try:
                    event_time = _timestamp(event_value)
                    available_time = event_time + lag
                except (TypeError, ValueError) as exc:
                    findings.append(
                        _time002_finding(
                            variable.name,
                            origin_value,
                            None,
                            "invalid_event_or_lag",
                            {"error": str(exc)},
                        )
                    )
                    continue
                findings.extend(
                    _availability_finding(
                        variable.name,
                        origin_value,
                        available_time,
                        "availability_lag_after_prediction_time",
                    )
                )
    return findings


def _result(rule_id: str, findings: list[Finding], summary: str) -> RuleResult:
    return RuleResult(
        rule_id=rule_id,
        status=AuditStatus.FAIL if findings else AuditStatus.PASS,
        findings=tuple(findings),
        summary=summary,
    )


def _availability_finding(
    variable: str, origin_value: Any, available_value: Any, reason: str
) -> list[Finding]:
    try:
        origin = _timestamp(origin_value)
        available = _timestamp(available_value)
        if available <= origin:
            return []
    except (TypeError, ValueError) as exc:
        return [_time002_finding(variable, origin_value, available_value, "invalid_time", {"error": str(exc)})]
    return [
        _time002_finding(
            variable,
            origin,
            available,
            reason,
            {},
        )
    ]


def _time002_finding(
    variable: str,
    origin: Any,
    available_time: Any,
    reason: str,
    extra: dict[str, Any],
) -> Finding:
    origin_text = _evidence_time(origin)
    available_text = _evidence_time(available_time)
    return Finding(
        rule_id="TIME002",
        severity=Severity.ERROR,
        message="feature is not available at prediction_time",
        evidence={
            "variable": variable,
            "origin": origin_text,
            "available_time": available_text,
            "reason": reason,
            **extra,
        },
        affected_time_range=(origin_text, available_text)
        if origin_text is not None and available_text is not None
        else None,
        remediation="Correct the availability declaration or remove the feature from this origin.",
    )


def _evidence_time(value: Any) -> str | None:
    if value is None:
        return None
    try:
        return _timestamp(value).isoformat()
    except (TypeError, ValueError):
        return str(value)


def _finding(issue: str, evidence: dict[str, Any], time_range: tuple[str, str] | None = None) -> Finding:
    messages = {
        "missing_required_columns": "time contract references columns that are absent from data",
        "invalid_time_values": "time contract contains values that are not parseable timestamps",
        "empty_time_columns": "time contract cannot be checked on empty time columns",
        "prediction_before_cutoff": "prediction_time must be after cutoff",
        "horizon_outside_time_range": "time range does not cover the declared prediction horizon",
        "timezone_mismatch": "time values and cutoff have incompatible timezone information",
    }
    remediations = {
        "invalid_time_values": "Use ISO-8601 time values and a supported frequency such as 1w.",
    }
    return Finding(
        rule_id="TIME003",
        severity=Severity.ERROR,
        message=messages[issue],
        evidence={"issue": issue, **evidence},
        affected_time_range=time_range,
        remediation=remediations.get(
            issue,
            "Align the declared time columns, cutoff, frequency, and horizon with the data.",
        ),
    )


def _timestamps(values: Any) -> list[datetime]:
    return [_timestamp(value) for value in list(values)]


def _timestamp(value: Any) -> datetime:
    if isinstance(value, datetime):
        return value
    text = str(value).strip()
    return datetime.fromisoformat(text)


def _frequency_delta(frequency: str) -> timedelta:
    match = re.fullmatch(r"(\d+)\s*([smhdw])", frequency.strip().lower())
    if match is None:
        raise ValueError("frequency must use <integer><s|m|h|d|w>, for example 1h")
    amount, unit = int(match.group(1)), _FREQUENCY_UNITS[match.group(2)]
    return timedelta(**{unit: amount})


def _duration_delta(duration: str) -> timedelta:
    match = re.fullmatch(r"(\d+)\s*([smhdw])", duration.strip().lower())
    if match is None:
        raise ValueError("availability_lag must use <integer><s|m|h|d|w>")
    amount, unit = int(match.group(1)), _FREQUENCY_UNITS[match.group(2)]
    return timedelta(**{unit: amount})
