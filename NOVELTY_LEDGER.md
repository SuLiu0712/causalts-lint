# Novelty Ledger

核查日期：2026-07-26  
方法：轻量 landscape review；优先论文、官方文档和官方仓库。  
结论：**原始“大一统审计层”定位存在高重复建设风险；所有者已选择独立项目并收窄范围，后续以持续重叠审计作为护栏。**

当前状态：`SCOPE_CONFIRMED_WITH_OVERLAP_GUARDRAILS`

Day 1 实施状态：仅建立包骨架与 smoke test，**尚无实现规则、adapter、CLI、端到端示例或可声称的功能性差异**。因此当前项目不把任何运行结果包装成对 tsauditor、Timefence 或其他工具的替代/优越主张。

## 1. 预测评测工具

### GIFT-Eval

- 来源：
  - 论文：https://arxiv.org/abs/2410.10393
  - 官方仓库：https://github.com/SalesforceAIResearch/gift-eval
- 解决什么：大规模、跨领域、跨频率的通用时序预测评测；包含多种预测长度和基线；提供面向预训练/评测的数据划分。
- 在已核查范围内不以什么为主：逐项目审计变量的真实发布时点、用户 DAG、调整集、运行时预处理 trace 或适配器实际消费字段。
- CausalTS-Lint 的差异：在模型评测之前验证研究信息契约；可以把 GIFT-Eval 任务元数据作为输入，但不重做 leaderboard。
- 重复风险：低到中。若本项目开始实现完整 benchmark runner 或指标库，风险立即升高。
- 决策：互补；不自研评测框架。

### fev / fev-bench

- 来源：
  - 官方仓库：https://github.com/autogluon/fev
  - 论文：https://arxiv.org/abs/2509.26468
- 解决什么：轻量、可扩展、可复现的预测任务与滚动窗口评测；明确区分 `past_data` 与预测时已知的 `future_data`；支持协变量与模型适配。
- 在已核查范围内不以什么为主：验证某列被声明为 known-future 是否在现实中真的可知；用户调整集或动态 DAG 的合法性；适配器消费 trace 与跨模型信息集证明。
- CausalTS-Lint 的差异：审计 fev 任务声明与外部可见时间/因果声明是否一致；输出的是发现而非预测分数。
- 重复风险：中。`future_data` 语义与本项目 TSFM 角色高度邻近。
- 决策：优先设计可把 fev task manifest 映射到本项目规范的后续接口；不复制其窗口与指标实现。

### Darts

- 来源：
  - 官方仓库：https://github.com/unit8co/darts
  - 协变量文档：https://unit8co.github.io/darts/userguide/covariates.html
  - 预测模型/回测文档：https://unit8co.github.io/darts/userguide/forecasting_overview.html
- 解决什么：广泛的预测模型、past/future covariates、historical forecasts 和 backtesting。
- 在已核查范围内不以什么为主：领域层面的发布滞后证明、用户因果调整集检查、跨不同框架的统一信息集证据。
- CausalTS-Lint 的差异：检查用户把变量送入 Darts/TSFM 前后的信息语义，不重新实现模型和回测。
- 重复风险：中。长度、协变量切片和 historical forecasts 与本项目若干拟议规则相邻。
- 决策：v0.1 不做 Darts adapter；后续只做边界 trace。

## 2. 时序因果发现与生成工具

### Tigramite / PCMCI / PCMCI+

- 来源：
  - 官方仓库：https://github.com/jakobrunge/tigramite
  - PCMCI 论文：https://doi.org/10.1126/sciadv.aau4996
  - PCMCI+ 论文：https://proceedings.mlr.press/v124/runge20a.html
  - 技术综述：https://www.nature.com/articles/s43017-023-00431-y
- 解决什么：针对时序的条件独立检验、因果发现、滞后/同时关系和部分因果效应分析；文档明确列出方法假设与输出。
- 在已核查范围内不以什么为主：研究管线的 cutoff、预处理 fit 范围、TSFM covariate role、跨模型信息集公平性。
- CausalTS-Lint 的差异：只把 Tigramite 输出当“带 provenance 的候选边”，检查用户是否越界标成真实因果，以及边与时间声明是否一致。
- 重复风险：低；若实现 PCMCI 或自动发现则变成高。
- 决策：不依赖 Tigramite 核心包；用 fixture 表达其输出 provenance。

### TimeGraph

- 来源：
  - 论文：https://arxiv.org/abs/2506.01361
  - 官方仓库：https://github.com/hferdous/TimeGraph
