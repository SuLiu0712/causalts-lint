"""Experimental split-contract checks for Day 6 evaluation manifests."""

from __future__ import annotations

import re
from datetime import datetime, timedelta
from itertools import pairwise
from typing import Any

from ..artifacts import (
    ArtifactCoverage,
    ArtifactEnvelopeError,
    ArtifactType,
    parse_artifact_envelope,
)
from ..audit import AuditContext, AuditStatus, Finding, RuleResult, Severity

_WINDOW_FIELDS = {"start", "end"}
_ROOT_FIELDS = {"version", "protocol", "frequency", "horizon", "purge", "embargo", "folds"}
_FOLD_FIELDS = {
    "fold_id",
    "origin",
    "train_window",
    "train_label_window",
    "prediction_window",
    "label_window",
}


def check_split_contract(context: AuditContext) -> RuleResult:
    """Validate an explicit split manifest without loading files or fitting models."""
    raw_manifest = context.artifacts.get("splits")
    if raw_manifest is None:
        return RuleResult(
            rule_id="SPLIT002",
            status=AuditStatus.INSUFFICIENT_INPUT,
            missing_artifacts=("splits",),
            summary="SPLIT002 requires an explicit split manifest.",
        )
    try:
        envelope = parse_artifact_envelope(raw_manifest, expected_type=ArtifactType.SPLIT_MANIFEST)
    except ArtifactEnvelopeError as exc:
        return RuleResult(
            rule_id="SPLIT002",
            status=AuditStatus.INSUFFICIENT_INPUT,
            findings=(_insufficient("invalid_artifact_envelope", {"error": str(exc)}),),
            summary="SPLIT002 received an invalid split-manifest envelope.",
        )
    if envelope.coverage is ArtifactCoverage.NOT_APPLICABLE:
        if envelope.records:
            return RuleResult(
                rule_id="SPLIT002",
                status=AuditStatus.INSUFFICIENT_INPUT,
                findings=(_insufficient("not_applicable_requires_empty_records"),),
                summary="SPLIT002 received an invalid split-manifest envelope.",
            )
        return RuleResult(
            rule_id="SPLIT002",
            status=AuditStatus.NOT_APPLICABLE,
            summary="The split-manifest envelope explicitly declares no applicable evaluation split.",
        )
    findings = _check_split_contract_findings(envelope.records)
    if envelope.coverage is ArtifactCoverage.PARTIAL:
        findings.insert(0, _insufficient("split_manifest_coverage_partial"))
    return RuleResult(
        rule_id="SPLIT002",
        status=(
            AuditStatus.FAIL
            if any(finding.severity is Severity.ERROR for finding in findings)
            else AuditStatus.INSUFFICIENT_INPUT
            if findings
            else AuditStatus.PASS
        ),
        findings=tuple(findings),
        summary="Checked explicit split-manifest window constraints.",
    )


def _check_split_contract_findings(manifest: Any) -> list[Finding]:
    """Preserve the original SPLIT002 detection logic."""
    try:
        root = _mapping(manifest, "splits")
        _reject_unknown(root, _ROOT_FIELDS, "splits")
        _require(root, _ROOT_FIELDS, "splits")
        frequency = _frequency_delta(_string(root["frequency"], "splits.frequency"))
        horizon = _positive_int(root["horizon"], "splits.horizon")
        purge = _duration(root["purge"], "splits.purge")
        embargo = _duration(root["embargo"], "splits.embargo")
        protocol = _string(root["protocol"], "splits.protocol")
        if protocol not in {"rolling", "expanding"}:
            raise ValueError("splits.protocol must be rolling or expanding")
        raw_folds = root["folds"]
        if not isinstance(raw_folds, list) or not raw_folds:
            raise ValueError("splits.folds must be a non-empty list")
        folds = [_parse_fold(item, index) for index, item in enumerate(raw_folds)]
        _check_folds(folds, protocol, frequency, horizon, purge, embargo)
    except (TypeError, ValueError, KeyError) as exc:
        return [_finding("invalid_manifest", {"error": str(exc)})]
    return []


