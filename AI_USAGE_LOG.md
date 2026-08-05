# AI 使用日志

## 2026-07-26：规划、资料核查与环境审计

### AI 协助内容

- 完整抽取原学习规划的段落、表格、页眉和页脚。
- 将原学习任务映射到 CausalTS-Lint 的 30 天工程计划。
- 执行本机只读环境检查。
- 检索并比较官方论文、官方文档和官方仓库。
- 生成项目规格、路线图、规则目录、假设和决策草案。
- 在所有者确认后，建立独立本地仓库、最小 Python 包骨架和 smoke test；未生成审计规则实现。

### 人工责任仍然保留

- 最终直接依赖与准确版本。
- `CITATION.cff` 作者名、发布身份和公开时间。
- 因果 estimand、DAG 和调整集是否有领域依据。
- 每条规则的语义边界和误报/漏报取舍。
- 最终关键代码的逐段审计和复现。

### 验证方式

- 文档：按正文顺序读取 130 个段落和 21 个表格，并检查页眉页脚。
- 环境：直接运行版本、导入、硬件、磁盘、Git 和工作区状态命令。
- Landscape：优先使用论文、项目官方文档和官方 GitHub 仓库；将相邻项目写入 `NOVELTY_LEDGER.md`。
- 规划：每个关键判断写入 `DECISIONS.md` 或 `ASSUMPTION_LEDGER.md`，避免把建议伪装成事实。
- Day 1 收尾：运行 editable install、pytest、`pip check`、`compileall`、remote/文件边界检查，并将未实现的 e2e、CLI、mypy 和规则测试明确记录为延后项。

### 已发现风险

- 高度重叠工具使原定位不够独特。
- 当前项目环境适合 Notebook；Day 1 已为正式仓库建立独立开发虚拟环境。
- GitHub CLI 缺失。
- 原 DOCX 无法用 LibreOffice 渲染做分页视觉 QA；已完成结构化全文提取。
- fake adapter 与真实 Chronos smoke test 的边界必须始终写入测试和 README。

### 隐私与公开动作

- 原始 DOCX 只在本机读取，未复制进仓库、未上传。
- 未读取或输出密钥。
- 已创建仅本地的 Git 仓库；未配置 remote、未 push、未创建公开仓库或 release。

## 2026-07-26：Day 1 收尾

### Codex 生成/修改

- 生成最小包骨架、pytest smoke test、正式仓库协作约束与项目账本迁移。
- 未生成审计规则、因果图算法、TSFM 模型调用、CLI 或端到端示例。

### 所有者可独立复现

```powershell
python -m pip install -e ".[dev]"
python -m pytest -q -p no:cacheprovider
python -m pip check
```

### 审计边界

- `1 passed` 只证明可安装和可导入；不证明未来泄漏、因果调整、TSFM 兼容性或研究有效性。
- 今天没有新规则；没有 mutation-test 结果，也不存在已测得的规则误报/漏报率。

## 2026-07-27：Day 2 依赖与工具链

### Codex 协助

- 对照项目范围决定 core/dev/optional 依赖；选择 pandas、PyYAML、NetworkX，省略 Pydantic。
- 写入依赖策略、许可证审计表、Ruff/mypy/build 配置和 Day 2 账本。
- 记录实际解析版本到 docs/requirements-day2.lock，并修复 setuptools 缺失和许可证字段 warning。
- 未实现 YAML 解析、审计规则、CLI、Chronos smoke test 或 e2e 示例。

### 人工责任

- 用户仍需理解每个依赖为什么存在、为什么省略 Pydantic，以及宽版本区间与发布锁定清单的区别。
- Day 22 前不能把初步许可证表当作最终法律/发布审计。

## 2026-07-27：Day 2 复盘与规范草案

### Codex 协助

- 解释省略 Pydantic 的原因、未来迁移边界和当前契约的扩展方式。
- 生成第一版 `causal_ts.yaml` 建议结构，并把其标记为 Day 7 前的非稳定设计。
- 更新决策、假设、重复建设风险、规则目录和研究日志；未实现解析器或新规则。

### 人工责任

- 用户需亲自审阅字段含义，尤其是 `available_at`、`allowed_lags`、adjustment set 和 TSFM role。
- 用户需用 Day 3–7 的正反 fixture 验证结构是否足以表达自己的研究管线。

## 2026-07-28：Day 3 schema 语义

### Codex 协助

