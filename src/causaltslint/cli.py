"""Small command-line wrapper around the public CausalTS-Lint audit API."""

from __future__ import annotations

import argparse
import json
from collections.abc import Sequence
from pathlib import Path
from typing import Any

import pandas as pd  # type: ignore[import-untyped]

from .audit import AuditReport, Rule, audit
from .registry import list_rule_definitions
from .spec import load_spec

_ARTIFACT_NAMES = {
    "splits",
    "input_lineage",
    "transform_trace",
    "adapter_consumption_trace",
}


def build_parser() -> argparse.ArgumentParser:
    """Build the minimal v0.1 command parser without adding audit behavior."""
    parser = argparse.ArgumentParser(prog="causaltslint", description="Audit explicit causal time-series contracts.")
    subparsers = parser.add_subparsers(dest="command", required=True)
    audit_parser = subparsers.add_parser("audit", help="run the registered audit rules")
    audit_parser.add_argument(
        "config",
        nargs="?",
        type=Path,
        help="causal_ts.yaml, or data.csv when --spec is supplied",
    )
    audit_parser.add_argument("--spec", type=Path, help="causal_ts.yaml for the data-first invocation")
    audit_parser.add_argument("--data", type=Path, help="optional CSV data for time-based rules")
    audit_parser.add_argument(
        "--artifact",
        action="append",
        default=[],
        metavar="NAME=PATH",
        help="JSON evidence: splits, input_lineage, transform_trace, or adapter_consumption_trace",
    )
    audit_parser.add_argument(
        "--rule",
        action="append",
        default=[],
        metavar="RULE_ID",
        help="run one or more registered rules instead of the default rule set",
    )
    audit_parser.add_argument("--format", choices=("json", "markdown"), default="json")
    audit_parser.add_argument("--output", type=Path, help="write the report to this UTF-8 file instead of stdout")
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    """Run the CLI and return a stable process exit code."""
    parser = build_parser()
    args = parser.parse_args(argv)
    if args.command == "audit":
        return _run_audit(args, parser)
    parser.error(f"unsupported command: {args.command}")
    return 2


def _run_audit(args: argparse.Namespace, parser: argparse.ArgumentParser) -> int:
    spec_path, data_path = _resolve_paths(args, parser)
    spec = load_spec(spec_path)
    data = None if data_path is None else pd.read_csv(data_path)
    artifacts = _load_artifacts(args.artifact, parser)
    rules = _select_rules(args.rule, parser)
    report = audit(data, spec, artifacts=artifacts, rules=rules)
    rendered = _render(report, args.format)
    if args.output is None:
        print(rendered, end="")
    else:
        args.output.write_text(rendered, encoding="utf-8")
    return 0 if report.is_clean else 1


def _resolve_paths(args: argparse.Namespace, parser: argparse.ArgumentParser) -> tuple[Path, Path | None]:
    config = args.config
    spec_option = args.spec
    data_option = args.data
    if spec_option is None:
        if config is None:
            parser.error("audit requires CONFIG, or --spec with a configuration path")
        return config, data_option
    if config is not None and data_option is not None:
        parser.error("provide data either positionally with --spec or through --data, not both")
    return spec_option, data_option if data_option is not None else config


def _load_artifacts(values: Sequence[str], parser: argparse.ArgumentParser) -> dict[str, Any]:
    artifacts: dict[str, Any] = {}
    for value in values:
        name, separator, path_text = value.partition("=")
        if not separator or not name or not path_text:
            parser.error("--artifact must use NAME=PATH")
        if name not in _ARTIFACT_NAMES:
            parser.error(f"--artifact name must be one of: {', '.join(sorted(_ARTIFACT_NAMES))}")
        if name in artifacts:
            parser.error(f"--artifact was provided more than once for {name}")
        artifact_path = Path(path_text)
        try:
            artifacts[name] = json.loads(artifact_path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as exc:
            parser.error(f"cannot load artifact {name} from {artifact_path}: {exc}")
    return artifacts


def _select_rules(rule_ids: Sequence[str], parser: argparse.ArgumentParser) -> tuple[Rule, ...] | None:
    if not rule_ids:
        return None
    by_id = {definition.rule_id: definition.rule_function for definition in list_rule_definitions()}
    unknown = [rule_id for rule_id in rule_ids if rule_id not in by_id]
    if unknown:
        parser.error(f"unknown rule id(s): {', '.join(unknown)}")
    return tuple(by_id[rule_id] for rule_id in rule_ids)


def _render(report: AuditReport, report_format: str) -> str:
    if report_format == "json":
        return report.to_json() + "\n"
    return report.to_markdown()
