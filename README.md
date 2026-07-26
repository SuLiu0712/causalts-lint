# CausalTS-Lint

Declarative research-contract checks for causal time-series and time-series foundation-model pipelines.

## Day 1 status

This repository currently contains only the installable package skeleton and a smoke test. It does **not** yet implement audit rules, a CLI, YAML parsing, or a model adapter.

The planned v0.1 scope is limited to deterministic checks of declared variable availability, future-information leakage, time splits, causal-contract consistency, and TSFM input contracts. It is not a causal-discovery system, a point-in-time dataset builder, or a forecasting benchmark.

## Local verification

```powershell
python -m pip install -e ".[dev]"
python -m pytest tests/test_smoke.py -q
```

No remote repository is configured by this project setup.

