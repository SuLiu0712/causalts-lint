# Day 8 — 第一批审计规则优先级设计

日期：2026-08-02

## 今日目标

在不实现代码的前提下，为实验过程可靠性审计选择第一批规则，并把 Day8 的 estimand 契约工作与后续因果规则衔接起来。

## 当前基础

- `TIME003`：基础 prediction origin、cutoff、horizon、frequency 契约；保持 experimental。
- `SPLIT002`：显式 split manifest 的 train/validation/prediction、label window、purge/embargo；保持 experimental。
- `causal_ts.yaml`：变量角色、可见时间、lag、treatment/outcome/adjustment_set。
- `AuditContext/Finding`：规则只接收显式 spec、data、artifacts，并输出可复现证据。

## 第一批优先级

| 优先级 | rule_id | 检查对象 | 发现的问题 | 需要输入 | 新增 artifact |
|---|---|---|---|---|---|
| P0 | TIME002 | `available_at`/`availability_lag` 与 prediction origin | 特征在预测时尚不可见、发布滞后被忽略 | spec + 数据事件/可见时间列 | 否；若可见时间不在数据中，需要显式 availability manifest |
| P0 | FUTURE001 | target/covariate lag 与模型输入窗口 | future-target、future observed covariate、centered window 越过 cutoff | spec + 输入 lineage/窗口声明 | 通常需要 input trace；仅靠最终 CSV 不足 |
| P0 | FIT001 | preprocessing fit/transform 时间范围 | scaler、插值器、编码器在 cutoff 后拟合 | spec + fold cutoff | 是，`transform_trace` |
| P1 | DAG001 | 候选 DAG 边、lag、同时性 | 原因节点晚于结果节点、lag 符号或允许 lag 冲突 | spec.causal + DAG | 否 |
| P1 | DAG002 | treatment/outcome/adjustment_set | treatment 后代或结果后可见变量进入调整集 | spec.causal + 变量可见时间 | 否 |
| P1 | CLAIM001 | provenance 与 causal claim level | Granger/PCMCI/attention/LLM 输出被标成 established causality | spec.causal claim 元数据 | 否 |
| P2 | TSFM001 | `tsfm_role` 与 adapter channel | past-observed 被当成 known-future，或未来实测值直接输入 | spec + adapter input manifest | 是，`adapter_input_trace` |
| P2 | TSFM002/003 | adapter I/O 与跨模型 information set | 长度错位、静默丢字段、模型收到的信息集不等价 | spec + adapter/model traces | 是 |

## 选择理由

- P0 规则最常见、最容易造成异常高分，并能直接复用当前 `spec + AuditContext`。
- P1 规则构成项目与通用时序泄漏工具的主要差异：它们审计动态因果契约，而不是重新实现因果发现。
- P2 规则需要模型适配器或运行 trace，先不阻塞 Day8–14 的因果规则学习和实现。
- 不把模型指标、排名或预测精度纳入规则优先级；这些不属于 CausalTS-Lint 的可靠性定义。

## Day 8 计划

1. 先把 `estimand`（treatment、outcome、时间窗、分析单位、目标 estimand）写进契约设计。
2. 为 P0/P1 规则分别写输入、证据、误报/漏报边界和最小 fixture 计划；不实现代码。
3. Day 9 再实现 DAG001；Day 10–13 依次处理 DAG002、DAG003、CLAIM001。

## 明确延期

不实现 CLI、TSFM adapter、真实数据接入、trace manifest、自动修复或完整因果发现算法。

## P0 Rule Contract 设计

### TIME002

当前可用条件是 spec 中有 `available_at`/`availability_lag`，数据中有事件时间、可见时间和 prediction origin。它主要检查声明与显式时间字段一致性；外部发布规则缺失时需要 `availability_manifest`，不能默认为 clean。

### FUTURE001

它需要把 spec 的 `allowed_lags`/`tsfm_role` 与实际模型输入来源对账。只有最终宽表时证据不足；可靠实现需要 `input_lineage` 或 `model_input_trace`，记录 source time、consumer origin、lag 和 channel。

### FIT001

它不能从最终数值反推出 scaler/插值器的 fit 历史，必须要求 `transform_trace`。检查对象是 fit_end 与 fold cutoff/train_end 的关系；无 trace 时应 abstain/insufficient，而不是报告 clean。

## 冻结与延期

- 三条规则的证据边界已记录；具体 rule_id 分支和错误枚举仍待实现前冻结。
- TIME002 可先做显式时间列正反例；FUTURE001 先做固定 input lineage fixture；FIT001 先定义最小 transform trace schema。
- 本日不新增 artifact 文件、不实现规则、不接入真实数据。