- 按 D-011 实现普通 mapping/list → frozen dataclass 的显式 parser。
- 添加 clean/leaky YAML、未来 lag、role/TSFM role 冲突和未知字段反例。
- 运行 pytest、Ruff、mypy；未实现 CLI、完整规则、DAG 推理或模型接入。

### 人工责任

- 用户仍需审计 `prediction_time` 作为逐样本列、`cutoff` 作为固定边界的含义，并在 Day 4 的数据规则中验证实际数据是否遵守。

## 2026-07-29：Day 4 audit core objects

### Codex 协助

- 实现 `AuditContext`、`Finding`、`AuditReport` 及 JSON/Markdown 输出预留。
- 添加 context/report 单元测试；未实现审计规则、CLI、DAG 推理或 TSFM 接入。
- 评估 pandas-stubs 与 Python 3.11 的兼容性后撤回该开发依赖，保持 `data` 的轻量对象边界。

### 人工责任

- 用户需理解 finding 的证据必须来自显式输入；报告为空不代表研究有效，也不代表模型结果正确。

## 2026-07-30：Day 5 audit 最小闭环

### Codex 协助

- 实现 `audit()`、最小规则序列和实验性 TIME003。
- 实现 `audit()`、最小规则序列和实验性 TIME003。

## 2026-08-01：Day 7 协议边界冻结

### Codex 协助

- 将 validation window 纳入 split manifest 设计，区分 `train_validation_prediction` 与显式 `train_prediction`。
- 将 validation window 纳入 split manifest 设计，区分 `train_validation_prediction` 与显式 `train_prediction`。

## 2026-08-01：长期 prediction-level provenance 观察

### Codex 协助

- 记录从 experiment-level 到 prediction-level provenance 的潜在架构演进。
- 评估现有 `spec`、split manifest 和 `AuditContext.artifacts` 的承载能力。
- 将 preprocessing trace、model input trace 和 output verification 标记为后续阶段；未新增代码。

### 人工责任

- 用户需在后续真实流程验证中确认哪些 provenance 能可靠获得，哪些只能由研究者显式声明。

## 2026-08-03：Day 9 TIME002

### Codex 协助

- 实现 experimental `TIME002`，覆盖 `available_at` 和 `availability_lag` 两种声明。
- 添加 equal/after-origin/lag-unavailable 测试，并运行 pytest、Ruff、mypy。
- 未使用 input lineage、transform trace、adapter trace；未修改 TIME003。

### 人工责任

- 用户需确认 TIME002 只证明声明与数据字段一致，不证明现实发布过程真实，也不替代 FUTURE001/FIT001。

### Day9最终验收

- Codex重跑 pytest、Ruff、mypy 和 `git diff --check`；结果全部通过。
- 用户仍需在后续阶段审计 TIME002 的代码边界；本日未引入新功能、未接入真实数据、未公开push。
- 明确实验过程可靠性四个支柱及不负责的模型性能/真实因果判断。
- 重新评估 `SPLIT002`：后续扩展 validation 检查，但不在本轮改代码。

### 人工责任

- 用户需确认 validation 是否参与调参、何时允许 `train_prediction` 模式，以及 Day7 后的 manifest 字段冻结。
- 实现 `audit()`、最小规则序列和实验性 TIME003。

## 2026-08-06：Day 12 FUTURE001

### Codex 协助

- 基于已冻结的 `input_lineage v1` 实现 experimental `check_future001` 纯函数。
- 规则只读取 `AuditContext.artifacts["input_lineage"]`，不修改默认 `audit()` 规则序列。
- 添加历史输入、故意未来输入、origin 边界、known-future 和证据不足测试。
- 运行项目虚拟环境中的 pytest、Ruff、mypy 和 `git diff --check`。

### 人工责任

- 用户需审计 lineage 是否忠实记录实际模型输入；规则不验证未记录的上游步骤。
- 用户需区分 `INFO/insufficient_input` 与“无发现”；前者不是 clean 结论。
- 用户需决定何时将 FUTURE001 从 experimental 提升为 stable，并确认是否纳入默认规则。

## 2026-08-07：Day 13 FIT001

### Codex 协助

- 实现 experimental `check_fit001`，只读取 spec cutoff、transform trace 和按需的 split 训练边界。
- 添加顶层/fold 边界、reference read、trace 错误、缺 trace 与 not-applicable 测试。
- 维持 FUTURE001、TIME002、SPLIT002 和默认 `audit()` 不变。
- 运行 pytest、Ruff、mypy 和 `git diff --check`。

