from __future__ import annotations

import json
from pathlib import Path

from causaltslint.cli import main

ROOT = Path(__file__).parents[1]
FIXTURES = ROOT / "tests" / "fixtures" / "cli"


def test_audit_emits_json_and_zero_for_complete_passing_default_rules(capsys) -> None:
    spec_path = FIXTURES / "causal_ts.yaml"
    data_path = FIXTURES / "clean.csv"
    split_path = FIXTURES / "splits.json"

    exit_code = main(
        ["audit", str(spec_path), "--data", str(data_path), "--artifact", f"splits={split_path}"]
    )

    payload = json.loads(capsys.readouterr().out)
    assert exit_code == 0
    assert {item["rule_id"]: item["status"] for item in payload["rule_results"]} == {
        "TIME002": "pass",
        "TIME003": "pass",
        "SPLIT002": "pass",
    }
    assert all({"rule_id", "status", "findings", "missing_artifacts", "summary"} <= set(item) for item in payload["rule_results"])


def test_data_first_spelling_writes_markdown_report(monkeypatch, capsys) -> None:
    spec_path = FIXTURES / "causal_ts.yaml"
    data_path = FIXTURES / "clean.csv"
    split_path = FIXTURES / "splits.json"
    writes: dict[str, str] = {}

    def capture_write(path: Path, text: str, *, encoding: str) -> int:
        writes[str(path)] = text
        assert encoding == "utf-8"
        return len(text)

    monkeypatch.setattr(Path, "write_text", capture_write)

    exit_code = main(
        [
            "audit",
            str(data_path),
            "--spec",
            str(spec_path),
            "--artifact",
            f"splits={split_path}",
            "--format",
            "markdown",
            "--output",
            "report.md",
        ]
    )

    assert exit_code == 0
    assert capsys.readouterr().out == ""
    rendered = writes["report.md"]
    assert "# CausalTS-Lint audit report" in rendered
    assert "| TIME003 | pass |" in rendered


def test_markdown_output_is_written_to_an_actual_file(capsys) -> None:
    spec_path = FIXTURES / "causal_ts.yaml"
    data_path = FIXTURES / "clean.csv"
    split_path = FIXTURES / "splits.json"
    output_path = ROOT / "tests" / ".day26_cli_output.md"

    exit_code = main(
        [
            "audit",
            str(spec_path),
            "--data",
            str(data_path),
            "--artifact",
            f"splits={split_path}",
            "--format",
            "markdown",
            "--output",
            str(output_path),
        ]
    )

    assert exit_code == 0
    assert capsys.readouterr().out == ""
    rendered = output_path.read_text(encoding="utf-8")
    assert "# CausalTS-Lint audit report" in rendered
    assert "| SPLIT002 | pass |" in rendered


def test_fail_result_returns_nonzero_with_json_evidence(capsys) -> None:
    spec_path = FIXTURES / "causal_ts.yaml"
    data_path = FIXTURES / "leaky.csv"
    split_path = FIXTURES / "splits.json"

    exit_code = main(
        ["audit", str(spec_path), "--data", str(data_path), "--artifact", f"splits={split_path}"]
    )

    payload = json.loads(capsys.readouterr().out)
    assert exit_code == 1
    time003 = next(item for item in payload["rule_results"] if item["rule_id"] == "TIME003")
    assert time003["status"] == "fail"
    assert time003["findings"][0]["evidence"]["issue"] == "prediction_before_cutoff"


def test_insufficient_input_returns_nonzero_not_clean(capsys) -> None:
    spec_path = FIXTURES / "causal_ts.yaml"

    exit_code = main(["audit", str(spec_path)])

    payload = json.loads(capsys.readouterr().out)
    assert exit_code == 1
    assert {item["status"] for item in payload["rule_results"]} == {"insufficient_input"}
