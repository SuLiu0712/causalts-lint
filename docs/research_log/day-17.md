# Day 17 — minimal artifact envelope

日期：2026-08-02

## 今日目标

为运行证据冻结统一、可本地解析的 artifact envelope，使规则能区分证据不存在、证据不完整和证据明确不适用。

## 完成内容

- 新增 `ArtifactEnvelope(version, artifact_type, coverage, producer, records)` 与显式 parser。
- coverage 固定为 `complete`、`partial`、`not_applicable`。
- `input_lineage`、`transform_trace`、`split_manifest` 已迁移至该外壳；各自原有 records payload 和记录级检测保持独立。
- 缺 artifact 返回 `INSUFFICIENT_INPUT`；partial 同样不能产生 clean 结论；not_applicable 仅在 records 为空时返回 `NOT_APPLICABLE`。
- 若 partial artifact 中已发现 ERROR，规则优先报告 `FAIL`，避免已证实违规被证据不完整状态掩盖。

## 设计选择

- envelope 只定义元数据与 records 入口，不试图统一三类 records 的内部领域语义。
- split manifest 的 records 是原有 split payload mapping；lineage 和 transform trace 的 records 是记录列表。该差异被显式文档化，不通过隐式转换掩盖。
- producer 是可审计来源标签，不代表外部身份认证、软件供应链证明或完整运行血缘。

## 测试证据

- complete envelope 可解析并读取 producer/coverage。
- partial 与 not_applicable coverage 可辨识。
- 缺 input_lineage 时，FUTURE001 为 `INSUFFICIENT_INPUT`，报告不 clean。
- 项目 `.venv`：`50 passed`。

## 未做与边界

- 未新增审计规则、动态插件、CLI 或 artifact 文件加载。
- 未接入 OpenLineage、MLflow、数据库、图数据库或任何远程 provenance 服务。
- envelope 不能证明 producer/coverage 声明真实，也不能发现未记录的 pipeline 步骤。
