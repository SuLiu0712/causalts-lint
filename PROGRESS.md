# 项目进度

最后更新：2026-08-05（Day 26）

## 当前状态

**Day 1–25 已完成。Day 26 已完成 v0.1 发布前一致性审查：自包含 clean/leaky 示例、CLI 文档与文件输出回归均已补齐；规则逻辑未改。**

## 已完成

- [x] 完整读取原学习规划正文、21 个表格、页眉和页脚。
- [x] 提炼与项目相关的约束。
- [x] 审计 Python、Git、GitHub CLI、CPU、GPU、内存、磁盘和 Windows 风险。
- [x] 检查现有仓库与未提交用户改动；确认无 Git remote。
- [x] 核查 GIFT-Eval、fev、Darts、Tigramite、TimeGraph、DoTime、Feast、TSFMAudit。
- [x] 扩展核查 tsauditor、Timefence、Leakage Buster、leaklint、LeakLens、FeatureLeakageLens、Causal-Audit、DoWhy/DAGitty。
- [x] 识别高度重复建设风险并暂停实现。
- [x] 给出两种最小 API 方案，暂推荐 spec-first 单入口。
- [x] 建立项目规格、路线图、决策、假设、规则和 AI 使用台账初稿。
- [x] 所有者接受收窄定位：变量可见时间、未来信息泄漏、时间切分、因果契约一致性。
- [x] 决定新建独立本地 `causalts-lint` 仓库；学习仓库继续保存 Notebook、图片和个人练习。
- [x] 决定核心 CI 使用 fake adapter，可选真实 `autogluon/chronos-2-small`（28M）smoke test。
- [x] 明确 fake 只验证接口/规则/测试稳定性，不作为真实模型实验。
- [x] LICENSE 暂定 Apache-2.0；CITATION 作者待所有者填写，暂不写 ORCID。
- [x] 初筛拟议直接依赖许可证：Apache-2.0、MIT、BSD-3-Clause 与项目许可证无明显冲突。
- [x] 固定 2026-07-26 为 Day 1。
- [x] 在 `NOVELTY_LEDGER.md` 加入 tsauditor/Timefence 准确链接、功能重叠矩阵和持续复核规则。
- [x] 初始化本地 `causalts-lint` Git 仓库；确认未配置 remote。
- [x] 建立最小 `src` 包骨架、`pyproject.toml`、README 和 Day 1 研究日志。
- [x] 在独立 `.venv` 中完成 editable install、`pip check` 与 pytest smoke test。

## Day 1 验收进度

- [x] 范围确认。
- [x] 环境审计。
- [x] 规划四文档按所有者决策更新。
- [x] 所有者审阅本轮文档变更。
- [x] 初始化干净的本地 `causalts-lint` Git 仓库。
- [x] 建立最小 `src` 包骨架和 `pyproject.toml`。
- [x] 在独立环境跑通最小 import/smoke test。

Day 1 不要求完成任何完整审计规则。

## Day 1 收尾证据

- [x] `python -m pip install -e ".[dev]"`：editable install 成功。
- [x] `python -m pytest -q -p no:cacheprovider`：`1 passed in 0.01s`。
- [x] `python -m pip check`：`No broken requirements found.`
- [x] `python -m compileall -q src`：退出 0。
- [x] 核查 Git remote：无输出，即未配置 remote；仓库内无 `.docx` 或 `.ipynb` 学习材料。
- [x] 核查源代码：仅包版本入口和 smoke test；没有规则、CLI、模型适配器或 audit 命令实现。

明确延后，且**不滚入 Day 2**：端到端示例（Day 23）、CLI 审计（Day 24）、mypy 类型检查（Day 27）、故意破坏规则测试（首条规则实现当天）。pytest 的 `.pytest_cache` 在本机曾遇到权限 warning；Day 1 验收统一用 `-p no:cacheprovider`，不把缓存问题误记为测试失败。

## 后续仍需所有者确认

- [x] Day 2：确认最终最小直接依赖和版本；精确解析版本见 `docs/requirements-day2.lock`。
- [ ] Day 7：确认冻结的公开 API 与至少 8 条 stable 规则。
- [ ] Day 27 前：提供 `CITATION.cff` 作者名；ORCID 可省略。
- [ ] Day 30：明确授权是否创建/公开 GitHub 仓库、push 和发布 v0.1。

