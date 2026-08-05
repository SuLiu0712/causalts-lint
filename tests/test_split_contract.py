import json
from pathlib import Path

from causaltslint import AuditContext, audit, load_spec
from causaltslint.rules import check_split_contract

ROOT = Path(__file__).parents[1]


def _manifest(name: str) -> dict:
    return json.loads((ROOT / "tests" / "fixtures" / name).read_text(encoding="utf-8"))


def _context(manifest: dict) -> AuditContext:
    spec = load_spec(ROOT / "examples" / "clean" / "causal_ts.yaml")
    return AuditContext.from_inputs(spec, artifacts={"splits": _envelope(manifest)})


def _envelope(manifest: dict) -> dict:
    return {
        "version": "1",
        "artifact_type": "split_manifest",
        "coverage": "complete",
        "producer": "test fixture",
        "records": manifest,
    }


def test_clean_rolling_manifest_passes() -> None:
    assert check_split_contract(_context(_manifest("splits_clean.json"))).findings == ()


def test_overlap_manifest_fails_purge_contract() -> None:
    findings = check_split_contract(_context(_manifest("split002_overlap.json"))).findings
    assert len(findings) == 1
    assert findings[0].rule_id == "SPLIT002"
    assert findings[0].evidence["issue"] == "invalid_manifest"
    assert "purge" in findings[0].evidence["error"]


def test_audit_runs_split_rule_only_when_manifest_is_present() -> None:
    report = audit(
        None,
        load_spec(ROOT / "examples" / "clean" / "causal_ts.yaml"),
        artifacts={"splits": _envelope(_manifest("splits_clean.json"))},
    )
    assert report.findings == []


def test_expanding_manifest_keeps_training_start_fixed() -> None:
    manifest = _manifest("splits_clean.json")
    manifest["protocol"] = "expanding"
    manifest["folds"][1]["train_window"]["start"] = manifest["folds"][0]["train_window"]["start"]
    manifest["folds"][1]["train_label_window"]["start"] = manifest["folds"][0]["train_label_window"]["start"]
    assert check_split_contract(_context(manifest)).findings == ()
