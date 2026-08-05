# 决策日志

## D-001：不覆盖现有学习产物

- 日期：2026-07-26
- 状态：已决定
- 决策：把现有 README、Notebook 和 `reports/notes` 视为用户资产；规划阶段只新增文件。
- 原因：工作区存在未提交修改，重写会混淆学习记录和新项目。

## D-002：所有公开动作需要再次确认

- 日期：2026-07-26
- 状态：已决定
- 决策：不创建远程仓库、不 push、不发布、不上传原 DOCX 或密钥。
- 原因：用户明确要求。

## D-003：从“统一时序审计工具”收窄为“研究契约检查器”

- 日期：2026-07-26
- 状态：已决定
- 决策：不与 tsauditor/Timefence 等正面竞争通用泄漏检测和数据构建；重点检查动态 DAG/调整集、TSFM 变量角色、适配器消费记录和跨模型信息集。
- 原因：轻量 landscape review 发现高度重叠。
- 复核触发：所有者不同意，或发现现有工具已完整覆盖上述三个接缝。

## D-004：v0.1 采用 spec-first 单入口 API

- 日期：2026-07-26
- 状态：提议，Day 7 冻结
- 决策：公开 `audit(...) -> AuditReport`，CLI 与之镜像；内部规则用纯函数。
- 原因：最小、可测试、容易解释，避免过度抽象。

## D-005：运行时不使用 LLM

- 日期：2026-07-26
- 状态：已决定
- 决策：规则裁决全部确定性执行；AI 只参与开发辅助和文档。
- 原因：每条报警必须可复现，不依赖口头判断。

## D-006：TSFM 作为可选依赖

- 日期：2026-07-26
- 状态：已决定
- 决策：核心 CI 使用 fake adapter；可选真实 smoke test 使用 `autogluon/chronos-2-small`（28M）。fake 只验证接口、规则和测试稳定性，不得作为真实模型实验结果。
- 原因：Windows CPU、离线测试、安装速度和模型下载稳定性。

## D-008：建立独立本地正式仓库

- 日期：2026-07-26
- 状态：已决定
- 决策：在独立本地 `causalts-lint` 目录建立 Git 仓库，Day 1 只包含可安装骨架与 smoke test；不设置 remote。
- 原因：正式项目需与学习 Notebook、图片和个人练习隔离，同时保留可公开发布的工程历史。
- 复核触发：迁移任何学习材料前，先完成整理、测试和隐私检查。

## D-009：Day 1 以最小工程闭环收尾

- 日期：2026-07-26
- 状态：已决定
- 决策：Day 1 只验收本地仓库隔离、editable install、导入和 smoke test；不提前实现规则、示例、CLI 或类型检查。
- 原因：这些能力分别已排在 Day 3–24 和 Day 27；提前补齐会挤占依赖冻结与契约设计。
- 证据：pytest `1 passed`、`pip check` 通过、`compileall` 退出 0、无 Git remote。
- 删除而非延期：不把端到端示例、CLI 审计、mypy 或规则 mutation test 滚入 Day 2；它们保留在路线图原定日期。

## D-010：Day 2 冻结最小直接依赖

- 日期：2026-07-27
- 状态：已决定
- 决策：core 使用 pandas、PyYAML、NetworkX；不引入 Pydantic。dev 使用 pytest、Ruff、mypy、build。Chronos/torch/transformers 留到 Day 17 的可选 smoke test。
- 原因：覆盖表格、YAML 和有限 DAG 检查，同时保持 Windows CPU 安装轻量、类型结构可解释。
- 复核触发：若 Day 3–7 的 schema/规则证明标准库不足，必须记录新增依赖的用途、许可证和替代方案。

## D-007：Day 22 只冻结实验和发布范围

- 日期：2026-07-26
- 状态：已决定
- 决策：Day 1 锁定定位，Day 7 冻结 API/规则类别，Day 22 只冻结最终压力测试、示例和发布内容。
- 原因：避免把项目启动推迟到最后一周。

## D-011：Day 2 采用可迁移的轻量规范结构

- 日期：2026-07-27
- 状态：提议，Day 7 冻结
- 决策：第一版 `causal_ts.yaml` 使用普通映射/列表；核心字段为 `time`, `target`, `prediction_time`, `cutoff`, `horizon`, `variables`, `causal` 和 `tsfm`。
- 原因：标准库 dataclass + 显式校验足以表达当前契约，避免在 schema 尚未稳定时引入 Pydantic 运行时依赖。
- 扩展方式：`variables[*]` 保留角色、可见时间、lag；`causal` 和 `tsfm` 使用可选嵌套块，后续可增加字段而不改变 `audit(spec, data, ...)` 入口。
- 迁移成本：若未来加入 Pydantic，主要改动在 YAML 解析/校验层、错误类型和 fixture；规则函数应继续消费内部 dataclass，因此不应重写规则语义。
- 复核触发：Day 3–7 若需要复杂联合校验、清晰的用户输入错误路径或稳定 JSON Schema，再评估 Pydantic。

建议结构（非稳定 API）：