## 尚未开始

- [ ] 规范解析器。
- [ ] 任何审计规则实现。
- [ ] fixture、端到端示例、CI。
- [ ] 公开仓库、push、PyPI 或 GitHub Release。

## 下一步

完成 Day 2 本地验证后，再进入 Day 3；不提前实现 YAML 解析或审计规则。

## Day 2 验收进度

- [x] 直接依赖和删除理由已记录。
- [x] 开发工具链和 Windows pytest cache 策略已记录。
- [x] 初步许可证矩阵已记录；准确版本/传递依赖发布审计仍保留到 Day 22。
- [x] 安装 core/dev 依赖并运行 pytest、Ruff、mypy、build。

## Day 2 复盘

- [x] 记录不使用 Pydantic 的阶段性理由：当前 schema 小、需要轻量 Windows CPU 安装和可审计错误路径。
- [x] 记录未来迁移成本：主要集中在 YAML 解析/校验、错误类型和 fixture；规则消费的内部 dataclass 保持不变。
- [x] 记录扩展策略：嵌套 `variables`、`causal`、`tsfm` 块可增加字段，公开 `audit(...)` 入口不变；Day 7 冻结前仍属提议。
- [x] 写入第一版 `causal_ts.yaml` 建议结构。

## Day 3 验收进度

- [x] 冻结 `prediction_time`、`cutoff`、可见时间、lag、role/TSFM role 的最小语义。
- [x] 建立 dataclass + 显式校验的 `load_spec`/`parse_spec`，拒绝未知字段和冲突声明。
- [x] 建立 clean/leaky 示例及 5 类 schema 反例。
- [x] pytest：`8 passed`；mypy：通过；Ruff：通过。
- [ ] 完整 lint rules、CLI、DAG 推理和 TSFM 接入：按范围明确延后。

## Day 4 验收进度

- [x] 设计 `AuditContext(spec, data, artifacts)`。
- [x] 设计 `Finding` 六字段及稳定 severity 值。
- [x] 设计 `AuditReport` 收集、JSON 和 Markdown 输出接口。
- [x] pytest：`11 passed`；Ruff：通过；mypy：通过。
- [ ] 审计规则、CLI、DAG 推理、TSFM 接入：未开始，按范围延后。

## Day 5 验收进度

- [x] 实现最小 `audit(data, spec, artifacts=None, rules=None)` 入口。
- [x] 建立纯函数规则执行机制，默认仅执行 `TIME003`。
- [x] 完成 TIME003 正反例：时间列/预测列、cutoff 和 horizon 覆盖检查。
- [x] pytest：`14 passed`；Ruff：通过；mypy：通过。
- [ ] 完整未来泄漏体系、CLI、DAG 推理、TSFM 接入：未实现，按范围延后。

## Day 6 验收进度

- [x] 冻结 prediction origin、顶层 cutoff、fold train_end 和 future-only label window 语义。
- [x] 写入 rolling/expanding、purge/embargo 协议文档。
- [x] 新增 clean split 与 purge 不足反例。
- [x] 实现 experimental `SPLIT002` split contract，不修改 TIME003。
- [x] split contract：`3 passed`。
- [ ] trace manifest、CLI、TSFM、完整切分规则：按范围延后。

## Day 7 协议冻结进度

- [x] 冻结 validation window 属于 split manifest，不属于 `causal_ts.yaml`。
- [x] 冻结 `evaluation_mode=train_validation_prediction|train_prediction` 的缺失声明方式。
- [x] 冻结 train/validation/prediction(test) 的时间顺序、label window 和 purge/embargo 关系。
- [x] 明确项目可靠性定义为实验过程审计，不做性能排名或真实因果判断。
- [x] 重新标记 `SPLIT002`：扩展 validation 检查，但继续 experimental。
- [ ] 代码实现、真实数据、CLI、TSFM、trace manifest：延期。

## Day 9 验收进度

- [x] 实现 experimental `TIME002`，不修改 TIME003。
- [x] 覆盖 available_at 等于 origin、晚于 origin、availability_lag 导致不可用三类测试。
- [x] Finding evidence 包含 variable、origin、available_time、reason。
- [x] pytest：`21 passed`；Ruff：通过；mypy：通过。
- [ ] FUTURE001、FIT001、CLI、真实数据和trace接入：延期。

