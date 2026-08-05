# 时间序列评测协议 v1（Day 6）

状态：语义冻结草案；`SPLIT002` 实现保持 experimental，Day 7 再冻结 rule_id 和全部边界。

## 1. 时间语义

- `prediction_time` 是每个预测样本的 forecast origin（预测起点），不是一个全局固定时间。rolling evaluation 中每个 fold 有一个自己的 origin。
- 顶层 `cutoff` 是单次评测中允许用于训练/拟合的最后时间边界；它不是所有变量的可见时间边界。变量可见性仍由 `available_at` / `availability_lag` 管理。
- split manifest 中的 `train_window.end` 是该 fold 的有效 `train_end`/fold cutoff；它可以随 rolling 或 expanding fold 向前移动。它必须满足 `train_end <= origin`，但不改写 spec 顶层 cutoff 的含义。

## 2. 标签窗口

v1 采用 future-only forecasting：标签不包含 origin 本身。给定时间步长 `Δ` 和 horizon `H`：

```text
label_window = [prediction_time + Δ, prediction_time + H × Δ]
```

窗口端点均为包含端点；fold 必须显式记录 `label_window`，不能只写 train/test 百分比。

## 3. Fold 结构

每个 fold 至少包含：

```json
{
  "fold_id": "fold-1",
  "origin": "2026-01-01T06:00:00Z",
  "train_window": {"start": "...", "end": "..."},
  "train_label_window": {"start": "...", "end": "..."},
  "prediction_window": {"start": "...", "end": "..."},
  "label_window": {"start": "...", "end": "..."}
}
```

v1 将 `prediction_window` 限定为单 origin，即其 start/end 必须都等于 `origin`。这样可避免把多 origin 聚合窗口和标签窗口混为一谈。

## 4. Rolling 与 expanding

- rolling：每个 fold 的训练窗口长度固定，训练起点和终点随 origin 向前移动。
- expanding：训练起点固定，训练终点随 origin 向前扩展。
- fold origin 必须严格递增；每个 fold 的训练标签窗口必须位于训练窗口内。

## 5. Purge 与 embargo

- `purge`：从训练侧清除可能与验证/测试标签窗口重叠的样本；协议检查要求 `train_label_window.end + purge <= label_window.start`。
- `embargo`：训练结束后额外禁止使用的一段时间；协议检查要求 `train_window.end + embargo <= prediction_window.start`。
- 二者属于评测协议层的声明和验证，不塞进 TIME003，也不由模型或 TSFM adapter 推断。

## 6. 边界

本协议不实现模型、指标、CLI、trace manifest 或真实因果判断；它只验证 fold 的时间区间声明是否自洽。没有 split manifest 时，split contract abstain，不声称切分安全。

## Day 7 冻结补充：validation window

validation 属于 evaluation protocol，因此放在 split manifest，不放进 `causal_ts.yaml`。`causal_ts.yaml` 描述变量、可见性和预测任务语义；manifest 描述一次实验如何训练、选择模型和报告测试结果。

manifest 顶层新增设计字段：`evaluation_mode: train_validation_prediction | train_prediction`。

- `train_validation_prediction`：每个 fold 必须提供 `validation_window` 和 `validation_label_window`。
- `train_prediction`：必须显式声明无 validation；不能因字段缺失而静默推断。

有 validation 的 fold 包含 `train_window`、`train_label_window`、`validation_window`、`validation_label_window`、`prediction_window` 和 `label_window`。合法关系为：

```text
train → (purge/embargo) → validation → (purge/embargo) → prediction(test)
```

各阶段及其 label window 不得违规重叠；validation 可用于模型选择，prediction/test 只能用于最终报告。`SPLIT002` 后续扩展这些检查，但 Day 7 仍保持 experimental。

## 长期架构观察：从 experiment-level 到 prediction-level

未来的 split/spec 互操作层可以为每个预测样本或预测批次关联 provenance，至少包含 `forecast_origin`、`target_interval`、每个特征的 `available_at`、`training_label_boundary` 和 `preprocessing_trace` 引用。它是证据链设计，不改变当前 `prediction_time`、`cutoff`、`horizon` 的语义。

prediction-level provenance、preprocessing trace、model input trace 和 output verification 均属于后续阶段；v0.1 只保留 `artifacts` 承载显式记录的能力，不实现追踪器或自动验证器。
