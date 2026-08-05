# Day 19 — TSFM001 covariate-role audit

日期：2026-08-03

## 今日目标

基于 fake adapter 的显式 consumption trace，实现第一条 TSFM 信息集审计规则：`TSFM001 — COVARIATE_ROLE_INVALID`。

## 完成内容

- 新增 `check_tsfm001(context) -> RuleResult`。
- 规则只读取 `artifacts["adapter_consumption_trace"]`，不读取 data、spec、input lineage、transform trace 或其他 artifact。
- 检查 declared/consumed input 的 role 与 channel 是否一致；重点覆盖 past-observed 进入 known-future channel，以及 target 进入 known-future channel。
- 新增 `adapter_consumption_trace` v1 artifact type。
- 使用两个确定性 fake adapter fixture：clean trace 与 past-observed 错送 future channel 的反例。
- TSFM001 已注册为 experimental 且默认关闭。

## 设计选择

- role 表示研究契约语义：target、past_observed、known_future_covariate、static；channel 表示 adapter API 实际通道。分离两者才能审计重分类错误。
- `declared_inputs` 和 `consumed_inputs` 都进行 role/channel 对账；是否声明却被丢弃属于未来 TSFM002 的职责。
- 缺 trace、partial coverage、无效 envelope/record 只产生证据不足，不被解释为通过；partial trace 中已发现明确 role 冲突时，FAIL 优先。

## 测试证据

- clean：past-observed 位于 context/past channel，known-future 位于 future channel，规则 PASS。
- invalid：past-observed 被实际消费到 known-future channel，规则 FAIL，reason 为 `past_observed_in_known_future_channel`。
- missing：缺 adapter trace，规则返回 `INSUFFICIENT_INPUT` 与缺失 artifact 名称。
- 项目 `.venv`：`53 passed`。

## 未做与边界

- 未接入 Chronos、TimesFM、MOMENT 或任何真实模型，也没有训练或评测模型。
- 不检查预测效果、模型内部注意力、变量真实来源时间或 known-future 的现实可获得性。
- 不检查 adapter 是否静默丢弃声明变量、长度对齐或多模型信息集公平性；这些留给 TSFM002/TSFM003。