## Day 9 最终关机前状态

- [x] Day9文件修改已写入文件系统。
- [x] TIME002实现、正例、反例和边界测试完成。
- [x] pytest `21 passed`、Ruff、mypy、`git diff --check`通过。
- [x] 无公开remote、未提交、未push；无待处理的Day9阻塞项。

## Day 12 验收进度

- [x] 实现 experimental `FUTURE001` 纯函数，不修改默认 `audit()` 规则。
- [x] 仅消费 `artifacts["input_lineage"]`，不读取 data、文件系统或 cutoff 作为可见性边界。
- [x] 覆盖历史 target、未来 target、未来 past-observed、origin 相等、合法 known-future 和 lineage 不足。
- [x] 缺少 lineage 或必要字段返回 `INFO/insufficient_input`，不伪装为 clean。
- [x] pytest：`30 passed`；Ruff、mypy、`git diff --check`通过。
- [ ] FUTURE001 仍为 experimental；未加入默认规则，未实现 TSFM、CLI、真实模型或 transform/split 规则。

## Day 13 验收进度

- [x] 实现 experimental `FIT001` 纯函数，不修改默认 `audit()`。
- [x] 检查顶层 cutoff、fold `train_window.end`、reference read 边界与 trace 时间范围。
- [x] 缺少/不完整 trace 返回 INFO，不伪装为 clean；明确越界返回 ERROR。
- [x] pytest：`38 passed`；Ruff、mypy、`git diff --check`通过。
- [ ] FIT001 仍为 experimental；未接入 CLI、文件加载、真实 pipeline trace 或自动代码分析。

## Day 15 验收进度

- [x] 新增 `AuditStatus`：`PASS`、`FAIL`、`INSUFFICIENT_INPUT`、`NOT_APPLICABLE`。
- [x] 新增 `RuleResult`；规则接口由 `AuditContext -> list[Finding]` 迁移为 `AuditContext -> RuleResult`。
- [x] `AuditReport` 收集 `rule_results`，同时保留扁平 `findings` 兼容视图。
- [x] 已迁移 TIME003、TIME002、SPLIT002、FUTURE001、FIT001 的返回包装；原有 Finding 判定条件不变。
- [x] 缺少 `data`、`splits`、`input_lineage` 或 `transform_trace` 时不再表现为 clean；报告保留缺失 artifact 名称。
- [x] `FIT001` 的显式 `coverage=not_applicable` 映射为 `NOT_APPLICABLE`。
- [x] pytest（项目 `.venv`）：`42 passed`。
- [ ] 尚未实现 registry、CLI、artifact envelope/schema 或任何新审计规则；这些留给后续日期。

## Day 16 验收进度

- [x] 新增静态 `RuleDefinition` registry，包含 rule ID、函数、maturity、required artifacts 和 default-enabled 标记。
- [x] 默认 `audit()` 从 registry 获取 TIME003、SPLIT002、TIME002；显式 `rules=` 仍可完全覆盖该集合。
- [x] FUTURE001、FIT001 已注册但默认关闭，避免普通审计在缺 trace 时自动运行。
- [x] 新增 registry 列表、默认集、experimental 默认关闭与显式覆盖测试。
- [ ] 未引入动态插件发现、第三方扩展、配置系统或新审计规则。

## Day 17 验收进度

- [x] 冻结并实现 v1 artifact envelope：version、artifact_type、coverage、producer、records。
- [x] input_lineage、transform_trace、split manifest 均迁移到 envelope；原有记录级检测条件不扩展。
- [x] complete、partial、not_applicable 与缺 artifact 映射到明确 RuleResult 状态。
- [x] 新增 envelope 解析与缺 artifact 不为 clean 的测试；pytest：`50 passed`。
- [ ] 未实现 OpenLineage、MLflow、数据血缘服务、图数据库、外部 artifact 文件加载或新规则。

## Day 19 验收进度

