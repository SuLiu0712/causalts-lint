"""Static rule metadata for the v0.1 audit entry point.

This module deliberately contains no dynamic discovery or plugin loading.
"""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum

from .audit import Rule
from .rules import (
    check_fit001,
    check_future001,
    check_split_contract,
    check_time002,
    check_time_contract,
    check_tsfm001,
    check_tsfm002,
    check_tsfm003,
)


class RuleMaturity(str, Enum):
    """Documented maturity of a registered rule."""

    STABLE = "stable"
    EXPERIMENTAL = "experimental"


@dataclass(frozen=True)
class RuleDefinition:
    """Static metadata required to select and explain one audit rule."""

    rule_id: str
    rule_function: Rule
    maturity: RuleMaturity
    required_artifacts: tuple[str, ...] = ()
    default_enabled: bool = False

    def __post_init__(self) -> None:
        if not self.rule_id.strip():
            raise ValueError("rule_id must be non-empty")
        if not callable(self.rule_function):
            raise TypeError("rule_function must be callable")
        if not isinstance(self.maturity, RuleMaturity):
            object.__setattr__(self, "maturity", RuleMaturity(self.maturity))


RULE_DEFINITIONS: tuple[RuleDefinition, ...] = (
    RuleDefinition(
        rule_id="TIME003",
        rule_function=check_time_contract,
        maturity=RuleMaturity.EXPERIMENTAL,
        default_enabled=True,
    ),
    RuleDefinition(
        rule_id="SPLIT002",
        rule_function=check_split_contract,
        maturity=RuleMaturity.EXPERIMENTAL,
        required_artifacts=("splits",),
        default_enabled=True,
    ),
    RuleDefinition(
        rule_id="TIME002",
        rule_function=check_time002,
        maturity=RuleMaturity.EXPERIMENTAL,
        default_enabled=True,
    ),
    RuleDefinition(
        rule_id="FUTURE001",
        rule_function=check_future001,
        maturity=RuleMaturity.EXPERIMENTAL,
        required_artifacts=("input_lineage",),
    ),
    RuleDefinition(
        rule_id="FIT001",
        rule_function=check_fit001,
        maturity=RuleMaturity.EXPERIMENTAL,
        required_artifacts=("transform_trace",),
    ),
    RuleDefinition(
        rule_id="TSFM001",
        rule_function=check_tsfm001,
        maturity=RuleMaturity.EXPERIMENTAL,
        required_artifacts=("adapter_consumption_trace",),
    ),
    RuleDefinition(
        rule_id="TSFM002",
        rule_function=check_tsfm002,
        maturity=RuleMaturity.EXPERIMENTAL,
        required_artifacts=("adapter_consumption_trace",),
    ),
    RuleDefinition(
        rule_id="TSFM003",
        rule_function=check_tsfm003,
        maturity=RuleMaturity.EXPERIMENTAL,
        required_artifacts=("adapter_consumption_trace",),
    ),
)


def list_rule_definitions() -> tuple[RuleDefinition, ...]:
    """List the static v0.1 rules in deterministic registry order."""
    return RULE_DEFINITIONS


def default_rule_definitions() -> tuple[RuleDefinition, ...]:
    """Return only rules intentionally enabled for the baseline audit."""
    return tuple(definition for definition in RULE_DEFINITIONS if definition.default_enabled)


def default_rules() -> tuple[Rule, ...]:
    """Return baseline rule functions without exposing a plugin mechanism."""
    return tuple(definition.rule_function for definition in default_rule_definitions())
