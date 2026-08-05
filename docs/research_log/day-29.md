# Day 29 — 本地发布演练与最终公开前审查

## 发布前审查结果

审查范围包括 README、docs、examples、tests、GitHub Actions workflow、CITATION、CONTRIBUTING、LICENSE、MANIFEST 和项目账本。初次扫描发现历史研究日志/账本含本机绝对路径、Windows 用户目录、用户名和临时 venv 标识；它们已被替换为通用本地描述。复扫未发现此类文本。未发现私人学习文档、密钥、个人文件名或内部调试输出进入拟公开范围。

README 与实际能力一致：项目定位为 **evidence-bound information-flow audits for causal time-series and TSFM experiments**。它明确不保证无泄漏、不做自动因果发现、不评价模型性能、不判断真实因果结论，也不是完整 MLOps 或 benchmark 平台。

## 本地 release rehearsal

- 当前 `pyproject.toml` 版本为 `0.1.0.dev0`；直接 runtime dependencies 为 pandas 和 PyYAML。
- 通过 `MANIFEST.in` 构建 Day29 sdist/wheel 成功。sdist 包含 README、LICENSE、CONTRIBUTING、CITATION；wheel 包含 LICENSE 和 `causaltslint` console script。
- 已有独立 wheel 安装环境中，`causaltslint audit` 可运行：clean example exit `0`，leaky example exit `1`。
- 开发环境验证：pytest `72 passed`；Ruff、mypy 均通过。

## GitHub 发布前状态

只读检查本地 Git 配置，未发现 remote 段。没有执行 `git add`、`git commit`、`git remote`、`git push`、创建 GitHub repository 或 GitHub release。首次 push 仍需所有者明确确认；GitHub Actions workflow 已就绪，但必须在远端首次 push 后由所有者人工观察实际运行。

## 剩余风险与人工处理

1. `CITATION.cff` 的作者仍为 TODO，必须由项目所有者填写真实姓名；ORCID 保持空缺，不能推测填写。
2. 当前版本仍是开发版本 `0.1.0.dev0`；公开 v0.1 前须确认最终版本策略。
3. CI 尚无远端运行证据；本机独立安装也不替代另一台 Windows 机器验证。
4. 依赖许可证表是工程初筛，不是法律意见；发布前仍应对最终 wheel/依赖集进行人工复核。
