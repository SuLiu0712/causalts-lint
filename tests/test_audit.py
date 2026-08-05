import json
from dataclasses import replace
from pathlib import Path

import pandas as pd

from causaltslint import (
    AuditContext,
    AuditReport,
    AuditStatus,
    Finding,
    RuleResult,
    Severity,
    audit,
    load_spec,
)
from causaltslint.rules import check_time_contract

ROOT = Path(__file__).parents[1]


def test_context_contains_spec_data_and_artifacts() -> None:
    spec = load_spec(ROOT / "examples" / "clean" / "causal_ts.yaml")
    data = pd.DataFrame({"timestamp": ["2026-01-01T00:00:00Z"], "demand": [1.0]})
    context = AuditContext.from_inputs(spec, data, {"splits": {"strategy": "chronological"}})
    assert context.spec is spec
    assert context.data is data
    assert context.artifacts["splits"]["strategy"] == "chronological"


def test_finding_and_report_have_stable_json_and_markdown() -> None:
    finding = Finding(
        rule_id="TIME001",
        severity="error",  # type: ignore[arg-type]
        message="time axis is inconsistent",
        evidence={"row": 3, "delta": "-1h"},
        affected_time_range=("2026-01-01T02:00:00Z", "2026-01-01T01:00:00Z"),
        remediation="Sort rows by the declared time column before auditing.",
    )
    report = AuditReport(metadata={"example": "leaky"}).add(finding)
    payload = json.loads(report.to_json())
    assert payload["findings"][0]["severity"] == "error"
    assert payload["findings"][0]["affected_time_range"][0].endswith("Z")
    markdown = report.to_markdown()
    assert "TIME001" in markdown and "Sort rows" in markdown


def test_empty_report_is_renderable() -> None:
    report = AuditReport()
    assert report.to_dict() == {"rule_results": [], "findings": [], "metadata": {}}
    assert "No findings." in report.to_markdown()
    assert Severity.INFO.value == "info"


def test_pass_result_has_no_findings() -> None:
    result = RuleResult(rule_id="TIME003", status=AuditStatus.PASS, summary="Checked a complete input.")
    report = AuditReport(rule_results=[result])
    assert report.findings == []
    assert report.is_clean is True
    markdown = report.to_markdown()
    assert "## Rule Summary" in markdown
    assert "| TIME003 | pass | 检查时间契约一致性 |" in markdown
    assert "## Rule Details" in markdown
    assert "### TIME003" in markdown
    assert "Description:" in markdown
    assert "Purpose:" in markdown
    assert "确保实验声明中的时间定义与数据时间范围一致。" in markdown
    assert "Checks:" in markdown
    assert "- timestamp 列与 prediction_time 列存在" in markdown


def test_fail_result_contains_finding() -> None:
    finding = Finding(
        rule_id="TEST002",
        severity=Severity.ERROR,
        message="deterministic test failure",
        evidence={"reason": "fixture"},
        affected_time_range=None,
        remediation="Fix the fixture.",
    )
    result = RuleResult(
        rule_id="TEST002",
        status=AuditStatus.FAIL,
        findings=(finding,),
        summary="A violation was found.",
    )
    assert result.findings == (finding,)
    markdown = AuditReport(rule_results=[result]).to_markdown()
    assert "| rule_id | problem | evidence | suggestion |" in markdown
    assert "deterministic test failure" in markdown
    assert '"reason": "fixture"' in markdown
    assert "Fix the fixture." in markdown


def test_time003_invalid_frequency_report_includes_value_and_fix() -> None:
    spec = load_spec(ROOT / "examples" / "clean" / "causal_ts.yaml")
    broken_spec = replace(spec, time=replace(spec.time, frequency="weekly"))
    data = pd.DataFrame(
        {
            "timestamp": ["2026-01-01T01:00:00Z"],
            "prediction_time": ["2026-01-01T01:00:00Z"],
        }
    )

    report = audit(data, broken_spec, rules=[check_time_contract])
    markdown = report.to_markdown()

    assert report.rule_results[0].status is AuditStatus.FAIL
    assert "frequency" in markdown
    assert "weekly" in markdown
    assert "1w" in markdown
    assert "### TIME003" in markdown
    assert "Purpose:" in markdown
    assert "Checks:" in markdown


def test_insufficient_input_is_not_interpreted_as_clean() -> None:
    result = RuleResult(
        rule_id="TEST003",
        status=AuditStatus.INSUFFICIENT_INPUT,
        missing_artifacts=("input_lineage",),
        summary="Evidence was not supplied.",
    )
    report = AuditReport(rule_results=[result])
    assert report.findings == []
    assert report.is_clean is False
    assert report.to_dict()["rule_results"][0]["status"] == "insufficient_input"


def test_audit_accepts_rule_results() -> None:
    spec = load_spec(ROOT / "examples" / "clean" / "causal_ts.yaml")

    def passing_rule(context: AuditContext) -> RuleResult:
        assert context.spec is spec
        return RuleResult(rule_id="TEST004", status=AuditStatus.PASS, summary="Passed.")

    report = audit(None, spec, rules=[passing_rule])
    assert report.rule_results[0].status is AuditStatus.PASS
