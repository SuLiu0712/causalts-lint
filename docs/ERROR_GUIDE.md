# CausalTS-Lint error guide

Use this guide with the report's **Findings** table. Read all four columns:
`rule_id` identifies the rule, `problem` describes the observed inconsistency,
`evidence` contains the supplied values, and `suggestion` gives the next
correction to consider. A finding is about the inputs supplied to the audit; it
does not prove anything about omitted pipeline steps or real-world causality.

## TIME003

**Check purpose:** validate basic time-contract consistency and horizon coverage
against the supplied CSV.

| Common problem | How to understand it | How to fix it |
|---|---|---|
| `missing_required_columns` | The `time.column` or `prediction_time` named in YAML is absent from the CSV. The evidence lists `missing_columns`. | Add the correct time/origin column to the CSV, or change YAML only if its declaration was wrong. A prediction-time column must contain forecast origins, not an arbitrary date. |
| `invalid_time_values` with an evidence error mentioning `frequency` | The frequency is not in the supported duration format. | Use `1w` instead of `weekly`; similarly use `1d` or `1h`, not `daily` or `hourly`. |
| `prediction_before_cutoff` | At least one declared prediction origin is at or before the cutoff. | Correct the cutoff or prediction-origin column so predictions begin after the contract boundary. |
| `horizon_outside_time_range` | The observed data does not reach the end required by the declared horizon. | Provide data that covers the full label window, or correct the declared frequency/horizon if they are inaccurate. |

## TIME002

**Check purpose:** determine whether explicitly declared variable availability is
later than a row's forecast origin.

| Common problem | How to understand it | How to fix it |
|---|---|---|
| `feature is not available at prediction_time` | The evidence gives a variable, origin, available time, and reason. The value is declared available after that prediction origin. | Remove that value from the origin's inputs, move the origin later, or correct the availability declaration only if the recorded availability time is wrong. |
| `invalid_time` or `invalid_event_or_lag` in evidence | The relevant origin/event/availability value could not be interpreted as a time, or the declared lag could not be applied. | Use parseable ISO-8601 timestamps in the CSV and a supported duration format for `availability_lag`. |

TIME002 checks only explicit `available_at` or `availability_lag` declarations.
It does not verify an external publication calendar or hidden model inputs.

## SPLIT002

**Check purpose:** validate the explicit rolling or expanding split-manifest
contract.

| Common problem or status | How to understand it | How to fix it |
|---|---|---|
| `INSUFFICIENT_INPUT` with missing `splits` | The default audit did not receive a split-manifest artifact. | Supply `--artifact splits=split_manifest.json` with a valid v1 split-manifest envelope. |
| `invalid_manifest` | The supplied split manifest has an invalid structure or violates a checked window constraint. Its evidence `error` explains the first detected issue. | Correct the manifest's protocol, fold fields, time values, label windows, purge, or embargo to match the declared evaluation procedure. |
| partial coverage | The artifact producer declares incomplete evidence. This is not a clean result, even if no explicit split violation was found. | Supply a complete split-manifest artifact, or keep the result as insufficient rather than treating it as PASS. |

SPLIT002 does not choose a split strategy or decide whether your scientific
evaluation design is appropriate. It only checks the explicit manifest against
the implemented contract. For complete rule boundaries and examples, see
[RULE_CATALOG.md](RULE_CATALOG.md).
