# CausalTS-Lint 30 天路线图（范围确认版）

周期：2026-07-26 至 2026-08-24；2026-07-26 固定计为 Day 1。  
正常投入：3–4 小时/天；最低线：2 小时/天。  
总原则：先完成需要所有者承担判断责任的理论与契约，再让 Codex 加速样板工程；每天只设一个主要目标。

仓库边界：`causal-tsfm-summer` 保存学习材料；所有可发布代码在独立本地 `causalts-lint` 仓库完成。迁移内容必须先整理、测试和做隐私检查。

## 里程碑

- Day 1：锁定差异化范围，初始化正式本地仓库并跑通最小测试。
- Day 7：冻结核心公开 API 与规则类别。
- Day 14：因果规则最小闭环完成。
- Day 21：时间/TSFM 规则和压力测试闭环完成。
- Day 22：只冻结最终实验、示例和发布范围；项目此前已经持续实现。
- Day 30：经所有者明确确认后发布 GitHub Release v0.1。

## 第 1 周：从方向门到可测试契约

### Day 1（7/26）— 锁定范围并建立最小工程闭环

- 唯一主要目标：确认差异化范围后，在新的本地 `causalts-lint` 仓库跑通“安装/导入/最小测试”。
- 我要亲自掌握的理论：研究契约与预测评测/PIT/因果发现的边界；本地仓库、`src` layout、`pyproject.toml` 和 smoke test 分别解决什么。
- Codex 可以协助：更新规划与重叠矩阵；经本轮文档确认后初始化本地仓库、生成最小骨架和测试并逐段解释；不得实现批量规则。
- 预计时间：3 h 50 min（范围/landscape 80m，环境与许可证 45m，仓库骨架 75m，测试/日志 30m）。
- 文件级产物：规划四文档；正式仓库中的 `pyproject.toml`、`src/causaltslint/__init__.py`、`tests/test_smoke.py`、`docs/research_log/day-01.md`。
- 验收命令：在 `causalts-lint` 中运行 `python -m pytest tests/test_smoke.py -q`。
- 通过/失败标准：通过=范围有 3 条可验证差异、本地仓库无 remote、editable install/import/smoke 通过且不依赖 GPU；失败=仍以“从未有人做过”为 novelty、混入学习 Notebook，或开始堆规则。
- 2 小时最低线：完成范围/环境/许可证记录，初始化本地 Git 仓库，跑通一个 import smoke test。
- 时间不足时删除：删 coverage、pre-commit、额外 CLI 和任何审计规则；不删仓库隔离、最小安装与 smoke test。

### Day 2（7/27）— 冻结最小依赖与开发工具链

- 唯一主要目标：在 Day 1 骨架上锁定能支撑 v0.1 的最小直接依赖和可复现开发命令。
- 我要亲自掌握的理论：运行依赖/可选依赖/开发依赖、版本约束、传递依赖、许可证与 lock/constraints 的边界。
- Codex 可以协助：逐项证明 pandas/PyYAML/Pydantic/NetworkX 是否必要，核对准确版本和许可证，配置 pytest/Ruff/mypy/build；不得引入插件框架。
- 预计时间：3 h 20 min（依赖审计 70m，工具配置 70m，干净安装试跑 40m，日志 20m）。
- 文件级产物：更新 `pyproject.toml`、`docs/dependency_policy.md`、`docs/license_audit.md`、`docs/research_log/day-02.md`。
- 验收命令：`python -m pytest -q`，随后运行 `python -m build`。
- 通过/失败标准：通过=每个直接依赖都有用途、许可证和删除理由，核心安装不包含 Chronos/GPU；失败=依赖从当前 Notebook 环境偶然继承或许可证不明。
- 2 小时最低线：冻结 core/dev/optional 三组，跑通测试和 wheel 构建。
- 时间不足时删除：删 lock 工具和多版本矩阵，只保留明确版本区间、许可证表和本地构建。

### Day 3（7/28）— 冻结 `causal_ts.yaml` 最小语义

