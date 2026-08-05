import json
from pathlib import Path

from causaltslint import AuditContext, AuditStatus, parse_spec
from causaltslint.rules import check_tsfm003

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


def test_equal_consumed_information_sets_pass() -> None:
    context = AuditContext.from_inputs(_spec(), artifacts={"adapter_consumption_trace": _fixture("tsfm003_clean.json")})
    result = check_tsfm003(context)
    assert result.status is AuditStatus.PASS
    assert result.findings == ()


def test_extra_future_covariate_fails_parity() -> None:
    context = AuditContext.from_inputs(
        _spec(),
        artifacts={"adapter_consumption_trace": _fixture("tsfm003_information_mismatch.json")},
    )
    result = check_tsfm003(context)
    assert result.status is AuditStatus.FAIL
    assert len(result.findings) == 1
    assert result.findings[0].evidence["reason"] == "future_covariate_set_mismatch"
    assert result.findings[0].evidence["extra_for_model"] == ["holiday"]


def test_missing_adapter_trace_is_insufficient() -> None:
    result = check_tsfm003(AuditContext.from_inputs(_spec()))
    assert result.status is AuditStatus.INSUFFICIENT_INPUT
    assert result.missing_artifacts == ("adapter_consumption_trace",)
