# Day 2 license audit

日期：2026-07-27

这是拟议直接依赖的初步许可证记录，不是法律意见。发布前必须按准确版本、wheel 元数据、传递依赖和 NOTICE 再审计。

| 依赖 | 许可证 | 官方来源 | 初步结论 |
|---|---|---|---|
| pandas | BSD-3-Clause | https://github.com/pandas-dev/pandas/blob/main/LICENSE | 与 Apache-2.0 初步兼容 |
| PyYAML | MIT | https://github.com/yaml/pyyaml/blob/main/LICENSE | 与 Apache-2.0 初步兼容 |
| pytest | MIT | https://github.com/pytest-dev/pytest/blob/main/LICENSE | 仅开发依赖；初步兼容 |
| Ruff | MIT（仓库同时列出部分第三方组件许可） | https://github.com/astral-sh/ruff/blob/main/LICENSE | 仅开发依赖；发布时复核 |
| mypy | MIT | https://github.com/python/mypy/blob/master/LICENSE | 仅开发依赖；初步兼容 |
| types-PyYAML | MIT | https://github.com/python/typeshed/blob/main/LICENSE | 仅开发依赖；初步兼容 |
| build | MIT-style | https://github.com/pypa/build/blob/main/LICENSE | 仅开发依赖；初步兼容 |
| setuptools | MIT | https://github.com/pypa/setuptools/blob/main/LICENSE | 仅开发/构建依赖；初步兼容 |

Chronos 暂未进入 pyproject.toml。官方 chronos-forecasting 仓库标为 Apache-2.0；Day 17 真实 smoke test 前再核对包、模型权重和模型卡许可。

发布阻断条件：许可证文本无法确认、NOTICE 要求未处理、依赖版本超出本表，或直接复制了不兼容许可代码。

## Day 28 release review

`LICENSE` contains the Apache License 2.0 text, matching the declared project license. The compatibility entries above remain initial, non-legal conclusions. NetworkX was removed from the runtime set after owner confirmation because current source and tests do not use it; the final wheel must be rebuilt and independently installed before release.