- 唯一主要目标：让 clean/leaky 两个小例子都能用同一份 schema 表达。
- 我要亲自掌握的理论：target、prediction_time、cutoff、horizon、事件时间、可见时间、lag 的差别。
- Codex 可以协助：给出 schema 候选、解析器骨架和无效配置测试；解释每个字段的不变量。
- 预计时间：3 h 40 min（时间边界 70m，schema 70m，解析/测试 60m，日志 20m）。
- 文件级产物：`docs/spec_schema.md`、`examples/clean/causal_ts.yaml`、`tests/test_spec.py`、`docs/research_log/day-03.md`。
- 验收命令：`python -m pytest tests/test_spec.py -q`
- 通过/失败标准：通过=必需字段、角色互斥、时间/lag 单位都有正反例；失败=解析器悄悄接受未知或冲突字段。
- 2 小时最低线：完成字段词典、一个合法 YAML、两个无效 YAML 测试。
- 时间不足时删除：删 DAG 多格式和高级默认值，不删严格校验。

### Day 4（7/29）— 冻结 Finding/Report 数据结构

- 唯一主要目标：定义每条报警必须携带的可审计证据。
- 我要亲自掌握的理论：类型、dataclass/验证模型、序列化、稳定错误码和退出码。
- Codex 可以协助：实现最小 `Finding`/`AuditReport`、JSON/Markdown golden tests，并解释序列化。
- 预计时间：3 h 20 min（类型 50m，设计 45m，实现 75m，测试/日志 30m）。
- 文件级产物：`src/causaltslint/report.py`、`tests/test_report.py`、`docs/report_contract.md`、`docs/research_log/day-04.md`。
- 验收命令：`python -m pytest tests/test_report.py -q`
- 通过/失败标准：通过=同一输入输出字节稳定，finding 有规则 ID、证据、时间范围和修复建议；失败=仅输出自然语言。
- 2 小时最低线：完成数据结构和 JSON golden test。
- 时间不足时删除：删 Markdown 美化，不删稳定 JSON。

### Day 5（7/30）— 证明 trace manifest 的必要性

- 唯一主要目标：用一个全数据 scaler 反例证明最终 CSV 无法独立揭示所有泄漏。
- 我要亲自掌握的理论：fit/transform 分离、训练截止点、双向插值和数据 lineage。
- Codex 可以协助：构造 20 行 toy pipeline、定义最小 transform/adapter trace；不得设计通用 tracing 框架。
- 预计时间：3 h 30 min（原理 60m，反例 70m，trace schema 60m，日志 20m）。
- 文件级产物：`examples/leaky/full_data_scaler.py`、`docs/trace_contract.md`、`tests/fixtures/fit001_full_data_scaler.json`、`docs/research_log/day-05.md`。
- 验收命令：`python examples/leaky/full_data_scaler.py`
- 通过/失败标准：通过=能展示相同最终 shape 下 clean/leaky 的区别只能由 fit 时间记录证明；失败=用高分或相关性猜泄漏。
- 2 小时最低线：完成一个 scaler 反例和 trace 字段表。
- 时间不足时删除：删自动 instrumentation，只保留显式 JSON trace。

### Day 6（7/31）— 评测协议先于模型

- 唯一主要目标：冻结 rolling/expanding、label window、purge/embargo 的最小表示。
- 我要亲自掌握的理论：walk-forward、horizon、origin、label window overlap、naive baseline、MASE/coverage。
- Codex 可以协助：写 split manifest schema、3-fold toy fixture 和验证测试。
- 预计时间：3 h 40 min（FPP3/原理 75m，手算窗口 45m，fixture/测试 80m，日志 20m）。
- 文件级产物：`docs/evaluation_protocol_v1.md`、`tests/fixtures/splits_clean.json`、`tests/fixtures/split002_overlap.json`、`docs/research_log/day-06.md`。
- 验收命令：`python -m pytest tests/test_split_contract.py -q`
- 通过/失败标准：通过=不用模型即可手算每个 fold 的训练、预测和标签区间；失败=只写 train/test 百分比。
- 2 小时最低线：画 3 个窗口，手工指出一个重叠反例并写测试。
- 时间不足时删除：删概率指标实现和多种 window 策略，只留 expanding。

### Day 7（8/1）— 冻结 API 与规则类别