### 人工责任

- 用户需确认 transform trace 覆盖实际所有 learned/reference-based 预处理步骤。
- `INFO/insufficient_input` 和 `INFO/invalid_transform_trace` 不是 clean 结论。
- 用户需审计 `fit_end`、`read_end` 与 fold 训练边界在自己管线中的真实含义。

## 2026-08-01：Day 15 audit status 迁移

### Codex 协助

- 实现 `AuditStatus` 与 `RuleResult`，把规则结论从单条 Finding severity 中分离出来。
- 将现有 TIME003、TIME002、SPLIT002、FUTURE001、FIT001 的返回接口迁移到 `RuleResult`；未新增任何检测条件或规则类别。
- 为 `AuditReport` 增加 `rule_results` 和 `is_clean`，并保留扁平 `findings` 视图以降低现有调用方的迁移成本。
- 增加 PASS、FAIL、INSUFFICIENT_INPUT 行为测试；使用项目 `.venv` 运行 pytest，结果为 `42 passed`。

### 人工责任

- 用户需确认后续 CLI 的严格模式是否应将 `INSUFFICIENT_INPUT` 作为非零退出；本日没有实现 CLI 或退出码策略。
- `NOT_APPLICABLE` 只能基于明确声明或可验证事实使用，不能用来隐藏缺失运行证据。

### 环境说明

- 本机默认 Anaconda Python 的 pandas/NumPy 二进制不兼容，不能作为本项目验证环境；项目 `.venv\\Scripts\\python.exe` 验证正常。本日未更改任何依赖。

## 2026-08-01：Day 16 static rule registry

### Codex 协助

- 新增静态 `RuleDefinition` registry 和最小 maturity metadata；未实现插件发现或配置加载。
- 将默认 `audit()` 规则选择迁移到 registry，保留 `rules=` 对默认集的显式覆盖。
- 注册 FUTURE001/FIT001 但保持默认关闭，并添加 registry 行为测试。

### 人工责任

- 用户需在后续冻结时决定哪些规则可提升为 stable；`default_enabled` 不是稳定性或因果有效性的证明。
- 用户需确认未来 CLI 是否允许选择 experimental profile；本日未实现 CLI 或 profile 配置。

## 2026-08-02：Day 17 artifact envelope

### Codex 协助

- 实现本地 v1 artifact envelope parser 和 coverage enum；不添加外部依赖或服务。
- 将 FUTURE001、FIT001、SPLIT002 的 artifact 输入迁移为统一 envelope，并保留其原有记录级检测边界。
- 添加 complete、partial、not_applicable 与缺 artifact 的最小测试；项目 `.venv` pytest 为 `50 passed`。

### 人工责任

- 用户需保证 producer 和 coverage 的自我声明真实；工具只能审计提供的 evidence，不保证未记录步骤不存在。
- `not_applicable` 仅适用于明确没有该类证据对象的运行，不能用于规避 trace 或 split manifest。

## 2026-08-03：Day 19 TSFM001

### Codex 协助

- 实现 experimental `check_tsfm001(context)`，只读取 fake adapter consumption trace。
- 添加 adapter-consumption artifact type、静态 registry 条目、clean/invalid JSON fixture 和缺 trace 测试。
- 未接入真实 TSFM、未训练模型、未下载权重；pytest 结果为 `53 passed`。

### 人工责任

- 用户需确认 fake adapter trace 如实代表未来真实 adapter 的声明与实际消费；规则不能由 trace 自行证明该事实。
- 用户需区分 role/channel 合法性与变量现实可获得性；后者不属于 TSFM001。

## 2026-08-05：Day 20 TSFM002

### Codex 协助

- 实现 experimental `check_tsfm002(context)`，只消费 fake adapter consumption trace。
- 添加声明/消费、dropped input 和长度契约的确定性检查，以及三份 JSON fixture 和缺 trace 测试。
- 在静态 registry 注册 TSFM002，默认关闭；未加载模型、未训练、未下载权重。

### 人工责任

- 用户需保证 trace 中 declared、consumed 和 dropped 输入如实反映 adapter 调用。
- TSFM002 只能证明 trace 内部契约矛盾，不能证明模型真实利用变量、变量在现实中可获得，或不同模型获得公平信息集。

