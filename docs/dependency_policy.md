# Day 2 dependency policy

日期：2026-07-27

## 已冻结的最小直接依赖

| 组 | 依赖 | 版本约束 | 保留理由 |
|---|---|---|---|
| core | pandas | >=2.2,<3 | CSV、时间列、lag 和 split manifest 的表格操作 |
| core | PyYAML | >=6.0,<7 | 读取声明式 causal_ts.yaml |
| dev | pytest | >=8,<10 | 单元和契约测试 |
| dev | Ruff | >=0.9,<1 | lint/format |
| dev | mypy | >=1.13,<2 | 静态类型检查 |
| dev | types-PyYAML | >=6.0,<7 | PyYAML 的开发期类型桩 |
| dev | build | >=1.2,<2 | wheel/sdist 构建 |
| dev | setuptools | >=68,<81 | 本地 build backend；支持 no-isolation 构建 |

## Day 28 release review

NetworkX was removed from runtime dependencies after the owner confirmed that v0.1 does not implement causal discovery, DAG computation, or d-separation. No source module or test imports it, and no frozen v0.1 rule uses DAG traversal. Historical Day2 records remain as historical evidence only; they do not describe the final runtime set.

## 明确省略

- Pydantic：先用标准库 dataclass、类型注解和显式校验，减少运行时抽象。
- Chronos/torch/transformers：不进入核心安装；Day 17 另做可选真实 smoke test。
- Darts、fev、Feast、Tigramite：不作为核心依赖，只在后续互操作实验中考虑。

## 版本与复现规则

- pyproject.toml 保存直接依赖的兼容区间；Day 22 再生成发布用准确锁定清单。
- 传递依赖由 pip check 和构建环境记录，不手工复制进 core requirements。
- 核心安装必须能在 Windows CPU、CPython 3.11/3.12 下工作，不下载模型、不访问网络。
- pytest cache 在当前 Windows 环境出现过权限 warning；项目默认关闭 cacheprovider。
