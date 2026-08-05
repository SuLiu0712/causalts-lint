# Day 10 — FUTURE001 设计分析

日期：2026-08-04

## 今日目标

设计未来信息泄漏规则 `FUTURE001`，不实现代码，不修改默认审计规则。

## 为什么需要 input_lineage

最终宽表只能显示变量和时间列，不能证明模型实际消费了哪些来源时间的数据。需要显式记录：

- 哪个变量被使用；
- 哪个 consumer origin 消费它；
- 实际 source time 是什么；
- lag 和输入 channel 如何声明。

因此，FUTURE001 依赖运行证据 `input_lineage`，而不是仅凭相关性、列名或预测结果推断泄漏。

## FUTURE001 检查什么

- target 或 `past_observed` 变量的 `source_time > consumer_origin`；
- 输入记录的有效 lag 为负；
- 显式 `declared_lag` 不在变量 `allowed_lags` 中；
- lineage 记录缺少必要字段时报告证据不足。

## FUTURE001 不检查什么

- 不根据 `cutoff` 判断预测输入是否可见；
- 不验证现实世界发布时间；
- 不把 known-future 变量仅因时间在未来就判为错误；
- 不检查 transform 是否跨 cutoff；
- 不检查 split label window overlap；
- 不从高相关性、模型指标或未记录代码步骤断言泄漏。

## 与现有规则的区别

- `TIME002`：检查显式 availability 声明是否晚于 prediction origin。
- `TIME003`：检查基础时间列、cutoff、horizon 和数据范围是否自洽。
- `SPLIT002`：检查不同评测切分的 label window、purge 和 embargo。
- `FUTURE001`：检查实际模型输入 lineage 是否使用 origin 之后的来源值。

## 当天状态

- 仅完成设计分析。
- 未修改代码、测试、默认 `audit()` 规则或规则逻辑。
- 下一步是冻结 `input_lineage v1`，再考虑实现 FUTURE001。