- [x] 实现 experimental `TSFM001`，只读取 `adapter_consumption_trace`。
- [x] 检查 past-observed 进入 known-future channel、target 进入 future channel，以及其他明确 role/channel 冲突。
- [x] 新增 fake adapter clean/invalid JSON fixture 与缺 trace 的证据不足测试。
- [x] 在 registry 注册 TSFM001，保持默认关闭。
- [x] pytest：`53 passed`。
- [ ] 未接入 Chronos、TimesFM、MOMENT 或任何真实模型；未实现性能评估、注意力检查、真实来源验证或 TSFM002。

## Day 20 验收进度

- [x] 实现 experimental `TSFM002`，只读取 `adapter_consumption_trace`。
- [x] 检查声明未消费、dropped-input 声明矛盾、context/static 长度不匹配和 known-future 长度不足 horizon。
- [x] 新增 clean、dropped-input、length-mismatch fixture 与缺 trace 测试。
- [x] 在 registry 注册 TSFM002，保持默认关闭。
- [x] pytest：`58 passed`。
- [ ] 未接入真实 TSFM、模型训练、性能/attention 分析、现实可获得性检查、角色/通道检查或跨模型信息集比较。

## Day 21 验收进度

- [x] 实现 experimental `TSFM003 — INFORMATION_SET_PARITY`，只读取 `adapter_consumption_trace`。
- [x] 以显式 `comparison_id` 分组，比较不同 `model_id` 的实际 consumed target、past-observed context、known-future、static、context length 与 horizon。
- [x] 新增 clean、不一致和缺 trace 三类最小测试；缺少或 partial 证据返回 `INSUFFICIENT_INPUT`，不表示公平。
- [x] 在静态 registry 注册 TSFM003，保持默认关闭；未接入真实模型或性能评价。
- [x] pytest：`61 passed`；Ruff、mypy 通过。
- [ ] 不检查模型性能、attention、复杂度、训练预算、现实可获得性、trace 完整性或模型内部变量利用。

## Day 22 v0.1 发布范围冻结

- [x] 冻结 v0.1 的 8 条实现规则：TIME002、TIME003、SPLIT002、FUTURE001、FIT001、TSFM001、TSFM002、TSFM003。
- [x] 确认三组相邻边界无职责重复：TIME002/FUTURE001、TIME003/SPLIT002、TSFM001/002/003；它们依赖不同的显式证据。
- [x] 冻结保留能力：spec-first API、RuleResult、静态 registry、artifact envelope 与四类本地 evidence artifact。
- [x] 冻结明确不做：通用数据质量、benchmark/leaderboard、自动因果发现、自动修复、真实 TSFM 训练、动态插件与外部血缘服务。
- [x] Day23–30 仅允许测试、示例、CLI、报告、打包、CI、文档与发布演练；不新增规则或修改既有检测逻辑。
- [ ] 规则 maturity：8 条仍是 experimental。稳定性提升必须以 Day23–28 的端到端、干净环境、CI 与限制审计证据为依据，而非自动发生。

## Day 23 冻结规则测试收敛

- [x] 新增 `tests/test_v01_rule_matrix.py`，通过公共 `audit()` 入口对 8 条冻结规则运行 clean 与故意错误的成对回归检查。
- [x] 新增 `docs/mutation_matrix_v0.1.md`：逐条记录注入问题、期望 rule id、证据来源和不应误报的边界。
- [x] 对 artifact 规则确认缺 evidence 返回 `INSUFFICIENT_INPUT`；TIME002/TIME003 的 data 缺失行为已由各自单元测试覆盖，不伪装为 clean。
- [x] 新补边界：TSFM003 的单模型 comparison 返回 `NOT_APPLICABLE`，不误报为跨模型信息集不公平。
- [x] 新矩阵测试：`4 passed`；全套验证待本日最终质量检查。
- [ ] 剩余发布前覆盖缺口：file-backed clean/leaky 示例、CLI/退出码、Windows 干净安装、CI、真实小流程验证、trace 自报完整性和真实 TSFM 兼容性均留给后续冻结日程；不以新增规则解决。

## Day 24 CLI、报告与退出码

