from causaltslint import AuditContext, parse_spec
from causaltslint.rules import check_fit001


def _spec():
    return parse_spec(
        {
            "version": "0.1",
            "time": {"column": "timestamp", "timezone": "UTC", "frequency": "1h"},
            "target": "demand",
            "prediction_time": "origin",
            "cutoff": "2026-01-01T10:00:00+00:00",
            "horizon": 1,
            "variables": [
                {"name": "demand", "role": "target", "tsfm_role": "past_observed"},
            ],
        }
    )


def _record(fit_start: str, fit_end: str, **extra: object) -> dict[str, object]:
    return {
        "record_id": "scaler-1",
        "transform_id": "standard-scaler",
        "transform_type": "standardizer",
        "phase": "train",
        "input_columns": ["demand"],
        "fit_start": fit_start,
        "fit_end": fit_end,
        **extra,
    }


def _context(
    records: list[dict[str, object]] | None,
    *,
    coverage: str = "complete",
    splits: dict[str, object] | None = None,
) -> AuditContext:
    artifacts: dict[str, object] = {}
    if records is not None:
        artifacts["transform_trace"] = {
            "version": "1",
            "artifact_type": "transform_trace",
            "coverage": coverage,
            "producer": "test fixture",
            "records": records,
        }
    if splits is not None:
        artifacts["splits"] = {
            "version": "1",
            "artifact_type": "split_manifest",
            "coverage": "complete",
            "producer": "test fixture",
            "records": splits,
        }
    return AuditContext.from_inputs(_spec(), artifacts=artifacts)


def test_fit_end_equal_cutoff_passes() -> None:
    assert (
        check_fit001(
            _context([_record("2026-01-01T08:00:00+00:00", "2026-01-01T10:00:00+00:00")])
        ).findings
        == ()
    )


def test_fit_end_after_cutoff_is_reported() -> None:
    findings = check_fit001(
        _context([_record("2026-01-01T08:00:00+00:00", "2026-01-01T10:01:00+00:00")])
    ).findings
    assert len(findings) == 1
    assert findings[0].severity.value == "error"
    assert findings[0].evidence["reason"] == "fit_end_after_boundary"
    assert findings[0].evidence["boundary_source"] == "spec.cutoff"


def test_fold_train_end_is_stricter_than_top_level_cutoff() -> None:
    splits = {
        "folds": [
            {
                "fold_id": "fold-1",
                "train_window": {"end": "2026-01-01T09:00:00+00:00"},
            }
        ]
    }
    record = _record(
        "2026-01-01T08:00:00+00:00",
        "2026-01-01T10:00:00+00:00",
        fold_id="fold-1",
    )
    findings = check_fit001(_context([record], splits=splits)).findings
    assert len(findings) == 1
    assert findings[0].severity.value == "error"
    assert findings[0].evidence["reason"] == "fit_end_after_boundary"
    assert findings[0].evidence["boundary_source"] == "splits.folds[].train_window.end"


def test_reference_read_end_after_boundary_is_reported() -> None:
    record = _record(
        "2026-01-01T08:00:00+00:00",
        "2026-01-01T09:00:00+00:00",
        read_start="2026-01-01T08:00:00+00:00",
        read_end="2026-01-01T10:01:00+00:00",
    )
    findings = check_fit001(_context([record])).findings
    assert len(findings) == 1
    assert findings[0].severity.value == "error"
    assert findings[0].evidence["reason"] == "read_end_after_boundary"


def test_fit_start_after_fit_end_is_invalid_trace() -> None:
    findings = check_fit001(
        _context([_record("2026-01-01T10:00:00+00:00", "2026-01-01T08:00:00+00:00")])
    ).findings
    assert len(findings) == 1
    assert findings[0].severity.value == "info"
    assert findings[0].evidence["reason"] == "invalid_transform_trace"
    assert findings[0].evidence["detail"] == "fit_start_after_fit_end"


def test_missing_transform_trace_is_insufficient_not_clean() -> None:
    findings = check_fit001(_context(None)).findings
    assert len(findings) == 1
    assert findings[0].severity.value == "info"
    assert findings[0].evidence["reason"] == "insufficient_input"
    assert findings[0].evidence["detail"] == "transform_trace_missing"


def test_not_applicable_trace_passes() -> None:
    assert check_fit001(_context([], coverage="not_applicable")).findings == ()


def test_fold_without_matching_boundary_is_insufficient() -> None:
    record = _record(
        "2026-01-01T08:00:00+00:00",
        "2026-01-01T09:00:00+00:00",
        fold_id="missing-fold",
    )
    findings = check_fit001(_context([record], splits={"folds": []})).findings
    assert len(findings) == 1
    assert findings[0].severity.value == "info"
    assert findings[0].evidence["reason"] == "insufficient_input"
    assert findings[0].evidence["detail"] == "fold_boundary_unavailable"
