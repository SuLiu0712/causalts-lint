from causaltslint import (
    ArtifactCoverage,
    ArtifactType,
    AuditStatus,
    audit,
    parse_artifact_envelope,
    parse_spec,
)
from causaltslint.rules import check_future001


def _envelope(coverage: str) -> dict[str, object]:
    return {
        "version": "1",
        "artifact_type": "input_lineage",
        "coverage": coverage,
        "producer": "test fixture",
        "records": [],
    }


def _spec():
    return parse_spec(
        {
            "version": "0.1",
            "time": {"column": "timestamp", "timezone": "UTC", "frequency": "1h"},
            "target": "demand",
            "prediction_time": "origin",
            "cutoff": "2026-01-01T00:00:00+00:00",
            "horizon": 1,
            "variables": [{"name": "demand", "role": "target", "tsfm_role": "past_observed"}],
        }
    )


def test_complete_artifact_envelope_is_readable() -> None:
    envelope = parse_artifact_envelope(_envelope("complete"), expected_type=ArtifactType.INPUT_LINEAGE)
    assert envelope.coverage is ArtifactCoverage.COMPLETE
    assert envelope.producer == "test fixture"


def test_partial_artifact_envelope_is_identifiable() -> None:
    envelope = parse_artifact_envelope(_envelope("partial"), expected_type=ArtifactType.INPUT_LINEAGE)
    assert envelope.coverage is ArtifactCoverage.PARTIAL


def test_not_applicable_artifact_envelope_is_identifiable() -> None:
    envelope = parse_artifact_envelope(_envelope("not_applicable"), expected_type=ArtifactType.INPUT_LINEAGE)
    assert envelope.coverage is ArtifactCoverage.NOT_APPLICABLE


def test_missing_artifact_is_not_clean() -> None:
    report = audit(None, _spec(), rules=[check_future001])
    assert report.rule_results[0].status is AuditStatus.INSUFFICIENT_INPUT
    assert report.is_clean is False
