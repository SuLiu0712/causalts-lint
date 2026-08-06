# CLI v0.1

`causaltslint` is a thin wrapper around the public `audit()` API. It loads only explicit YAML, CSV and JSON evidence; it does not infer evidence, train a model, run a benchmark, or change data.

## Run an audit

For a first, complete default audit, pass the contract first, then the CSV and
the required split-manifest artifact:

```powershell
causaltslint audit causal_ts.yaml --data data.csv `
  --artifact splits=split_manifest.json --format markdown --output audit_report.md
```

This contract-first spelling is the recommended form. The equivalent data-first
spelling is also supported:

```powershell
causaltslint audit data.csv --spec causal_ts.yaml `
  --artifact splits=split_manifest.json --format markdown --output audit_report.md
```

`--spec` only changes how the two input paths are supplied; it does not select
different rules or behavior. Install from a local clone before running either
command; the required Python 3.11+ virtual-environment steps are in the
[README Quick Start](../README.md#quick-start).

Provide registered evidence artifacts as JSON mappings. The names are deliberately fixed in v0.1:

```powershell
causaltslint audit causal_ts.yaml --data data.csv `
  --artifact splits=splits.json `
  --artifact input_lineage=input_lineage.json `
  --artifact transform_trace=transform_trace.json `
  --artifact adapter_consumption_trace=adapter_trace.json
```

For the default audit, `splits` is required. Its JSON must be a version-1
split-manifest envelope; see the [minimal template and field explanations in
the User Guide](USER_GUIDE.md). The CLI does not
generate this evidence from a CSV.

Without `--rule`, the CLI runs exactly the default static registry set: `TIME003`, `SPLIT002`, and `TIME002`. The other frozen v0.1 rules are registered as experimental and must be selected explicitly:

```powershell
causaltslint audit causal_ts.yaml --rule FUTURE001 `
  --artifact input_lineage=input_lineage.json
```

Repeating `--rule` selects an explicit set and replaces the default set; it does not add to it.

## Reports and exit codes

JSON is printed to stdout by default. JSON and Markdown reports both contain each rule's `rule_id`, `status`, `findings`, `missing_artifacts`, and `summary`.

```powershell
causaltslint audit causal_ts.yaml --data data.csv --format json --output report.json
causaltslint audit causal_ts.yaml --data data.csv --format markdown --output report.md
```

| Rule result status | Meaning | Exit code |
|---|---|---:|
| `PASS` | No violation was found in the supplied evidence. | 0 only if every result is `PASS` or `NOT_APPLICABLE` |
| `FAIL` | Supplied evidence violates the rule contract. | 1 |
| `INSUFFICIENT_INPUT` | Evidence is missing, invalid, or partial. It is not a clean result. | 1 |
| `NOT_APPLICABLE` | Explicit evidence establishes that the rule does not apply. | 0 if all other results are `PASS`/`NOT_APPLICABLE` |
| Invalid command-line usage | The command cannot be interpreted. | 2 |

`INSUFFICIENT_INPUT` is deliberately non-zero: absence of evidence is not a clean audit result.