## 2026-08-05：Day 21 TSFM003

### Codex 协助

- 实现 experimental `check_tsfm003(context)`，只消费 fake adapter consumption trace。
- 为 trace record 增加可选 `comparison_id`，仅用于将本应公平比较的不同 model calls 分组；不改变 TSFM001/TSFM002 的检查语义。
- 比较每个比较组中模型实际消费的 target、past-observed context、known-future、static、context length 和 horizon；添加 clean、future-covariate mismatch、缺 trace 测试。
- 在静态 registry 注册 TSFM003，默认关闭；未加载、训练或评估真实 TSFM。

### 人工责任

- 用户需确保 `comparison_id` 只连接同一实验、同一预测任务且本应使用相同信息集的模型调用。
- 用户需确保 fake/未来真实 adapter trace 完整且如实记录实际消费输入；规则不能验证其外部真实性。
- 信息集一致只是公平比较的必要条件之一，不代表性能、训练预算、超参数、随机性或真实可获得性也公平。

## 2026-08-05：Day 22 v0.1 发布范围冻结

### Codex 协助

- 审查 8 条已实现规则的检查对象、输入 evidence 与不检查范围，记录 TIME002/FUTURE001、TIME003/SPLIT002、TSFM001/002/003 的职责分界。
- 冻结 v0.1 仅保留现有 8 条 experimental 规则以及 spec-first、RuleResult、静态 registry 与本地 artifact envelope/evidence 体系。
- 将 Day23–30 收敛为测试、示例、CLI、CI、打包、文档、限制说明和发布演练；未生成代码、未改变规则逻辑、未接入真实模型。

### 人工责任

- 用户需在后续端到端、干净 Windows 环境和 CI 证据完成后，决定是否有规则可以提升为 stable，或应继续标记 experimental/移出最终 profile。
- 用户需确认最终发布文本不会把 fake adapter、trace 自报完整性或规则通过结果表述成真实模型性能、现实发布过程或真实因果结论。
- 任何真实 Chronos smoke test 都需由用户审计其输入、版本和许可；其结果不能替代核心规则测试。

## 2026-08-05：Day 23 冻结规则测试收敛

### Codex 协助

- 盘点 8 条冻结规则的现有 unit tests 与 JSON/in-memory fixtures；未新增规则、artifact 类型或检测条件。
- 新增通过公共 `audit()` 入口的 release-scope regression matrix：8 条 clean、8 条故意错误、6 条缺 artifact 和 8 条边界结论。
- 新增 mutation matrix 文档，明确每个注入错误的 expected rule id、证据来源和不得误报的边界；补充 TSFM003 单模型 comparison 的 `NOT_APPLICABLE` 回归断言。

### 人工责任

- 用户需检查 mutation matrix 是否代表其研究中最危险的错误注入；矩阵只证明规则对显式、预构造 evidence 有反应。
- 用户需在 Day24–28 验证 CLI、干净安装、完整示例和外部小流程；通过单元矩阵不证明真实 trace/availability 声明完整或模型研究有效。

## 2026-08-05：Day 24 CLI、报告与退出码

### Codex 协助

- 新增 `causaltslint` console script 和薄 CLI：读取 explicit YAML spec、可选 CSV、可选 JSON artifact，调用既有 `audit()` 并渲染既有 `AuditReport` 的 JSON/Markdown。
- 支持 config-first 与 data-first 两种等价调用，以及从既有静态 registry 显式选择注册 rule；未增加规则、插件、模型、GUI 或自动修复逻辑。
- 将 `FAIL` 与 `INSUFFICIENT_INPUT` 固定为退出码 1；只有全 PASS/NOT_APPLICABLE 为 0；argument usage error 为 2。
- 添加 JSON、Markdown、data-first、FAIL 与 evidence-insufficient CLI 测试。首次测试受本机 pytest temp permission 限制，改用仓库内 fixture 和 write mock；该改动只提高测试环境稳定性。
- 刷新 editable install 后，实际 `causaltslint.exe` 在 clean fixture 输出 PASS Markdown 报告；最终 `pytest` 为 `69 passed`，Ruff、mypy 和 diff check 通过。

### 人工责任

- 用户需理解 CLI 的结果完全依赖提供的 YAML/CSV/artifact，不能把退出码 0 表述为现实研究有效或真实模型公平。
- 用户需在 Day25 的全新 Windows venv 中验证 wheel 安装后 console script；Day24 editable 测试不是发布级安装证据。
- 用户需在发布文档中区分默认 registry 规则与用 `--rule` 显式运行的 experimental rule。

