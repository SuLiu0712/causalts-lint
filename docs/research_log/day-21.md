# Day 21 — TSFM003 information-set parity

日期：2026-08-05  
状态：完成（experimental rule）

## 今日目标

实现 `TSFM003 — INFORMATION_SET_PARITY`：审计同一 TSFM 比较中，不同模型是否实际消费同一信息集；不将其扩展为模型性能评测。

## 实现与设计选择

- 新增纯函数 `check_tsfm003(context)`，只读取 `AuditContext.artifacts["adapter_consumption_trace"]`。
- trace record 新增可选 `comparison_id`。只有具有同一 comparison id 的不同 model id 才被视为待比较对象；这避免把不同任务、不同实验或不同设置的调用错误混在一起。
- 规则从 `consumed_inputs` 构造每个模型的实际信息集，并比较：target、past-observed context variables、known-future covariates、static variables、`context_length` 与 `horizon`。
- 信息不一致产生 `FAIL`，例如 `future_covariate_set_mismatch`；缺 artifact、partial coverage 或无法解释的比较记录产生 `INSUFFICIENT_INPUT`；明确空的 `not_applicable` trace 产生 `NOT_APPLICABLE`。
- TSFM003 注册为 experimental 且默认关闭。Day21 没有接入 Chronos/TimesFM/MOMENT，没有训练、推理或下载权重。

## 为什么这样设计

模型比较是否公平取决于实际输入，而不只取决于论文或配置中的声明。因此 TSFM003 消费 adapter 的运行证据，而不从模型名称、指标或注意力权重推断。`comparison_id` 是最小显式比较契约：研究者需声明哪些调用本应等价，工具再对可审计字段作确定性比较。

## 证据与边界

- 最小正例：`tests/fixtures/tsfm003_clean.json`。
- 最小反例：`tests/fixtures/tsfm003_information_mismatch.json`，模型 B 多消费 `holiday` future covariate，必须触发 FAIL。
- 缺 trace 不得解释为 clean，而是 `INSUFFICIENT_INPUT`。
- 本规则不判断性能、attention、模型复杂度、训练预算、超参数、随机性、变量现实可获得性或 trace 的外部真实性。相同变量名和长度也不能证明模型内部以同样方式利用变量。

## 验证

- `pytest -q`：61 passed。
- `ruff check .`：通过。
- `mypy src`：通过。
- `git diff --check`：待本日文档同步后执行。

## 后续问题

- 未来真实 adapter 需要稳定地产生 `comparison_id` 与完整 consumed-input trace。
- 时间索引逐点对齐、训练预算公平性和真实模型兼容性属于后续明确阶段，不能由当前 fake trace 推断。