- 唯一主要目标：完成第一次无 AI 答辩并冻结 v0.1 API/稳定规则候选。
- 我要亲自掌握的理论：为什么 spec-first 足够、每条规则的输入/证据/不能保证什么。
- Codex 可以协助：生成 12 个答辩问题、API contract tests、整理错误账本；不能替答。
- 预计时间：3 h 30 min（闭卷答辩 60m，contract tests 90m，裁剪范围 60m，日志 20m）。
- 文件级产物：`docs/week1_defense.md`、`docs/api_contract.md`、`tests/contract/`、更新 `RULE_CATALOG.md`/`DECISIONS.md`、`docs/research_log/day-07.md`。
- 验收命令：`python -m pytest tests/contract -q`
- 通过/失败标准：通过=公开 API 只有最小入口，至少 8 条规则输入明确且每条已有 fixture 计划；失败=仍在添加插件系统或不能解释 evidence。
- 2 小时最低线：完成 8 题闭卷答辩，冻结 API 和 8 条规则。
- 时间不足时删除：删除第 9–12 条规则和任何扩展接口，不推迟冻结。

## 第 2 周：因果图与调整集的确定性检查

### Day 8（8/2）— 把 estimand 写进契约

- 唯一主要目标：明确 treatment、outcome、时间窗和目标人群/单位，避免只有变量名。
- 我要亲自掌握的理论：潜在结果、一致性、SUTVA、ATE/ATT、动态效应与预测目标的区别。
- Codex 可以协助：生成 estimand card 模板和缺字段测试。
- 预计时间：3 h 20 min（理论 90m，项目 card 50m，测试 50m，日志 10m）。
- 文件级产物：`docs/estimand_card.md`、`tests/test_causal_spec.py`、`docs/research_log/day-08.md`。
- 验收命令：`python -m pytest tests/test_causal_spec.py -q`
- 通过/失败标准：通过=一页写清 treatment/outcome/timing/unit；失败=把预测目标直接称为因果效应。
- 2 小时最低线：完成一个完整 estimand card 和一个缺失时间窗的失败测试。
- 时间不足时删除：删金融/气象双例，只保留一个合成例。

### Day 9（8/3）— 实现动态 DAG 时间方向规则

- 唯一主要目标：完成 DAG001 的正反例与最小实现。
- 我要亲自掌握的理论：SCM、DAG、d-separation、lagged edge、contemporaneous edge、时间展开图。
- Codex 可以协助：实现图解析和 `DAG001`；逐行解释图遍历与 lag 约定。
- 预计时间：3 h 40 min（图理论 80m，手算 40m，实现 70m，测试/日志 50m）。
- 文件级产物：`src/causaltslint/rules/dag.py`、`tests/test_dag001.py`、正反 fixture、`docs/research_log/day-09.md`。
- 验收命令：`python -m pytest tests/test_dag001.py -q`
- 通过/失败标准：通过=未来原因边必失败、合法过去边通过、证据含边与时间索引；失败=合法时间方向被描述成真实因果。
- 2 小时最低线：手算 3 个边并完成一个正例一个反例。
- 时间不足时删除：删图格式转换，只支持 YAML edge list。

### Day 10（8/4）— 实现处理后变量规则

- 唯一主要目标：完成 DAG002，并与成熟 backdoor 工具的小图结果对照。
- 我要亲自掌握的理论：后门、混杂、中介、处理后偏差、总效应与直接效应。
- Codex 可以协助：实现 treatment 后代路径检查，生成 DoWhy/DAGitty 对照表。
- 预计时间：3 h 40 min（理论 85m，图题 45m，实现 70m，交叉验证/日志 40m）。
- 文件级产物：`tests/test_dag002.py`、`docs/adjustment_crosscheck.md`、正反 fixture、`docs/research_log/day-10.md`。
- 验收命令：`python -m pytest tests/test_dag002.py -q`
- 通过/失败标准：通过=中介进入总效应调整集必失败且路径证据正确；失败=自研调整算法与成熟工具小图不一致而无解释。
- 2 小时最低线：完成一张图、一个错误调整集和路径测试。
- 时间不足时删除：删最小调整集枚举，只检查明确后代。

### Day 11（8/5）— 实现碰撞点规则

- 唯一主要目标：完成 DAG003 的可解释 collider path 证据。
- 我要亲自掌握的理论：fork、chain、collider、选择偏差和条件化如何打开路径。
- Codex 可以协助：实现有限 DAG 子集上的 collider 检查，生成路径级 evidence。
- 预计时间：3 h 30 min（理论/图题 90m，实现 70m，测试 40m，日志 10m）。
- 文件级产物：`tests/test_dag003.py`、`docs/collider_examples.md`、正反 fixture、`docs/research_log/day-11.md`。
- 验收命令：`python -m pytest tests/test_dag003.py -q`
- 通过/失败标准：通过=最小 collider 反例失败且输出被打开路径；失败=对不确定结构强行 error。
- 2 小时最低线：手算 3 张图，完成明确 collider 的正反例。
- 时间不足时删除：删 collider descendant 扩展，只保留直接 collider。

