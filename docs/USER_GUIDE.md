# CausalTS-Lint user guide

This guide is for researchers running their first CausalTS-Lint audit. It
explains the files the tool reads and how to interpret its output. A passing
audit checks only the declarations and evidence supplied to the tool; it does
not establish real causal truth, model accuracy, or complete absence of
unrecorded leakage.

## 1. Quick concept

CausalTS-Lint receives three kinds of explicit input:

1. An experiment declaration: `causal_ts.yaml`.
2. Tabular time-series data: a CSV file.
3. Runtime-evidence artifacts: for example, a split-manifest JSON file.

It produces a JSON or Markdown audit report. The tool checks whether the
declared contract, tabular data, and supplied runtime evidence are consistent
with the implemented information-flow rules. It does not infer missing
evidence, train a model, or discover a causal graph.

## 2. Input files

| Input | CLI argument | Role | Example |
|---|---|---|---|
| `causal_ts.yaml` | positional configuration path | Declares the experiment's time fields, target, variables, and forecast boundary. | `causaltslint audit causal_ts.yaml` |
| `data.csv` | `--data` | Supplies the CSV columns used by time-based rules. | `--data data.csv` |
| `split_manifest.json` | `--artifact splits=xxx.json` | Supplies explicit evaluation-split evidence for `SPLIT002`. | `--artifact splits=split_manifest.json` |

| Output | CLI argument | Role | Example |
|---|---|---|---|
| Markdown report | `--format markdown --output xxx.md` | Selects Markdown and writes the rendered audit report. | `--format markdown --output audit_report.md` |

The filename after `--output` is your choice. `audit_report.md`,
`audit_report_v2.md`, and `audit_after_fix.md` are all valid names; the CLI does
not impose a naming convention.

The default audit runs `TIME003`, `SPLIT002`, and `TIME002`. The other
experimental rules require explicit `--rule RULE_ID` selection and their own
artifacts. See [the Rule Catalog](RULE_CATALOG.md) before adding those inputs.

