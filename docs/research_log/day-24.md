# Day 24 — 最小 CLI、报告与退出码

日期：2026-08-05  
状态：完成；未新增规则或修改既有规则逻辑

## 今日目标

为既有 `audit()` API 添加最薄的命令行入口、JSON/Markdown 基础报告和可用于 pytest/CI 的退出码。

## 实现

- 新增 `causaltslint` console script，主命令为 `causaltslint audit`。
- config-first 调用：`causaltslint audit causal_ts.yaml --data data.csv`。
- 保留项目原先 data-first 调用：`causaltslint audit data.csv --spec causal_ts.yaml`。
- `--artifact NAME=PATH` 只接受固定的 v0.1 evidence 名称：`splits`、`input_lineage`、`transform_trace`、`adapter_consumption_trace`；JSON 内容原样交给已有 artifact/parser/rule 层。
- 未给 `--rule` 时运行现有默认 registry 集；重复 `--rule RULE_ID` 可显式选择已注册规则，不实现动态插件或 profile 系统。
- JSON 是 stdout 默认格式；`--format markdown` 生成现有 Markdown report；`--output PATH` 写 UTF-8 文件。

## 退出码

| 结果 | 退出码 |
|---|---:|
| 全部 PASS 或 NOT_APPLICABLE | 0 |
| 任一 FAIL 或 INSUFFICIENT_INPUT | 1 |
| 无效命令行参数 | 2 |

将 `INSUFFICIENT_INPUT` 设为非零是刻意设计：没有足够运行证据不是通过审计。

## 测试与环境说明

- 新增 CLI tests：默认规则 JSON 成功、data-first Markdown 写出、TIME003 失败非零、缺 data/artifact 非零。
- 首次使用 pytest 的 `tmp_path` 在本机临时目录因权限被拒绝而无法启动；改为仓库内只读 fixture，并 mock Markdown 写出。这不改变 CLI 行为，也不掩盖 Day25 仍需进行的干净环境真实文件写出验证。
- 实际 editable `causaltslint.exe` 已在 clean fixture 输出三条 PASS 的 Markdown 报告并以 0 退出；最终 `pytest -q` 为 69 passed，Ruff、mypy、`git diff --check` 通过（仅既有 LF→CRLF 提示）。
- Day24 不引入 HTML/Streamlit、benchmark、自动修复、真实 TSFM 下载或训练。

## 边界

CLI 只负责文件读取、规则选择、报告渲染和退出码。它不解析 Python pipeline、不构建 point-in-time 数据、不验证 artifact 的现实完整性，也不把 fake adapter 结果升级为真实模型实验。
