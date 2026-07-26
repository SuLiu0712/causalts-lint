# Rule Catalog

状态：候选目录；Day 7 冻结类别和稳定 `rule_id`。  
发布门：至少 8 条规则达到 stable；每条必须有最小正例、最小反例和确定性证据。

## Day 1 执行状态

- 已实现 stable 规则：**0 / 8**。
- 今天新增规则：**0**；因此故意破坏（mutation）测试数量为 **0**，不存在“工具已经报警”的证据。
- 本目录中的 13 条均为候选契约，不得在 README、报告或对外介绍中写成已经运行的检测能力。
- 首条规则实现时，必须在同一变更中新增一个最小通过例、一个故意错误反例，并运行预期 `rule_id` 的断言。

## 统一发现结构

```text
rule_id
severity: info | warning | error
message
evidence
affected_time_range
remediation
```

没有足够输入时，规则返回 `skipped`/`insufficient_input` 元数据，不得伪装成通过。

---

## TIME001 — TIME_AXIS_INVALID

- 类别：时间结构
- 默认严重度：error（未排序/重复）；warning（非规则且未声明）
- 触发：
  - 时间列非单调递增；
  - 同一实体出现重复时间戳；
  - 观测间隔不规则但规范未声明允许。
- 错误信息：`TIME001 time axis is inconsistent with the declared temporal contract`
- 最小正例：`00:00, 01:00, 02:00`，唯一且小时频率。
- 最小反例：`00:00, 02:00, 01:00`。
- 证据：违规行号、相邻时间差、实体 ID、最早/最晚违规时点。
- 为什么重要：lag、cutoff、rolling window 和 DAG 时间方向都依赖可靠时间轴。
- 不能保证什么：规则不能证明采集时间真实，也不能判断不规则采样是否科学上合理。
- 计划 fixture：`tests/fixtures/time001_unsorted.csv`。

## TIME002 — FEATURE_UNAVAILABLE_AT_PREDICTION

- 类别：可见时间
- 默认严重度：error
- 触发：某特征的 `available_at > prediction_time`，或 `event_time + availability_lag > prediction_time` 仍被使用。
- 错误信息：`TIME002 feature is not available at prediction_time`
- 最小正例：预测 10:00；特征事件 09:00，发布滞后 30 分钟。
- 最小反例：预测 10:00；特征事件 09:50，发布滞后 30 分钟。
- 证据：变量名、事件时点、可见时点、预测时点、差值。
- 为什么重要：宏观修订、天气预报发布时间、传感器质控和新闻数据都有事件时间与可见时间差异。
- 不能保证什么：声明的发布时间可能错误；规则不访问外部发布日历核实。
- 计划 fixture：`tests/fixtures/time002_release_lag.csv`。

## SPLIT001 — NON_TEMPORAL_SPLIT

- 类别：切分
- 默认严重度：error
- 触发：
  - split manifest 声明 `shuffle=true`/`strategy=random`；
  - 任一训练样本时间晚于验证/测试样本的起点，且非明确 rolling fold；
  - fold 内时间顺序与规范冲突。
- 错误信息：`SPLIT001 split is not chronological under the declared protocol`
- 最小正例：train 1–60，validation 61–80，test 81–100。
- 最小反例：奇数行 train、偶数行 test。
- 证据：split 名称、边界、交叉样本行号与时点。
- 为什么重要：随机切分允许未来分布和相邻样本影响训练。
- 不能保证什么：时间切分本身不保证无泄漏，也不保证代表部署分布。
- 计划 fixture：`tests/fixtures/split001_random.json`。

## SPLIT002 — LABEL_WINDOWS_OVERLAP

- 类别：切分
- 默认严重度：error
- 触发：任意训练/验证/测试样本的 outcome label window 与另一 split 的 label window 重叠，且未应用声明的 purge/embargo。
- 错误信息：`SPLIT002 label windows overlap across splits`
- 最小正例：horizon=3；train label 截止 t=60，test feature 起点 t=64。
- 最小反例：horizon=5；train origin t=60 的标签用到 t=65，test 从 t=63 开始。
- 证据：两个样本 ID、split、窗口起止、重叠区间。
- 为什么重要：即使 feature rows 不重叠，未来标签区间仍可能共享结果信息。
- 不能保证什么：不判断标签定义是否科学合理，也不自动选择最佳 embargo。
- 计划 fixture：`tests/fixtures/split002_overlap.json`。

## FIT001 — TRANSFORM_FIT_CROSSES_CUTOFF

