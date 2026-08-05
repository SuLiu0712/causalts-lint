"""Release-scope regression matrix for the eight frozen v0.1 rules.

These tests exercise the public ``audit()`` entry point with an explicitly
selected rule.  They do not add rule behavior; they keep the frozen clean,
leaky, insufficient-evidence, and boundary cases visible in one place.
"""

from __future__ import annotations

import copy
import json
from collections.abc import Callable
from pathlib import Path
from typing import Any

import pandas as pd

from causaltslint import AuditContext, AuditStatus, RuleResult, audit, parse_spec
from causaltslint.rules import (
    check_fit001,
    check_future001,
    check_split_contract,
    check_time002,
    check_time_contract,
    check_tsfm001,
    check_tsfm002,
    check_tsfm003,
)

ROOT = Path(__file__).parents[1]
Rule = Callable[[AuditContext], RuleResult]


def _spec():
    return parse_spec(
        {
            "version": "0.1",
            "time": {"column": "timestamp", "timezone": "UTC", "frequency": "1h"},
            "target": "demand",
            "prediction_time": "origin",
            "cutoff": "2026-01-01T00:00:00+00:00",
            "horizon": 1,
            "variables": [
                {"name": "demand", "role": "target", "tsfm_role": "past_observed", "allowed_lags": [0, 1]},
                {
                    "name": "weather",
                    "role": "covariate",
                    "tsfm_role": "known_future",
                    "available_at": "weather_available_at",
                },
                {
                    "name": "sensor",
                    "role": "covariate",
                    "tsfm_role": "past_observed",
                    "availability_lag": "1h",
                    "allowed_lags": [1],
                },
                {"name": "weather_forecast", "role": "covariate", "tsfm_role": "known_future"},
            ],
        }
    )


def _fixture(name: str) -> dict[str, Any]:
    return json.loads((ROOT / "tests" / "fixtures" / name).read_text(encoding="utf-8"))


def _run(rule: Rule, *, data: object | None = None, artifacts: dict[str, Any] | None = None) -> RuleResult:
    return audit(data, _spec(), artifacts=artifacts, rules=(rule,)).rule_results[0]


def _split_artifact(name: str) -> dict[str, Any]:
    return {
        "version": "1",
        "artifact_type": "split_manifest",
        "coverage": "complete",
        "producer": "Day23 matrix",
        "records": _fixture(name),
    }


def _lineage_artifact(source_time: str) -> dict[str, Any]:
    return {
        "version": "1",
        "artifact_type": "input_lineage",
        "coverage": "complete",
        "producer": "Day23 matrix",
        "records": [
            {
                "record_id": "target-input",
                "variable": "demand",
                "consumer_origin": "2026-01-01T10:00:00+00:00",
                "source_time": source_time,
                "phase": "prediction",
                "channel": "target_context",
                "source_kind": "observed",
                "declared_lag": 1,
            }
        ],
    }


def _transform_artifact(fit_end: str) -> dict[str, Any]:
    return {
        "version": "1",
        "artifact_type": "transform_trace",
        "coverage": "complete",
        "producer": "Day23 matrix",
        "records": [
            {
                "record_id": "scaler-1",
                "transform_id": "standard-scaler",
                "transform_type": "standardizer",
                "phase": "train",
                "input_columns": ["demand"],
                "fit_start": "2025-12-31T22:00:00+00:00",
                "fit_end": fit_end,
            }
        ],
    }


def _time002_data(weather_available_at: str) -> pd.DataFrame:
    return pd.DataFrame(
        {
            "timestamp": [pd.Timestamp("2026-01-01T09:00:00Z")],
            "origin": [pd.Timestamp("2026-01-01T10:00:00Z")],
            "weather_available_at": [pd.Timestamp(weather_available_at)],
        }
    )


def _time003_data(origin: str) -> pd.DataFrame:
    return pd.DataFrame(
        {
            "timestamp": [
                pd.Timestamp("2026-01-01T01:00:00Z"),
                pd.Timestamp("2026-01-01T02:00:00Z"),
            ],
            "origin": [pd.Timestamp(origin), pd.Timestamp(origin)],
        }
    )


def test_frozen_rules_clean_examples_pass_through_public_audit() -> None:
    results = {
        "TIME002": _run(check_time002, data=_time002_data("2026-01-01T10:00:00Z")),
        "TIME003": _run(check_time_contract, data=_time003_data("2026-01-01T01:00:00Z")),
        "SPLIT002": _run(check_split_contract, artifacts={"splits": _split_artifact("splits_clean.json")}),
        "FUTURE001": _run(
            check_future001,
            artifacts={"input_lineage": _lineage_artifact("2026-01-01T09:00:00+00:00")},
        ),
        "FIT001": _run(
            check_fit001,
            artifacts={"transform_trace": _transform_artifact("2026-01-01T00:00:00+00:00")},
        ),
        "TSFM001": _run(
            check_tsfm001,
            artifacts={"adapter_consumption_trace": _fixture("tsfm001_clean.json")},
        ),
        "TSFM002": _run(
            check_tsfm002,
            artifacts={"adapter_consumption_trace": _fixture("tsfm002_clean.json")},
        ),
        "TSFM003": _run(
            check_tsfm003,
            artifacts={"adapter_consumption_trace": _fixture("tsfm003_clean.json")},
        ),
    }
    assert {rule_id: result.status for rule_id, result in results.items()} == {
        rule_id: AuditStatus.PASS for rule_id in results
    }