```yaml
version: "0.1"
time:
  column: timestamp
  timezone: UTC
  frequency: 1h
target: demand
prediction_time: timestamp
cutoff: "2026-01-01T00:00:00Z"
horizon: 24
variables:
  - name: demand
    role: target
    tsfm_role: past_observed
    allowed_lags: [1, 2, 24]
  - name: temperature
    role: confounder
    tsfm_role: known_future
    available_at: timestamp
    availability_lag: "0h"
causal:
  treatment: promo
  outcome: demand
  adjustment_set: [holiday]
  dag:
    edges: [[holiday, promo], [promo, demand]]
tsfm:
  context_length: 168
  horizon: 24
  require_equal_information_sets: true
```

## D-012：Day 4 报告对象保持规则无关

- 日期：2026-07-29
- 状态：提议，Day 7 冻结
- 决策：`AuditContext` 只携带已验证 `spec`、可选 `data` 和显式 `artifacts`；`Finding` 负责单条证据；`AuditReport` 负责收集与 JSON/Markdown 输出。
- 原因：先固定可审计的数据边界和报告契约，避免把规则执行顺序、CLI 退出码或插件系统提前耦合进核心对象。
- 类型边界：`data` 使用 `object | None`，运行时可传 pandas DataFrame，但不把 pandas 类型桩变成 Python 3.11 CI 要求。
- 复核触发：Day 7 若规则需要稳定的 dataframe protocol，再单独设计窄接口。

## D-013：Day 5 采用最小默认规则序列

- 日期：2026-07-30
- 状态：提议，Day 7 冻结
- 决策：`audit(data, spec, artifacts=None, rules=None)` 默认只执行 `TIME003`；规则是 `AuditContext -> list[Finding]` 的纯函数。`rules` 参数仅作为测试/组合边界，不建立插件注册表。
- 原因：先证明 spec → context → finding → report 闭环，避免在第一条规则尚未稳定时设计复杂调度框架。
- 影响：后续规则可以按同一签名追加；Day 7 再冻结执行顺序、跳过语义和稳定规则集合。

## D-014：Day 6 冻结 fold 评测协议，独立于 TIME003

## D-015：Day 7 将 validation 纳入 split manifest

## D-016：长期观察——预测级 provenance 不进入 v0.1

- 日期：2026-08-01
- 状态：观察项，未冻结实现
- 观察：未来可能从 experiment-level 契约下钻到 prediction-level provenance，关联 forecast origin、target interval、feature availability、training label boundary 和 preprocessing trace。
- 当前承载：`spec`/split manifest 表达声明语义，`AuditContext.artifacts` 暂时承载显式 trace 引用和运行证据；不立即引入新的追踪框架。
- 后续阶段：prediction-level provenance、preprocessing trace、model input trace、output verification 分阶段评估。
- 后续阶段：prediction-level provenance、preprocessing trace、model input trace、output verification 分阶段评估。

## D-017：P0 规则按证据等级实现

- 日期：2026-08-02
- 状态：提议，规则实现前冻结
- 决策：TIME002 可在显式事件/可见时间字段上先实现；FUTURE001 默认需要 input lineage；FIT001 必须依赖 transform trace。缺少运行证据时返回 insufficient/abstain，不报告 clean。
- 原因：最终 CSV 或模型分数无法可靠重建未来输入和预处理 fit 历史；把未知当通过会破坏实验可靠性定位。
- 影响：后续 artifact schema 只为可证明证据服务，不引入通用 tracing 框架。
- 边界：没有 provenance 不能推断 clean；模型输出验证也不等于真实因果判断。

- 日期：2026-08-01
- 状态：已冻结协议边界；实现仍待后续工作日
- 决策：validation window 和 validation label window 属于 evaluation protocol，写入 split manifest，不写入 `causal_ts.yaml`。
- 缺失声明：manifest 使用 `evaluation_mode=train_prediction` 明确无 validation；若为 `train_validation_prediction`，validation 两个窗口必填。
- 合法关系：train、validation、prediction(test) 按时间顺序排列；各阶段及其 label window 不得违规重叠，purge/embargo 分别检查相邻阶段。
- 原因：validation 参与模型选择和调参，但不改变变量可见性、target 或因果契约语义。
- 影响：`SPLIT002` 扩展 validation 检查，但继续保持 experimental；TIME003 不修改。

- 日期：2026-07-31
- 状态：提议，Day 7 冻结
- 决策：split manifest 使用单 origin fold，显式记录 train/prediction/label windows、train_label_window、purge 和 embargo；`SPLIT002` 独立检查，不修改 TIME003。
- 原因：顶层 cutoff 是 spec 级训练/拟合边界，fold train_end 会随 rolling/expanding 变化；混在 TIME003 会把基础时间契约和评测协议耦合。
- 范围：trace manifest 不属于 Day6 必需产物，延期到 FIT001/adapter trace 阶段；Day6 只验证 split 声明的时间关系。
- 复核触发：Day7 冻结 manifest 字段、是否允许多 origin prediction_window，以及 stable 规则数量。
