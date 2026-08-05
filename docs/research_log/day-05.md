# Day 5 — audit 最小闭环

日期：2026-07-30

## 目标

让 `spec → context → rule → finding → report` 闭环运行，不实现大量规则或 CLI。

## 已完成

- `audit(data, spec, artifacts=None, rules=None)` 创建 `AuditContext` 并汇总规则结果。
- 规则签名固定为 `AuditContext -> list[Finding]`；默认规则序列只有 `TIME003`。
- `TIME003` 检查必需时间列、`prediction_time` 与 `cutoff` 顺序，以及 `horizon × frequency` 是否超出数据时间范围。
- 新增 clean 正例、cutoff 反例和纯函数调用测试。

## 设计选择

- `rules` 是显式序列而非插件注册表：便于测试和未来追加，避免过早抽象。
- 无数据时 TIME003 abstain（返回空 finding），因为没有证据不能声称数据有问题。
- TIME003 暂定 experimental；Day 7 再决定稳定错误语义、跳过/不足输入元数据和规则集合。

## 验收

- pytest：`14 passed in 0.43s`。
- Ruff：`All checks passed!`。
- mypy：`Success: no issues found in 5 source files`。

## 边界与未解决问题

TIME003 不检查排序、发布滞后、未来协变量、预处理 trace 或真实可见性；`affected_time_range` 与时区边界的更严格语义留到后续规则设计。
