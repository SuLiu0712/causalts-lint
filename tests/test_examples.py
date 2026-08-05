from __future__ import annotations

import json
from pathlib import Path

from causaltslint.cli import main

ROOT = Path(__file__).parents[1]
EXAMPLES = ROOT / "examples"


def _run_default_example(name: str, capsys) -> tuple[int, dict[str, object]]:
    directory = EXAMPLES / name
    exit_code = main(
        [
            "audit",
            str(directory / "causal_ts.yaml"),
            "--data",
            str(directory / "data.csv"),
            "--artifact",
            f"splits={directory / 'splits.json'}",
        ]
    )
    return exit_code, json.loads(capsys.readouterr().out)


def test_clean_example_is_self_contained_and_passes_default_audit(capsys) -> None:
    exit_code, payload = _run_default_example("clean", capsys)

    assert exit_code == 0
    assert {item["rule_id"]: item["status"] for item in payload["rule_results"]} == {
        "TIME002": "pass",
        "TIME003": "pass",
        "SPLIT002": "pass",
    }


def test_leaky_example_is_self_contained_and_fails_time002(capsys) -> None:
    exit_code, payload = _run_default_example("leaky", capsys)

    assert exit_code == 1
    time002 = next(item for item in payload["rule_results"] if item["rule_id"] == "TIME002")
    assert time002["status"] == "fail"
    assert time002["findings"][0]["evidence"]["reason"] == "available_at_after_prediction_time"
