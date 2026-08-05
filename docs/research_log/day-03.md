# Day 3 — causal_ts.yaml 最小语义

日期：2026-07-28

## 目标

冻结最小规范语义，使 clean/leaky 示例使用同一 schema 表达；不实现完整 lint rule、CLI、DAG 推理或 TSFM 模型接入。

## 已决定

- `prediction_time` 是每个预测样本的时间起点列名；`cutoff` 是固定 ISO-8601 边界。
- `available_at`（可见时间列）与 `availability_lag`（事件到可见的滞后）二选一。
- `role` 是因果/数据语义；`tsfm_role` 是模型输入通道；`past_observed`、`known_future`、`static` 互斥。
- `allowed_lags` 只允许非负整数；负值代表未来信息并被拒绝。
- 未知字段、缺失必填字段和基本类型错误均拒绝；解析结果是 frozen dataclass。
- 负 `availability_lag` 也拒绝，因为它表示事件发生后不可能已提前可见。

## 文件与验证

- `docs/spec_schema.md`：字段语义和草案。
- `examples/clean/causal_ts.yaml`：合法例。
- `examples/leaky/causal_ts.yaml`：负 lag 未来信息例。
- `tests/test_spec.py` 与 `tests/fixtures/spec/`：五类 schema 反例，以及可见滞后冲突测试。

## 边界

解析器不判断外部发布时间是否真实，不做 DAG 可识别性推理，不执行完整泄漏规则；这些属于后续审计层。
