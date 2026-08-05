# Rule Catalog

状态：候选目录；Day 7 冻结类别和稳定 `rule_id`。  
发布门：至少 8 条规则达到 stable；每条必须有最小正例、最小反例和确定性证据。

## Day 1 执行状态

- 已实现 stable 规则：**0 / 8**。
- 今天新增规则：**0**；因此故意破坏（mutation）测试数量为 **0**，不存在“工具已经报警”的证据。
- 本目录中的 13 条均为候选契约，不得在 README、报告或对外介绍中写成已经运行的检测能力。
- 首条规则实现时，必须在同一变更中新增一个最小通过例、一个故意错误反例，并运行预期 `rule_id` 的断言。

## Day 2 设计边界

- YAML 结构目前只是输入契约草案，不新增 stable 规则；Day 2 仍为 **0 / 8**。
- 解析层未来应把缺字段、类型错误和未知角色报告为可定位的输入错误；这不等同于因果有效性判断。
- 规则函数消费内部规范对象，不应直接依赖 YAML 库。这样未来若迁移到 Pydantic，只替换解析/校验层，不重写规则证据语义。

Day 3 未新增 stable 审计规则；schema 级失败（未知字段、负 lag、角色冲突）是输入拒绝，不计入 v0.1 的 8 条审计规则。

## Day 6 `SPLIT002` 实施状态

- 状态：experimental；不计入 Day7 前的 stable 数量。
- 当前检查：manifest/fold 字段、origin 顺序、rolling/expanding 窗口形状、future-only label window、train label containment、purge 和 embargo。
- 最小正例：`tests/fixtures/splits_clean.json`。
- 最小反例：`tests/fixtures/split002_overlap.json`，purge 不足时失败。
- 不能保证什么：不评估模型指标，不构建数据集，不证明所有隐藏 pipeline 步骤没有泄漏；没有 manifest 时只 abstain。

### Day 7 validation 扩展边界

- `SPLIT002` 后续应检查 `evaluation_mode`、validation/validation_label_window、train→validation→prediction 的顺序，以及两段 purge/embargo。
- `train_prediction` 是显式无 validation 声明；字段缺失本身不应被解释为 clean。
- 这些新增分支保持 experimental，直到拥有 clean、无 validation 声明、validation overlap 和 label overlap 的最小正反 fixture。

## Day 8 P0 Rule Contracts

### TIME002 — FEATURE_UNAVAILABLE_AT_PREDICTION

1. **目的**：检查变量声明的可见时间是否不晚于每个 forecast origin。
2. **检查问题**：`available_at > prediction_time`，或 `event_time + availability_lag > prediction_time` 时仍把变量声明为可用；不猜测外部发布日历。
3. **输入**：spec 的 `prediction_time`、`time.column`、变量 `available_at`/`availability_lag`/`tsfm_role`；data 的事件时间、可见时间、origin 和变量；可选 `availability_manifest`。
4. **v0.1 条件**：显式事件、可见时间和 origin 存在时可实现；只有变量名或相关性时不可实现。
5. **缺证据时**：新增 `availability_manifest`，不能把缺失证据解释为 clean；可返回 `insufficient_input`。
6. **Finding evidence**：变量、事件时间、计算/声明的 available_at、prediction_time、lag、受影响行/时间范围和证据来源。
7. **边界**：只能检查声明与显式时间字段一致性，不能证明外部发布声明真实。

### FUTURE001 — FUTURE_INFORMATION_USED

1. **目的**：阻止 target 或 past-observed covariate 的未来值进入模型输入。
2. **检查问题**：lead/lag 方向错误、future-target、centered/forward window 越过 origin/cutoff、未来实测协变量被直接使用。
3. **输入**：spec 的 target、prediction_time、cutoff、horizon、`tsfm_role`、`allowed_lags`；data 的时间和变量；`input_lineage`/`model_input_trace`。
4. **v0.1 条件**：显式列名、lag 或输入窗口 manifest 存在时可实现；只有最终宽表时不能可靠判断。
5. **缺证据时**：新增 lineage，至少包含变量、source_time、consumer_origin、lag、channel；缺失时 abstain/insufficient。
6. **Finding evidence**：变量、来源时间、消费 origin、允许/实际 lag、输入通道、cutoff、样本和时间范围。
7. **边界**：不能凭高相关性断言泄漏，也不能证明未记录代码步骤不存在泄漏。

