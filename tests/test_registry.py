from pathlib import Path

from causaltslint import (
    AuditStatus,
    audit,
    default_rule_definitions,
    list_rule_definitions,
    load_spec,
)
from causaltslint.rules import check_future001

ROOT = Path(__file__).parents[1]


def _spec():
    return load_spec(ROOT / "examples" / "clean" / "causal_ts.yaml")


def test_registry_lists_static_rule_metadata() -> None:
    definitions = list_rule_definitions()
    assert [definition.rule_id for definition in definitions] == [
        "TIME003",
        "SPLIT002",
        "TIME002",
        "FUTURE001",
        "FIT001",
        "TSFM001",
        "TSFM002",
        "TSFM003",
    ]
    assert all(definition.maturity.value == "experimental" for definition in definitions)
    assert all(definition.description for definition in definitions)
    assert all(definition.purpose for definition in definitions)
    assert all(definition.checks for definition in definitions)
    assert all(isinstance(definition.checks, tuple) for definition in definitions)


def test_default_rule_set_matches_enabled_definitions() -> None:
    assert [definition.rule_id for definition in default_rule_definitions()] == [
        "TIME003",
        "SPLIT002",
        "TIME002",
    ]
    report = audit(None, _spec())
    assert [result.rule_id for result in report.rule_results] == ["TIME003", "SPLIT002", "TIME002"]


def test_trace_dependent_experimental_rules_are_not_default_enabled() -> None:
    defaults = {definition.rule_id for definition in default_rule_definitions()}
    assert "FUTURE001" not in defaults
    assert "FIT001" not in defaults
    assert "TSFM001" not in defaults
    assert "TSFM002" not in defaults
    assert "TSFM003" not in defaults


def test_explicit_rules_override_registry_defaults() -> None:
    report = audit(None, _spec(), rules=[check_future001])
    assert [result.rule_id for result in report.rule_results] == ["FUTURE001"]
    assert report.rule_results[0].status is AuditStatus.INSUFFICIENT_INPUT
