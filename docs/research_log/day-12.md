# Day 12 — FUTURE001 实现

日期：2026-08-06

## 今日目标

实现 experimental `FUTURE001`，不扩大到 TSFM、transform、split 或真实模型审计。

## 完成内容

- 新增 `check_future001(context)` 纯函数。
- 只读取 `context.artifacts["input_lineage"]`。
- 计算按 spec frequency 表示的 `effective_lag`。
- 对 target 和 `past_observed` 的未来来源时间生成 error Finding。
- 对不在 `allowed_lags` 中的显式 `declared_lag` 生成 error Finding。
- 缺少 artifact、记录字段、未知字段或时间格式错误时返回 `INFO/insufficient_input`。
- 未修改 TIME002、SPLIT002 或默认 `audit()` 规则。

## 关键边界

- `source_time == consumer_origin` 不由 FUTURE001 判错，交由 TIME002 判断可见性。
- known-future 变量不会仅因来源时间在未来而被判错。
- `cutoff` 不是预测输入可见时间边界。
- 规则不验证现实发布时间、隐藏处理步骤、模型性能或真实因果。

## 测试证据

- pytest：`30 passed`。
- Ruff：通过。
- mypy：通过。
- `git diff --check`：无空白错误；Windows 换行提示不构成失败。

## 未完成与下一步

- FUTURE001 仍为 experimental，未进入默认规则序列。
- 尚未实现 input lineage 文件加载、CLI、TSFM adapter trace 或真实模型 smoke test。
- 下一步应由人工审计 lineage schema 和 Finding 证据，再决定是否继续 Day13。