### Day 12（8/6）— 给时变调整写清边界

- 唯一主要目标：证明 v0.1 的静态 adjustment check 不能替代纵向因果方法。
- 我要亲自掌握的理论：两时点 treatment/confounder feedback、时变混杂、IPW 直觉。
- Codex 可以协助：构造两时点反例、添加 `unsupported_longitudinal_feedback` 提示和文档。
- 预计时间：3 h 20 min（理论 100m，反例 60m，边界测试 30m，日志 10m）。
- 文件级产物：`docs/longitudinal_limit.md`、`tests/test_longitudinal_boundary.py`、`docs/research_log/day-12.md`。
- 验收命令：`python -m pytest tests/test_longitudinal_boundary.py -q`
- 通过/失败标准：通过=检测到反馈结构时明确 abstain/unsupported；失败=把普通 DAG 后代规则当作纵向识别方案。
- 2 小时最低线：画两时点 DAG，写出为什么普通回归失败。
- 时间不足时删除：删 IPW 代码，只保留推导和边界测试。

### Day 13（8/7）— 实现因果主张 provenance 规则

- 唯一主要目标：完成 CLAIM001，阻止把发现/注意力/LLM 输出直接标成因果事实。
- 我要亲自掌握的理论：预测相关、Granger、PCMCI 候选边、结构因果、干预效应、反事实的层级。
- Codex 可以协助：设计枚举值、实现规则、生成 10 个 claim 分类练习。
- 预计时间：3 h 20 min（理论 70m，分类练习 45m，实现/测试 75m，日志 30m）。
- 文件级产物：`src/causaltslint/rules/claims.py`、`tests/test_claim001.py`、`docs/claim_levels.md`、`docs/research_log/day-13.md`。
- 验收命令：`python -m pytest tests/test_claim001.py -q`
- 通过/失败标准：通过=四类 provenance 越界均被稳定识别；失败=工具尝试判断论文证据是否“足够真”。
- 2 小时最低线：完成 claim level 表和一个 PCMCI 反例。
- 时间不足时删除：删自由文本 NLP 检查，只保留显式枚举。

### Day 14（8/8）— 因果规则周验收

- 唯一主要目标：用合成小图证明因果规则会报错、会 abstain、不会越界。
- 我要亲自掌握的理论：estimand → DAG → adjustment → claim boundary 的完整链条。
- Codex 可以协助：整理 fixture matrix、mutation tests 和周答辩题。
- 预计时间：3 h 40 min（闭卷 60m，fixture matrix 70m，回归测试 70m，复盘 20m）。
- 文件级产物：`docs/week2_defense.md`、`tests/causal/`、更新 `RULE_CATALOG.md`/`PROGRESS.md`、`docs/research_log/day-14.md`。
- 验收命令：`python -m pytest tests/causal -q`
- 通过/失败标准：通过=DAG001–003 与 CLAIM001 全有最小正反例，且用户能口述局限；失败=只有 happy path 或只看覆盖率。
- 2 小时最低线：重跑四条因果规则，脱稿解释每条“不能保证什么”。
- 时间不足时删除：删额外大图和性能测试，不删最小 fixture。

## 第 3 周：时间边界、TSFM 接口与主动证伪

### Day 15（8/9）— 实现时间轴与切分规则

- 唯一主要目标：完成 TIME001、SPLIT001、SPLIT002 的最小闭环。
- 我要亲自掌握的理论：不规则采样、rolling origin、purge/embargo、标签窗口。
- Codex 可以协助：实现线性扫描规则和边界测试，解释复杂度。
- 预计时间：3 h 50 min（原理复盘 50m，实现 100m，fixture 60m，日志 20m）。
- 文件级产物：`src/causaltslint/rules/time.py`、`src/causaltslint/rules/splits.py`、相关测试、`docs/research_log/day-15.md`。
- 验收命令：`python -m pytest tests/test_time001.py tests/test_split001.py tests/test_split002.py -q`
- 通过/失败标准：通过=排序、随机切分、标签重叠各有可定位证据；失败=非规则频率一律 error 而不看声明。
- 2 小时最低线：只完成 SPLIT002 和 TIME001 的正反例。
- 时间不足时删除：删多实体优化，保留单实体正确性。

