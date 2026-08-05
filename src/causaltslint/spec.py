"""Load and validate the small, explicit CausalTS-Lint specification."""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Any

import yaml


class SpecError(ValueError):
    """Raised when a causal_ts.yaml violates the v0.1 input contract."""


@dataclass(frozen=True)
class TimeSpec:
    column: str
    timezone: str
    frequency: str


@dataclass(frozen=True)
class VariableSpec:
    name: str
    role: str
    tsfm_role: str
    available_at: str | None = None
    availability_lag: str | None = None
    allowed_lags: tuple[int, ...] = ()


@dataclass(frozen=True)
class CausalSpec:
    treatment: str
    outcome: str
    adjustment_set: tuple[str, ...]
    dag: Mapping[str, Any] | None = None


@dataclass(frozen=True)
class TSFMSpec:
    context_length: int
    horizon: int
    require_equal_information_sets: bool = False


@dataclass(frozen=True)
class CausalTSSpec:
    version: str
    time: TimeSpec
    target: str
    prediction_time: str
    cutoff: str
    horizon: int
    variables: tuple[VariableSpec, ...]
    causal: CausalSpec | None = None
    tsfm: TSFMSpec | None = None


_ROOT_FIELDS = {
    "version",
    "time",
    "target",
    "prediction_time",
    "cutoff",
    "horizon",
    "variables",
    "causal",
    "tsfm",
}
_TIME_FIELDS = {"column", "timezone", "frequency"}
_VARIABLE_FIELDS = {
    "name",
    "role",
    "tsfm_role",
    "available_at",
    "availability_lag",
    "allowed_lags",
}
_CAUSAL_FIELDS = {"treatment", "outcome", "adjustment_set", "dag"}
_TSFM_FIELDS = {"context_length", "horizon", "require_equal_information_sets"}
_TSFM_ROLES = {"past_observed", "known_future", "static"}
_CAUSAL_ROLES = {
    "target",
    "treatment",
    "outcome",
    "covariate",
    "confounder",
    "mediator",
    "collider",
    "static",
    "identifier",
}


def load_spec(source: str | Path | Mapping[str, Any]) -> CausalTSSpec:
    """Load a YAML path or mapping and return a validated immutable spec."""
    raw: Any
    if isinstance(source, Mapping):
        raw = source
    else:
        raw = yaml.safe_load(Path(source).read_text(encoding="utf-8"))
    return parse_spec(raw)


def parse_spec(raw: Any) -> CausalTSSpec:
    """Validate a decoded YAML mapping without inferring missing semantics."""
    root = _mapping(raw, "root")
    _reject_unknown(root, _ROOT_FIELDS, "root")
    _require(root, _ROOT_FIELDS - {"causal", "tsfm"}, "root")

    version = _string(root["version"], "version")
    if version not in {"0.1", "1", "1.0"}:
        raise SpecError("version must be '0.1' or '1'")
    time = _parse_time(root["time"])
    target = _string(root["target"], "target")
    prediction_time = _string(root["prediction_time"], "prediction_time")
    if prediction_time != time.column and not prediction_time:
        raise SpecError("prediction_time must be a non-empty data column name")
    cutoff = _timestamp(root["cutoff"], "cutoff")
    horizon = _positive_int(root["horizon"], "horizon")
    variables = _parse_variables(root["variables"])
    by_name = {item.name: item for item in variables}
    if len(by_name) != len(variables):
        raise SpecError("variables must not contain duplicate names")
    if target not in by_name:
        raise SpecError("target must name one of variables")
    if by_name[target].role != "target":
        raise SpecError("target variable must have role 'target'")

    causal = _parse_causal(root.get("causal"), by_name)
    tsfm = _parse_tsfm(root.get("tsfm"), horizon)
    return CausalTSSpec(
        version=version,
        time=time,
        target=target,
        prediction_time=prediction_time,
        cutoff=cutoff,
        horizon=horizon,
        variables=variables,
        causal=causal,
        tsfm=tsfm,
    )


def _parse_time(value: Any) -> TimeSpec:
    data = _mapping(value, "time")
    _reject_unknown(data, _TIME_FIELDS, "time")
    _require(data, _TIME_FIELDS, "time")
    return TimeSpec(
        column=_string(data["column"], "time.column"),
        timezone=_string(data["timezone"], "time.timezone"),
        frequency=_string(data["frequency"], "time.frequency"),
    )


def _parse_variables(value: Any) -> tuple[VariableSpec, ...]:
    if isinstance(value, Mapping):
        items: list[Mapping[str, Any]] = []
        for name, item in value.items():
            entry = dict(_mapping(item, f"variables.{name}"))
            entry.setdefault("name", name)
            items.append(entry)
    elif isinstance(value, Sequence) and not isinstance(value, (str, bytes)):
        items = [_mapping(item, f"variables[{index}]") for index, item in enumerate(value)]
    else:
        raise SpecError("variables must be a mapping or list")

    parsed: list[VariableSpec] = []
    for index, item in enumerate(items):
        path = f"variables[{index}]"
        _reject_unknown(item, _VARIABLE_FIELDS, path)
        _require(item, {"name", "role", "tsfm_role"}, path)
        name = _string(item["name"], f"{path}.name")
        role = _string(item["role"], f"{path}.role")
        if role not in _CAUSAL_ROLES:
            raise SpecError(f"{path}.role has unknown value {role!r}")
        tsfm_role = _parse_tsfm_role(item["tsfm_role"], f"{path}.tsfm_role")
        available_at = _optional_string(item.get("available_at"), f"{path}.available_at")
        availability_lag = _optional_duration(
            item.get("availability_lag"), f"{path}.availability_lag"
        )
        if available_at is not None and availability_lag is not None:
            raise SpecError(f"{path} cannot set both available_at and availability_lag")
        allowed_lags = _lags(item.get("allowed_lags", ()), f"{path}.allowed_lags")
        parsed.append(
            VariableSpec(
                name=name,
                role=role,
                tsfm_role=tsfm_role,
                available_at=available_at,
                availability_lag=availability_lag,
                allowed_lags=allowed_lags,
            )
        )
    if not parsed:
        raise SpecError("variables must contain at least one variable")
    return tuple(parsed)