def test_frozen_rule_mutations_fail_through_public_audit() -> None:
    results = {
        "TIME002": _run(check_time002, data=_time002_data("2026-01-01T10:01:00Z")),
        "TIME003": _run(check_time_contract, data=_time003_data("2026-01-01T00:00:00Z")),
        "SPLIT002": _run(check_split_contract, artifacts={"splits": _split_artifact("split002_overlap.json")}),
        "FUTURE001": _run(
            check_future001,
            artifacts={"input_lineage": _lineage_artifact("2026-01-01T11:00:00+00:00")},
        ),
        "FIT001": _run(
            check_fit001,
            artifacts={"transform_trace": _transform_artifact("2026-01-01T00:01:00+00:00")},
        ),
        "TSFM001": _run(
            check_tsfm001,
            artifacts={"adapter_consumption_trace": _fixture("tsfm001_past_as_future.json")},
        ),
        "TSFM002": _run(
            check_tsfm002,
            artifacts={"adapter_consumption_trace": _fixture("tsfm002_dropped_input.json")},
        ),
        "TSFM003": _run(
            check_tsfm003,
            artifacts={"adapter_consumption_trace": _fixture("tsfm003_information_mismatch.json")},
        ),
    }
    assert {rule_id: result.status for rule_id, result in results.items()} == {
        rule_id: AuditStatus.FAIL for rule_id in results
    }
    assert {result.findings[0].rule_id for result in results.values()} == set(results)


def test_artifact_rules_report_missing_evidence_instead_of_clean() -> None:
    rules = {
        "SPLIT002": check_split_contract,
        "FUTURE001": check_future001,
        "FIT001": check_fit001,
        "TSFM001": check_tsfm001,
        "TSFM002": check_tsfm002,
        "TSFM003": check_tsfm003,
    }
    assert {rule_id: _run(rule).status for rule_id, rule in rules.items()} == {
        rule_id: AuditStatus.INSUFFICIENT_INPUT for rule_id in rules
    }


def test_boundaries_do_not_create_unrelated_false_positives() -> None:
    expanding = _split_artifact("splits_clean.json")
    records = expanding["records"]
    assert isinstance(records, dict)
    expanding_records = copy.deepcopy(records)
    expanding_records["protocol"] = "expanding"
    expanding_records["folds"][1]["train_window"]["start"] = expanding_records["folds"][0]["train_window"]["start"]
    expanding_records["folds"][1]["train_label_window"]["start"] = expanding_records["folds"][0]["train_label_window"]["start"]
    expanding["records"] = expanding_records

    one_model_trace = _fixture("tsfm003_clean.json")
    one_model_records = one_model_trace["records"]
    assert isinstance(one_model_records, list)
    one_model_trace["records"] = one_model_records[:1]

    results = {
        "TIME002": _run(check_time002, data=_time002_data("2026-01-01T10:00:00Z")),
        "TIME003": _run(check_time_contract, data=_time003_data("2026-01-01T01:00:00Z")),
        "SPLIT002": _run(check_split_contract, artifacts={"splits": expanding}),
        "FUTURE001": _run(
            check_future001,
            artifacts={"input_lineage": _lineage_artifact("2026-01-01T10:00:00+00:00")},
        ),
        "FIT001": _run(
            check_fit001,
            artifacts={"transform_trace": _transform_artifact("2026-01-01T00:00:00+00:00")},
        ),
        "TSFM001": _run(
            check_tsfm001,
            artifacts={"adapter_consumption_trace": _fixture("tsfm001_clean.json")},
        ),
        "TSFM002": _run(
            check_tsfm002,
            artifacts={"adapter_consumption_trace": _fixture("tsfm002_clean.json")},
        ),
        "TSFM003": _run(check_tsfm003, artifacts={"adapter_consumption_trace": one_model_trace}),
    }
    assert {rule_id: result.status for rule_id, result in results.items()} == {
        "TIME002": AuditStatus.PASS,
        "TIME003": AuditStatus.PASS,
        "SPLIT002": AuditStatus.PASS,
        "FUTURE001": AuditStatus.PASS,
        "FIT001": AuditStatus.PASS,
        "TSFM001": AuditStatus.PASS,
        "TSFM002": AuditStatus.PASS,
        "TSFM003": AuditStatus.NOT_APPLICABLE,
    }