## 2026-08-05：Day 25 Windows 干净环境安装验证

### Codex 协助

- 使用项目开发 venv 构建 wheel/sdist；创建仓库外的独立 Windows venv，并从 `dist` 中 wheel 安装 CausalTS-Lint 及其声明依赖。
- 通过 `pip show` 确认安装位置是新 venv 的 `site-packages`，而不是仓库 source；通过 `pip check` 确认依赖完整。
- 从新 venv 实际运行 `causaltslint.exe audit`，对 clean CSV 和 split artifact 输出 3 条 PASS、0 findings。
- 保留独立本地 clean venv 供复查；未删除或公开任何文件。

### 人工责任

- 用户需理解本次依赖来自同机 pip cache，因此它是独立安装验证，不是另一台机器或离线安装证明。
- 用户需在最终 Windows 环境以 PowerShell 运行一次相同命令，并在 Day25/Day29 复查实际 `--output` 写入和正式 clean/leaky 示例。
- 用户仍需在 Day27–30 完成 CI、许可证/发布元数据、隐私审计和明确授权前的发布检查。

## 2026-08-05：Day 26 开源前一致性审查

### Codex 协助

- 复核 README、`docs/cli.md`、registry、示例、CLI 测试、`pyproject.toml` 与发布元数据文件是否一致；没有增加规则或更改既有规则判断条件。
- 将原先只含 YAML 的 clean/leaky 示例补为各自包含 spec、CSV 和 split-manifest evidence 的可运行目录；clean 的 24 小时数据覆盖 `TIME003` 声明的 horizon，leaky 则保留可复现的 `TIME002` 失败。
- 添加真实 Markdown `--output` 文件写出测试与 examples 端到端 CLI 测试；实际输出文件被 `.gitignore` 忽略，以适配本机受限 pytest 临时目录，且不会被自动删除。
- 更新 CLI/README 的默认 registry、四种 rule status、非零退出码和能力边界表述。

### 人工责任

- 用户需在发布前提供/确认 Apache-2.0 `LICENSE`、`CONTRIBUTING.md` 与 `CITATION.cff` 作者信息；当前这些文件尚不存在。
- 用户需决定 NetworkX 是否在 v0.1 需要保留；当前源代码未导入它，不能把 Day26 的静态检查当作完整依赖/许可证法律审计。
- 用户需在 Day27–30 确认 CI、跨 Python/另一台 Windows 安装、隐私内容和发布文案；无授权前不得 push、建 remote 或发布。

## 2026-08-05：Day 27 元数据与依赖审查

### Codex 协助

- 新增 Apache License 2.0 文本、面向本项目范围的贡献指南和 `CITATION.cff`；引用文件使用显式 TODO 姓名占位，未编造作者身份或 ORCID。
- 补齐 README 的开发安装、本地 wheel 安装、CLI、验证、贡献和引用入口，并保持“声明/运行证据审计”边界。
- 搜索 `src`、`tests`、`docs`、README 与配置后确认 NetworkX 没有运行时导入；记录“经所有者确认后移除”的建议，但按任务约束不直接删除依赖。
- 解析 `CITATION.cff` 的 YAML 并构建更新后的 wheel；构建日志确认 Apache-2.0 文本进入 wheel 的 `dist-info/licenses`，全量 pytest、Ruff 与 mypy 通过。

### 人工责任

- 用户必须在公开发布前替换 `CITATION.cff` 的 TODO 姓名并核对版权归属；没有提供真实姓名前不能把占位引用当作正式发布元数据。
- 用户需决定 NetworkX 是否移除；一旦移除，必须重新 build 并重复 Day25 Windows wheel 安装验证。
- 无 GitHub remote、push、Actions 配置或 release 动作；这些仍需明确授权。

## 2026-08-05：Day 28 依赖最小化、重新打包与 CI 准备

### Codex 协助

