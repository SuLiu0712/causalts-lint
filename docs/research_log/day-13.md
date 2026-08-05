# Day 13 — FIT001 preprocessing leakage audit

日期：2026-08-07

## 今日目标

实现 experimental `FIT001`，以显式 transform trace 审计 learned transform 的拟合范围和 reference-based transform 的读取范围。

## 完成内容

- 新增 `check_fit001(context)` 纯函数。
- 只读取 `spec.cutoff`、`artifacts["transform_trace"]`，以及记录声明 `fold_id` 时的 split 训练边界。
- 顶层边界使用 `spec.cutoff`；fold 级边界使用 `splits.folds[].train_window.end`。
- `fit_end > boundary` 触发 ERROR `fit_end_after_boundary`。
- `read_end > boundary` 触发 ERROR `read_end_after_boundary`。
- `fit_start > fit_end`、无效时间或无效 trace 字段触发 INFO `invalid_transform_trace`。
- 缺少 trace、partial coverage 或无法匹配 fold boundary 触发 INFO `insufficient_input`。
- `coverage=not_applicable` 且 records 为空时允许无发现。

## 设计选择

- FIT001 审计的是 trace 中声明的拟合/参考数据范围，不从 Python 源码或最终数据表反推 pipeline 行为。
- 有 `fold_id` 时不回退到顶层 cutoff，避免把缺失 fold 边界误判为通过。
- reference read 的含义限定为决定预处理参数或填补值时读取的参考观测，不表示普通推理阶段被转换的数据范围。

## 不检查

- 不检查 FUTURE001 的模型输入来源时间。
- 不检查 TIME002 的变量可见性。
- 不检查 SPLIT002 的标签窗口、purge 或 embargo。
- 不根据变换方法名称、模型指标或相关性自动推断泄漏。

## 测试证据

- pytest：`38 passed`。
- Ruff：通过。
- mypy：通过。
- `git diff --check`：无空白错误；Windows 换行提示不构成失败。

## 当前边界

FIT001 只能证明显式 trace 与声明训练边界之间的可计算不一致。它不能证明 trace 完整真实，也不能发现未记录的全量拟合、插值读取或隐藏 pipeline 步骤。规则保持 experimental，未加入默认 `audit()`。
