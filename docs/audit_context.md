# Day 4 audit core objects

当前流程固定为：

```text
causal_ts.yaml -> load_spec -> CausalTSSpec
                              ↓
                     AuditContext(spec, data, artifacts)
                              ↓
                  TIME003 / future rule functions -> Finding
                              ↓
                       AuditReport -> JSON/Markdown
```

## `AuditContext`

- `spec`：Day 3 校验后的 frozen `CausalTSSpec`，是规则的声明来源。
- `data`：可选表格对象（通常是 pandas `DataFrame`）；类型边界保持为 `object`，避免把第三方类型桩变成 CI 要求。Day 4 不读取文件、不改变数据。
- `artifacts`：可选字典，保存 split/transform/adapter trace 等可复现运行证据；不从模型或 LLM 推断。
- `AuditContext.from_inputs(...)` 只组装对象，未来规则以 context 为唯一输入边界。

## `Finding`

每条发现包含 `rule_id`、`severity`、`message`、`evidence`、`affected_time_range` 和 `remediation`。`severity` 的稳定值为 `info`、`warning`、`error`；时间范围使用 `(start, end)` ISO 字符串元组。

## `audit()`

`audit(data, spec, artifacts=None, rules=None)` creates one context, executes the default rule tuple, and aggregates returned findings. A caller may pass a short rule sequence for deterministic tests; this is not a plugin registry.

## `AuditReport`

报告目前只负责收集 finding 和输出：`add`、`extend`、`to_dict`、`to_json`、`write_json`、`to_markdown`、`write_markdown`。Day 5 不定义退出码或 CLI。

## 长期观察：prediction-level provenance

当前 v0.1 主要审计 experiment-level 契约。未来可把证据粒度扩展到单次预测：forecast origin、target interval、feature availability time、training label boundary、preprocessing trace、model input trace 和 output verification。

现有 `AuditContext.artifacts: dict[str, Any]` 可以暂时承载这些显式证据，不需要立即重构；字段稳定后再考虑专门 dataclass。`AuditContext` 不应自行推断缺失 provenance，也不应把模型输出当作因果真值。