- 解决什么：为时序因果发现生成带真值图的合成 benchmark，覆盖非线性、非平稳、缺失、非规则采样、混杂等现实属性。
- 在已核查范围内不以什么为主：真实研究管线的声明式审计、TSFM 适配器或 CI linter。
- CausalTS-Lint 的差异：可借鉴其 DGP 作为外部压力 fixture，但本项目输出规则发现而非图恢复指标。
- 重复风险：低。
- 决策：引用其 benchmark 设计，不复制数据生成框架。

### DoTime / CausalTimePrior

- 来源：
  - 论文：https://arxiv.org/abs/2603.11090
  - PyPI：https://pypi.org/project/dotime/
  - 早期官方代码来源：https://github.com/thummd/CausalTimePrior
- 解决什么：生成带干预与反事实真值的时序 SCM；支持多类干预和 regime-switching，用于 causal foundation model 的训练/评测。
- 在已核查范围内不以什么为主：对用户现实 CSV、切分、预处理和模型输入的 lint。
- CausalTS-Lint 的差异：placebo intervention 和 regime-shift 可以消费其思想/数据，但不自研 SCM 生成器。
- 重复风险：低到中。主动压力测试若扩展成完整生成框架会重复。
- 决策：v0.1 使用手写最小合成 fixture；不把 DoTime 设为 Windows 核心依赖。

## 3. Point-in-time 数据工具

### Feast

- 来源：
  - 官方文档：https://docs.feast.dev/getting-started/concepts/point-in-time-joins
  - 官方仓库：https://github.com/feast-dev/feast
- 解决什么：特征存储、历史特征检索和 point-in-time correct join；按实体时间向后检索特征并受 TTL 等约束。
- 在已核查范围内不以什么为主：因果 DAG/调整集、TSFM 模型输入角色、标签窗口重叠和论文结论边界。
- CausalTS-Lint 的差异：读取 point-in-time 产物或 manifest 后做研究契约一致性检查；不建特征库、不执行在线/离线物化。
- 重复风险：中。`available_at`/发布滞后检查与 point-in-time 正确性相邻。
- 决策：规范应允许记录 Feast/外部 PIT 工具 provenance，避免自建 join engine。

## 4. TSFM 预训练污染检测

### TSFMAudit

- 来源：
  - 论文：https://arxiv.org/abs/2605.26161
  - 官方仓库：https://github.com/kkevin117/TSFMAudit
- 解决什么：通过 probe-time adaptation dynamics 评估候选 TSFM 与数据集之间的预训练污染风险；论文在 6 个 TSFM 和大量数据集上评估。
- 在已核查范围内不以什么为主：单次研究运行中的未来协变量误用、cutoff 后拟合、DAG/调整集或适配器丢字段。
- CausalTS-Lint 的差异：明确不检测预训练污染，只检查 inference/evaluation pipeline 的信息契约；报告中提示二者是不同风险。
- 重复风险：低，但命名中的 “TSFM audit” 容易让用户误解。
- 决策：README 必须明确排除预训练污染，并链接 TSFMAudit。

## 5. 高度相似的通用/时序泄漏审计工具

### tsauditor

- 准确官方链接：
  - 仓库：https://github.com/imann128/tsauditor
- 官方仓库已声明的能力：
  - 不规则/重复时间戳、缺失、异常与非平稳性；
  - target equivalence、正 lag 相关、rolling lookahead；
  - `available_at` point-in-time 泄漏；
  - JSON/PDF 报告、修复建议；
  - TimesFM adapter；
  - Windows/Linux/macOS CI。
- 在已核查范围内不以什么为主：用户 DAG 的时间边合法性、调整集后代/碰撞点检查、模型比较的信息集等价性、适配器“声明与实际消费”的 trace 对账。
- CausalTS-Lint 的差异：必须锁定在上述因果/模型契约接缝；普通 profiler、异常、相关性泄漏和自动修复不做。
- 重复风险：**高**。
- 决策：独立实现收窄后的 v0.1；若不能用端到端 fixture 证明至少三个稳定规则超出其边界，则降级相关功能。v0.1 后再评估适配器或 Pull Request。

### Timefence

- 准确官方链接：
  - 官方仓库：https://github.com/gauthierpiarrette/timefence
  - 官方文档：https://timefence.dev
- 官方仓库已声明的能力：
  - Python 或 YAML 声明 sources/features/labels；
  - point-in-time join、embargo、staleness；
  - time-based train/validation/test split；
  - audit/build、JSON/HTML/Rich 报告；
  - `--strict` 非零 CI 退出码。