- [x] 新增最小 console script：`causaltslint audit CONFIG [--data DATA.csv]`；兼容 data-first `causaltslint audit DATA.csv --spec CONFIG`。
- [x] CLI 只加载显式 YAML、CSV 和固定名称的 JSON artifact，调用现有 `audit()`；可用重复 `--rule RULE_ID` 从静态 registry 选择已注册规则。
- [x] 支持 JSON（stdout 默认）或 Markdown（`--format`）报告，以及 `--output PATH` UTF-8 写出；报告保留 rule id、status、findings、missing artifacts、summary。
- [x] 退出码冻结：只有全部 PASS/NOT_APPLICABLE 为 0；任意 FAIL/INSUFFICIENT_INPUT 为 1；命令行使用错误为 2。
- [x] 新增 CLI JSON、Markdown、data-first、FAIL 和 INSUFFICIENT_INPUT 测试。为避开本机受限 pytest 临时目录，测试使用仓库内固定 fixture 与 write mock。
- [x] 最终验证：实际 editable console script 在 clean fixture 输出 Markdown/PASS；`pytest` 为 `69 passed`，Ruff、mypy 与 `git diff --check` 通过。
- [ ] 待 Day25：从新建 Windows venv 安装 wheel 后运行实际 console script；Day24 不把 editable 环境当作干净安装证明。

## Day 25 Windows 干净环境安装验证

- [x] 使用开发 `.venv` 构建 `dist/causalts_lint-0.1.0.dev0-py3-none-any.whl` 与 sdist；构建成功。
- [x] 创建独立 clean venv，从 wheel 安装，不使用 editable install；`pip show` 的安装位置为该 venv 的 `Lib\site-packages`。
- [x] 新 venv 的 `causaltslint.exe` 可发现并可运行；clean CSV + split evidence 输出 3 条 PASS、0 findings，`pip check` 为 `No broken requirements found.`。
- [x] 记录 editable 与 wheel 的差异、PowerShell 路径/activation 注意事项；验证 venv 已保留供所有者复查，未直接删除任何文件。
- [x] 开发环境回归：`pytest` 为 `69 passed`，Ruff 与 mypy 通过，`git diff --check` 无错误（仅既有 LF→CRLF 提示）。
- [ ] 剩余发布门：同机 pip 缓存不等于另一台全新 Windows 机器；尚未验证正式 clean/leaky examples、实际 Markdown `--output` 文件写出、CI、release metadata 和 wheel 的跨 Python 版本安装。

## Day 26 发布前一致性审查

- [x] 将 `examples/clean` 与 `examples/leaky` 整理为各自自包含的 spec、CSV 和 split-manifest evidence；clean 默认审计通过，leaky 默认审计确定触发 `TIME002`。
- [x] 修正 leaky 示例的 schema 无效负 lag，使其成为可运行的运行时可见性反例；未弱化任何检测条件。
- [x] 明确默认 CLI registry 仅为 `TIME003`、`SPLIT002`、`TIME002`；其余冻结规则均为显式 `--rule` 选择的 experimental 规则。
- [x] 对齐 README、CLI 文档和示例的四种 status/退出码语义；`INSUFFICIENT_INPUT` 始终为非零且不表示 clean。
- [x] 新增实际 Markdown `--output` 写出回归和自包含 clean/leaky example CLI 回归；不使用受限的 pytest 临时目录。
- [x] 质量审查发现：console script 与 public API 已可用；`LICENSE`、`CONTRIBUTING.md`、`CITATION.cff` 仍不存在，NetworkX 目前未被源代码导入，CI 与跨版本干净安装仍未完成。
- [ ] 不进入发布：Day27–30 仍需处理 CI、许可证/贡献/引用元数据、依赖最小化复核、隐私检查与仅经授权的 release 演练。

## Day 27 元数据与依赖审查

- [x] 新增 Apache-2.0 `LICENSE`、`CONTRIBUTING.md` 与 `CITATION.cff`；引用文件的姓名仍为明确 TODO，占位不含虚构 ORCID。
- [x] README 现包含开发安装、本地 wheel 安装、CLI、测试、贡献与引用入口；能力边界保持为基于声明和运行证据的信息流审计。
- [x] 更新元数据后的 wheel 已成功构建到保留的 Day25 验证目录，构建日志确认 wheel 包含 `dist-info/licenses/LICENSE`。
- [x] 审查 runtime/dev/build dependencies：pandas 与 PyYAML 有当前用途；pytest/Ruff/mypy/types-PyYAML/build/setuptools 分别有测试、静态检查或构建用途。
- [x] 证据表明 NetworkX 只存在于配置/历史依赖记录，未被 source 或 tests 使用；建议经所有者确认后在最终 release build 前移除，而 Day27 不直接删除。
- [ ] 未完成发布门：CI、最终依赖移除后的重建/Windows 验证、跨机器安装、作者姓名替换、隐私检查与明确授权后的 remote/release 流程。

