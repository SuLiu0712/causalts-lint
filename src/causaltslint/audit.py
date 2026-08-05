"""Core audit context, rule-result, and report value objects."""

from __future__ import annotations

import json
from collections.abc import Callable, Sequence
from dataclasses import dataclass, field
from enum import Enum
from pathlib import Path
from typing import Any

from .spec import CausalTSSpec

Rule = Callable[["AuditContext"], "RuleResult"]


class Severity(str, Enum):
    """Stable finding severity values used by reports and CI later."""

    INFO = "info"
    WARNING = "warning"
    ERROR = "error"


class AuditStatus(str, Enum):
    """The conclusion of one rule execution, distinct from finding severity."""

    PASS = "pass"
    FAIL = "fail"
    INSUFFICIENT_INPUT = "insufficient_input"
    NOT_APPLICABLE = "not_applicable"


TimeRange = tuple[str, str] | None


@dataclass(frozen=True)
class AuditContext:
    """Inputs shared by deterministic audit rules."""

    spec: CausalTSSpec
    # Kept as object to support pandas without making its third-party stubs a CI requirement.
    data: object | None = None
    artifacts: dict[str, Any] = field(default_factory=dict)

    @classmethod
    def from_inputs(
        cls,
        spec: CausalTSSpec,
        data: object | None = None,
        artifacts: dict[str, Any] | None = None,
    ) -> AuditContext:
        """Build a context without loading files or inferring hidden inputs."""
        return cls(spec=spec, data=data, artifacts={} if artifacts is None else dict(artifacts))


@dataclass(frozen=True)
class Finding:
    """One deterministic, reproducible audit observation."""

    rule_id: str
    severity: Severity
    message: str
    evidence: dict[str, Any]
    affected_time_range: TimeRange
    remediation: str

    def __post_init__(self) -> None:
        if not self.rule_id.strip():
            raise ValueError("rule_id must be non-empty")
        if not self.message.strip():
            raise ValueError("message must be non-empty")
        if not self.remediation.strip():
            raise ValueError("remediation must be non-empty")
        if not isinstance(self.severity, Severity):
            object.__setattr__(self, "severity", Severity(self.severity))
        if self.affected_time_range is not None and len(self.affected_time_range) != 2:
            raise ValueError("affected_time_range must be (start, end) or None")

    def to_dict(self) -> dict[str, Any]:
        """Return JSON-compatible data with a stable field set."""
        return {
            "rule_id": self.rule_id,
            "severity": self.severity.value,
            "message": self.message,
            "evidence": self.evidence,
            "affected_time_range": list(self.affected_time_range)
            if self.affected_time_range is not None
            else None,
            "remediation": self.remediation,
        }


@dataclass(frozen=True)
class RuleResult:
    """One rule's status, findings, and declared evidence gap."""

    rule_id: str
    status: AuditStatus
    findings: tuple[Finding, ...] = ()
    missing_artifacts: tuple[str, ...] = ()
    summary: str = ""

    def __post_init__(self) -> None:
        if not self.rule_id.strip():
            raise ValueError("rule_id must be non-empty")
        if not isinstance(self.status, AuditStatus):
            object.__setattr__(self, "status", AuditStatus(self.status))
        if self.status is AuditStatus.PASS and self.findings:
            raise ValueError("PASS RuleResult must not contain findings")
        if self.status is AuditStatus.FAIL and not self.findings:
            raise ValueError("FAIL RuleResult must contain at least one finding")

    def to_dict(self) -> dict[str, Any]:
        """Return JSON-compatible data with the rule outcome made explicit."""
        return {
            "rule_id": self.rule_id,
            "status": self.status.value,
            "findings": [finding.to_dict() for finding in self.findings],
            "missing_artifacts": list(self.missing_artifacts),
            "summary": self.summary,
        }


@dataclass
class AuditReport:
    """Collection of findings with JSON/Markdown output hooks."""

    rule_results: list[RuleResult] = field(default_factory=list)
    metadata: dict[str, Any] = field(default_factory=dict)

    @property
    def findings(self) -> list[Finding]:
        """Flattened compatibility view; rule status remains the source of truth."""
        return [finding for result in self.rule_results for finding in result.findings]

    @property
    def is_clean(self) -> bool:
        """Return true only for a complete audit with no failed rule."""
        return bool(self.rule_results) and all(
            result.status in {AuditStatus.PASS, AuditStatus.NOT_APPLICABLE}
            for result in self.rule_results
        )

    def add(self, finding: Finding) -> AuditReport:
        """Legacy helper: add one failing finding as its own rule result."""
        self.add_result(
            RuleResult(
                rule_id=finding.rule_id,
                status=AuditStatus.FAIL,
                findings=(finding,),
                summary="Legacy finding added directly to the report.",
            )
        )
        return self

    def add_result(self, result: RuleResult) -> AuditReport:
        """Append one explicit rule result."""
        self.rule_results.append(result)
        return self

    def to_dict(self) -> dict[str, Any]:
        return {
            "rule_results": [result.to_dict() for result in self.rule_results],
            "findings": [finding.to_dict() for finding in self.findings],
            "metadata": self.metadata,
        }

    def to_json(self, *, indent: int = 2) -> str:
        """Serialize the report without writing files."""
        return json.dumps(self.to_dict(), ensure_ascii=False, indent=indent, sort_keys=True)

    def write_json(self, path: str | Path) -> None:
        """Write deterministic JSON output to a UTF-8 file."""
        Path(path).write_text(self.to_json() + "\n", encoding="utf-8")

    def to_markdown(self) -> str:
        """Render a compact human-readable report; rule execution is out of scope."""
        lines = ["# CausalTS-Lint audit report", "", "## Rule results", ""]
        if not self.rule_results:
            lines.append("No rules were run.")
        else:
            lines.extend(
                [
                    "| rule_id | status | missing_artifacts | summary |",
                    "|---|---|---|---|",
                ]
            )
            for result in self.rule_results:
                missing = ", ".join(result.missing_artifacts)
                lines.append(
                    f"| {result.rule_id} | {result.status.value} | {missing} | {result.summary} |"
                )
        lines.extend(["", "## Findings", "", f"Findings: {len(self.findings)}", ""])
        if not self.findings:
            lines.append("No findings.")
            return "\n".join(lines) + "\n"
        lines.extend(
            [
                "| rule_id | severity | message | affected_time_range | remediation |",
                "|---|---|---|---|---|",
            ]
        )
        for finding in self.findings:
            time_range = "" if finding.affected_time_range is None else " → ".join(finding.affected_time_range)
            lines.append(
                f"| {finding.rule_id} | {finding.severity.value} | {finding.message} "
                f"| {time_range} | {finding.remediation} |"
            )
        return "\n".join(lines) + "\n"

    def write_markdown(self, path: str | Path) -> None:
        """Write Markdown output to a UTF-8 file."""
        Path(path).write_text(self.to_markdown(), encoding="utf-8")


def audit(
    data: object | None,
    spec: CausalTSSpec,
    artifacts: dict[str, Any] | None = None,
    rules: Sequence[Rule] | None = None,
) -> AuditReport:
    """Run the small default rule set against explicit inputs.

    ``rules`` is a simple testing seam, not a plugin registry. When omitted,
    the default set is read from the static v0.1 rule registry.
    """
    from .registry import default_rules

    selected_rules = default_rules() if rules is None else tuple(rules)
    context = AuditContext.from_inputs(spec=spec, data=data, artifacts=artifacts)
    report = AuditReport(metadata={"rule_count": len(selected_rules)})
    for rule in selected_rules:
        report.add_result(rule(context))
    return report
