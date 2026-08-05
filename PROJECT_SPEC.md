# CausalTS-Lint 项目规格（v0.1 范围确认版）

最后更新：2026-07-26  
状态：**v0.1 方向已确认；允许建立最小骨架，禁止在 Day 7 前扩张规则类别**

## 1. 一句话定位

CausalTS-Lint 是面向因果时序和 TSFM 研究管线的**声明式研究契约检查器**：它读取研究者显式提供的变量可见时间、时间切分、因果图、调整集和模型输入记录，用确定性规则检查未来信息泄漏及这些声明之间的不一致。

它不替代预测评测库、point-in-time 数据构建工具、因果发现算法或预训练污染检测器。

## 2. 为什么需要收紧原始定位

2026-07-26 的轻量核查发现，`tsauditor`、Timefence、Leakage Buster、LeakLens、leaklint 等已经覆盖了大量通用时间泄漏、可见时间、切分、报告和 CI 功能；Causal-Audit 已覆盖时序因果发现前的假设风险审计。直接实现“统一时序泄漏审计器”有明显重复建设风险。

所有者已接受收窄定位。v0.1 的差异化集中在三个接缝：

1. **动态 DAG 与调整集的时间语义**：检查用户声明的 lag、同时性、后处理变量、碰撞点和结果后可见变量。
2. **TSFM 输入契约与适配器消费记录**：检查变量角色、预测时可见性、长度，以及适配器是否丢弃或重分类变量。
3. **跨模型信息集等价性**：在声称公平比较时，验证各模型真正收到的变量、时间范围与已知未来信息一致。

通用时间排序、重复时间戳等能力只保留支撑上述契约的最小规则，不作为 novelty。与 `tsauditor`、Timefence 的重叠必须在 `NOVELTY_LEDGER.md` 中逐条维护。

## 3. 用户与核心用例

目标用户是正在做因果预测、时序因果推断或 TSFM 对比实验的研究人员。

核心用例：

- 在提交实验或论文结果前，对 `data + spec + split/trace` 做可复现审计。
- 在 pytest/GitHub Actions 中阻止未来信息泄漏或不公平模型比较。
- 用故意错误的 fixture 证明规则确实会报警。
- 生成 JSON 和 Markdown 报告，供研究日志与代码审查使用。

## 3.1 仓库边界

- 正式项目使用新的本地 `causalts-lint` 仓库。
- `causal-tsfm-summer` 继续保存学习 Notebook、图片和个人练习，不改造成正式包仓库。
- 只有经过整理、测试、隐私检查且适合公开的内容，才允许迁移到正式仓库；不搬运原始学习文档。
- 当前阶段只创建本地仓库；未经所有者再次明确确认，不创建公开 GitHub 仓库、不配置公开 remote、不 push、不发布。

## 4. v0.1 必须完成

### 4.1 包与接口

- 可用 `pip install .` 安装的 Python 包，包名暂定 `causaltslint`。
- 一个主入口：`audit(data, spec, artifacts=None) -> AuditReport`。
- CLI 镜像 Python API：
  - `causaltslint audit data.csv --spec causal_ts.yaml`
  - `causaltslint check-splits splits.json --spec causal_ts.yaml`
  - `causaltslint stress-test manifest.yaml --spec causal_ts.yaml`
- JSON/Markdown 报告；按严重度返回稳定非零退出码。
- `Finding` 至少包含 `rule_id`、`severity`、`message`、`evidence`、`affected_time_range`、`remediation`。

### 4.2 声明式规范

`causal_ts.yaml` 至少表达：

- 时间列、target、prediction_time、cutoff、horizon；
- treatment、outcome、adjustment_set；
- 变量角色；
- `past_observed`、`known_future`、`static`；
- `availability_lag` 或 `available_at`；
- `allowed_lags`；
- 可选候选 DAG；
- 可选的 split manifest、transform fit trace、adapter consumption trace。

规范必须拒绝歧义。例如同一变量不能同时是 `past_observed` 和 `known_future`。

### 4.3 规则

- Day 7 冻结规则类别；发布时至少 8 条规则达到“稳定”。
- 当前候选共 13 条，详见 `RULE_CATALOG.md`；Day 7 至少冻结 8 条，其余可降为 experimental 或删除。
- 每条稳定规则必须有一个通过正例和一个失败反例。
- 规则只依据显式输入和可复现计算，不依赖 LLM 判断。

