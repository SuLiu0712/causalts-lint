# Day 6 — 时间序列评测协议

日期：2026-07-31

## 目标

冻结 rolling/expanding、label window、purge/embargo 的模型无关语义，并用最小 split manifest 验证契约。

## 已冻结语义

- `prediction_time` 是每个预测样本的 forecast origin；fold 级 origin 严格递增。
- 顶层 `cutoff` 是单次评测的训练/拟合上界；fold 的 `train_window.end` 是该 fold 的有效 train_end，不改变顶层字段含义。
- future-only label window 为 `[origin + frequency, origin + horizon × frequency]`。
- rolling 保持训练窗口长度；expanding 保持训练起点并扩展训练终点。
- purge 隔离训练标签窗口与测试标签窗口；embargo 隔离训练终点与预测起点。

## 已完成

- `docs/evaluation_protocol_v1.md`。
- clean rolling fixture 与 purge 不足反例。
- experimental `SPLIT002` split contract：fold 结构、窗口关系、rolling/expanding 约束、purge/embargo。
- `audit()` 在提供 `artifacts["splits"]` 时执行 split contract；没有 manifest 时 abstain。

## 取舍

- 不实现 trace manifest；它保留为后续 FIT001/adapter trace 阶段的输入证据，不阻塞 Day6。
- 不修改 TIME003；fold 级逻辑独立存在，避免把评测协议塞入基础时间契约规则。
- `SPLIT002` 保持 experimental，Day7 再冻结 rule_id、错误分支和 skipped/insufficient-input 表达。

## 验收

- split contract：`3 passed`。
- 全套测试：`17 passed in 0.42s`。
- Ruff：`All checks passed!`。
- mypy：`Success: no issues found in 6 source files`。