### Day 16（8/10）— 实现可见时间、未来信息与 fit trace

- 唯一主要目标：完成 TIME002、FUTURE001、FIT001。
- 我要亲自掌握的理论：事件时间/处理时间/发布时间、as-of、centered window、fit/transform。
- Codex 可以协助：实现明确字段上的确定性对账，拒绝相关性猜测。
- 预计时间：3 h 50 min（原理 55m，实现 110m，测试 55m，日志 10m）。
- 文件级产物：三个规则测试与 fixture、`docs/availability_examples.md`、`docs/research_log/day-16.md`。
- 验收命令：`python -m pytest tests/test_time002.py tests/test_future001.py tests/test_fit001.py -q`
- 通过/失败标准：通过=每条发现给出源时间、可见时间、cutoff/prediction time；失败=没有 trace 也声称预处理 clean。
- 2 小时最低线：完成 TIME002 与 FUTURE001；FIT001 可保持 contract-only。
- 时间不足时删除：删自动解析 pipeline 源码，不删显式 trace。

### Day 17（8/11）— 掌握 TSFM 协变量语义并实现 TSFM001

- 唯一主要目标：区分 past-observed、known-future、static，并映射到 Chronos-2/fev/Darts 术语。
- 我要亲自掌握的理论：context、horizon、future covariate、forecast vintage、同一变量“预报值”和“实测值”的区别。
- Codex 可以协助：基于官方 API 写映射表、实现 TSFM001 和 fake adapter；fake 只验证接口/规则，不产生真实模型实验结论。
- 预计时间：3 h 30 min（官方文档 60m，映射 50m，实现/测试 80m，日志 20m）。
- 文件级产物：`docs/tsfm_covariate_roles.md`、`src/causaltslint/adapters/base.py`、`tests/test_tsfm001.py`、`docs/research_log/day-17.md`。
- 验收命令：`python -m pytest tests/test_tsfm001.py -q`
- 通过/失败标准：通过=未来实测天气失败、真实当时发布的天气预报可通过，且文档明确 fake 结果不是模型结果；失败=按列名猜角色或把 fake 指标写成 Chronos 实验。
- 2 小时最低线：完成角色表、一个正例和一个反例。
- 时间不足时删除：删真实模型调用，只用 fake adapter。

### Day 18（8/12）— 实现适配器消费契约

- 唯一主要目标：完成 TSFM002，捕获长度错位和静默丢字段。
- 我要亲自掌握的理论：shape、索引对齐、截断/广播、adapter boundary 和可观察性。
- Codex 可以协助：实现 adapter trace schema、fake adapter 正反例、清楚解释每个 shape。
- 预计时间：3 h 30 min（shape 手算 40m，trace 50m，实现 80m，测试/日志 40m）。
- 文件级产物：`docs/adapter_trace.md`、`tests/test_tsfm002.py`、`tests/fixtures/tsfm002_adapter_drop.json`、`docs/research_log/day-18.md`。
- 验收命令：`python -m pytest tests/test_tsfm002.py -q`
- 通过/失败标准：通过=23/24 长度和丢字段均能精确报警，核心 CI 只靠 fake adapter 稳定复现；失败=依赖真实 Chronos 下载才能测试或声称 fake 验证了模型兼容性。
- 2 小时最低线：完成长度不一致和丢字段两个失败测试。
- 时间不足时删除：删自动 wrapper，只要求 adapter 显式返回 trace。

### Day 19（8/13）— 实现跨模型信息集等价性

- 唯一主要目标：完成 TSFM003，证明“同一数据集”不等于“同一信息集”。
- 我要亲自掌握的理论：公平模型比较、controlled comparison、消融与唯一变化因素。
- Codex 可以协助：实现 manifest diff、生成可读差异和两个 fake model traces。
- 预计时间：3 h 20 min（实验设计 65m，实现 75m，测试 50m，日志 10m）。
- 文件级产物：`src/causaltslint/rules/comparison.py`、`tests/test_tsfm003.py`、`docs/information_set.md`、`docs/research_log/day-19.md`。
- 验收命令：`python -m pytest tests/test_tsfm003.py -q`
- 通过/失败标准：通过=变量集合、时间范围、角色或 cutoff 任一差异可定位；失败=只比较列名。
- 2 小时最低线：完成变量集合与时间范围两个 diff case。
- 时间不足时删除：删嵌套多模型 UI，只输出结构化 diff。