The recommended command puts `causal_ts.yaml` first. The equivalent form
`causaltslint audit data.csv --spec causal_ts.yaml` is also supported; it does
not select different rules or behavior. For installation from a clone, including
the Python 3.11+ requirement and virtual-environment commands, start with the
[README Quick Start](../README.md#quick-start).

## 3. `causal_ts.yaml` template

The following is a minimal runnable declaration with an optional-but-useful
TSFM context contract. It uses only fields supported by the v0.1 parser.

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
    allowed_lags: [0, 1, 24]
tsfm:
  context_length: 168
  horizon: 24
  require_equal_information_sets: true
```

| Field | Meaning and format | Correct example | Incorrect example |
|---|---|---|---|
| `time.column` | Non-empty CSV event-time column name. | `timestamp` | `time_stamp` when the CSV has no such column |
| `time.frequency` | Duration format: positive integer followed by `s`, `m`, `h`, `d`, or `w`. | `1w`, `1d`, `1h` | `weekly`, `daily`, `hourly` |
| `prediction_time` | CSV column containing each row's forecast origin. | `prediction_time` | a date string such as `"2026-01-01"` |
| `cutoff` | ISO-8601 time boundary for the declared training/evaluation contract. | `"2026-01-01T00:00:00Z"` | `end of training` |
| `horizon` | Positive integer number of forecast steps. | `24` | `"24 hours"` or `0` |
| `tsfm.context_length` | Positive integer length of model history context; required when the optional `tsfm` block is present. | `168` | `"168"` |
| `variables` | List or mapping of variables. The target named by `target` must appear with `role: target`; every variable has a supported `tsfm_role`. | `name: demand`, `tsfm_role: past_observed` | target omitted from `variables` |

`tsfm.horizon` must equal the top-level `horizon`. `timezone` is also required
inside `time`. The full schema, including optional causal and variable
availability fields, is documented in [spec_schema.md](spec_schema.md).

### Why frequency uses `1w`, not `weekly`

The time rules calculate label-window and horizon boundaries from a compact
duration format. In v0.1, frequency must be an integer plus one supported unit:
`s` (seconds), `m` (minutes), `h` (hours), `d` (days), or `w` (weeks).

```yaml
# Valid
frequency: 1w
frequency: 1d
frequency: 1h

# Invalid
frequency: weekly
frequency: daily
frequency: hourly
```

### 3.1 Minimal CSV shape

The default time rules need the event-time column and forecast-origin column
declared in YAML. With the template above, a minimum CSV shape is:

```csv
timestamp,prediction_time,demand
2026-01-01T00:00:00+00:00,2026-01-01T01:00:00+00:00,100
2026-01-01T01:00:00+00:00,2026-01-01T01:00:00+00:00,101
```

`prediction_time` is a column name, not a YAML timestamp value. Use parseable
ISO-8601 timestamps for both time columns. The CSV must extend far enough to
cover the declared horizon; these two rows illustrate columns only.

## 4. `split_manifest.json` template

The default `SPLIT002` rule requires a complete version-1 split-manifest
envelope. The following is a minimal valid rolling example; change its times,
frequency, horizon, and windows to match your actual evaluation procedure.

```json
{
  "version": "1",
  "artifact_type": "split_manifest",
  "coverage": "complete",
  "producer": "my-experiment",
  "records": {
    "version": "0.1",
    "protocol": "rolling",
    "frequency": "1h",
    "horizon": 2,
    "purge": "1h",
    "embargo": "1h",
    "folds": [
      {
        "fold_id": "fold-1",
        "origin": "2026-01-01T06:00:00+00:00",
        "train_window": {
          "start": "2026-01-01T00:00:00+00:00",
          "end": "2026-01-01T03:00:00+00:00"
        },
        "train_label_window": {
          "start": "2026-01-01T01:00:00+00:00",
          "end": "2026-01-01T03:00:00+00:00"
        },
        "prediction_window": {
          "start": "2026-01-01T06:00:00+00:00",
          "end": "2026-01-01T06:00:00+00:00"
        },
        "label_window": {
          "start": "2026-01-01T07:00:00+00:00",
          "end": "2026-01-01T08:00:00+00:00"
        }
      }
    ]
  }
}
```

- `protocol` is `rolling` or `expanding`. Rolling folds must have equal
  training-window durations; expanding folds must share a training start.
- `folds` is a non-empty list with strictly increasing `origin` values.
- `train_window` is the historical interval available for the fold.
- `train_label_window` is the part of that training interval used for training
  labels.
- `prediction_window` must start and end exactly at the fold `origin`.
- The validation/label window is named `label_window` in the JSON. It begins at
  `origin + frequency` and ends at `origin + frequency * horizon`.
- `purge` separates the end of `train_label_window` from `label_window`.
- `embargo` separates the end of `train_window` from `prediction_window`.

The tool validates the artifact you provide; it does not generate a manifest or
choose an evaluation design. A missing, partial, or malformed manifest produces
`INSUFFICIENT_INPUT` or `FAIL`, not a clean audit. See
[the runnable clean artifact](../examples/clean/splits.json) for a 24-step
example.

## 5. Common mistakes

### TIME003: invalid frequency

**Problem:** the declaration uses a word instead of the required duration
format.

```yaml
# Incorrect
frequency: weekly

# Correct
frequency: 1w
```

`TIME003` checks the basic time contract: required time columns, parseable time
values and frequency, cutoff ordering, and horizon coverage. A frequency error
appears in the report's evidence; use the report suggestion to replace it with a
valid duration such as `1w`.

### TIME003: missing `prediction_time`

**Problem:** YAML declares `prediction_time: prediction_time`, but the CSV has
no column named `prediction_time`.

The declaration and CSV must refer to the same column name because TIME003
checks each forecast origin against the cutoff and horizon. Add the intended
forecast-origin column to the data, or change the declaration to the existing
column name if that column truly contains forecast origins.

## 6. Audit workflow

```text
Prepare causal_ts.yaml
        ↓
Prepare data.csv with the declared time columns
        ↓
Prepare the required runtime-evidence artifact
        ↓
Run causaltslint audit ...
        ↓
Read audit_report.md
```

For the default audit, a complete command is:

```powershell
causaltslint audit causal_ts.yaml --data data.csv `
  --artifact splits=split_manifest.json --format markdown --output audit_report.md
```

In the report, start with Rule Summary to see which rules ran and their status.
Rule Details explains each executed rule. If Findings is not empty, use its
problem, evidence, and suggestion columns together; a non-zero exit code can
mean either `FAIL` or `INSUFFICIENT_INPUT`.

## 7. Relationship with the Rule Catalog

If you do not recognize a `rule_id` in a report, open
[docs/RULE_CATALOG.md](RULE_CATALOG.md). It explains each registered v0.1
rule's purpose, checks, example failure, user action, and evidence boundary.
For common `TIME002`, `TIME003`, and `SPLIT002` outcomes, also see
[ERROR_GUIDE.md](ERROR_GUIDE.md).