## Day 28 依赖最小化、重新打包与 CI 准备

- [x] 经所有者确认后从 runtime dependencies 移除 NetworkX；`src` 与 tests 没有 NetworkX 引用。v0.1 不做自动因果发现、DAG 图计算或 d-separation。
- [x] 新建轻量 Windows GitHub Actions 配置：Python 3.11/3.12 仅运行 pytest、Ruff、mypy；不下载模型、不用 GPU、不运行 benchmark。
- [x] 通过 `MANIFEST.in` 构建移除依赖后的最终 sdist 与 wheel；wheel metadata 不含 NetworkX，wheel 含 Apache-2.0 `LICENSE`，sdist 含 LICENSE、CONTRIBUTING、CITATION，console-script 元数据为 `causaltslint = causaltslint.cli:main`。
- [x] 新建并保留最终 clean venv；从最终 wheel 安装后 `pip check` 通过，clean example exit 0，leaky example exit 1 且触发 `TIME002`。
- [x] 开发环境回归：pytest `72 passed`，Ruff、mypy 通过。
- [ ] 剩余发布门：CI 尚未在 GitHub 实际运行；CITATION 作者 TODO、跨机器验证、隐私审查、最终版本号、GitHub remote/push/release 授权仍待所有者处理。

## Day 29 本地发布演练与公开前审查

- [x] 扫描 README、docs、examples、tests、workflow、元数据和账本后，发现并脱敏历史日志中的本机绝对路径、Windows 用户目录、用户名和临时环境标识；复扫未发现此类公开文本。
- [x] v0.1 定位、README 和元数据一致：evidence-bound information-flow audits for causal time-series and TSFM experiments；未宣传自动因果发现、性能提升、真实因果结论、完整 MLOps 或 benchmark 平台。
- [x] Day29 sdist/wheel 构建成功；最终 sdist 包含 README、LICENSE、CONTRIBUTING、CITATION，wheel 包含 LICENSE 和 `causaltslint` console script。
- [x] 已独立安装环境复验 CLI：clean example exit 0，leaky example exit 1；开发环境 pytest `72 passed`、Ruff、mypy 通过。
- [x] 只读检查本地 `.git/config`：没有 remote 段；未执行 add、commit、remote、push、建仓库或 release。
- [ ] 发布阻塞项：所有者必须替换 `CITATION.cff` 作者 TODO；首次 push/remote 需明确授权；GitHub Actions 尚未实际运行；仍建议另一台 Windows 机器复验、审阅最终版本号与公开文本。

## Day 30 v0.1.0 最终演练与答辩准备

- [x] 将 `pyproject.toml`、公共 `__version__` 与 `CITATION.cff` 同步为正式 `0.1.0`；引用作者已由所有者填写，README 移除过期 TODO 表述。
- [x] 最终 checklist 通过：README、LICENSE、CONTRIBUTING、CITATION、MANIFEST、examples、CLI、CI workflow 均存在且与实验性 evidence-bound 定位一致。
- [x] 最终 `0.1.0` sdist/wheel 构建成功；独立 wheel 安装环境显示 `causaltslint.__version__ == "0.1.0"`，clean exit 0，leaky exit 1，`pip check` 通过。
- [x] 最终开发环境质量检查：pytest `72 passed`，Ruff、mypy 通过；版本 smoke test 已从旧 dev 版本断言同步为 release 版本断言。
- [x] 完成答辩叙事与边界复核：规则通过仅说明给定声明/运行证据未触发规则，不证明真实因果、无泄漏、模型性能或完整公平性。
- [ ] 公开发布仍待所有者授权：本地无 remote、未 commit、未 push；首次 GitHub Actions 需要远端运行并人工观察，建议再做一台 Windows 机器复验。
