# CausalTS-Lint

CausalTS-Lint is a small, declarative, evidence-bound information-flow audit tool for causal time-series and time-series foundation-model (TSFM) experiments.

It checks explicit research contracts and supplied runtime evidence. A passing result does **not** guarantee that a research pipeline is leak-free, that a model is accurate, that a comparison is fully fair, or that a declared causal graph is true.

## v0.1 scope

The frozen v0.1 rule set is:

- `TIME002`: declared feature availability at a forecast origin.
- `TIME003`: basic time-contract consistency and horizon coverage.
- `SPLIT002`: explicit rolling/expanding split-contract windows.
- `FUTURE001`: future source times in explicit input lineage.
- `FIT001`: preprocessing fit/read boundaries from transform trace evidence.
- `TSFM001`–`TSFM003`: fake-adapter role/channel, I/O-contract, and information-set-parity checks.

All v0.1 rules are experimental. The default CLI audit intentionally runs only `TIME003`, `SPLIT002`, and `TIME002`. The remaining rules require their corresponding explicit evidence artifact and are selected with `--rule`.

This project is not a general data-quality platform, forecasting benchmark, leaderboard, causal-discovery system, automatic repair tool, or real TSFM training framework.

## Quick start

For development from this checkout:

```powershell
python -m pip install -e ".[dev]"
causaltslint audit examples/clean/causal_ts.yaml --data examples/clean/data.csv `
  --artifact splits=examples/clean/splits.json --format markdown
```

For a locally built wheel (the project is not published to PyPI):

```powershell
python -m build --wheel --no-isolation
python -m pip install dist\causalts_lint-*.whl
```

The clean example exits `0`. The intentionally leaky example exits `1` and reports `TIME002`:

```powershell
causaltslint audit examples/leaky/causal_ts.yaml --data examples/leaky/data.csv `
  --artifact splits=examples/leaky/splits.json --format json
```

See [examples/README.md](examples/README.md) for the evidence layout and [docs/cli.md](docs/cli.md) for complete CLI behavior.

## Status and exit codes

| Rule status | Meaning | CLI exit effect |
|---|---|---:|
| `PASS` | The rule found no violation in the supplied evidence. | 0 only when every rule is `PASS` or `NOT_APPLICABLE` |
| `FAIL` | The supplied evidence violates the rule contract. | 1 |
| `INSUFFICIENT_INPUT` | Required evidence is absent, invalid, or partial. This is not clean. | 1 |
| `NOT_APPLICABLE` | Explicit evidence establishes that the rule does not apply. | 0 when all other rules are `PASS`/`NOT_APPLICABLE` |

## Public Python API

```python
from causaltslint import audit, load_spec

spec = load_spec("examples/clean/causal_ts.yaml")
report = audit(data, spec, artifacts={"splits": split_manifest})
print(report.to_json())
```

`audit()` only consumes the data and artifacts supplied by the caller; it does not discover files, execute a model, infer a causal graph, or alter research data.

It also does not detect TSFM pretraining-data contamination; that is a separate risk from an experiment's declared inputs and runtime evidence.

## Local verification

```powershell
python -m pytest -q
python -m ruff check src tests
python -m mypy src
python -m build --wheel --no-isolation
```

## Contributing and citation

See [CONTRIBUTING.md](CONTRIBUTING.md) for scope, evidence, test, privacy, and local-release guardrails.

See [CITATION.cff](CITATION.cff) to cite the software. No ORCID is included or inferred.

The project is licensed under [Apache-2.0](LICENSE).