- 在已核查范围内不以什么为主：因果图、调整集、TSFM covariate role 和跨模型信息集。
- CausalTS-Lint 的差异：不构建训练集，只审计研究设计与模型输入语义。
- 重复风险：**高**，尤其是 YAML、可见时间、CLI、CI。
- 决策：不实现 PIT join/build；把 Timefence manifest 视为未来可接入证据。

### tsauditor / Timefence 功能重叠矩阵

符号：`是`=官方材料明确覆盖；`部分`=能力相邻但目标或证据不同；`否/未见`=本次核查的官方材料中未见其作为核心能力，不代表绝对不存在。

| 能力 | CausalTS-Lint v0.1 | tsauditor | Timefence | v0.1 边界决定 |
|---|---|---|---|---|
| 排序、重复/不规则时间戳 | 最小支持 | 是 | 部分 | 只保留支撑契约的基础规则，不宣称 novelty |
| `available_at` / 发布滞后 | 是，和 prediction time 对账 | 是 | 是，服务 PIT join/embargo/staleness | 不建 PIT 引擎；重点转向同一规范内的跨契约对账 |
| future-target / future-covariate 泄漏 | 是，依赖显式角色和时间证据 | 是，含 target equivalence/正 lag/rolling lookahead | 部分，PIT 构建可预防若干泄漏 | 只做确定性声明检查，不复制广谱统计启发式 |
| 时间切分 | 是，含 split manifest | 未见为核心能力 | 是 | 只实现研究审计所需的最小切分验证 |
| 标签窗口重叠 / purge 证据 | 是 | 未见明确核心规则 | 部分，支持 embargo | 保留为可复现的 split-contract 规则 |
| point-in-time 数据集构建 | 否 | 否 | 是 | 明确不做；未来消费 Timefence manifest |
| 通用异常/缺失/平稳性审计 | 否 | 是 | 未见为核心能力 | 明确不做 |
| 动态 DAG 时间方向与 adjustment set | 是 | 未见 | 未见 | 核心差异；只查用户声明一致性，不推断真实因果 |
| TSFM covariate role | 是 | 部分，含 TimesFM adapter | 未见 | 检查角色、可见时间和信息集，不重做模型预测 |
| adapter 实际消费/丢弃 trace | 是 | 未见明确 trace 对账 | 未见 | 核心差异；核心 CI 用 fake adapter 证明规则 |
| 跨模型 information-set parity | 是 | 未见 | 未见 | 核心差异 |
| JSON/人类可读报告与 CI 退出码 | 是 | 是 | 是 | 必需工程能力，不作为 novelty |
| 自动修复/数据重建 | 否 | 是 | 是，build 模式 | 明确不做 |

矩阵维护规则：

1. 每新增或提升为 stable 的规则，都必须先在本矩阵和对应项目的最新官方文档中复核。
2. 如果 tsauditor/Timefence 已提供同输入、同证据、同失败语义的稳定规则，优先删除本项目重复规则或改为互操作。
3. 如果三个核心差异无法形成端到端正反 fixture，则在 Day 7 或 Day 22 再次触发范围暂停。
4. v0.1 后再评估对 tsauditor/Timefence 提供 adapter、manifest bridge 或 Pull Request；这不改变独立 v0.1 的展示目标。

### Leakage Buster

- 来源：https://github.com/li147852xu/leakage-buster
- 解决什么：时间/target/CV/统计泄漏、修复计划、多格式报告、类型模型和标准退出码。
- 在已核查范围内不以什么为主：动态 DAG 与调整集、TSFM 适配器和跨模型信息集证明。
- CausalTS-Lint 的差异：只做声明式因果时序实验契约，不做广谱相关性/统计启发式和自动修复。
- 重复风险：高（输出与 CLI 形态），核心因果语义风险中等。
- 决策：避免复制其报告/自动修复卖点。

### leaklint / LeakLens / FeatureLeakageLens

- 来源：
  - leaklint：https://pypi.org/project/leaklint/
  - LeakLens：https://pypi.org/project/leaklens/
  - FeatureLeakageLens：https://github.com/SidharthKriplani/featureleakagelens
- 解决什么：以 linter/CI 形态检查 target、train/test、时间和 pipeline 泄漏；提供 JSON/SARIF/HTML 等结构化报告。
- 在已核查范围内不以什么为主：完整的动态因果图语义和 TSFM 信息集 trace。
- CausalTS-Lint 的差异：不能再把“像 linter、可 CI、JSON 报告”本身当 novelty；贡献必须来自规则语义和证据契约。
- 重复风险：**高**。
- 决策：报告层只做必要的 JSON/Markdown，不在 v0.1 竞争 HTML/SARIF。

## 6. 因果图与因果发现前审计

### Causal-Audit

