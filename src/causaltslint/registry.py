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
    description: str = ""
    purpose: str = ""
    checks: tuple[str, ...] = ()

    def __post_init__(self) -> None:
        if not self.rule_id.strip():
            raise ValueError("rule_id must be non-empty")
        if not callable(self.rule_function):
            raise TypeError("rule_function must be callable")
        if not isinstance(self.maturity, RuleMaturity):
            object.__setattr__(self, "maturity", RuleMaturity(self.maturity))
        if not isinstance(self.description, str):
            raise TypeError("description must be a string")
        if not isinstance(self.purpose, str):
            raise TypeError("purpose must be a string")
        if not isinstance(self.checks, tuple) or not all(isinstance(check, str) for check in self.checks):
            raise TypeError("checks must be a tuple of strings")


RULE_DEFINITIONS: tuple[RuleDefinition, ...] = (
    RuleDefinition(
        rule_id="TIME003",
        rule_function=check_time_contract,
        maturity=RuleMaturity.EXPERIMENTAL,
        default_enabled=True,
        description="检查时间契约一致性",
        purpose="确保实验声明中的时间定义与数据时间范围一致。",
        checks=(
            "timestamp 列与 prediction_time 列存在",
            "时间值、cutoff 与 frequency 格式可解析",
            "prediction_time 晚于 cutoff",
            "数据覆盖声明的 horizon 结束时间",
        ),
    ),
    RuleDefinition(
        rule_id="SPLIT002",
        rule_function=check_split_contract,
        maturity=RuleMaturity.EXPERIMENTAL,
        required_artifacts=("splits",),
        default_enabled=True,
        description="检查滚动或扩展时间切分契约",
        purpose="确保显式评测切分的窗口、标签区间和隔离声明彼此一致。",
        checks=(
            "split manifest envelope 与字段结构有效",
            "fold origin 严格递增，rolling 或 expanding 窗口形状一致",
            "训练、预测与未来标签窗口符合声明的 frequency 和 horizon",
            "purge 与 embargo 满足声明的时间隔离",
        ),
    ),
    RuleDefinition(
        rule_id="TIME002",
        rule_function=check_time002,
        maturity=RuleMaturity.EXPERIMENTAL,
        default_enabled=True,
        description="检查预测时刻变量是否可见",
        purpose="避免在预测起点使用尚未按声明可见的变量值。",
        checks=(
            "对声明 available_at 的变量比较可见时间与 prediction_time",
            "对声明 availability_lag 的变量比较事件时间加滞后与 prediction_time",
        ),
    ),
    RuleDefinition(
        rule_id="FUTURE001",
        rule_function=check_future001,
        maturity=RuleMaturity.EXPERIMENTAL,
        required_artifacts=("input_lineage",),
        description="检查显式输入血缘中的未来信息",
        purpose="发现显式模型输入血缘中使用未来 target 或 past-observed 值的情况。",
        checks=(
            "input_lineage envelope 的完整性与覆盖状态",
            "target 与 past_observed 的 source_time 不晚于 consumer_origin",
            "显式 declared_lag 在变量声明的 allowed_lags 范围内",
        ),
    ),
    RuleDefinition(
        rule_id="FIT001",
        rule_function=check_fit001,
        maturity=RuleMaturity.EXPERIMENTAL,
        required_artifacts=("transform_trace",),
        description="检查预处理拟合和读取边界",
        purpose="防止预处理拟合或参考数据读取越过适用的训练边界。",
        checks=(
            "transform_trace envelope 的完整性与覆盖状态",
            "fit_end 不晚于 spec cutoff 或匹配 fold 的 train_window.end",
            "read_end 不晚于相同的适用边界",
        ),
    ),
    RuleDefinition(
        rule_id="TSFM001",
        rule_function=check_tsfm001,
        maturity=RuleMaturity.EXPERIMENTAL,
        required_artifacts=("adapter_consumption_trace",),
        description="检查 TSFM 输入角色与通道是否一致",
        purpose="发现 TSFM adapter 将变量放入与声明角色不兼容通道的情况。",
        checks=(
            "adapter_consumption_trace envelope 的完整性与覆盖状态",
            "declared_inputs 与 consumed_inputs 的 role 和 channel 匹配",
            "target 或 past_observed 未进入 known_future 通道",
        ),
    ),
    RuleDefinition(
        rule_id="TSFM002",
        rule_function=check_tsfm002,
        maturity=RuleMaturity.EXPERIMENTAL,
        required_artifacts=("adapter_consumption_trace",),
        description="检查 TSFM 适配器输入输出契约",
        purpose="确保单次 TSFM adapter 调用的声明、消费、丢弃和长度契约一致。",
        checks=(
            "声明输入实际被消费，dropped input 记录自洽",
            "target 与 past_observed 长度等于 context_length",
            "static 长度为 1，known_future 长度至少覆盖 horizon",
        ),
    ),
    RuleDefinition(
        rule_id="TSFM003",
        rule_function=check_tsfm003,
        maturity=RuleMaturity.EXPERIMENTAL,
        required_artifacts=("adapter_consumption_trace",),
        description="检查可比较模型的信息集是否一致",
        purpose="确保被声明为可比较的模型调用实际消费相同的信息集。",
        checks=(
            "同一 comparison_id 下比较不同 model_id 的记录",
            "target、past-observed、known-future 与 static 变量集合一致",
            "context_length 与 horizon 一致",
        ),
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
