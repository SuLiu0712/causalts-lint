# Day 22 — v0.1 发布范围冻结

日期：2026-08-05  
状态：范围冻结完成；当天未新增规则或修改代码

## 冻结结论

v0.1 的实现规则固定为 8 条：`TIME002`、`TIME003`、`SPLIT002`、`FUTURE001`、`FIT001`、`TSFM001`、`TSFM002`、`TSFM003`。后续工作不再增加 rule id、检查类别或既有规则逻辑。

这 8 条目前均为 experimental。它们已有最小正反例和确定性 evidence，但尚未完成发布前的端到端、干净 Windows、CI 与限制审计验证。因此发布材料必须如实使用 experimental 表述，不能把无 finding 写成研究有效、无泄漏或真实模型公平的证明。

## 重叠检查

- `TIME003` 是顶层时间契约/数据覆盖检查；`SPLIT002` 是 fold、label window、purge/embargo 的评测协议检查。
- `TIME002` 是变量可见时间声明检查；`FUTURE001` 是实际 input lineage 的 source-time 检查。一个变量可在 source time 上不未来、却因发布滞后不可用，反之亦然。
- `FIT001` 只审计 preprocessing 的 fit/read boundary；不审计模型输入来源时间。
- `TSFM001` 审计 role/channel；`TSFM002` 审计单模型声明/消费/丢弃与长度契约；`TSFM003` 审计同一 comparison id 下跨模型实际信息集一致性。

## v0.1 保留内容

- spec-first API、`RuleResult` 四状态、静态 rule registry、artifact envelope。
- `input_lineage`、`transform_trace`、split manifest、`adapter_consumption_trace` 四类本地证据。
- 已冻结规则的单元/破坏测试、clean/leaky 端到端示例、薄 CLI、结构化报告、Windows 安装验证、CI、开源元数据与发布演练。

## 明确不做

- 通用时序数据质量工具、benchmark、leaderboard。
- 自动因果发现、自动判断真实因果、自动修复。
- 真实 TSFM 训练或把真实模型下载作为核心 CI 前提。
- 动态插件、外部 data-lineage 服务、图数据库、未实现 DAG/claim 规则、额外 TSFM adapter。

## Day23–30 调整

建议按冻结范围继续：Day23 clean/leaky 示例与 mutation matrix；Day24 薄 CLI/退出码/报告；Day25 Windows 干净安装；Day26 代码审计；Day27 CI 与开源元数据；Day28 外部小流程与 limitations；Day29 RC/README；Day30 仅在所有者明确确认后发布。

若发现规则缺陷，优先补测试、证据说明、限制或将规则降级；不以新规则或大重构扩大 v0.1。
