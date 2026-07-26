# Day 1 — 项目骨架、范围冻结与收尾

日期：2026-07-26

## 今天完成了什么

- 确认 v0.1 是研究契约检查器，不做完整因果发现、PIT 数据构建或 TSFM 评测平台。
- 创建独立本地 Git 仓库；未配置 remote，未公开 push。
- 建立最小 `src` layout、`pyproject.toml`、README 与 pytest smoke test。
- 迁入已审核、可公开的项目账本；没有迁入 Notebook、图片、原始 DOCX、密钥或私人数据。
- 核心包没有运行依赖；pytest 仅作为开发 extra。

## 我逐段审计了什么

1. `pyproject.toml`：项目名、开发版本、Python 版本下限和唯一开发 extra `pytest`。
2. `src/causaltslint/__init__.py`：只暴露 `__version__ = "0.1.0.dev0"`，没有隐藏规则、CLI 或模型调用。
3. `tests/test_smoke.py`：只断言安装后的包可导入且版本匹配；它不是功能规则测试。
4. README 与 AGENTS：明确声明 Day 1 没有 audit rule、CLI、YAML 解析或 adapter，且不声称真实因果。

## 验收命令与结果

| 命令/检查 | 结果 | 解释 |
|---|---|---|
| `python -m pip install -e ".[dev]"` | 通过 | editable install 成功 |
| `python -m pytest -q -p no:cacheprovider` | 通过：`1 passed in 0.01s` | 包可导入；禁用无关缓存以绕过本机权限 warning |
| `python -m pip check` | 通过 | 无损坏依赖 |
| `python -m compileall -q src` | 通过 | Python 源码可编译 |
| `python -m pytest tests/e2e -q` | 不可用 | Day 23 才创建 e2e 示例 |
| `python -m mypy --version` | 不可用 | Day 27 才配置类型检查 |
| `python -m causaltslint audit ...` | 不可用 | Day 24 才实现 CLI；Day 1 不伪造 audit 命令 |

## 规则、误报与因果边界

- 今日新增/实现规则：0；故意破坏测试：0；稳定规则：0/8。
- 因此没有可测的规则误报、漏报或报警准确率；不能把 smoke test 说成“发现了泄漏”。
- 代码与 README 未出现“发现真实因果”或等价承诺；项目只计划检查用户声明与可复现证据的一致性。

## 不滚入明天的内容

- 不把 e2e 示例、CLI、mypy、真实 Chronos 或任何规则塞进 Day 2。
- Day 2 只做最小依赖、准确版本、许可证和开发工具链决策。

## 建议的本地提交信息

```text
chore: initialize local package skeleton and record Day 1 evidence
```
