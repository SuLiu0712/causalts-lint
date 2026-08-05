# Day 20 — TSFM002 model I/O contract audit

日期：2026-08-05

## 今日目标

实现 `TSFM002 — MODEL_IO_CONTRACT_INVALID`，检查 fake adapter trace 中的声明输入、实际消费、丢弃记录与最小长度契约。

## 完成内容

- 新增 `check_tsfm002(context) -> RuleResult`，只读取 `artifacts["adapter_consumption_trace"]`。
- 声明变量不在 consumed inputs 时报告 `declared_input_not_consumed`，并记录是否有 dropped record。
- dropped record 指向未声明变量、同时被消费变量，或与 declared role/channel 不一致时报告 ERROR。
- target/past-observed 的 consumed length 必须等于 context length；static 为 1；known-future 至少覆盖 horizon。
- 新增 clean、dropped-input、known-future 长度不足 JSON fixture，以及缺 trace 和 dropped 未声明变量测试。
- TSFM002 已注册为 experimental 且默认关闭。

## 设计选择

- TSFM002 用变量名比较 declared 与 consumed，故意不把 role/channel 变化再报告为本规则的主张；该职责属于 TSFM001。
- declared 却被 dropped 仍是模型 I/O 契约失败，即使 adapter 给出了 reason；reason 作为可审计证据，而不是自动豁免。
- partial coverage 产生 `INSUFFICIENT_INPUT`；若已有明确 I/O 违规，FAIL 优先。

## 测试证据

- clean trace：声明、实际消费、长度和空 dropped list 一致，规则 PASS。
- dropped trace：holiday 被声明但没有消费，规则 FAIL，evidence 标记 `dropped_recorded=true`。
- length trace：known-future 长度 23、小于 horizon 24，规则 FAIL。
- 缺 trace：规则返回 `INSUFFICIENT_INPUT`，不称为 clean。
- 项目 `.venv`：`58 passed`。

## 未做与边界

- 未接入 Chronos、TimesFM、MOMENT 或任何真实模型；没有训练、推理或性能比较。
- 不检查 attention、模型是否真正利用变量、变量来源、现实可获得性或 role/channel 冲突。
- 不检查逐时间点对齐、adapter 内部截断行为的运行时证明，或跨模型信息集公平性；后续 TSFM003 再处理。
