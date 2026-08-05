import pandas as pd

from causaltslint import AuditContext, parse_spec
from causaltslint.rules import check_time002


def _spec():
    return parse_spec(
        {
            "version": "0.1",
            "time": {"column": "event_time", "timezone": "UTC", "frequency": "1h"},
            "target": "demand",
            "prediction_time": "origin",
            "cutoff": "2026-01-01T00:00:00Z",
            "horizon": 1,
            "variables": [
                {"name": "demand", "role": "target", "tsfm_role": "past_observed"},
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
                },
            ],
        }
    )


def _context(weather_time: str, event_time: str = "2026-01-01T09:00:00Z") -> AuditContext:
    data = pd.DataFrame(
        {
            "event_time": [pd.Timestamp(event_time)],
            "origin": [pd.Timestamp("2026-01-01T10:00:00Z")],
            "weather_available_at": [pd.Timestamp(weather_time)],
        }
    )
    return AuditContext.from_inputs(_spec(), data)


def test_available_at_equal_origin_is_allowed() -> None:
    assert check_time002(_context("2026-01-01T10:00:00Z")).findings == ()


def test_available_at_after_origin_is_reported_with_evidence() -> None:
    findings = check_time002(_context("2026-01-01T10:01:00Z")).findings
    weather = [item for item in findings if item.evidence["variable"] == "weather"]
    assert len(weather) == 1
    assert weather[0].rule_id == "TIME002"
    assert weather[0].evidence["origin"].endswith("+00:00")
    assert weather[0].evidence["available_time"].endswith("+00:00")
    assert weather[0].evidence["reason"] == "available_at_after_prediction_time"


def test_availability_lag_can_make_feature_unavailable() -> None:
    findings = check_time002(_context("2026-01-01T10:00:00Z", "2026-01-01T10:00:00Z")).findings
    sensor = [item for item in findings if item.evidence["variable"] == "sensor"]
    assert len(sensor) == 1
    assert sensor[0].evidence["reason"] == "availability_lag_after_prediction_time"
