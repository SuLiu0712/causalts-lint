# Day 11 — input_lineage v1 冻结

日期：2026-08-05

## 今日目标

冻结 FUTURE001 所需的 `input_lineage v1` schema，不实现 FUTURE001 代码。

## 根结构

```json
{
  "version": "1",
  "records": [
    {
      "record_id": "pred-001-demand-1",
      "variable": "demand",
      "consumer_origin": "2026-01-01T10:00:00+00:00",
      "source_time": "2026-01-01T09:00:00+00:00",
      "phase": "prediction",
      "channel": "target_context",
      "source_kind": "observed",
      "declared_lag": 1
    }
  ]
}
```

## 字段设计和语义

根字段：

- `version`：artifact schema 版本，当前为 `"1"`；
- `records`：逐条输入消费记录；
- 可保留 `extensions`，但核心规则不读取其内部语义。

记录必填字段：

- `record_id`：可复现定位的记录 ID；
- `variable`：必须对应 spec 中的变量；
- `consumer_origin`：输入被消费时的预测或训练样本起点；
- `source_time`：实际来源时间，不是发布时间；
- `phase`：`train`、`validation` 或 `prediction`；
- `channel`：如 `target_context`、`past_covariate`、`known_future_covariate`、`static`；
- `source_kind`：如 `observed`、`forecast`、`calendar`、`static`、`derived`。

可选字段包括 `declared_lag`、`sample_id`、`entity_id`、`model_id` 和 `adapter_id`。时间字段使用带时区的 ISO-8601 表示。有效 lag 按：

```text
effective_lag = consumer_origin - source_time
```

`source_time == consumer_origin` 不由 FUTURE001 单独判错；变量可见性由 TIME002 处理。known-future 变量不能仅因来源时间在未来就自动判错。

## coverage 与证据不足原则

本日冻结的是记录结构，不把“完整覆盖”误写成已经存在的自动证明。设计原则是：

- 缺少 `input_lineage` 不能返回 clean；
- 缺少必要字段、未知字段或时间不可解析时，应报告 `insufficient_input`；
- 证据不足与“没有发现违规”必须区分；
- 后续如需表示完整/部分覆盖，应通过明确的 artifact 元数据扩展，而不是由规则猜测。

## TSFM provenance 扩展方向

未来可利用 `channel`、`model_id`、`adapter_id` 和扩展字段关联：

- 模型输入槽位与实际消费变量；
- context、horizon 和 future covariate 长度；
- adapter 的丢弃、重命名或重分类行为；
- 多模型信息集等价性；
- prediction-level provenance 和输出验证。

这些内容不属于 `input_lineage v1` 的核心实现，也不在本日实现。

## 当天状态

- 完成 `input_lineage v1` 设计冻结。
- 未实现 FUTURE001、TSFM 规则、CLI 或文件加载器。
- 未修改 `AuditContext`、默认 `audit()` 规则或其他规则逻辑。
