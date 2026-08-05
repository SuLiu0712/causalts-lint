# Contributing to CausalTS-Lint

Thank you for helping improve a small research-contract audit tool. CausalTS-Lint checks explicit declarations and supplied runtime evidence; it does not certify a pipeline as leak-free, establish real causal truth, or rank model performance.

## Before proposing a change

1. Read `PROJECT_SPEC.md`, `DECISIONS.md`, `RULE_CATALOG.md`, and `NOVELTY_LEDGER.md`.
2. Keep v0.1 focused on causal time-series/TSFM information-flow auditing. Do not add a benchmark, automatic causal discovery, automatic repair, real-model training, or a general data-quality framework.
3. Do not include private data, learning documents, credentials, or generated reports containing sensitive evidence.

## Local setup and checks

```powershell
python -m pip install -e ".[dev]"
python -m pytest -q
python -m ruff check src tests
python -m mypy src
```

Use UTF-8 and `pathlib`-safe paths. Core tests must run on Windows CPU without a GPU or network. Fake adapters exercise contracts and rules; they are not real TSFM experiments.

## Rule and evidence changes

Rules are deterministic, pure functions of `AuditContext`. Do not make a missing artifact look clean: use `INSUFFICIENT_INPUT` unless explicit evidence supports `NOT_APPLICABLE`.

For every new or changed rule, include:

- a stable `rule_id` and precise contract;
- one minimal passing fixture and one intentional failing fixture;
- evidence fields, remediation, known limits, and a documented non-goal;
- tests for normal, boundary, and insufficient-evidence behavior;
- an update to `RULE_CATALOG.md`, the mutation matrix, and the daily research log.

Do not alter a rule merely to make an example pass. Fix the declared contract or its evidence instead.

## Submitting changes

Keep pull requests small and explain the research-validity risk addressed. Include the commands you ran and state whether artifacts are complete, partial, or not applicable. Maintainers decide whether experimental rules become default-enabled or stable.

No contributor may create a remote, push, publish a package, or create a release from this local project without explicit owner authorization.