### 4.4 证明性材料

- 至少 12 个故意错误 fixture。
- `examples/clean` 与 `examples/leaky` 两个端到端示例。
- 5 类主动压力测试：future-target canary、时间反转、placebo intervention、变量时间平移、regime shift。
- 一个轻量 Chronos 示例：
  - 核心 CI 使用 fake adapter，不下载模型；它只验证接口契约、审计规则和测试稳定性；
  - 可选真实 smoke test 使用官方模型表中的 `autogluon/chronos-2-small`（28M），只验证 Chronos 接口兼容性；
  - fake adapter 的结果不得作为真实模型预测或实验结果展示；
  - 真实 smoke test 不进入核心 CI 的通过门，不得让 Windows CPU 安装依赖 GPU。
- 至少一个专门阻止未来泄漏的 CI 测试。

### 4.5 发布质量

- Windows 11 CPU + CPython 3.11/3.12。
- `pytest`、类型检查、构建检查、Windows CI 通过。
- README、CONTRIBUTING、LICENSE、CITATION.cff。
- LICENSE 暂定 Apache-2.0；`CITATION.cff` 作者写为 `TODO: owner to fill`，暂不写 ORCID。
- 干净环境一条命令重跑核心示例。
- GitHub Release v0.1；此动作必须在所有者明确确认后执行。

### 4.6 拟议直接依赖与许可证门

下表是 2026-07-26 对**拟议**直接依赖官方许可证文件的初筛；具体版本尚未锁定。

| 组 | 直接依赖 | 官方许可证 | 与 Apache-2.0 的初步判断 | v0.1 用途 |
|---|---|---|---|---|
| core | pandas | BSD-3-Clause | 兼容 | 表格与时间列处理 |
| core | PyYAML | MIT | 兼容 | 读取 `causal_ts.yaml` |
| core | Pydantic | MIT | 兼容 | 严格规范与报告类型；Day 2 决定是否保留 |
| core | NetworkX | BSD-3-Clause | 兼容 | 候选 DAG 的最小图检查 |
| optional `chronos` | chronos-forecasting | Apache-2.0 | 兼容 | `autogluon/chronos-2-small` 真实 smoke test |
| dev | pytest | MIT | 兼容 | 测试 |
| dev | Ruff | MIT | 兼容 | lint/format |
| dev | mypy | MIT | 兼容 | 类型检查 |
| dev | build | MIT-style | 兼容 | wheel/sdist 构建 |

约束：

- Python 标准库 `argparse`、`dataclasses` 不算外部依赖。
- Day 2 以“能删除就删除”为原则冻结最小直接依赖；未实际采用的包不进入 `pyproject.toml`。
- 以上不是法律意见，也不替代版本级审计。Day 22 冻结版本后，必须复核准确版本、许可证文本、NOTICE 要求、传递依赖和模型权重/模型卡许可。
- 任一新增直接依赖必须在合并前补入本表；许可证不清楚时不得进入 release。

## 5. 可选

- 第 9–12 条候选规则若未达到稳定标准，可降为 experimental。
- HTML 报告、SARIF。
- Darts、fev、TimesFM、MOMENT 适配器。
- 与 Feast/Timefence/tsauditor 的导入或互操作示例。
- v0.1 后评估向 tsauditor/Timefence 提供适配器或 Pull Request。
- 自动修复建议的机器可读格式；不自动改数据。
- 更丰富的 DAG 格式和图可视化。
- 性能优化与 Polars 支持。

## 6. 明确不做

- 不重写完整因果发现算法。
- 不训练基础模型。
- 不自动判断现实世界中的真实因果。
- 不把 Granger、PCMCI、注意力或 LLM 输出升级为因果事实。
- 不解决所有 TSFM 预训练污染；该问题由 TSFMAudit 等专门工具处理。
- 不构建 point-in-time 特征存储或数据集构建器；优先与 Feast/Timefence 互操作。
- 不做通用异常检测、漂移监控或全功能数据质量平台。
- 不支持所有数据格式、模型和图格式。
- 不为演示堆入 Spark、数据库、Web 服务或大型可视化依赖。

## 7. 真值边界