### FIT001 — TRANSFORM_FIT_CROSSES_CUTOFF

1. **目的**：检查 learned transform 是否只用允许边界前的数据拟合。
2. **检查问题**：`fit_end > fold cutoff`、全数据拟合、双向插值读取 cutoff 后观测、trace 与 fold 不一致。
3. **输入**：spec 的 cutoff、fold `train_end`、time column；data 仅作时间/列名核对；必需 `transform_trace`。
4. **v0.1 条件**：只有显式 transform trace 存在时可可靠实现；无 trace 只能证据不足。
5. **缺证据时**：新增版本化 trace，记录 transform_id、类型、fit_start/end、fold_id、输入列和插值方向。
6. **Finding evidence**：transform_id、类型、输入列、fit 范围、cutoff/train_end、fold_id、违规方向和时间范围。
7. **边界**：不能证明 trace 没漏记操作，也不能判断变换方法本身是否科学。

### 证据层级总结

- TIME002 可先做 spec + data 一致性；外部发布语义需要 availability artifact。
- FUTURE001 通常需要实际 input lineage；最终 CSV 单独不足。
- FIT001 必须依赖 transform trace；三者都不能把缺证据转成通过。

## Day 9 TIME002 实施状态

- 状态：experimental；尚不计入 stable 规则数量。
- 已实现：逐行比较 `available_at` 与 prediction origin；或用 `event_time + availability_lag` 计算 available time。
- 已测试：`available_at == prediction_time` 通过；`available_at > prediction_time` 失败；lag 导致不可用失败。
- 当前输入边界：只使用 `AuditContext.spec` 和 `data`；不读取 input lineage、transform trace 或 adapter trace。
- 缺少可见时间列时当前 abstain，不将其解释为 clean；后续可增加 `insufficient_input` 发现类型。
- 不能保证：不判断现实世界真实发布过程，不检测未记录的上游处理或模型内部输入重构。

## TIME003 — TIME_CONTRACT_INCONSISTENT

- 类别：基础时间契约（Day 5 首个可运行规则）
- 状态：experimental；Day 7 冻结
- 触发：数据缺少 `time.column`/`prediction_time`；`prediction_time <= cutoff`；或数据时间范围无法覆盖 `prediction_time + horizon × frequency`。
- 错误信息：`TIME003 time contract ...`（具体 message 由 issue 证据补充）。
- 最小正例：`cutoff=00:00`，预测起点从 `01:00` 开始，`horizon=1`、`frequency=1h`，数据覆盖到最后预测起点后的1小时。
- 最小反例：任一预测起点早于/等于 cutoff，或末端时间早于声明 horizon 所需结束时间。
- 证据：缺失列、预测/观察时间范围、cutoff、required_end 和 issue 类型。
- 为什么重要：时间起点、训练边界和预测窗口不一致时，后续泄漏/切分规则的输入就不可信。
- 不能保证什么：不检查排序、发布滞后、未来协变量、预处理 fit trace 或真实部署可见性；未报警不等于无泄漏。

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

## TSFM003 — INFORMATION_SET_PARITY

