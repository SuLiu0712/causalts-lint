from causaltslint import AuditContext, parse_spec
from causaltslint.rules import check_future001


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
                {
                    "name": "demand",
                    "role": "target",
                    "tsfm_role": "past_observed",
                    "allowed_lags": [0, 1],
                },
                {
                    "name": "sensor",
                    "role": "covariate",
                    "tsfm_role": "past_observed",
                    "allowed_lags": [1],
                },
                {
                    "name": "weather_forecast",
                    "role": "covariate",
                    "tsfm_role": "known_future",
                },
            ],
        }
    )


def _record(
    variable: str,
    source_time: str,
    *,
    channel: str = "target_context",
    source_kind: str = "observed",
    declared_lag: int | None = None,
) -> dict[str, object]:
    record: dict[str, object] = {
        "record_id": f"r-{variable}",
        "variable": variable,
        "consumer_origin": "2026-01-01T10:00:00+00:00",
        "source_time": source_time,
        "phase": "prediction",
        "channel": channel,
        "source_kind": source_kind,
    }
    if declared_lag is not None:
        record["declared_lag"] = declared_lag
    return record


def _context(records: list[dict[str, object]] | None) -> AuditContext:
    artifacts = (
        {}
        if records is None
        else {
            "input_lineage": {
                "version": "1",
                "artifact_type": "input_lineage",
                "coverage": "complete",
                "producer": "test fixture",
                "records": records,
            }
        }
    )
    return AuditContext.from_inputs(_spec(), artifacts=artifacts)


def test_historical_target_input_passes() -> None:
    assert check_future001(_context([_record("demand", "2026-01-01T09:00:00+00:00", declared_lag=1)])).findings == ()


def test_future_target_input_fails_with_evidence() -> None:
    findings = check_future001(_context([_record("demand", "2026-01-01T11:00:00+00:00")])).findings
    assert len(findings) == 1
    finding = findings[0]
    assert finding.rule_id == "FUTURE001"
    assert finding.severity.value == "error"
    assert finding.evidence["reason"] == "source_time_after_origin"
    assert finding.evidence["effective_lag"] == -1
    assert finding.evidence["lineage_record_index"] == 0


def test_future_past_observed_covariate_fails() -> None:
    findings = check_future001(
        _context([_record("sensor", "2026-01-01T11:00:00+00:00", channel="past_covariate")])
    ).findings
    assert len(findings) == 1
    assert findings[0].evidence["variable"] == "sensor"
    assert findings[0].evidence["reason"] == "source_time_after_origin"


def test_source_at_origin_is_not_future001_error() -> None:
    assert check_future001(_context([_record("demand", "2026-01-01T10:00:00+00:00")])).findings == ()


def test_declared_lag_outside_allowed_lags_fails() -> None:
    findings = check_future001(
        _context([_record("sensor", "2026-01-01T09:00:00+00:00", channel="past_covariate", declared_lag=2)])
    ).findings
    assert len(findings) == 1
    assert findings[0].evidence["reason"] == "declared_lag_not_allowed"
    assert findings[0].evidence["allowed_lags"] == [1]


def test_known_future_input_is_not_misreported() -> None:
    assert (
        check_future001(
            _context(
                [
                    _record(
                        "weather_forecast",
                        "2026-01-01T11:00:00+00:00",
                        channel="known_future_covariate",
                        source_kind="forecast",
                    )
                ]
            )
        ).findings
        == ()
    )


def test_missing_lineage_is_insufficient_not_clean() -> None:
    findings = check_future001(_context(None)).findings
    assert len(findings) == 1
    assert findings[0].severity.value == "info"
    assert findings[0].evidence["reason"] == "insufficient_input"
    assert findings[0].evidence["detail"] == "input_lineage_missing"


def test_missing_lineage_record_field_is_insufficient() -> None:
    record = _record("demand", "2026-01-01T09:00:00+00:00")
    del record["channel"]
    findings = check_future001(_context([record])).findings
    assert len(findings) == 1
    assert findings[0].severity.value == "info"
    assert findings[0].evidence["reason"] == "insufficient_input"
    assert findings[0].evidence["detail"] == "missing_required_field"
    assert findings[0].evidence["lineage_record_index"] == 0


def test_unknown_lineage_field_is_not_consumed() -> None:
    record = _record("demand", "2026-01-01T09:00:00+00:00")
    record["unexpected"] = "ignored"
    findings = check_future001(_context([record])).findings
    assert len(findings) == 1
    assert findings[0].evidence["reason"] == "insufficient_input"
    assert findings[0].evidence["detail"] == "unknown_lineage_field"
