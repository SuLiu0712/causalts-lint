# Day 23 — v0.1 冻结规则测试收敛

日期：2026-08-05  
状态：完成；仅新增测试与文档，未修改规则逻辑

## 今日目标

为 Day22 冻结的 8 条规则建立统一的 clean/leaky 回归证明，并把故意破坏测试的预期写成可审计 mutation matrix。

## 完成内容

- 新增 `tests/test_v01_rule_matrix.py`。它通过公共 `audit()` 入口逐条运行明确选择的 rule，而不是绕过 audit pipeline 直接调用私有逻辑。
- clean matrix 覆盖 TIME002、TIME003、SPLIT002、FUTURE001、FIT001、TSFM001、TSFM002、TSFM003 的 PASS 情况。
- leaky matrix 对每条规则注入一个最小明确错误，并断言得到对应的 FAIL/rule id。
- artifact evidence matrix 确认 SPLIT002、FUTURE001、FIT001、TSFM001、TSFM002、TSFM003 缺 artifact 时为 `INSUFFICIENT_INPUT`，不等同于 clean。
- boundary matrix 复核可见时间等于 origin、最短 horizon 覆盖、expanding split、source time 等于 origin、fit end 等于 cutoff、合法 TSFM trace，以及单模型 TSFM003 为 `NOT_APPLICABLE`。
- 新增 `docs/mutation_matrix_v0.1.md`，记录每条规则的注入、期望 rule id、证据来源与不应误报边界。

## Fixture 覆盖结论

- split 与 TSFM 规则已有 JSON fixtures；TIME002、TIME003、FUTURE001、FIT001 使用小型 in-memory 输入，因为它们审计的证据对象可由测试直接构造。
- 每条冻结规则已有 clean 与 violation 证明；artifact 依赖规则已有 missing-artifact 证明；TIME002/TIME003 的必要输入是 tabular data 而非 artifact。
- 不新增 stress framework、HTML、benchmark 或真实 TSFM。Day23 的“端到端”仅表示公开 API 从 explicit input 到 `RuleResult` 的完整链路，不是 CLI 或真实模型管线；后两项仍属于 Day24 及后续工作。

## 剩余覆盖缺口

- 尚无 file-backed clean/leaky project example、CLI/非零退出码、Windows 干净安装、CI 或真实公开数据的小流程验证。
- tool 无法验证 trace producer、coverage 声明或 availability 声明在现实中完整真实。
- fake adapter 只验证接口和审计规则；真实 TSFM 兼容性若在后续运行，也只能是可选 smoke test，不能替代本矩阵。

## 验证

- `python -m pytest tests/test_v01_rule_matrix.py -q`：4 passed。
- 完整 pytest、Ruff、mypy 与 diff check 在当天文档同步后执行。