- 类别：模型比较
- 默认严重度：error
- 状态：experimental；已注册，但 `default_enabled=false`，不进入 baseline audit。
- 输入：只读取 `artifacts["adapter_consumption_trace"]` 的 v1 envelope；每条待比较记录必须有同一非空 `comparison_id`、`model_id`、`consumer_origin`、`context_length`、`horizon` 与 `consumed_inputs`。
- 触发：同一 `comparison_id` 中不同 `model_id` 的实际 consumed target、past-observed context variables、known-future covariates、static variables、context length 或 horizon 不一致。
- 错误信息：`TSFM003 compared models consumed different information sets`，并用确定性 reason 指出差异分量。
- 最小正例：模型 A/B 在同一 comparison id 都消费同一 target 历史、past context、holiday future、static 变量，且 `context_length=48`、`horizon=24`。
- 最小反例：模型 B 额外消费 `holiday` future covariate；产生 `future_covariate_set_mismatch`。
- 证据：comparison id、reference/model id、记录 id、origin、比较分量，以及新增/缺失变量或两边长度值。
- 缺 trace 或 partial/无效 comparison records：返回 `INSUFFICIENT_INPUT`，不得理解为比较公平；明确的空 `not_applicable` envelope 返回 `NOT_APPLICABLE`。
- 为什么重要：模型优劣只有在真实消费的信息集一致时才可作公平的预测比较。
- 不检查：性能、attention、模型复杂度、训练预算、超参数、随机种子、变量现实可获得性或 trace 之外的时间逐点对齐。
- 不能保证什么：trace 自身完整真实；相同变量名和长度不证明模型内部等价利用变量，也不保证训练或评测的其他条件公平。
- fixture：`tests/fixtures/tsfm003_clean.json`、`tests/fixtures/tsfm003_information_mismatch.json`。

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

## Day 12 FUTURE001 实施状态

- 状态：experimental；已导出 `check_future001`，但未加入默认 `audit()` 规则序列。
- 输入：只读取 `AuditContext.artifacts["input_lineage"]`，要求 version `"1"` 和 records 列表。
- 检查：target 或 `past_observed` 变量的 `source_time > consumer_origin`；以及显式 `declared_lag` 不在变量 `allowed_lags` 中。
- 不检查：`cutoff` 越界、现实发布时间、known-future 自动错误、transform 跨 cutoff 或 split overlap。
- 缺少或不完整 lineage：返回 `INFO`、`reason=insufficient_input`，不表示 clean。
- Finding evidence 至少包含：`variable`、`origin`、`source_time`、`effective_lag`、`phase`、`channel`、`reason`、`lineage_record_index`。
- 已测试：历史 target、未来 target、未来 past-observed 协变量、origin 相等、合法 known-future、缺少 lineage 和缺少字段。
- 不能保证：自报 lineage 完整真实；不能发现未记录的模型输入重构或上游泄漏。

## Day 13 FIT001 实施状态

- 状态：experimental；已导出 `check_fit001`，未加入默认 `audit()` 规则序列。
- 输入：读取 `spec.cutoff` 和 `artifacts["transform_trace"]`；只有 trace 记录含 `fold_id` 时，读取匹配 `splits.folds[].train_window.end` 作为更严格的训练边界。
- ERROR：`fit_end_after_boundary` 与 `read_end_after_boundary`。
- INFO：缺少 trace、`coverage=partial`、trace 字段/时间错误或 fold boundary 不可用；分别使用 `insufficient_input` 或 `invalid_transform_trace`。
- `coverage=not_applicable` 且 records 为空时允许无发现，显式表示没有此规则需要审计的 learned/reference-based transform。
- 不检查：模型输入未来值、变量可见性、label window、Python pipeline 源码，或根据变换方法名称推断泄漏。
- 已测试：顶层 cutoff 相等/越界、fold 训练边界越界、reference read 越界、fit 时间反转、缺 trace、not applicable 和未匹配 fold。
- 不能保证：trace 自身完整真实；不能发现未记录的全数据拟合、插值读取或任意隐藏 pipeline 步骤。

## Day 16 最小 registry 状态

- `src/causaltslint/registry.py` 使用静态 `RuleDefinition` tuple；它不是插件系统，不支持动态发现、第三方加载或配置驱动注册。
- 每条注册信息包含 `rule_id`、`rule_function`、`maturity`、`required_artifacts`、`default_enabled`。
- 当前默认集保持为 TIME003、SPLIT002、TIME002，以兼容原有 `audit()` 行为。
- FUTURE001 与 FIT001 已注册但 `default_enabled=false`：二者分别依赖 `input_lineage`、`transform_trace`，尚不应在普通 baseline audit 中自动执行。
- 所有当前规则仍为 experimental；`default_enabled` 仅表示 baseline audit 是否执行，不能被解释为 stable 认证。