### Day 20（8/14）— 主动注入未来泄漏

- 唯一主要目标：证明工具能抓住 future-target canary 和变量时间平移。
- 我要亲自掌握的理论：canary test、负对照、为何高准确率不是泄漏证据。
- Codex 可以协助：写确定性注入器、seed、stress manifest 和测试。
- 预计时间：3 h 30 min（理论 45m，注入器 75m，端到端测试 70m，日志 20m）。
- 文件级产物：`src/causaltslint/stress.py`、`tests/stress/test_future_canary.py`、`tests/stress/test_variable_shift.py`、`docs/research_log/day-20.md`。
- 验收命令：`python -m pytest tests/stress/test_future_canary.py tests/stress/test_variable_shift.py -q`
- 通过/失败标准：通过=clean 不报警、注入后稳定触发预期 rule_id；失败=靠模型分数变化判断。
- 2 小时最低线：只完成 future-target canary 的 clean/leaky 成对测试。
- 时间不足时删除：删通用注入 API，保留两个固定 fixture。

### Day 21（8/15）— 完成其余压力测试与周答辩

- 唯一主要目标：时间反转、placebo、regime shift 三项形成有边界的压力报告。
- 我要亲自掌握的理论：placebo intervention、机制切换、非平稳、压力测试能证伪什么。
- Codex 可以协助：生成最小合成数据和报告骨架；不得把 placebo 结果解释成真实效应。
- 预计时间：3 h 50 min（理论 60m，三 fixture 100m，答辩 50m，日志 20m）。
- 文件级产物：`tests/stress/test_reverse_time.py`、`test_placebo.py`、`test_regime_shift.py`、`docs/week3_defense.md`、`docs/research_log/day-21.md`。
- 验收命令：`python -m pytest tests/stress -q`
- 通过/失败标准：通过=五类压力测试都产生预注册结果，regime shift 不被误称为泄漏；失败=只展示正常数据。
- 2 小时最低线：完成时间反转和 regime shift，并做 8 分钟口头解释。
- 时间不足时删除：placebo 可改成文档化 fixture，不增加估计器。

## 第 4 周：冻结、打包、复现与发布

### Day 22（8/16）— 冻结最终实验与发布范围

- 唯一主要目标：在已有实现上只选择最终规则、fixture、示例和发布证据。
- 我要亲自掌握的理论：优先级、停止规则、claim–evidence–limit、稳定/experimental 的区别。
- Codex 可以协助：跑全套测试矩阵、统计缺口、生成 release scope diff，并按锁定版本复核直接/传递依赖及模型许可。
- 预计时间：3 h 20 min（审计 70m，裁剪 60m，冻结文档 50m，日志 20m）。
- 文件级产物：`docs/release_scope_v0.1.md`、`docs/license_audit.md`、更新 `PROJECT_SPEC.md`/`RULE_CATALOG.md`/`DECISIONS.md`、`docs/research_log/day-22.md`。
- 验收命令：`python -m pytest -q`
- 通过/失败标准：通过=至少 8 条 stable，所有必需 fixture 已存在，准确依赖/模型许可已复核，新增功能冻结；失败=仍新增规则类别、许可不清或等待此日才开始实现。
- 2 小时最低线：把规则分为 stable/experimental/dropped 并写停止理由。
- 时间不足时删除：先删 HTML、额外 adapter、自动修复和第 9 条以后未稳定规则。

### Day 23（8/17）— 完成 clean/leaky 端到端示例

- 唯一主要目标：新用户一眼看到“相同工具如何通过 clean、阻止 leaky”。
- 我要亲自掌握的理论：端到端可复现、golden report、误报/漏报边界。
- Codex 可以协助：整理小数据、规范、trace 和 expected JSON/Markdown。
- 预计时间：3 h 40 min（示例设计 60m，组装 90m，golden test 50m，日志 20m）。
- 文件级产物：`examples/clean/`、`examples/leaky/`、`tests/e2e/test_examples.py`、`docs/research_log/day-23.md`。
- 验收命令：`python -m pytest tests/e2e/test_examples.py -q`
- 通过/失败标准：通过=clean 退出 0，leaky 以预期非零退出且报告证据可复现；失败=示例依赖 Notebook 状态。
- 2 小时最低线：完成一个 clean 和一个 future-target leaky CLI 示例。
- 时间不足时删除：删多数据集和图表，只保留两个小 CSV。

