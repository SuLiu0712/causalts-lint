# Day 14 — rule integration review and open-source landscape review

日期：2026-08-01

## 今日目标

检查现有审计规则的整合状态，并重新核查相邻开源工具，确认 CausalTS-Lint 的研究边界与差异化方向。

## 规则整合检查

- 当时 TIME003、TIME002、SPLIT002、FUTURE001、FIT001 均以 `AuditContext` 为输入，并以 `list[Finding]` 为输出；规则函数本身保持无文件 I/O、无全局状态的纯函数边界。
- `Finding` 的六个核心字段已经统一：`rule_id`、`severity`、`message`、`evidence`、`affected_time_range`、`remediation`。
- 仍存在证据语义不统一的问题：部分规则以 `issue` 描述问题，部分规则以 `reason` 描述问题；FUTURE001/FIT001 用 INFO 表示证据不足，而缺 split/data 的规则可能静默返回空 Finding。
- experimental 规则尚无代码级 registry 或统一 profile 管理；当前仅通过规则目录、命名和是否加入默认 `audit()` 区分成熟度。
- FUTURE001 和 FIT001 暂不进入默认 `audit()`：它们依赖可选的 `input_lineage` 与 `transform_trace`。在尚未统一“证据不足”状态前，默认执行会使缺 artifact 的普通审计看似通过或产生难以解释的 INFO。该问题留给 Day15 的 status 设计处理。

## GitHub 生态调研结论

- Timefence、tsauditor 等工具已覆盖大量通用时序泄漏审计需求，包括时间切分、point-in-time 约束、可用时间、报告和 CI 集成。
- 因此，CausalTS-Lint 不应定位为通用时间序列数据质量平台、异常检测器、point-in-time 数据构建器或预测评测榜单。
- 定位收紧为：**面向因果时序与 TSFM 实验的、基于声明契约和运行证据的信息流审计工具。**

## 应坚持的差异化方向

- `input_lineage`：用输入来源时间和 consumer origin 的运行证据审计未来信息输入，而非仅从最终数据表猜测。
- `transform_trace`：用显式拟合/读取范围审计预处理边界，而非扫描 Python 源码或根据方法名推断泄漏。
- TSFM 信息集公平比较：后续比较不同模型实际接收的变量、时间范围和未来协变量，而非比较预测分数。
- 因果声明契约一致性：后续检查用户显式给出的 treatment、outcome、adjustment set 和带时间语义的候选 DAG；不自动判断真实因果。

## 当日边界

- 当天未修改代码、未新增审计规则、未接入模型、未创建 CLI 或插件系统。
- 生态调研用于调整后续优先级，不构成对已有工具“完全替代”或“从未有人做过”的主张。