## Day 17 artifact envelope v1

- `input_lineage`、`transform_trace`、`splits` 均使用相同的 v1 envelope：`version`、`artifact_type`、`coverage`、`producer`、`records`。
- `artifact_type` 分别为 `input_lineage`、`transform_trace`、`split_manifest`；当前 parser 拒绝缺字段、未知字段、错误类型和未知 coverage。
- `records` 是 artifact-specific payload：lineage/transform trace 为记录列表；split manifest 为保留既有 `protocol`、`frequency`、`horizon`、`purge`、`embargo`、`folds` 的 mapping。
- `coverage=complete` 表示 producer 声称 records 覆盖该 artifact 应覆盖的证据；工具不验证此声明在现实中真实完整。
- `coverage=partial` 产生 `INSUFFICIENT_INPUT`；若已经有可证明的 ERROR，则仍以 `FAIL` 报告。
- `coverage=not_applicable` 只在 records 为空时产生 `NOT_APPLICABLE`；它不能替代缺失 artifact。
- artifact 缺失产生 `INSUFFICIENT_INPUT`，不会让 `AuditReport.is_clean` 成为真。
- 边界：此 envelope 是本地 JSON/mapping 契约，不实现 OpenLineage、MLflow、服务端血缘、图数据库或跨运行存储。

## Day 19 TSFM001 实施状态

- 状态：experimental；已注册，但 `default_enabled=false`，不进入 baseline audit。
- 输入：只读取 `artifacts["adapter_consumption_trace"]`；要求 v1 `adapter_consumption_trace` envelope。
- 检查：声明或实际消费的 input role 是否与 adapter channel 明显冲突；特别报告 `past_observed_in_known_future_channel` 和 `target_in_known_future_channel`。
- 证据：trace record、声明/消费集合、变量、role、channel、expected_channel、input index 与确定性 reason。
- 缺 trace、partial coverage、not-applicable 使用错误或无效 trace 字段返回 `INSUFFICIENT_INPUT`；明确 `not_applicable` 且空 records 返回 `NOT_APPLICABLE`。
- 最小正例：`tests/fixtures/tsfm001_clean.json`。
- 最小反例：`tests/fixtures/tsfm001_past_as_future.json`。
- 不检查：模型性能、注意力、真实模型调用、变量来源时间或 known-future 变量在现实中是否可获得；后两类分别由 FUTURE001/TIME002 等证据契约负责。
- 不能保证：fake adapter trace 的 producer 声明真实，也不能证明模型在统计意义上真正利用了某个已消费变量。

## Day 20 TSFM002 实施状态

- 状态：experimental；已注册，但 `default_enabled=false`，不进入 baseline audit。
- 输入：只读取 `artifacts["adapter_consumption_trace"]`；要求 v1 `adapter_consumption_trace` envelope。
- 检查：声明变量未出现在实际 consumed inputs；dropped input 未声明、同时被消费，或与声明的 role/channel 不一致；target/past-observed context 长度不匹配；static 长度不是 1；known-future 长度小于 horizon。
- 证据：trace record、变量、声明/消费集合、drop 是否被记录、role、channel、实际/期望长度和确定性 reason。
- 缺 trace、partial coverage、not-applicable 使用错误或无效 trace 字段返回 `INSUFFICIENT_INPUT`；明确 `not_applicable` 且空 records 返回 `NOT_APPLICABLE`。
- 最小正例：`tests/fixtures/tsfm002_clean.json`。
- 最小反例：`tests/fixtures/tsfm002_dropped_input.json`、`tests/fixtures/tsfm002_length_mismatch.json`。
- 不检查：模型性能、attention、变量真实来源、现实可获得性、role/channel 冲突或模型是否真正利用已消费变量。
- 不能保证：相同变量名的复杂多通道输入被真实模型等价处理；trace 自身完整真实；时间索引逐点对齐或跨模型信息集公平性。