def _check_folds(
    folds: list[dict[str, Any]],
    protocol: str,
    frequency: timedelta,
    horizon: int,
    purge: timedelta,
    embargo: timedelta,
) -> None:
    origins = [fold["origin"] for fold in folds]
    if any(left >= right for left, right in pairwise(origins)):
        raise ValueError("fold origins must be strictly increasing")
    train_lengths = [fold["train_window"]["end"] - fold["train_window"]["start"] for fold in folds]
    if protocol == "rolling" and len(set(train_lengths)) != 1:
        raise ValueError("rolling train windows must have equal duration")
    if protocol == "expanding":
        starts = [fold["train_window"]["start"] for fold in folds]
        if len(set(starts)) != 1:
            raise ValueError("expanding train windows must share the same start")
    for fold in folds:
        train = fold["train_window"]
        train_labels = fold["train_label_window"]
        prediction = fold["prediction_window"]
        labels = fold["label_window"]
        origin = fold["origin"]
        if train["end"] > origin:
            raise ValueError(f"{fold['fold_id']} train_window ends after origin")
        if train_labels["start"] < train["start"] or train_labels["end"] > train["end"]:
            raise ValueError(f"{fold['fold_id']} train_label_window is outside train_window")
        if prediction["start"] != origin or prediction["end"] != origin:
            raise ValueError(f"{fold['fold_id']} prediction_window must equal origin")
        expected_start = origin + frequency
        expected_end = origin + frequency * horizon
        if labels["start"] != expected_start or labels["end"] != expected_end:
            raise ValueError(f"{fold['fold_id']} label_window does not match origin, frequency, and horizon")
        if train_labels["end"] + purge > labels["start"]:
            raise ValueError(f"{fold['fold_id']} purge is insufficient for label-window separation")
        if train["end"] + embargo > prediction["start"]:
            raise ValueError(f"{fold['fold_id']} embargo is insufficient before prediction")


def _parse_fold(value: Any, index: int) -> dict[str, Any]:
    data = _mapping(value, f"splits.folds[{index}]")
    _reject_unknown(data, _FOLD_FIELDS, f"splits.folds[{index}]")
    _require(data, _FOLD_FIELDS, f"splits.folds[{index}]")
    return {
        "fold_id": _string(data["fold_id"], "fold_id"),
        "origin": _timestamp(data["origin"], "origin"),
        "train_window": _window(data["train_window"], "train_window"),
        "train_label_window": _window(data["train_label_window"], "train_label_window"),
        "prediction_window": _window(data["prediction_window"], "prediction_window"),
        "label_window": _window(data["label_window"], "label_window"),
    }


def _window(value: Any, path: str) -> dict[str, datetime]:
    data = _mapping(value, path)
    _reject_unknown(data, _WINDOW_FIELDS, path)
    _require(data, _WINDOW_FIELDS, path)
    start, end = _timestamp(data["start"], f"{path}.start"), _timestamp(data["end"], f"{path}.end")
    if start > end:
        raise ValueError(f"{path}.start must not be after end")
    return {"start": start, "end": end}


def _finding(issue: str, evidence: dict[str, Any]) -> Finding:
    return Finding(
        rule_id="SPLIT002",
        severity=Severity.ERROR,
        message={
            "invalid_manifest": "split manifest violates the declared evaluation contract",
        }[issue],
        evidence={"issue": issue, **evidence},
        affected_time_range=None,
        remediation="Correct fold windows, horizon, purge, embargo, and protocol declarations.",
    )


def _insufficient(reason: str, extra: dict[str, Any] | None = None) -> Finding:
    evidence = {"reason": "insufficient_input", "detail": reason}
    if extra:
        evidence.update(extra)
    return Finding(
        rule_id="SPLIT002",
        severity=Severity.INFO,
        message="split manifest is insufficient for SPLIT002",
        evidence=evidence,
        affected_time_range=None,
        remediation="Provide a complete version 1 split-manifest envelope before treating the audit as complete.",
    )


def _mapping(value: Any, path: str) -> dict[str, Any]:
    if not isinstance(value, dict):
        raise TypeError(f"{path} must be a mapping")
    return value


def _reject_unknown(data: dict[str, Any], allowed: set[str], path: str) -> None:
    unknown = sorted(set(data) - allowed)
    if unknown:
        raise ValueError(f"{path} has unknown field(s): {', '.join(unknown)}")


def _require(data: dict[str, Any], fields: set[str], path: str) -> None:
    missing = sorted(fields - set(data))
    if missing:
        raise ValueError(f"{path} is missing required field(s): {', '.join(missing)}")


def _string(value: Any, path: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise TypeError(f"{path} must be a non-empty string")
    return value.strip()


def _positive_int(value: Any, path: str) -> int:
    if isinstance(value, bool) or not isinstance(value, int) or value <= 0:
        raise TypeError(f"{path} must be a positive integer")
    return int(value)


def _timestamp(value: Any, path: str) -> datetime:
    return datetime.fromisoformat(_string(value, path))


def _duration(value: Any, path: str) -> timedelta:
    text = _string(value, path)
    match = re.fullmatch(r"(\d+)\s*([smhdw])", text.lower())
    if match is None:
        raise ValueError(f"{path} must use <integer><s|m|h|d|w>")
    amount, unit = int(match.group(1)), match.group(2)
    names = {"s": "seconds", "m": "minutes", "h": "hours", "d": "days", "w": "weeks"}
    return timedelta(**{names[unit]: amount})


def _frequency_delta(text: str) -> timedelta:
    return _duration(text, "splits.frequency")
