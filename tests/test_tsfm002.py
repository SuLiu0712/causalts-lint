import json
from pathlib import Path

from causaltslint import AuditContext, AuditStatus, parse_spec
from causaltslint.rules import check_tsfm002

ROOT = Path(__file__).parents[1]


def _spec():
    return parse_spec(
        {
            "version": "0.1",
            "time": {"column": "timestamp", "timezone": "UTC", "frequency": "1h"},
            "target": "demand",
            "prediction_time": "origin",
            "cutoff": "2026-01-01T00:00:00+00:00",
            "horizon": 24,
            "variables": [{"name": "demand", "role": "target", "tsfm_role": "past_observed"}],
        }
    )


def _fixture(name: str) -> dict[str, object]:
    return json.loads((ROOT / "tests" / "fixtures" / name).read_text(encoding="utf-8"))


def test_clean_adapter_io_contract_passes() -> None:
    context = AuditContext.from_inputs(_spec(), artifacts={"adapter_consumption_trace": _fixture("tsfm002_clean.json")})
    result = check_tsfm002(context)
    assert result.status is AuditStatus.PASS
    assert result.findings == ()


def test_dropped_declared_input_fails_with_trace_evidence() -> None:
    context = AuditContext.from_inputs(
        _spec(),
        artifacts={"adapter_consumption_trace": _fixture("tsfm002_dropped_input.json")},
    )
    result = check_tsfm002(context)
    assert result.status is AuditStatus.FAIL
    assert len(result.findings) == 1
    assert result.findings[0].evidence["reason"] == "declared_input_not_consumed"
    assert result.findings[0].evidence["dropped_recorded"] is True


def test_known_future_length_below_horizon_fails() -> None:
    context = AuditContext.from_inputs(
        _spec(),
        artifacts={"adapter_consumption_trace": _fixture("tsfm002_length_mismatch.json")},
    )
    result = check_tsfm002(context)
    assert result.status is AuditStatus.FAIL
    assert len(result.findings) == 1
    assert result.findings[0].evidence["reason"] == "known_future_length_below_horizon"


def test_dropped_input_not_declared_fails() -> None:
    trace = _fixture("tsfm002_clean.json")
    records = trace["records"]
    assert isinstance(records, list)
    record = records[0]
    assert isinstance(record, dict)
    record["dropped_inputs"] = [
        {
            "variable": "not_declared",
            "role": "known_future_covariate",
            "channel": "known_future_covariate",
            "reason": "fixture",
        }
    ]
    result = check_tsfm002(AuditContext.from_inputs(_spec(), artifacts={"adapter_consumption_trace": trace}))
    assert result.status is AuditStatus.FAIL
    assert result.findings[0].evidence["reason"] == "dropped_input_not_declared"


def test_missing_adapter_trace_is_insufficient() -> None:
    result = check_tsfm002(AuditContext.from_inputs(_spec()))
    assert result.status is AuditStatus.INSUFFICIENT_INPUT
    assert result.missing_artifacts == ("adapter_consumption_trace",)
