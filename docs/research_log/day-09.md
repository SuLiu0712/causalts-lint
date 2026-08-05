# Day 9 — TIME002 feature availability

日期：2026-08-03

## 目标

实现第一条可见时间规则：检查给定 availability 声明是否违反 prediction origin 约束，不声称判断现实世界真实发布过程。

## 已完成

- `TIME002` 已加入默认 `audit()` 规则序列。
- `available_at` 模式：逐行检查 available time 是否晚于 origin。
- `availability_lag` 模式：用 `event_time + lag` 计算 available time，再与 origin 对账。
- Finding evidence 固定包含 `variable`、`origin`、`available_time`、`reason`。
- 未依赖 input lineage、transform trace 或 adapter trace。

## 测试

- `available_at == prediction_time`：通过。
- `available_at > prediction_time`：失败。
- availability lag 导致不可用：失败。
- 全套 pytest：`21 passed`；Ruff通过；mypy通过。

## 边界

TIME002 只检查显式声明与数据时间字段的一致性。缺少 availability 列时当前 abstain；不判断外部真实发布时间、不检查隐藏 pipeline、不替代 FUTURE001 或 FIT001。

## 关机前最终验收

- pytest：`21 passed in 2.02s`。
- Ruff：`All checks passed!`。
- mypy：`Success: no issues found in 6 source files`。
- `git diff --check`：无空白错误；仅有 Windows 换行提示。
- TIME002 已完成本日范围；FUTURE001、FIT001、真实发布过程验证和trace接入不属于今日必需项。