- 类别：预处理运行记录
- 默认严重度：error
- 前置输入：`transform_trace.json`
- 触发：标准化、插值器、编码器、特征选择器或 learned transform 的 `fit_end > fold.cutoff`；双向插值读取 cutoff 后点。
- 错误信息：`FIT001 transform was fitted with observations beyond cutoff`
- 最小正例：Scaler `fit_start=t1, fit_end=t60`；fold cutoff=t60。
- 最小反例：Scaler `fit_end=t100`；fold cutoff=t60。
- 证据：transform 名称、fit 时间范围、fold cutoff、违规输入列。
- 为什么重要：最终 CSV 可能看不出 scaler/插值器是在全数据上拟合的。
- 不能保证什么：没有可信 trace 时不能从数值反推执行历史；自报 trace 可能不完整。
- 计划 fixture：`tests/fixtures/fit001_full_data_scaler.json`。

## FUTURE001 — FUTURE_INFORMATION_USED

- 类别：未来目标/协变量
- 默认严重度：error
- 触发：
  - 输入窗口包含 `target` 的正 lag；
  - `past_observed` 变量在 prediction_time 后的观测值进入输入；
  - centered/forward window 的右端越过 cutoff。
- 错误信息：`FUTURE001 model input contains future target or future observed covariate values`
- 最小正例：在 t 预测，只使用 `target[t-1]` 与过去温度。
- 最小反例：特征 `target_lead_1 = target[t+1]`。
- 证据：变量、来源时间、消费时间、允许 lag、违规范围。
- 为什么重要：这是最直接且常造成异常高分的前视偏差。
- 不能保证什么：不能仅凭高相关性断言泄漏；需要 lineage/lag 声明或显式列。
- 计划 fixture：`tests/fixtures/future001_target_lead.csv`。

## DAG001 — TEMPORAL_EDGE_INVALID

- 类别：因果图时间语义
- 默认严重度：error
- 触发：
  - 边的原因节点时间晚于结果节点；
  - lag 符号与规范约定冲突；
  - 同时性边被编码成滞后边或反之；
  - 边使用超出变量 `allowed_lags` 的 lag。
- 错误信息：`DAG001 edge violates declared temporal ordering or lag semantics`
- 最小正例：`x[t-1] -> y[t]`，lag=1 在允许范围。
- 最小反例：`x[t+1] -> y[t]`。
- 证据：边、源/目标时间索引、声明 lag、允许 lag。
- 为什么重要：时间顺序是动态因果图最基本的必要约束。
- 不能保证什么：合法时间方向不证明边为真实因果；同时性方向通常还需额外假设。
- 计划 fixture：`tests/fixtures/dag001_future_parent.yaml`。

## DAG002 — POST_TREATMENT_ADJUSTMENT

- 类别：调整集
- 默认严重度：error
- 触发：`adjustment_set` 包含 treatment 的后代，或其可见时间晚于 treatment/outcome 定义允许的调整时点。
- 错误信息：`DAG002 adjustment_set contains a post-treatment or post-outcome variable`
- 最小正例：`C -> T -> Y`，调整集 `[C]`。
- 最小反例：`T -> M -> Y`，调整集 `[M]`。
- 证据：变量、从 treatment 到变量的有向路径、变量可见时间。
- 为什么重要：控制中介/处理后变量会改变 estimand，甚至引入偏差。
- 不能保证什么：排除后代并不意味着剩余集合满足 backdoor；时变处理可能需要更复杂的纵向方法。
- 计划 fixture：`tests/fixtures/dag002_post_treatment.yaml`。

## DAG003 — COLLIDER_ADJUSTMENT

- 类别：调整集
- 默认严重度：error（明确未遮蔽 collider）；warning（结构含糊）
- 触发：调整集包含在 treatment-outcome 相关路径上可明确识别的 collider 或其后代，从而打开原本封闭路径。
- 错误信息：`DAG003 adjustment_set controls a declared collider or its descendant`
- 最小正例：`T -> Y <- U`，调整集为空。
- 最小反例：`T -> C <- U -> Y`，调整集 `[C]`。
- 证据：碰撞结构、被打开的路径、调整变量。
- 为什么重要：控制碰撞点会制造非因果关联。
- 不能保证什么：只对用户给出的 DAG 成立；隐藏变量或错图会改变判断。
- 计划 fixture：`tests/fixtures/dag003_collider.yaml`。

## CLAIM001 — CAUSAL_CLAIM_PROVENANCE_INVALID

