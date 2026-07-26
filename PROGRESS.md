# 项目进度

最后更新：2026-07-26

## 当前状态

**Day 1 最小工程闭环已完成：独立本地仓库可安装、可导入、smoke test 通过。尚未开始审计规则实现。**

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

- [ ] Day 2：确认最终最小直接依赖和版本。
- [ ] Day 7：确认冻结的公开 API 与至少 8 条 stable 规则。
- [ ] Day 27 前：提供 `CITATION.cff` 作者名；ORCID 可省略。
- [ ] Day 30：明确授权是否创建/公开 GitHub 仓库、push 和发布 v0.1。

## 尚未开始

- [ ] 规范解析器。
- [ ] 任何审计规则实现。
- [ ] fixture、端到端示例、CI。
- [ ] 公开仓库、push、PyPI 或 GitHub Release。

## 下一步

Day 1 已通过。下一工作日进入 Day 2：逐项确认最小直接依赖、准确版本与许可证；不提前实现 YAML 解析或审计规则。
