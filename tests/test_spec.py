from pathlib import Path

import pytest

from causaltslint import SpecError, load_spec

ROOT = Path(__file__).parents[1]


def test_clean_spec_loads_with_per_sample_prediction_time() -> None:
    spec = load_spec(ROOT / "examples" / "clean" / "causal_ts.yaml")
    assert spec.prediction_time == "prediction_time"
    assert spec.cutoff.endswith("Z")
    assert spec.tsfm is not None and spec.tsfm.horizon == spec.horizon


@pytest.mark.parametrize(
    ("name", "message"),
    [
        ("leaky", "negative"),
        ("role_conflict", "role 'target'"),
        ("tsfm_conflict", "past_observed and known_future"),
        ("unknown_field", "unknown field"),
    ],
)
def test_invalid_specs_fail_deterministically(name: str, message: str) -> None:
    with pytest.raises(SpecError, match=message):
        load_spec(ROOT / "tests" / "fixtures" / "spec" / f"{name}.yaml")


def test_available_at_and_lag_cannot_both_be_declared() -> None:
    raw = {
        "version": "0.1",
        "time": {"column": "timestamp", "timezone": "UTC", "frequency": "1h"},
        "target": "y",
        "prediction_time": "prediction_time",
        "cutoff": "2026-01-01T00:00:00Z",
        "horizon": 1,
        "variables": [
            {
                "name": "y",
                "role": "target",
                "tsfm_role": "past_observed",
                "available_at": "published_at",
                "availability_lag": "1h",
            }
        ],
    }
    with pytest.raises(SpecError, match="both available_at and availability_lag"):
        load_spec(raw)


def test_negative_availability_lag_is_future_information() -> None:
    raw = {
        "version": "0.1",
        "time": {"column": "timestamp", "timezone": "UTC", "frequency": "1h"},
        "target": "y",
        "prediction_time": "prediction_time",
        "cutoff": "2026-01-01T00:00:00Z",
        "horizon": 1,
        "variables": [
            {
                "name": "y",
                "role": "target",
                "tsfm_role": "past_observed",
                "availability_lag": "-1h",
            }
        ],
    }
    with pytest.raises(SpecError, match="future information"):
        load_spec(raw)