- 类别：结论边界
- 默认严重度：error
- 触发：边 provenance 为 `granger`、`pcmci`、`attention` 或 `llm`，但 claim level 被声明为 `causal_fact` 且没有额外识别依据字段。
- 错误信息：`CLAIM001 association/discovery output is labeled as established causality`
- 最小正例：PCMCI 边标为 `candidate_causal_edge`，并记录假设。
- 最小反例：attention 权重边标为 `true_cause`。
- 证据：边、provenance、claim level、缺失的 identification evidence。
- 为什么重要：预测关系、图发现输出和真实干预因果是不同层级的主张。
- 不能保证什么：有额外证据字段也不代表证据充分；工具只检查声明层级是否自洽。
- 计划 fixture：`tests/fixtures/claim001_attention_fact.yaml`。

## TSFM001 — COVARIATE_ROLE_INVALID

- 类别：TSFM 输入
- 默认严重度：error
- 触发：
  - `past_observed` 被送入 future-known 通道；
  - known-future 变量在具体 prediction_time 实际不可见；
  - target 被错误重分类为 future covariate。
- 错误信息：`TSFM001 covariate role or availability is incompatible with the model input channel`
- 最小正例：日历特征作为 known-future；实测温度只在 context 中。
- 最小反例：未来 24 小时“实测温度”直接作为 known-future。
- 证据：变量、规范角色、适配器通道、可见时点。
- 为什么重要：TSFM API 接受 future covariates 不代表这些值在预测时存在。
- 不能保证什么：变量被称为“forecast”不证明它来自真实当时可用的预报版本。
- 计划 fixture：`tests/fixtures/tsfm001_observed_as_future.json`。

## TSFM002 — MODEL_IO_CONTRACT_INVALID

- 类别：TSFM 输入/适配器
- 默认严重度：error
- 触发：
  - target/context/horizon/future covariate 长度不一致；
  - 时间索引不连续或对不齐；
  - adapter trace 显示声明字段被静默丢弃/重命名而无映射。
- 错误信息：`TSFM002 actual adapter input violates the declared model I/O contract`
- 最小正例：context 48 点、horizon 24、所有 future covariate 恰有 24 点，字段消费完整。
- 最小反例：horizon 24，但 weather future covariate 只有 23 点，或 adapter 丢弃 `holiday`。
- 证据：期望/实际 shape、缺失时间戳、丢弃字段和映射。
- 为什么重要：适配器可能悄悄截断、广播或忽略协变量，使实验与描述不一致。
- 不能保证什么：shape 正确不代表模型真正利用协变量；需要模型内部实验才能判断利用程度。
- 计划 fixture：`tests/fixtures/tsfm002_adapter_drop.json`。

## TSFM003 — INFORMATION_SET_MISMATCH

- 类别：模型比较
- 默认严重度：error
- 触发：当 `require_equal_information_sets=true` 时，不同模型 trace 的变量集合、时间范围、available-at 状态、context 或 horizon 不同。
- 错误信息：`TSFM003 compared models did not receive equivalent information sets`
- 最小正例：模型 A/B 都收到 target 历史 48 点、holiday future 24 点、同一 cutoff。
- 最小反例：模型 A 额外收到真实未来天气，模型 B 没有。
- 证据：逐模型信息集差异（新增、缺失、时间范围、角色）。
- 为什么重要：模型优劣只有在信息集一致时才是公平比较。
- 不能保证什么：信息集一致不保证训练预算、超参数或随机性公平。
- 计划 fixture：`tests/fixtures/tsfm003_information_mismatch.json`。

---

## 主动压力测试目录

压力测试不是独立“因果真值裁判”，而是证明审计规则对故意错误有反应。

| ID | 注入 | 预期触发 |
|---|---|---|
| STRESS-FUTURE-TARGET | 加入 `target[t+1]` canary | FUTURE001 |
| STRESS-REVERSE-TIME | 反转时间轴 | TIME001，必要时 DAG001 |
| STRESS-PLACEBO | 在无处理效应的合成数据声明 placebo intervention | 报告实验异常但不自动声称因果；主要验证 claim 边界 |
| STRESS-SHIFT | 将一个变量向未来平移 | TIME002/FUTURE001/TSFM001 |
| STRESS-REGIME | 在测试段改变机制 | 记录失效窗口；不把漂移本身当泄漏 |

## Day 7 冻结准则

规则只有同时满足以下条件才进入 stable：

- 输入可明确定义，不依赖猜测；
- 正反例都小于约 20 行/节点，失败可人工推演；
- 错误信息和证据稳定；
- Windows CPU 上单测快速；
- 与现有工具的差异或互操作边界已写清；
- 明确“不能保证什么”；
- 用户能不用 AI 解释触发逻辑。
