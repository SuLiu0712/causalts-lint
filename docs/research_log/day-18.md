# Day 18 — TSFM adapter consumption trace contract v1

日期：2026-08-03  
状态：设计完成；当天未实现真实模型调用

## 今日目标

设计 fake adapter contract，为后续 TSFM001、TSFM002、TSFM003 提供可审计的运行证据。目标是记录适配器声明应该提供什么，以及它实际把什么传入模型，而不是评估模型表现。

## 完成内容

- 设计 `adapter_consumption_trace` v1，遵循统一 artifact envelope：`version`、`artifact_type`、`coverage`、`producer`、`records`。
- `artifact_type` 固定为 `adapter_consumption_trace`；`coverage` 使用 `complete`、`partial`、`not_applicable`，用于区分完整证据、部分证据和明确不适用。
- 每条 record 规划记录 adapter 的声明输入、实际消费输入与丢弃输入：`declared_inputs`、`consumed_inputs`、`dropped_inputs`。
- 为后续跨模型公平比较预留 `comparison_id`：同一 comparison id 表示研究者声明这些模型调用本应可比较；其具体 parity 检查留给 TSFM003。

## 字段语义

- `declared_inputs`：adapter 声明应该提供给模型的信息，是输入契约的预期集合。
- `consumed_inputs`：adapter 实际传入模型的信息，是审计模型实际信息集的运行证据。
- `dropped_inputs`：已声明但 adapter 没有消费的信息；必须能够解释其与声明、实际消费的关系。
- 每个输入保留变量名、`role`、`channel` 与长度等最小信息。`role` 表示数据的时间语义角色（target、past_observed、known_future_covariate、static）；`channel` 表示 adapter 把它送入模型 API 的位置。两者分离，才能检查“过去实测变量被放入未来通道”等错误。

## 与已有 artifact 的区别

- `input_lineage` 记录输入来源时间与消费者 origin，用于审计未来信息是否进入模型输入。
- `adapter_consumption_trace` 记录最终模型消费的信息，用于审计 role/channel 契约、声明与实际消费差异、长度约束和模型间信息集一致性。
- 两者互补：来源时间合法不代表 adapter 没有丢弃或错放变量；adapter 消费正确也不证明来源时间在预测时真实可见。

## 设计边界

- 不接入真实 TSFM，不运行 Chronos、TimesFM 或 MOMENT。
- fake adapter 只验证接口、证据契约和审计规则的确定性行为，不能被表述为真实模型实验结果。
- 不从 attention、模型名称或预测指标推断实际消费输入；证据只来自 trace。

## 测试 fixture 规划

- clean trace：声明、消费、角色、通道和长度一致。
- role 错误：past-observed 或 target 被放入 known-future channel。
- dropped input：声明输入被丢弃，或 dropped 记录与实际消费矛盾。
- length mismatch：context 或 future covariate 长度与 context length/horizon 不一致。
- partial trace：coverage 不完整，规则必须返回证据不足而非 clean。
- not applicable：明确不适用且 records 为空，规则返回不适用而非伪造通过。
