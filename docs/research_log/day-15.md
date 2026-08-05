# Day 15 — audit status and rule-result migration

日期：2026-08-01

## 今日目标

把“规则没有 ERROR Finding”与“规则已被完整审计并通过”分开表示。冻结四种规则结论：`PASS`、`FAIL`、`INSUFFICIENT_INPUT`、`NOT_APPLICABLE`。

## 完成内容

- 新增 `AuditStatus` 和 `RuleResult(rule_id, status, findings, missing_artifacts, summary)`。
- 规则函数改为返回 `RuleResult`；`AuditReport` 记录 `rule_results`，并继续提供扁平 `findings` 视图。
- TIME003/TIME002 缺 data、SPLIT002 缺 split manifest、FUTURE001 缺 input lineage、FIT001 缺 transform trace 时，返回 `INSUFFICIENT_INPUT`，不再被空 Finding 误读为 clean。
- FIT001 在 trace 明确声明 `coverage=not_applicable` 且无记录时返回 `NOT_APPLICABLE`。
- 保留原有 Finding 生成逻辑：本日没有新增泄漏、切分、因果或 TSFM 检测条件。

## 设计选择

- status 属于 `RuleResult`，而不是 `Finding`。Finding 只描述已经观察到的问题或证据不足的具体原因。
- 报告的 `is_clean` 只在所有已运行规则均为 PASS/NOT_APPLICABLE 时为真；存在 `INSUFFICIENT_INPUT` 时，即使 findings 为空，也不称为 clean。
- `missing_artifacts` 仅记录缺失的直接证据名称；完整 artifact envelope/schema 留到 Day 16。

## 测试证据

- PASS 不生成 Finding。
- FAIL 必须包含至少一个 Finding。
- INSUFFICIENT_INPUT 不会被 `AuditReport.is_clean` 解释为成功。
- 项目 `.venv`：`42 passed`。

## 未做与边界

- 未引入 Pydantic、registry、插件系统、CLI 或 artifact schema。
- 未改变 TIME002、SPLIT002、FUTURE001、FIT001 的检测边界。
- 默认 Anaconda Python 的 pandas/NumPy 安装不兼容；验证使用项目 `.venv`，未修改依赖。