def _parse_tsfm_role(value: Any, path: str) -> str:
    if isinstance(value, Sequence) and not isinstance(value, (str, bytes)):
        roles = [_string(item, path) for item in value]
        if len(roles) != 1:
            if "past_observed" in roles and "known_future" in roles:
                raise SpecError(f"{path} cannot be both past_observed and known_future")
            raise SpecError(f"{path} must contain exactly one role")
        value = roles[0]
    role = _string(value, path)
    if role not in _TSFM_ROLES:
        raise SpecError(f"{path} has unknown value {role!r}")
    return role


def _parse_causal(value: Any, variables: Mapping[str, VariableSpec]) -> CausalSpec | None:
    if value is None:
        return None
    data = _mapping(value, "causal")
    _reject_unknown(data, _CAUSAL_FIELDS, "causal")
    _require(data, {"treatment", "outcome", "adjustment_set"}, "causal")
    treatment = _string(data["treatment"], "causal.treatment")
    outcome = _string(data["outcome"], "causal.outcome")
    adjustment = _string_list(data["adjustment_set"], "causal.adjustment_set")
    for field, name in [("treatment", treatment), ("outcome", outcome), *[("adjustment_set", x) for x in adjustment]]:
        if name not in variables:
            raise SpecError(f"causal.{field} references unknown variable {name!r}")
    dag = data.get("dag")
    if dag is not None:
        dag = _mapping(dag, "causal.dag")
        _reject_unknown(dag, {"edges"}, "causal.dag")
        edges = dag.get("edges")
        if not isinstance(edges, Sequence) or isinstance(edges, (str, bytes)):
            raise SpecError("causal.dag.edges must be a list")
    return CausalSpec(treatment, outcome, tuple(adjustment), dag)


def _parse_tsfm(value: Any, root_horizon: int) -> TSFMSpec | None:
    if value is None:
        return None
    data = _mapping(value, "tsfm")
    _reject_unknown(data, _TSFM_FIELDS, "tsfm")
    _require(data, {"context_length", "horizon"}, "tsfm")
    horizon = _positive_int(data["horizon"], "tsfm.horizon")
    if horizon != root_horizon:
        raise SpecError("tsfm.horizon must equal root horizon")
    equal = data.get("require_equal_information_sets", False)
    if not isinstance(equal, bool):
        raise SpecError("tsfm.require_equal_information_sets must be boolean")
    return TSFMSpec(_positive_int(data["context_length"], "tsfm.context_length"), horizon, equal)


def _mapping(value: Any, path: str) -> Mapping[str, Any]:
    if not isinstance(value, Mapping):
        raise SpecError(f"{path} must be a mapping")
    return value


def _reject_unknown(data: Mapping[str, Any], allowed: set[str], path: str) -> None:
    unknown = sorted(set(data) - allowed)
    if unknown:
        raise SpecError(f"{path} has unknown field(s): {', '.join(unknown)}")


def _require(data: Mapping[str, Any], fields: set[str], path: str) -> None:
    missing = sorted(fields - set(data))
    if missing:
        raise SpecError(f"{path} is missing required field(s): {', '.join(missing)}")


def _string(value: Any, path: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise SpecError(f"{path} must be a non-empty string")
    return value.strip()


def _optional_string(value: Any, path: str) -> str | None:
    return None if value is None else _string(value, path)


def _optional_duration(value: Any, path: str) -> str | None:
    text = _optional_string(value, path)
    if text is not None and text.startswith("-"):
        raise SpecError(f"{path} cannot be negative because it would expose future information")
    return text


def _string_list(value: Any, path: str) -> list[str]:
    if not isinstance(value, Sequence) or isinstance(value, (str, bytes)):
        raise SpecError(f"{path} must be a list of strings")
    return [_string(item, path) for item in value]


def _positive_int(value: Any, path: str) -> int:
    if isinstance(value, bool) or not isinstance(value, int) or value <= 0:
        raise SpecError(f"{path} must be a positive integer")
    return int(value)


def _lags(value: Any, path: str) -> tuple[int, ...]:
    if not isinstance(value, Sequence) or isinstance(value, (str, bytes)):
        raise SpecError(f"{path} must be a list of non-negative integers")
    result: list[int] = []
    for lag in value:
        if isinstance(lag, bool) or not isinstance(lag, int) or lag < 0:
            raise SpecError(f"{path} cannot contain negative or non-integer lags")
        result.append(lag)
    return tuple(result)


def _timestamp(value: Any, path: str) -> str:
    text = _string(value, path)
    try:
        datetime.fromisoformat(text)
    except ValueError as exc:
        raise SpecError(f"{path} must be an ISO-8601 timestamp") from exc
    return text