本工具能保证的是：“给定用户声明和提供的运行证据，规则发现了某个可证明的不一致。”

本工具不能保证：

- 声明本身真实或完整；
- 用户未提供的处理步骤不存在泄漏；
- 候选 DAG 是真实因果图；
- 调整后效应可由现实数据无偏识别；
- TSFM 未在预训练中见过评测数据；
- 未报警就代表研究结论正确。

## 8. API 方案比较

### 方案 A：Spec-first 单入口

```python
from causaltslint import audit

report = audit(
    data="data.csv",
    spec="causal_ts.yaml",
    artifacts={
        "splits": "splits.json",
        "transforms": "transform_trace.json",
        "adapter": "adapter_trace.json",
    },
)
report.write_json("audit.json")
report.write_markdown("audit.md")
report.raise_for_severity("error")
```

优点：

- 与 CLI 一一对应，学习成本低；
- 端到端测试容易；
- 可以先用纯函数实现规则，不暴露复杂框架；
- 适合 30 天和本科阶段维护。

缺点：

- 第三方规则注册和增量执行不够灵活；
- `artifacts` 的 schema 必须设计清楚。

### 方案 B：显式 AuditSession + 规则组合

```python
from causaltslint import AuditSession
from causaltslint.rules import TimeRules, CausalRules, TSFMRules

session = AuditSession.from_files(
    data="data.csv",
    spec="causal_ts.yaml",
    splits="splits.json",
)
report = session.run([
    TimeRules(),
    CausalRules(),
    TSFMRules(),
])
```

优点：

- 容易选择规则组、缓存中间结果和扩展第三方规则；
- 对后续多模型、多数据源审计更自然。

缺点：

- 容易过早引入生命周期、注册表和插件抽象；
- API 表面积更大，测试矩阵和文档负担更重；
- 对 v0.1 的核心价值没有直接增益。

### 已选方案

采用**方案 A**。内部规则保持类似 `check(context) -> list[Finding]` 的纯函数；只有当出现两个真实外部扩展需求后，再公开 Session/插件接口。Day 7 冻结具体字段和行为，不重新讨论是否改成 Session/插件框架。

## 9. 最小规范草图

```yaml
version: 1
time:
  column: timestamp
  prediction_time: "2026-01-01T00:00:00Z"
  cutoff: "2025-12-31T23:59:59Z"
  horizon: 24

target: demand

variables:
  demand:
    role: target
    covariate_type: past_observed
    allowed_lags: [1, 24, 168]
  temperature_forecast:
    role: covariate
    covariate_type: known_future
    available_at: forecast_issue_time
  measured_temperature:
    role: covariate
    covariate_type: past_observed
    availability_lag: "15m"

causal:
  treatment: policy
  outcome: demand
  adjustment_set: [holiday]
  dag:
    edges:
      - {from: holiday, to: policy, lag: 0, provenance: domain_assumption}
      - {from: policy, to: demand, lag: 1, provenance: domain_assumption}

comparison:
  require_equal_information_sets: true
```

## 10.1 Day 7 审计可靠性边界

CausalTS-Lint 的可靠性定义是**实验过程可靠性审计**：在给定显式规范、数据和运行证据时，检查时间切分可靠性、信息集合法性、评测公平性和因果时间约束一致性。

它不负责模型性能排名、预测效果评价或现实世界真实因果结论判断。validation window 属于 evaluation protocol，由 split manifest 声明；缺失时必须显式声明 `evaluation_mode=train_prediction`。

## 10. 已确认决策与剩余发布门

已确认：

- 收窄为变量可见时间、未来信息泄漏、时间切分与因果契约一致性审计；
- 创建独立 `causalts-lint` 本地仓库；
- 核心 CI 使用 fake adapter，可选真实 `autogluon/chronos-2-small` smoke test；
- LICENSE 暂定 Apache-2.0；
- 2026-07-26 是 Day 1。

仍需所有者在相应日期确认：

- Day 2：最终最小直接依赖及准确版本；
- Day 7：公开 API 字段和至少 8 条 stable 规则类别；
- Day 22：最终实验、示例、依赖和发布范围；
- Day 27 前：`CITATION.cff` 的作者名；ORCID 可继续省略；
- Day 30：是否创建/公开 GitHub 仓库并发布 v0.1。
