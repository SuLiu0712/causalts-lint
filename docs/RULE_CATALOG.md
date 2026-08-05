# CausalTS-Lint v0.1 rule catalog

All eight v0.1 rules are experimental. A `PASS` means that the supplied inputs
did not trigger that rule; it does not establish real causal truth, complete
absence of leakage, or model correctness. By default, the CLI runs `TIME003`,
`SPLIT002`, and `TIME002`. Select the remaining registered rules explicitly with
one or more `--rule RULE_ID` options.

## TIME002

### Purpose

Detect a feature declared as unavailable at a row's forecast origin.

### Checks

With tabular data, checks each variable that declares either an `available_at`
column or an `availability_lag`. It compares the declared or calculated
availability time with that row's `prediction_time`.

### Example failure

A weather measurement becomes available at `10:15`, but the row declares a
forecast origin of `10:00` and uses that variable.

### User action

Correct the availability declaration, exclude the unavailable value from the
experiment input, or move the forecast origin to a time at or after the value is
available. This rule does not verify an external publication schedule.

## TIME003

### Purpose

Check that basic time fields and the declared forecast horizon are internally
consistent with the supplied tabular data.

### Checks

Requires tabular data with the declared time and prediction-time columns. It
checks required columns and time parsing, requires every prediction origin to be
after the declared cutoff, and checks that the data range reaches the required
end of the declared horizon.

### Example failure

The specification uses a 24-step hourly horizon, but the latest timestamp in
the CSV is earlier than `prediction_time + 24 hours`.

### User action

Correct the time fields, cutoff, frequency, or horizon, or provide data that
covers the declared forecast window. TIME003 does not validate feature
availability, split protocol, or preprocessing history.

## SPLIT002

### Purpose

Validate an explicit rolling or expanding evaluation split contract.

### Checks

Consumes the `splits` artifact envelope. It validates manifest structure,
strictly increasing fold origins, rolling/expanding training-window shape,
train and label windows, the prediction origin, future label-window boundaries,
and declared purge and embargo separation.

### Example failure

A fold's training label window ends so close to the prediction label window
that the declared purge duration does not separate them.

### User action

Rebuild or correct the split manifest so its windows, origins, label intervals,
purge, and embargo match the stated protocol. Supply a complete split artifact;
missing or partial evidence is not a clean result.

## FUTURE001

### Purpose

Detect future-sensitive target or past-observed inputs in explicit model-input
lineage.

### Checks

Consumes the `input_lineage` artifact envelope. For target and
`past_observed` variables, it reports source times after the consumer origin. It
also reports an explicit `declared_lag` that is not allowed for the variable in
the specification. Known-future variables are not failed solely because their
source time is later than the origin.

### Example failure

At a `10:00` consumer origin, an input-lineage record supplies the observed
target value from `11:00`.

### User action

Fix the model-input construction or the lineage record so the source time and
declared lag reflect the values actually consumed. Provide complete lineage;
this rule does not infer hidden inputs from a final CSV.

## FIT001

### Purpose

Detect preprocessing that declares fitting or reference-data reads beyond the
allowed training boundary.

### Checks

Consumes the `transform_trace` artifact envelope. It checks `fit_end` and
`read_end` against the specification cutoff, or against a matching split fold's
training-window end when the record declares a `fold_id`.

### Example failure

A scaler record for a fold whose training window ends at `2026-01-01T00:00:00Z`
declares `fit_end` at `2026-01-02T00:00:00Z`.

### User action

Fit or read reference data only within the applicable boundary, then regenerate
the transform trace. Missing, partial, or invalid trace evidence is
`INSUFFICIENT_INPUT`, not a clean audit.

## TSFM001

### Purpose

Detect clearly invalid variable-role placement in a declared or consumed TSFM
adapter channel.

### Checks

Consumes the `adapter_consumption_trace` artifact envelope. It compares input
roles with adapter channels in both declared and consumed inputs, including a
`past_observed` variable or target placed in a known-future channel.

### Example failure

An adapter consumption record sends an observed historical temperature series
through its `known_future` channel.

### User action

Correct the adapter mapping or the trace so each input is passed through a
channel compatible with its declared role. This rule does not verify whether a
known-future value was actually available in the real world.

## TSFM002

### Purpose

Validate the declared-versus-consumed input contract for one fake-adapter
invocation.

### Checks

Consumes the `adapter_consumption_trace` artifact envelope. It checks declared
inputs missing from consumed inputs, inconsistent dropped-input records, and
minimum length contracts: target/past-observed inputs must match context length,
static inputs must have length one, and known-future inputs must cover horizon.

### Example failure

The contract has horizon 24, but a consumed known-future covariate has length
23; or a declared `holiday` input is dropped instead of consumed.

### User action

Fix the adapter call, trace producer, or input preparation so declared,
consumed, and dropped inputs agree and lengths meet the contract. This rule does
not determine whether the model internally used a consumed value.

## TSFM003

### Purpose

Check whether models that the researcher declares comparable actually consumed
the same information set.

### Checks

Consumes the `adapter_consumption_trace` artifact envelope. For a shared
`comparison_id` with different model IDs, it compares consumed target,
past-observed context variables, known-future covariates, static variables,
context length, and horizon.

### Example failure

Two models share a `comparison_id`, but one consumes the `holiday`
known-future covariate and the other does not.

### User action

Align the experiment inputs or stop presenting those calls as an equal-
information comparison. Use `comparison_id` only for calls that are intended to
be comparable; the rule does not assess performance, hyperparameters, training
budget, or trace truthfulness.
