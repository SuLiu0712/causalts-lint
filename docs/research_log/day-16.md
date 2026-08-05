# Day 16 — minimal static rule registry

日期：2026-08-01

## 今日目标

用最小静态 registry 集中记录规则元数据，并使默认 `audit()` 不再硬编码规则函数。

## 完成内容

- 新增 `RuleDefinition(rule_id, rule_function, maturity, required_artifacts, default_enabled)`。
- 新增 `RuleMaturity`：`stable`、`experimental`。
- registry 使用固定 tuple 和确定性顺序；不扫描包、不加载 entry point、不读取配置文件。
- 默认 audit 集由 registry 的 `default_enabled` 选择：TIME003、SPLIT002、TIME002。
- FUTURE001、FIT001 已注册但默认关闭；显式传入 `rules=[...]` 时仍完全覆盖默认集合。

## 设计选择

- `maturity` 与 `default_enabled` 是不同概念：前者表示证据成熟度，后者只控制 baseline audit 是否运行。
- 当前规则仍标记为 experimental。保留既有默认集是 API 兼容选择，不表示其已经被提升为 stable。
- FUTURE001/FIT001 依赖 trace artifact，因此默认关闭，避免普通 audit 自动产生不相关的证据不足结果。

## 测试目标

- registry 可列出静态规则和元数据。
- 默认 audit 集与 enabled definitions 一致。
- FUTURE001/FIT001 不会被默认执行。
- 显式 `rules=` 可以只执行 FUTURE001。

## 未做与边界

- 未新增或修改任何规则的检测条件。
- 未实现动态插件发现、第三方规则、复杂 profile、CLI 或 artifact schema。
