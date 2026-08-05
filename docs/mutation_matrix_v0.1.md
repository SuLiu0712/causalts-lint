# v0.1 Mutation Matrix

状态：Day23 冻结后的回归矩阵。每行都由 `tests/test_v01_rule_matrix.py` 通过公共 `audit()` 入口执行；它只固定既有规则的输入/输出，不新增检测逻辑。

| Rule | Clean case | Mutation injected | Expected result / evidence source | Boundary that must not false-positive |
|---|---|---|---|---|
| TIME002 | `available_at == origin`，lag 恰好到 origin | `weather_available_at = origin + 1 min` | FAIL/TIME002；tabular data 的 origin、available time | 等于 origin 可用 |
| TIME003 | 数据覆盖 `origin + horizon`，origin 在 cutoff 后 | `origin == cutoff` | FAIL/TIME003；tabular data 的 timestamp、origin、cutoff | 最后观测恰好等于 required end |
| SPLIT002 | `splits_clean.json` | `split002_overlap.json` 的 purge 不足 | FAIL/SPLIT002；split manifest windows | 合法 expanding window |
| FUTURE001 | target source time 在 origin 前 | target source time 在 origin 后 | FAIL/FUTURE001；`input_lineage` | source time 等于 origin 不由此规则报警 |
| FIT001 | `fit_end == cutoff` | `fit_end > cutoff` | FAIL/FIT001；`transform_trace` | fit 终点恰好等于 boundary |
| TSFM001 | role/channel 合法的 clean trace | past-observed 放入 known-future channel | FAIL/TSFM001；adapter consumption trace | 合法 known-future 输入 |
| TSFM002 | 声明/消费一致，future 长度覆盖 horizon | 已声明 `holiday` 被 dropped | FAIL/TSFM002；adapter consumption trace | future length 恰好等于 horizon |
| TSFM003 | A/B 在同一 comparison id 消费同一信息集 | B 额外消费 `holiday` future covariate | FAIL/TSFM003；adapter consumption trace | 仅一模型时 NOT_APPLICABLE，不虚报不公平 |

## Evidence-gap coverage

- `SPLIT002`、`FUTURE001`、`FIT001`、`TSFM001–003` 缺失各自 artifact 时必须返回 `INSUFFICIENT_INPUT`，不能成为 clean。
- `TIME002` 与 `TIME003` 的必要证据是 tabular data，不要求 artifact；缺 data 也返回 `INSUFFICIENT_INPUT`，其行为由各自单元测试覆盖。
- 该矩阵不证明 trace、availability 声明或 producer 自报 coverage 在现实中完整真实；它仅证明工具会对预先注入、可复现的契约错误作出预期响应。
