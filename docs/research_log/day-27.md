# Day 27 — v0.1 开源元数据与依赖审查

## 今日目标

补齐开源发布前的最小许可证、贡献和引用元数据，并审查直接依赖是否与已冻结的 v0.1 实现一致。今天不增加规则、不修改审计逻辑、不创建 remote、不 push。

## 完成内容

- 新增根目录 `LICENSE`，使用 Apache License 2.0 正文，与 `pyproject.toml` 的 `license = "Apache-2.0"` 对齐。
- 新增 `CONTRIBUTING.md`，说明本项目是基于声明和运行证据的信息流审计工具，列出 Windows 本地验证、规则证据要求、隐私边界和未经所有者授权不得发布的限制。
- 新增 `CITATION.cff`。作者姓名使用明确的 `TODO` 占位，未生成姓名或 ORCID；公开发布前必须由所有者替换。
- README 现连接安装、CLI、测试、贡献、许可证和引用。它不承诺无泄漏、不声称发现真实因果，也不评价模型性能。
- 使用更新后的元数据构建 wheel 成功；构建日志确认 `LICENSE` 被包含在 wheel 的 `dist-info/licenses`。

## 依赖审查

| 依赖组 | 结论 |
|---|---|
| runtime: pandas、PyYAML | 保留：CSV/时间表格和 YAML spec 读取有当前运行时用途。 |
| runtime: NetworkX | 建议移除：仅存在于 `pyproject.toml` 和历史依赖记录，当前 `src`、tests 均没有导入；Day27 不删除，等待所有者确认。 |
| dev: pytest、Ruff、mypy、types-PyYAML | 保留：对应测试、lint、类型检查和 YAML 类型桩。 |
| build: build、setuptools | 保留：用于 wheel/sdist 构建和 no-isolation 验证。 |

该结论是工程用途审查，不是完整法律意见。现有许可证兼容性表仍需在最终依赖集与准确 wheel 元数据确定后复核。

## 仍需完成的发布门

1. 所有者填写引用作者姓名并确认版权归属。
2. 若确认移除 NetworkX，重建 wheel 并重复独立 Windows venv 安装验证。
3. 配置并验证 CI，完成跨机器/跨 Python 安装、隐私/敏感内容和最终 release 文案检查。
4. 仅在所有者明确授权后，才创建 remote、push 或发布。
