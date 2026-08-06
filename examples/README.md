# Runnable examples

Each example directory is self-contained: it has a validated `causal_ts.yaml`, the CSV passed to the CLI, and the explicit split-manifest artifact required by the default `SPLIT002` rule.

Before running an example, follow the clone, Python 3.11+, virtual-environment,
and installation steps in the [README Quick Start](../README.md#quick-start).
The commands below use the recommended contract-first CLI spelling:
`causaltslint audit causal_ts.yaml --data data.csv`. The equivalent data-first
spelling with `--spec` is documented in [docs/cli.md](../docs/cli.md).

## Clean default audit

```powershell
causaltslint audit examples/clean/causal_ts.yaml --data examples/clean/data.csv `
  --artifact splits=examples/clean/splits.json --format markdown `
  --output audit_report.md
```

Expected result: exit code `0`; `TIME003`, `SPLIT002`, and `TIME002` all return
`PASS`, and `audit_report.md` is created in the current directory. The example
CSV shows that `prediction_time` is a column containing per-row forecast
origins; `splits.json` is the required `SPLIT002` evidence artifact.

## Intentionally leaky default audit

```powershell
causaltslint audit examples/leaky/causal_ts.yaml --data examples/leaky/data.csv `
  --artifact splits=examples/leaky/splits.json --format json
```

Expected result: exit code `1`; `TIME002` returns `FAIL` because one declared temperature forecast is available after the recorded forecast origin. The example does not claim this proves a real publication process was leaky; it only exercises the explicit declaration/data contract.

If `--artifact splits=...` is omitted, `SPLIT002` returns `INSUFFICIENT_INPUT` and the command exits `1` by design. Do not treat missing split evidence as a clean audit.

To create a manifest for your own experiment, copy the real structure rather
than inventing fields: use the [split-manifest template and field explanations](../docs/USER_GUIDE.md).

The default commands do not run the experimental lineage, preprocessing, or TSFM rules. Run them explicitly with `--rule` and their appropriate evidence artifacts as documented in [../docs/cli.md](../docs/cli.md).
