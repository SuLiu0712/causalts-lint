# Day 26 — v0.1 开源前一致性审查

## 今日目标

在不增加规则、不修改既有规则判断逻辑、也不把证据不足伪装为通过的前提下，核对可运行示例、CLI、文档和包入口是否一致。

## Day25 安装证据

Day25 已从 wheel/sdist 构建产物在独立 Windows venv 中安装 `causalts-lint`，确认 console script 可发现、`causaltslint audit` 可运行，并对当时的 CLI clean fixture 输出默认三条 PASS。该 venv 被保留供人工复核，不作为跨机器安装证明。

## 人工 CLI 复核发现与处理

人工运行旧的 `examples/clean/causal_ts.yaml` 与短 CSV 后，`TIME003` 正确返回 FAIL：spec 声明 `frequency: 1h`、`horizon: 24`，但数据时间范围不足以覆盖从 forecast origin 开始的完整标签窗口。未提供 split artifact 时，`SPLIT002` 正确返回 `INSUFFICIENT_INPUT`。

处理不是放宽 `TIME003`/`SPLIT002`：示例被整理为每个目录都包含 YAML、覆盖完整 24 小时 horizon 的 CSV 及 split-manifest envelope。clean 示例对默认规则通过；leaky 示例保留一条 `available_at > prediction_time` 记录，稳定触发 `TIME002`。leaky spec 的无效负 `allowed_lags` 被修复为合法值，避免 schema 校验在运行时示例之前中断。

## 审查结论

- 默认 CLI registry 明确为 `TIME003`、`SPLIT002`、`TIME002`；其他冻结规则为显式选择的 experimental 规则。
- JSON、Markdown、`--output` 和退出码已有回归；新增实际 Markdown 写文件测试。`FAIL` 或 `INSUFFICIENT_INPUT` 均退出 1，只有全 `PASS`/`NOT_APPLICABLE` 才退出 0。
- README 和 CLI 文档改为“基于声明和运行证据的信息流审计”，并明确不保证无泄漏、不判断真实因果、不验证模型准确性或完整公平性。
- console script 与 public API 存在；`LICENSE`、`CONTRIBUTING.md`、`CITATION.cff` 尚缺，CI、跨版本/跨机器安装、依赖最小化与隐私审计仍是发布风险。静态检查发现 NetworkX 在当前源代码中未被导入，需在后续发布门单独决定是否移除。

## 未改变的边界

没有新增 rule、没有更改 `TIME002`、`TIME003`、`SPLIT002`、`FUTURE001`、`FIT001` 或任何 TSFM rule 的检测条件；没有接入真实模型、基准或自动因果发现；没有创建 remote、push 或公开任何内容。