- 来源：
  - 论文：https://arxiv.org/abs/2604.02488
  - 官方仓库：https://github.com/marcoruizrueda/causal-audit
- 解决什么：在时序因果发现前，对平稳性、非规则性、持续性、非线性和混杂代理做诊断，聚合校准风险并建议方法或 abstain。
- 在已核查范围内不以什么为主：用户提供 adjustment_set 的确定性图一致性、prediction cutoff、TSFM covariate role 和 adapter trace。
- CausalTS-Lint 的差异：不估计“方法失败概率”，不推荐 PCMCI/Granger；只对用户已声明的实验契约做可证明的静态/运行记录检查。
- 重复风险：**中高**。两者都可被描述为“研究有效性检查层”。
- 决策：产品叙事中避免“因果发现前风险评分”；使用“contract consistency”而非“assumption auditor”。

### DoWhy / DAGitty

- 来源：
  - DoWhy：https://github.com/py-why/dowhy
  - DoWhy backdoor 文档：https://www.pywhy.org/dowhy/v0.13/user_guide/causal_tasks/estimating_causal_effects/identifying_causal_effect/backdoor.html
  - DoWhy graph refutation：https://www.pywhy.org/dowhy/main/user_guide/refuting_causal_estimates/refuting_effect_estimates/graph_refutation.html
  - DAGitty 手册：https://www.dagitty.net/manual-3.x.pdf
- 解决什么：因果效应识别、调整集、图反驳/可证伪性、DAG 分析。
- 在已核查范围内不以什么为主：时序预测 cutoff、TSFM 信息角色、跨模型输入公平性。
- CausalTS-Lint 的差异：对动态、带 lag 的声明做轻量检查；成熟的通用 adjustment-set 算法应复用或对照，不重新发明。
- 重复风险：中。后代、碰撞点、backdoor 检查若无时序扩展，几乎是重复实现。
- 决策：Day 10 前确定是轻量 NetworkX 子集检查，还是调用成熟库；任何自研算法必须用 DAGitty/DoWhy 小图交叉验证。

## 7. 本项目拟补的缺口

只有在以下三个能力被端到端 fixture 证明后，才把它们写成项目差异：

1. **Temporal causal contract**：同一规范同时表达变量可见时间、lagged DAG、treatment/outcome/adjustment_set，并对时间方向和调整变量可观察性做确定性对账。
2. **Adapter consumption contract**：模型适配器输出它实际消费/丢弃/重分类的字段和时间范围，审计器与原规范逐项比较。
3. **Information-set parity**：不同模型的比较声明只有在实际输入变量、可见时间、上下文与 horizon 一致时通过。

以下不是 novelty：

- 有 YAML；
- 有 CLI/JSON/Markdown；
- 能在 CI 非零退出；
- 检查时间排序、重复时间戳或简单相关性；
- 支持 available_at；
- 提供一个 TSFM adapter；
- 生成修复建议。

## 8. 重复建设判定与执行决定

当前判定：**基础时间泄漏、YAML、报告和 CI 形态高度重叠；因果时间契约、adapter consumption trace 与跨模型信息集对账仍有可验证的差异空间。**

所有者决定：

1. 建立独立 CausalTS-Lint v0.1，以完成 30 天内可安装、可测试、可汇报的公开项目。
2. v0.1 只做变量可见时间、未来信息泄漏、时间切分和因果契约一致性；不扩张为完整因果发现、PIT 构建或 TSFM 评测平台。
3. 接受重复建设风险，但用上述矩阵、stable-rule 逐条复核和 Day 7/Day 22 范围门持续控制。
4. v0.1 后再考虑与 tsauditor/Timefence 的适配器或 Pull Request。

继续条件：三个核心差异都必须在发布前至少有一个端到端、无需 LLM 判断的正反例；否则 README 不得把对应能力写成项目差异。

## Day 2 复盘记录

- 当前 YAML/available-at/CLI 形态与 Timefence、tsauditor 明显重叠，不能作为 novelty；相关字段只服务于跨变量、因果契约和 TSFM 信息集的对账。
- 采用轻量嵌套规范不会改变重复建设风险。Day 7 前必须用 fixture 证明 `temporal causal contract`、adapter consumption trace 或 information-set parity 至少一个接缝的独特失败证据。
- 若最终只能复现通用 PIT/时间泄漏检查，应删除重复规则或改为与 tsauditor/Timefence 的 manifest 互操作。

- Day 3 的 YAML parser 和未知字段拒绝属于工程基础，不是 novelty；差异仍必须来自后续因果契约、adapter consumption trace 或 information-set parity 的可复现证据。