### Day 24（8/18）— 完成 CLI、报告和退出码

- 唯一主要目标：让三条建议 CLI 命令稳定工作。
- 我要亲自掌握的理论：CLI 参数、stdout/stderr、退出码、JSON/Markdown 机器/人类接口。
- Codex 可以协助：实现薄 CLI wrapper、golden tests、错误处理；解释 API 与 CLI 映射。
- 预计时间：3 h 30 min（CLI 基础 45m，实现 85m，测试 70m，日志 10m）。
- 文件级产物：`src/causaltslint/cli.py`、`tests/test_cli.py`、`docs/cli.md`、`docs/research_log/day-24.md`。
- 验收命令：`python -m pytest tests/test_cli.py -q`
- 通过/失败标准：通过=usage error、clean、warning/error gate 的退出码稳定；失败=CLI 包含 API 没有的业务逻辑。
- 2 小时最低线：只完成 `audit` 子命令、JSON 输出和 error 退出码。
- 时间不足时删除：`check-splits`/`stress-test` 可先作为 `audit` 的 manifest 模式，不复制逻辑。

### Day 25（8/19）— Windows 干净安装门

- 唯一主要目标：在全新 CPython 环境安装并运行核心示例。
- 我要亲自掌握的理论：wheel/sdist、依赖解析、PATH、Windows 路径/编码/换行。
- Codex 可以协助：构建 wheel、创建临时 venv 测试脚本、定位缺失依赖。
- 预计时间：3 h 40 min（打包 60m，干净安装 90m，Windows 修复 50m，日志 20m）。
- 文件级产物：`scripts/verify_clean_windows.ps1`、`tests/packaging/`、`docs/research_log/day-25.md`。
- 验收命令：`powershell -ExecutionPolicy Bypass -File scripts/verify_clean_windows.ps1`
- 通过/失败标准：通过=无系统包隐式依赖，wheel 安装后 clean/leaky 结果正确；失败=只能在开发 `.venv` 或 GPU 上运行。
- 2 小时最低线：在一个新 venv 安装 wheel 并跑 clean 示例。
- 时间不足时删除：删 Python 3.11 本地复测，保留 3.12 Windows；3.11 交给 CI。

### Day 26（8/20）— 全面代码审计与解释

- 唯一主要目标：所有者能逐段解释关键路径而不是“代码能跑”。
- 我要亲自掌握的理论：数据流、规则调度、图遍历、时间复杂度、异常与边界。
- Codex 可以协助：生成审计清单和调用图，逐文件回答问题，按发现补测试。
- 预计时间：3 h 40 min（代码走读 120m，修复/测试 60m，口头复盘 30m，日志 10m）。
- 文件级产物：`docs/code_audit.md`、更新 `AI_USAGE_LOG.md`、补充回归测试、`docs/research_log/day-26.md`。
- 验收命令：`python -m pytest -q`
- 通过/失败标准：通过=所有者能从 CLI 讲到 finding 输出，并指出至少 5 个失败边界；失败=存在不能解释的关键生成代码。
- 2 小时最低线：走读 spec → context → 2 条最危险规则 → report。
- 时间不足时删除：删非关键重构，不删审计和回归测试。

### Day 27（8/21）— CI、类型与发布元数据

- 唯一主要目标：建立 Windows 优先的自动质量门和完整开源元数据。
- 我要亲自掌握的理论：GitHub Actions、类型检查、许可证、CITATION、版本语义。
- Codex 可以协助：生成最小 workflow、Apache-2.0 LICENSE、CONTRIBUTING 和 CITATION.cff；作者只能由所有者填写，ORCID 可省略，不得发布。
- 预计时间：3 h 30 min（CI 60m，元数据 60m，本地验证 60m，日志 30m）。
- 文件级产物：`.github/workflows/ci.yml`、`CONTRIBUTING.md`、`LICENSE`、`CITATION.cff`、`docs/research_log/day-27.md`。
- 验收命令：`python -m pytest -q`
- 通过/失败标准：通过=Windows job 覆盖测试/类型/构建，未来泄漏专门测试单独可见，CITATION 作者已由所有者确认；失败=只有 Linux、核心 CI 下载 TSFM、作者仍为占位符或身份由 AI 编造。
- 2 小时最低线：完成 Windows 3.12 测试/构建和许可证选择。
- 时间不足时删除：删多 OS/多版本矩阵，保留 Windows 3.12 + Linux 3.11 最小矩阵。

