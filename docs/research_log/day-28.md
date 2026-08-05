# Day 28 — 依赖最小化、重新打包与 CI 准备

## 今日目标

在不增加规则、不改变既有审计逻辑、也不创建 GitHub remote/push/release 的条件下，移除确认不需要的 NetworkX，并重新验证可分发产物和独立 Windows 安装。

## NetworkX 移除与因果边界

所有者已确认 v0.1 不做自动因果发现、DAG 图计算或 d-separation。NetworkX 不被当前 `src` 或 tests 导入，也不被冻结规则使用，因此从 `pyproject.toml` runtime dependencies 移除。历史 Day2 依赖/许可证记录保留以说明当时决策，不代表最终发布依赖。

这不扩大工具的因果能力：CausalTS-Lint 仍只审计用户声明和运行证据的一致性，不自动得出真实因果结论。

## 发布产物验证

- 首次构建发现 sdist 只自动包含 LICENSE，未包含 CONTRIBUTING/CITATION；未覆盖或删除该产物，而是新增 `MANIFEST.in`，在单独保留的本地目录成功重建最终 sdist 与 wheel。
- 检查 wheel metadata：没有 NetworkX；`causaltslint = causaltslint.cli:main` entry point 存在；Apache-2.0 LICENSE 在 wheel 的 `dist-info/licenses` 中。
- 检查最终 sdist：根目录包含 LICENSE、CONTRIBUTING.md、CITATION.cff；最终 wheel 包含 LICENSE。
- 新建并保留最终 clean venv，从最终 wheel 安装；安装只解析 pandas、PyYAML 及其传递依赖，不安装 NetworkX。
- 独立 venv 中 `pip check` 通过；clean example 三条默认规则 PASS、exit 0；leaky example 的 TIME002 FAIL、exit 1。

## CI 状态

新增 `.github/workflows/ci.yml`，目标是 Windows Python 3.11/3.12。每个 job 只运行 editable dev install、pytest、Ruff 与 mypy。不访问模型、GPU 或 benchmark。由于没有 remote 且本日不允许 push，工作流尚未在 GitHub 实际执行。

## 本地质量结果与剩余风险

- pytest：`72 passed`
- Ruff：通过
- mypy：通过

剩余发布风险：CI 尚无远端运行证据；CITATION 作者仍为 TODO；尚未进行另一台机器的安装、隐私/敏感内容最终审查、最终版本号确定与公开发布授权。没有删除旧 venv 或构建产物。