- 按所有者确认从 `pyproject.toml` 的 runtime dependencies 移除 NetworkX；未修改任何审计 rule 或因果判断逻辑。源码/测试没有 NetworkX 引用，历史日志中的提及仅保留为可追溯记录。
- 新增 `.github/workflows/ci.yml`：Windows 3.11/3.12 matrix 仅安装项目开发依赖并执行 pytest、Ruff、mypy；没有模型下载、GPU、真实 TSFM 或 benchmark。
- 通过 `MANIFEST.in` 重建 sdist/wheel 并检查产物：wheel `METADATA` 无 NetworkX、含 LICENSE，sdist 含 LICENSE、CONTRIBUTING、CITATION，entry point 是 `causaltslint`。
- 新建保留的最终 Day28 独立 venv，从最终 wheel 安装并实际运行 console script；clean exit 0、leaky exit 1，`pip check` 与开发环境全量检查通过。

### 人工责任

- GitHub Actions 文件尚未在 GitHub 执行，因为项目仍没有 remote 且本日不允许创建/推送；用户需在获授权后的远端仓库观察 CI 结果。
- `CITATION.cff` 的 TODO 作者姓名仍须由项目所有者手动确认；不得自动填写或推测 ORCID。
- 仍需完成跨机器安装、敏感内容/隐私审查、最终版本与发布授权。

## 2026-08-05：Day 29 本地发布演练与公开前审查

### Codex 协助

- 对拟公开文本执行路径/用户名/临时目录扫描；发现的历史本机路径仅在账本和研究日志中，已改为通用本地描述并复扫确认无匹配。
- 复核 README、许可证、贡献/引用文件、MANIFEST、打包元数据与现有规则边界；不扩张项目定位，也未改变审计逻辑。
- 在新的保留目录构建 sdist/wheel；复验独立安装环境的 CLI，clean exit 0、leaky exit 1；运行 pytest、Ruff、mypy。
- 仅读取 `.git/config` 的 remote 段，确认不存在 remote；未运行任何 add、commit、remote、push、建仓库或 release 命令。

### 人工责任

- `CITATION.cff` 的作者 TODO 是公开发布阻塞项，必须由项目所有者填写真实姓名；不得自动生成 ORCID。
- 首次 remote/push、GitHub Actions 首次运行和 GitHub release 必须由所有者明确授权并人工观察。
- 本地验证不能替代另一台 Windows 机器安装、最终版本号选择、公开内容复读和许可证法律审计。

## 2026-08-05：Day 30 v0.1.0 最终演练与答辩准备

### Codex 协助

- 发现并修复三个版本一致性问题：pyproject、公共 `__version__` 和 CITATION 仍为 dev 版本；同步为所有者确定的 `0.1.0`。同步修正 release smoke test 与 README 的过期作者 TODO 文案。
- 构建最终 `0.1.0` sdist/wheel 并在新的独立环境从 wheel 安装；验证版本、console script、clean/leaky 退出码与 `pip check`。
- 根据 NOVELTY_LEDGER、规则目录与实际实现整理答辩叙事：强调声明/运行证据、artifact coverage、TSFM adapter consumption 与 information-set parity；明确不把这些说成真实因果、预测性能或完整 MLOps 证明。
- 未改任何审计规则逻辑，未新增规则，未创建 remote、commit、push 或 release。

### 人工责任

- 公开前仍需所有者逐项确认将要提交的文件、首次 remote/push 和 GitHub release 授权；本日不执行这些动作。
- 首次 GitHub Actions 运行需要人工观察；建议在另一台 Windows 机器重复 wheel 安装与 CLI 示例验证。
- 对外答辩需如实说明全部 v0.1 规则仍为 experimental，trace/artifact 的真实性与完整性由研究者负责。

## 2026-07-31：Day 6 评测协议

### Codex 协助

- 写入 rolling/expanding、future-only label window、purge/embargo 和 fold cutoff 语义。
- 实现 experimental `SPLIT002` split contract、clean/overlap fixtures 和测试。
- 未实现 trace manifest、CLI、TSFM 或模型指标。

### 人工责任

- 用户需手算至少三个 fold，确认 train window、train label window、origin 和 label window 的关系。
- Day 7 前需决定是否允许多-origin prediction window，以及 `SPLIT002` 是否进入 stable 集合。
- 添加时间契约正反例测试；运行 pytest、Ruff、mypy。
- 更新规则目录、README、决策、进度和 Day5 研究日志；未实现 CLI、完整泄漏体系、DAG 推理或模型接入。

### 人工责任

- 用户需逐段理解 TIME003 的 cutoff/horizon/frequency 假设，并确认它不能替代未来泄漏或可见时间规则。
- Day 7 前需决定规则执行顺序、skipped/insufficient_input 表达和 TIME003 是否 stable。
