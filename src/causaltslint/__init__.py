"""CausalTS-Lint public package namespace."""

from .artifacts import (
    ArtifactCoverage,
    ArtifactEnvelope,
    ArtifactEnvelopeError,
    ArtifactType,
    parse_artifact_envelope,
)
from .audit import (
    AuditContext,
    AuditReport,
    AuditStatus,
    Finding,
    Rule,
    RuleResult,
    Severity,
    audit,
)
from .registry import RuleDefinition, RuleMaturity, default_rule_definitions, list_rule_definitions
from .spec import CausalTSSpec, SpecError, load_spec, parse_spec

__version__ = "0.1.0"

__all__ = [
    "ArtifactCoverage",
    "ArtifactEnvelope",
    "ArtifactEnvelopeError",
    "ArtifactType",
    "AuditContext",
    "AuditReport",
    "AuditStatus",
    "CausalTSSpec",
    "Finding",
    "Rule",
    "RuleDefinition",
    "RuleMaturity",
    "RuleResult",
    "Severity",
    "SpecError",
    "__version__",
    "audit",
    "default_rule_definitions",
    "list_rule_definitions",
    "load_spec",
    "parse_artifact_envelope",
    "parse_spec",
]
