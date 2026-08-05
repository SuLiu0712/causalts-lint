# Day 2 — 最小依赖与开发工具链

日期：2026-07-27

## 目标

冻结支撑 v0.1 的最小直接依赖、开发工具和许可证记录；不实现产品功能。

## 当前决定

- core：pandas >=2.2,<3；PyYAML >=6.0,<7；networkx >=3.3,<4。
- dev：pytest >=8,<10；ruff >=0.9,<1；mypy >=1.13,<2；build >=1.2,<2；setuptools >=68,<81。
- 省略 Pydantic：先用标准库 dataclass + 显式校验。
- Chronos/torch/transformers 不进入核心安装，Day 17 再做可选 smoke test。

## 验收记录

- editable install：通过。
- pip check：通过，无损坏依赖。
- 导入检查：pandas 2.3.3、PyYAML 6.0.3、NetworkX 3.6.1。
- pytest：1 passed in 0.01s。
- Ruff：All checks passed!
- mypy：Success: no issues found in 1 source file。
- wheel：Successfully built causalts_lint-0.1.0.dev0-py3-none-any.whl。
- 实际解析版本保存在 docs/requirements-day2.lock。

## 失败与修复

- 首次安装因网络沙箱无法下载 setuptools；授权后完成。
- 首次 no-isolation 构建发现 venv 缺 setuptools；将其加入 dev/build 依赖并重新构建通过。
- setuptools 的 license table 弃用 warning 已改为 SPDX 字符串格式。

## 边界

依赖冻结不是功能实现；今天没有增加 YAML、规则、CLI 或模型代码。

## 复盘：规范与 Pydantic

当前不用 Pydantic，是因为 v0.1 的输入契约规模较小，标准库 dataclass、类型标注和显式校验更容易逐行审计，也避免在 schema 尚未冻结时增加运行时依赖。若未来加入 Pydantic，迁移集中在 YAML 解析器、嵌套模型、错误路径和 schema fixture；规则层应继续接收内部 dataclass，因此不需要重写规则本身。

当前设计支持后续 causal contract 扩展：将变量、因果和 TSFM 信息分成可选嵌套块，新增字段不会改变 `audit(...)` 入口。但这是设计假设，必须在 Day 3–7 用正反 fixture 验证。

第一版 YAML 草案见 `DECISIONS.md` 的 D-011；它包含时间列、target、预测时间、cutoff、horizon、变量角色/可见时间/lag、treatment/outcome/adjustment_set/DAG，以及 TSFM context/horizon/information-set 约束。
