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

## Project status

v0.1 is a local, experimental research-contract audit tool. Its current scope
is deterministic checks over explicit declarations and supplied evidence; a
passing result is not a certification of a research pipeline or its conclusions.

**Current release:** `v0.1.1`

This is the software/package release version. It is separate from the
`version: "0.1"` field in `causal_ts.yaml`, which identifies the input
specification contract.

Currently supported:

- time-contract auditing;
- split-contract auditing;
- future-information checks based on explicit input lineage;
- TSFM input-contract auditing based on explicit adapter-consumption evidence.

Not supported:

- automatic causal discovery;
- causal-effect estimation;
- model-accuracy ranking.

## Documentation

- [User Guide](docs/USER_GUIDE.md): first audit, input files, a valid declaration template, and common mistakes.
- [Rule Catalog](docs/RULE_CATALOG.md): purpose, checks, example failure, and user action for every registered v0.1 rule.
- [Error Guide](docs/ERROR_GUIDE.md): interpret common Findings and decide what to correct.

## Quick start

CausalTS-Lint audits a declared causal time-series experiment contract together
with the evidence artifacts you provide. It checks for deterministic
inconsistencies in those inputs; it does not discover real causal relationships,
run a model, or guarantee that a model or research conclusion is correct.

### 1. Install from a clone

CausalTS-Lint requires Python 3.11 or later. On the GitHub repository page,
copy the repository URL and then run the following in PowerShell:

```powershell
git clone <repository-url>
cd causalts-lint
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -e .
causaltslint --help
```

The editable install is a local installation from this clone; it installs the
package and its runtime dependencies. The project is not published to PyPI.
If PowerShell script execution is restricted, activate the environment with
`.\.venv\Scripts\activate.bat` in Command Prompt instead.

### 2. Prepare the files

| File | CLI argument | Purpose |
|---|---|---|
| `causal_ts.yaml` | positional configuration path | Declares the experiment contract: time fields, target, variables, and forecast boundary. |
| `data.csv` | `--data` | Provides the tabular time-series data used by time-based rules. |
| `split_manifest.json` | `--artifact splits=xxx.json` | Provides explicit runtime evidence of the evaluation time splits. |

| Output | CLI argument | Purpose |
|---|---|---|
| `audit_report.md` | `--format markdown --output audit_report.md` | Receives the generated human-readable audit report. |

The split manifest is required by the default `SPLIT002` rule. Other rules may
require additional evidence artifacts, such as `input_lineage`,
`transform_trace`, or `adapter_consumption_trace`; see
[the rule catalog](docs/RULE_CATALOG.md).

### 3. Create `causal_ts.yaml`

This is a valid starting template. The `variables` entry is required so that the
declared target has a corresponding variable definition.

```yaml
version: "0.1"
time:
  column: timestamp
  timezone: UTC
  frequency: 1h
target: demand
prediction_time: prediction_time
cutoff: "2026-01-01T00:00:00Z"
horizon: 24
variables:
  - name: demand
    role: target
    tsfm_role: past_observed
```

| Field | Meaning |
|---|---|
| `version` | Version of the CausalTS-Lint specification contract. |
| `target` | Name of the target variable; it must also appear in `variables`. |
| `time.column` | Name of the event-time column in `data.csv`. |
| `time.frequency` | Declared sampling interval, used to calculate horizon boundaries. |
| `horizon` | Number of time steps forecast from each prediction origin. |
| `prediction_time` | Name of the data column containing each row's forecast origin. |
| `cutoff` | ISO-8601 boundary for the latest time allowed by the declared training/evaluation contract. |

`time.timezone` and the target variable's `role`/`tsfm_role` are also required
by the v0.1 schema. See [docs/spec_schema.md](docs/spec_schema.md) for the full
field contract.

### 4. Prepare a matching CSV

At minimum, the CSV must contain the `time.column` and `prediction_time`
columns named in the declaration, as well as the declared target column. Both
time columns should use parseable ISO-8601 values. `prediction_time` is a CSV
column: it records the forecast origin for each row; it is not a fixed date in
the YAML file.

```csv
timestamp,prediction_time,demand
2026-01-01T00:00:00+00:00,2026-01-01T01:00:00+00:00,100
2026-01-01T01:00:00+00:00,2026-01-01T01:00:00+00:00,101
```

This illustrates the minimum column shape only. For a clean `TIME003` result,
the supplied data must also cover the full declared horizon after each
prediction origin. See [the User Guide](docs/USER_GUIDE.md) for a split-manifest
template and input-field details.

### 5. Run the first audit

After installing the package, run an audit with explicit paths to the contract,
data, and split evidence:

```powershell
causaltslint audit causal_ts.yaml --data data.csv `
  --artifact splits=split_manifest.json --format markdown --output audit_report.md
```

This contract-first form is the recommended spelling. The equivalent
data-first form is `causaltslint audit data.csv --spec causal_ts.yaml`; it does
not enable different rules or behavior.

The filename after `--output` is entirely your choice. For example,
`audit_report.md`, `audit_report_before_fix.md`, and `audit_report_v2.md` are
all valid; CausalTS-Lint does not impose a report-naming convention.

For a locally built wheel (the project is not published to PyPI):

```powershell
python -m pip install build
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
