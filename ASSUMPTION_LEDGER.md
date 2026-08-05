# 假设账本

| ID | 假设 | 当前证据 | 风险 | 验证/失效条件 | 状态 |
|---|---|---|---|---|---|
| A-001 | `causal-tsfm-summer` 保留学习材料，独立 `causalts-lint` 为正式项目仓库 | 所有者已确认；Day 1 已建立本地正式仓库 | 低 | 迁移材料前完成测试与隐私检查 | 接受 |
| A-002 | 30 天按 2026-07-26 至 2026-08-24 计算 | 所有者已确认 2026-07-26 为 Day 1 | 低 | 路线图日期需变更时显式更新 | 接受 |
| A-003 | 原始学习 DOCX 永不进入仓库 | 用户明确禁止未经确认上传原文档 | 低 | 发布前 `git ls-files` 和敏感文件审计 | 接受 |
| A-004 | v0.1 主要输入为单表 CSV + YAML + JSON 运行记录 | 这是最小 Windows/CPU 可复现形式 | 中 | 两个端到端示例无法表达需求时重新评估 | 提议 |
| A-005 | 用户愿意显式提供变量角色和可见时间 | 工具定位依赖声明式规范 | 高 | clean/leaky 示例能否写出不歧义规范 | 待验证 |
| A-006 | 因果规则仅在用户提供 DAG、treatment、outcome、adjustment_set 时启用 | 用户明确限定该条件 | 低 | 缺少任一项时必须返回 skipped/insufficient_input | 接受 |
| A-007 | 预处理越界和适配器丢字段不能仅从最终 CSV 推断，需要 trace manifest | 最终数据通常丢失执行历史 | 高 | Day 5 做最小 trace 原型；若不可审计则降级为输入契约检查 | 提议 |
| A-008 | 跨模型公平比较可以用“实际消费的信息集 manifest”确定性检查 | 模型包装器可记录列、时间范围和角色 | 中 | Chronos fake adapter 与第二个 fake adapter 对比测试 | 待验证 |
| A-009 | 项目许可证暂定 Apache-2.0 | 所有者已确认；拟议直接依赖初筛兼容 | 低 | Day 22 按准确版本复核许可证、NOTICE 与传递依赖 | 接受 |
| A-010 | `causaltslint` 名称在 PyPI/GitHub 可用 | 轻量搜索未发现明确同名结果 | 中 | 发布前用 PyPI API、GitHub 搜索和商标常识再次核查 | 未证实 |
| A-011 | 核心包无需 GPU 或网络 | 所有规则应为本地确定性检查 | 低 | Windows CPU CI 断网执行 | 接受 |
| A-012 | Chronos 示例不需要成为核心安装测试 | 所有者确认核心 CI 用 fake adapter，真实 Chronos 仅为可选 smoke test | 低 | 用户若要求一条命令必须真实下载模型，则重估 | 接受 |
| A-015 | pytest 缓存可被安全禁用而不影响 Day 1 正确性证据 | `.pytest_cache` 写入曾报 Windows 权限 warning；关闭 cacheprovider 后测试通过 | 低 | Day 2 检查是否需要修复权限或永久配置 | 暂时接受 |
| A-013 | 13 个候选规则能在 30 天内至少稳定 8 个 | 每天 3–4 小时且用户还在补工程基础 | 高 | Day 7 按测试复杂度冻结 8–10 个，余项 experimental/删除 | 待验证 |
| A-014 | “未报警”不能解释为研究有效 | 工具只能检查声明与证据 | 低 | 所有报告和 README 保留 truth boundary | 接受 |
| A-016 | pandas/PyYAML/NetworkX 足以支撑 v0.1 的最小数据、规范和 DAG 语义 | Day 2 只冻结接口依赖，尚未实现规则 | 中 | Day 3–14 若出现无法清晰表达的 schema/图检查，重新评估 | 待验证 |
| A-017 | Pydantic 可由标准库 dataclass + 显式校验替代 | Day 1 尚无 schema 实现；减少运行时依赖 | 中 | Day 3 schema 反例测试证明标准库不足时再引入 | 提议 |
| A-018 | 第一版 YAML 可用嵌套映射表达时间、变量、因果和 TSFM 契约，并保持后续扩展 | Day 3 parser、clean/leaky 示例和 5 类反例已通过 | 中 | Day 4–7 用真实审计上下文验证可读性和向后兼容 | 部分接受 |
