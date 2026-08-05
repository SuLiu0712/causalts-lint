from dataclasses import replace
from pathlib import Path

import pandas as pd

from causaltslint import AuditContext, audit, load_spec
from causaltslint.rules import check_time_contract

ROOT = Path(__file__).parents[1]


def _spec():
    spec = load_spec(ROOT / "examples" / "clean" / "causal_ts.yaml")
    assert spec.tsfm is not None
    return replace(spec, horizon=1, tsfm=replace(spec.tsfm, horizon=1))


def test_clean_time_contract_has_no_findings() -> None:
    data = pd.DataFrame(
        {
            "timestamp": pd.date_range("2026-01-01T01:00:00Z", periods=6, freq="h"),
            "prediction_time": pd.date_range("2026-01-01T01:00:00Z", periods=6, freq="h"),
        }
    )
    data.loc[5, "prediction_time"] = pd.Timestamp("2026-01-01T05:00:00Z")
    report = audit(data, _spec())
    assert report.findings == []


def test_prediction_before_cutoff_is_reported() -> None:
    data = pd.DataFrame(
        {
            "timestamp": pd.date_range("2026-01-01T00:00:00Z", periods=4, freq="h"),
            "prediction_time": pd.date_range("2025-12-31T23:00:00Z", periods=4, freq="h"),
        }
    )
    report = audit(data, _spec())
    assert [finding.rule_id for finding in report.findings] == ["TIME003"]
    assert report.findings[0].evidence["issue"] == "prediction_before_cutoff"


def test_rule_is_a_pure_context_to_rule_result_function() -> None:
    data = pd.DataFrame(
        {
            "timestamp": pd.date_range("2026-01-01T01:00:00Z", periods=2, freq="h"),
            "prediction_time": pd.date_range("2026-01-01T01:00:00Z", periods=2, freq="h"),
        }
    )
    result = check_time_contract(AuditContext.from_inputs(_spec(), data))
    assert result.findings[0].rule_id == "TIME003"
