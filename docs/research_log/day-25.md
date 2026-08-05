# Day 25 — Windows 干净环境安装验证

日期：2026-08-05  
状态：完成；当天未新增功能或修改规则逻辑

## 验证步骤与结果

1. 在开发环境运行 `python -m build --no-isolation`，生成：
   - `dist/causalts_lint-0.1.0.dev0-py3-none-any.whl`
   - `dist/causalts_lint-0.1.0.dev0.tar.gz`
2. 创建独立 Windows clean venv。
3. 用该 venv 的 Python 安装 wheel，而不是 `pip install -e .`。
4. `pip show causalts-lint` 显示 package 位于新 venv 的 `Lib\site-packages`；`pip check` 输出 `No broken requirements found.`。
5. 用新 venv 的实际 `causaltslint.exe` 运行 clean CSV、spec 与 split artifact，生成 Markdown report：TIME003、SPLIT002、TIME002 全为 PASS，findings 为 0，退出码为 0。
6. 开发环境回归：`pytest -q` 为 69 passed；Ruff、mypy 和 `git diff --check` 通过（仅既有 LF→CRLF 提示）。

验证 venv 被保留，未直接删除；它可用于所有者手工复查本次安装结果。

## editable install 与 wheel install 的区别

- 开发环境的 `pip install -e .` 指向仓库 source。源文件变化会立即影响 import 与 console script，适合开发，但不能证明 wheel 内容完整。
- 本次 wheel install 把构建产物安装到独立 venv 的 `site-packages`。它验证 package discovery、依赖声明、console-script entry point 和运行时 import 不依赖 editable link。
- 本次 build 使用 `--no-isolation`，以避免为 build 环节再次下载工具；这不影响后续 wheel 安装的非 editable 性质，但 Day29 仍应在发布流程中复查构建隔离与发布 artifact。

## PowerShell 注意事项

1. 路径含空格或中文时，用引号和 call operator：

   ```powershell
   & ".\clean-venv\Scripts\causaltslint.exe" audit data.csv --spec causal_ts.yaml
   ```

2. 激活 venv 不是必须的；直接调用 venv 中的 `python.exe` 或 `causaltslint.exe` 可绕过 `Activate.ps1` 的 execution-policy 问题。
3. 若要激活，先使用 `Set-ExecutionPolicy -Scope Process Bypass`，只影响当前 PowerShell 进程；不要修改系统级策略。
4. artifact 路径含空格时，将整个 `NAME=PATH` 参数加引号，例如 `--artifact "splits=$artifactPath"`。

## 剩余发布风险

- 验证发生在同一台机器且依赖来自 pip cache，未覆盖另一台 Windows 主机、无缓存或网络受限安装。
- 目前使用的是测试 clean fixture，正式可发布的 clean/leaky example、实际 `--output` 写文件和跨 Python 版本安装仍待后续日期验证。
- CI、GitHub Actions、release metadata、隐私审计、许可证复核与公开发布均未执行。