### Day 28（8/22）— 外部边界验证与最终压力报告

- 唯一主要目标：用陌生小数据和已冻结压力集验证误报/漏报说明。
- 我要亲自掌握的理论：外部效度、sensitivity、negative control、失败案例记录。
- Codex 可以协助：准备不含私人数据的外部小例、汇总规则命中矩阵、只做语言审校。
- 预计时间：3 h 40 min（预注册 35m，运行 100m，分析 65m，日志 20m）。
- 文件级产物：`docs/stress_test_report.md`、`docs/limitations.md`、`reports/rule_matrix.csv`、`docs/research_log/day-28.md`。
- 验收命令：`python -m pytest tests/stress tests/e2e -q`
- 通过/失败标准：通过=至少 12 个错误 fixture 预期全部命中，clean 无 error，并记录不能检测的案例；失败=只报告成功警报。
- 2 小时最低线：跑全 fixture matrix，人工抽查 3 条 evidence。
- 时间不足时删除：删性能 benchmark 和图表，不删 limitation。

可选真实模型门：只有核心测试全绿且剩余时间充足时，运行官方模型表中的 `autogluon/chronos-2-small`（28M）smoke test。它只证明当前适配器与该模型/API 版本兼容，不证明预测性能、因果有效性或无预训练污染；失败不得拖垮核心 CI。

### Day 29（8/23）— Release candidate、README 与答辩

- 唯一主要目标：形成可发布但尚未公开的 v0.1 RC。
- 我要亲自掌握的理论：claim–evidence–limit 写作、版本/变更日志、10 分钟 onboarding。
- Codex 可以协助：README 结构、命令校验、拼写/链接检查；只润色，不扩大 claim。
- 预计时间：3 h 50 min（README 90m，RC 构建 60m，8 分钟答辩 60m，修订 20m）。
- 文件级产物：`README.md`、`CHANGELOG.md`、本地 `dist/`、`docs/release_checklist.md`、`docs/research_log/day-29.md`。
- 验收命令：`python -m build`
- 通过/失败标准：通过=陌生用户 10 分钟内理解并运行，所有者 8 分钟脱稿讲清痛点/设计/规则/证据/局限，README 严格区分 fake adapter 与真实 smoke；失败=README 依赖 AI 解释、含越界 novelty 或把 fake 当真实实验。
- 2 小时最低线：完成 Quickstart、truth boundary、RC wheel 和一次录音。
- 时间不足时删除：删徽章、长教程和视觉美化，不删 Quickstart/limitations。

### Day 30（8/24）— 洁净复现与受控发布

- 唯一主要目标：完成最终复现；取得明确确认后才公开仓库并发布 v0.1。
- 我要亲自掌握的理论：release tag、artifact checksum、公开隐私审计、问题追踪和下月信息增益。
- Codex 可以协助：运行 release checklist、敏感文件扫描、生成 release notes；公开动作前再次停下确认。
- 预计时间：3 h 40 min（干净复现 80m，隐私/许可证 50m，答辩 50m，发布/回查 40m）。
- 文件级产物：`docs/final_repro.md`、`docs/privacy_check.md`、`docs/prioritized_backlog.md`、`docs/research_log/day-30.md`、经确认后的 GitHub Release v0.1。
- 验收命令：`python -m causaltslint audit examples/clean/data.csv --spec examples/clean/causal_ts.yaml`
- 通过/失败标准：通过=干净 Windows 安装、核心/CI/类型通过、clean/leaky 与 12 fixture 正确、所有者脱稿答辩、确认后 release 可下载；失败=任一关键规则不可复现、隐私不清或未经确认公开。
- 2 小时最低线：完成最终干净复现、隐私检查和答辩；发布可顺延，不能降低质量门。
- 时间不足时删除：删 PyPI 发布、宣传图和 stretch goals；不删测试、局限、隐私审计和 GitHub Release 质量。

## 每周恢复规则

- 连续两天未完成：第三天不补全部欠账，只保留当前判断任务和最小产物。
- 所有 optional/experimental 工作先删，不削弱 stable 规则的正反例和证据。
- 每 7 天必须不用 AI 讲清一次，并从头重跑至少一个故意错误 fixture。
- 每次 Codex 生成关键代码，先更新当天日志的“我逐段审计了什么”，再允许合并。