## Day 22 v0.1 发布范围冻结

### 冻结的实现规则（8 条）

`TIME002`、`TIME003`、`SPLIT002`、`FUTURE001`、`FIT001`、`TSFM001`、`TSFM002`、`TSFM003` 是 v0.1 唯一允许进入最终示例、CLI、CI 和发布文档的规则集合。Day23–30 不新增 rule id、不扩大任何既有检查逻辑。

当前 8 条均保持 **experimental**。它们拥有最小正反例与确定性 evidence，但尚未完成干净环境、端到端示例、CI 和外部小流程的发布前验证；不得提前表述为 stable、全面无泄漏认证或真实模型验证。

### 已核对的职责边界

- `TIME003` 检查顶层时间契约与数据覆盖；`SPLIT002` 检查 fold、label window、purge/embargo 的评测协议。前者不推断 fold，后者不替代数据时间覆盖检查。
- `TIME002` 检查变量声明/显式可见时间是否晚于 origin；`FUTURE001` 检查实际 lineage 是否把 future target 或 past-observed source time 输入模型。两者证据不同，均不能代替对方。
- `FIT001` 检查 learned/reference transform 的拟合或读取边界；不检查模型 input source time，后者由 `FUTURE001` 负责。
- `TSFM001` 检查单次 adapter 消费的 role/channel 明显冲突；`TSFM002` 检查同一次调用的声明、消费、dropped input 与长度契约；`TSFM003` 仅比较同一 `comparison_id` 下不同模型的实际消费信息集。三者分别对应语义放置、单模型 I/O 和跨模型公平性。

### v0.1 保留与明确不做

- 保留：spec-first API、`RuleResult` 状态、静态 registry、artifact envelope、input lineage、transform trace、split manifest、adapter consumption trace，以及 JSON/Markdown report 基础结构。
- 明确不做：通用数据质量平台、benchmark/leaderboard、自动因果发现或真实因果结论、自动修复、真实 TSFM 训练、真实模型作为核心 CI 依赖、动态插件系统、外部血缘服务和新的 DAG/claim 规则。
- 可选真实 Chronos smoke test 仍仅是后续兼容性证据；若执行，必须与 fake adapter 的接口/规则测试明确分开，且不得阻塞核心 CI。

### Day23–30 停止规则

- 只做：固定规则的 mutation/回归与端到端测试、clean/leaky 示例、薄 CLI、报告与退出码、Windows 打包/干净安装、代码审计、CI、许可证/发布元数据、限制说明和受控发布演练。
- 删除或降级：未实现的 `TIME001`、`SPLIT001`、`DAG001–003`、`CLAIM001`、通用 stress framework、HTML/Streamlit、额外 adapter、性能 benchmark 与 leaderboard。
- 若发布前发现规则语义缺陷，只允许补证据、测试、文档或将规则降级/移出最终 profile；不以新增规则或大重构修补范围。
# Day 26 public-interface consistency addendum

## Default CLI contract

The static default registry runs only `TIME003`, `SPLIT002`, and `TIME002`, in that order. `FUTURE001`, `FIT001`, `TSFM001`, `TSFM002`, and `TSFM003` are registered experimental rules and run only when selected explicitly through the Python API or repeatable CLI `--rule RULE_ID` options. An explicit rule list replaces the default set.

## Result-status contract

- `PASS`: no violation was found in the supplied evidence; it is not a proof that omitted evidence or real-world processes are valid.
- `FAIL`: supplied evidence violates the declared rule contract.
- `INSUFFICIENT_INPUT`: required evidence is absent, invalid, or partial; it is never a clean result and makes the CLI exit non-zero.
- `NOT_APPLICABLE`: explicit evidence establishes that the rule does not apply; it is not a substitute for missing evidence.

The Day26 runnable examples cover only the default rules. They do not make claims about actual causal truth, model performance, real-world publication processes, or TSFM fairness.
