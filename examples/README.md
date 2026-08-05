# Runnable examples

Each example directory is self-contained: it has a validated `causal_ts.yaml`, the CSV passed to the CLI, and the explicit split-manifest artifact required by the default `SPLIT002` rule.

## Clean default audit

```powershell
causaltslint audit examples/clean/causal_ts.yaml --data examples/clean/data.csv `
  --artifact splits=examples/clean/splits.json --format markdown
```

Expected result: exit code `0`; `TIME003`, `SPLIT002`, and `TIME002` all return `PASS`.

## Intentionally leaky default audit

```powershell
causaltslint audit examples/leaky/causal_ts.yaml --data examples/leaky/data.csv `
  --artifact splits=examples/leaky/splits.json --format json
```

Expected result: exit code `1`; `TIME002` returns `FAIL` because one declared temperature forecast is available after the recorded forecast origin. The example does not claim this proves a real publication process was leaky; it only exercises the explicit declaration/data contract.

If `--artifact splits=...` is omitted, `SPLIT002` returns `INSUFFICIENT_INPUT` and the command exits `1` by design. Do not treat missing split evidence as a clean audit.

The default commands do not run the experimental lineage, preprocessing, or TSFM rules. Run them explicitly with `--rule` and their appropriate evidence artifacts as documented in [../docs/cli.md](../docs/cli.md).
