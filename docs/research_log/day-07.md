# Day 7 — 审计协议边界冻结

日期：2026-08-01

## 已冻结

- validation window / validation label window 属于 split manifest，不属于 `causal_ts.yaml`。
- `evaluation_mode=train_validation_prediction` 时 validation 必填；`train_prediction` 时必须显式声明无 validation。
- train → validation → prediction(test) 按时间顺序；各阶段及标签窗口不得违规重叠，并分别考虑 purge/embargo。
- CausalTS-Lint 审计实验过程可靠性：时间切分、信息集、评测公平性、因果时间约束。
- 不做模型性能排名、预测效果评价或真实因果判断。

## `SPLIT002` 状态

后续扩展 validation 检查，但保持 experimental。需要 clean、无 validation 声明、validation overlap 和 label overlap fixtures 后，才可能进入 stable 候选。

## 延期

不接入真实数据集、CLI、TSFM、trace manifest；不修改 TIME003。

## 长期架构观察

当前审计对象主要是 experiment-level。未来可能需要 prediction-level provenance，把 forecast origin、target interval、feature availability、training label boundary 和 preprocessing trace 关联到单次预测或预测批次。

现有 `AuditContext.artifacts` 可以承载显式证据引用，因此暂不需要重构。prediction-level provenance、preprocessing trace、model input trace 和 output verification 均列为后续阶段；它们不进入当前 v0.1 冻结范围。
