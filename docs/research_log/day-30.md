# Day 30 — v0.1.0 最终演练与答辩准备

## 最终 release checklist

- README、LICENSE、CONTRIBUTING、CITATION、MANIFEST、runnable examples、CLI 和 Windows CI workflow 均存在。
- 版本已同步为 `0.1.0`：`pyproject.toml`、公共 `causaltslint.__version__` 与 `CITATION.cff` 一致；作者信息已由所有者填写，未添加 ORCID。
- 最终 sdist/wheel 构建成功。sdist 包含 README、LICENSE、CONTRIBUTING、CITATION；wheel 包含 LICENSE 与 console script。
- 独立 wheel 安装环境中版本为 `0.1.0`，clean example exit `0`，leaky example exit `1`，`pip check` 通过。
- pytest `72 passed`，Ruff 与 mypy 通过。

## 答辩核心叙事

**问题。** 因果时序和 TSFM 实验可能有漂亮的预测指标，却仍因不可见变量、未来输入、越界拟合、标签窗口重叠或模型比较信息集不一致而失去研究解释力。

**方法。** CausalTS-Lint 是一个 evidence-bound information-flow audit：用户以 spec 声明时间/变量/实验契约，并提供 input lineage、transform trace、split manifest 或 adapter-consumption trace 等运行证据。规则返回 PASS、FAIL、INSUFFICIENT_INPUT 或 NOT_APPLICABLE；证据缺失不会被当作通过。

**差异。** 已核查的预测评测、PIT 构建和通用时间泄漏工具解决了相邻问题。v0.1 的可验证接缝是把变量可见时间、lineage/fit evidence、TSFM adapter 实际消费/丢弃信息，以及跨模型 information-set parity 放在同一可审计证据模型中；CLI/JSON/CI 本身不是 novelty。

**边界。** 工具不自动发现真实因果、不估计因果效应、不训练或排名模型、不做完整 MLOps/benchmark，也不检测 TSFM 预训练污染。所有规则仍是 experimental；PASS 只说明给定证据没有触发该规则。

## 建议答辩结构

1. 痛点：指标好不等于实验过程可信。
2. 设计：`spec -> AuditContext -> RuleResult -> report`，并展示四种 status。
3. 规则：TIME002/TIME003/SPLIT002、FUTURE001/FIT001、TSFM001–003 的分工。
4. 证据：为什么数据本身不能证明 transform 边界或 adapter 实际消费，因而需要 artifact envelope。
5. 验证：clean/leaky example、故意错误 fixture、72 个测试、独立 wheel 安装。
6. Landscape：与 Timefence/tsauditor 的 PIT/通用泄漏能力相邻；本项目不建 PIT 引擎，重点是 evidence contracts 和 TSFM information-set checks。
7. 局限与未来：真实 adapter、外部数据流程、互操作 manifest 和经过证据积累后的规则稳定性。

## GitHub 发布前状态与剩余风险

本地仍无 remote，未 commit、未 push、未创建 release；本日不执行任何发布操作。首次 push 需所有者授权，CI 首次运行需人工观察。发布前仍建议另一台 Windows 机器复验，并对最终依赖许可与公开文本作人工复读。
