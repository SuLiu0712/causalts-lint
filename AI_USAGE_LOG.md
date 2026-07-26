# AI 使用日志

## 2026-07-26：规划、资料核查与环境审计

### AI 协助内容

- 完整抽取原学习规划的段落、表格、页眉和页脚。
- 将原学习任务映射到 CausalTS-Lint 的 30 天工程计划。
- 执行本机只读环境检查。
- 检索并比较官方论文、官方文档和官方仓库。
- 生成项目规格、路线图、规则目录、假设和决策草案。
- 在所有者确认后，建立独立本地仓库、最小 Python 包骨架和 smoke test；未生成审计规则实现。

### 人工责任仍然保留

- 最终直接依赖与准确版本。
- `CITATION.cff` 作者名、发布身份和公开时间。
- 因果 estimand、DAG 和调整集是否有领域依据。
- 每条规则的语义边界和误报/漏报取舍。
- 最终关键代码的逐段审计和复现。

### 验证方式

- 文档：按正文顺序读取 130 个段落和 21 个表格，并检查页眉页脚。
- 环境：直接运行版本、导入、硬件、磁盘、Git 和工作区状态命令。
- Landscape：优先使用论文、项目官方文档和官方 GitHub 仓库；将相邻项目写入 `NOVELTY_LEDGER.md`。
- 规划：每个关键判断写入 `DECISIONS.md` 或 `ASSUMPTION_LEDGER.md`，避免把建议伪装成事实。
- Day 1 收尾：运行 editable install、pytest、`pip check`、`compileall`、remote/文件边界检查，并将未实现的 e2e、CLI、mypy 和规则测试明确记录为延后项。

### 已发现风险

- 高度重叠工具使原定位不够独特。
- 当前项目环境适合 Notebook；Day 1 已为正式仓库建立独立开发虚拟环境。
- GitHub CLI 缺失。
- 原 DOCX 无法用 LibreOffice 渲染做分页视觉 QA；已完成结构化全文提取。
- fake adapter 与真实 Chronos smoke test 的边界必须始终写入测试和 README。

### 隐私与公开动作

- 原始 DOCX 只在本机读取，未复制进仓库、未上传。
- 未读取或输出密钥。
- 已创建仅本地的 Git 仓库；未配置 remote、未 push、未创建公开仓库或 release。

## 2026-07-26：Day 1 收尾

### Codex 生成/修改

- 生成最小包骨架、pytest smoke test、正式仓库协作约束与项目账本迁移。
- 未生成审计规则、因果图算法、TSFM 模型调用、CLI 或端到端示例。

### 所有者可独立复现

```powershell
python -m pip install -e ".[dev]"
python -m pytest -q -p no:cacheprovider
python -m pip check
```

### 审计边界

- `1 passed` 只证明可安装和可导入；不证明未来泄漏、因果调整、TSFM 兼容性或研究有效性。
- 今天没有新规则；没有 mutation-test 结果，也不存在已测得的规则误报/漏报率。
