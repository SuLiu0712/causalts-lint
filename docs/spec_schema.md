# `causal_ts.yaml` v0.1 最小语义

状态：Day 3 草案，Day 7 冻结。

## 核心约定

- `prediction_time` 是**数据列名**：每个预测样本都有自己的预测起点；它不是全局固定时间字符串。
- `cutoff` 是 ISO-8601 固定边界，用于描述本次训练/评估允许使用的最后时间。它与每行 `prediction_time` 不同。
- `horizon` 是从预测起点向未来预测的步数，必须为正整数；`tsfm.horizon` 必须一致。
- `available_at` 是可见时间列名；`availability_lag` 是从事件时间到可见时间的声明滞后。两者只能提供一个。
- `allowed_lags` 使用非负整数；0 表示当前时点，正数表示过去，负数会被拒绝，因为它代表未来信息。
- `role` 描述变量在因果/数据研究中的语义（如 `target`、`treatment`、`confounder`）。
- `tsfm_role` 描述变量进入模型时的信息通道：`past_observed`、`known_future` 或 `static`。两者不可混用；同一变量不能同时声明 `past_observed` 和 `known_future`。
- `causal` 只校验引用和 DAG 边的基本形状；Day 3 不做 DAG 推理。
- 未知字段一律拒绝，避免拼写错误被静默忽略。

## 第一版字段

```yaml
version: "0.1"
time:
  column: timestamp
  timezone: UTC
  frequency: 1h
target: demand
prediction_time: prediction_time
cutoff: "2026-01-01T00:00:00Z"
horizon: 24
variables:
  - name: demand
    role: target
    tsfm_role: past_observed
    allowed_lags: [0, 1, 24]
  - name: temperature
    role: confounder
    tsfm_role: known_future
    available_at: forecast_issue_time
    allowed_lags: [0]
causal:
  treatment: promo
  outcome: demand
  adjustment_set: [holiday]
  dag:
    edges: [[holiday, promo], [promo, demand]]
tsfm:
  context_length: 168
  horizon: 24
  require_equal_information_sets: true
```

规范解析器只建立可审计的内部 dataclass；它不证明发布时间真实、不推断真实因果，也不执行完整泄漏规则。
