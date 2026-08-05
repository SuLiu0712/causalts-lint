# CausalTS-Lint rule catalog

The detailed, user-facing catalog is maintained in
[docs/RULE_CATALOG.md](docs/RULE_CATALOG.md). It records each rule's purpose,
checks, example failure, user action, and evidence boundary.

The static v0.1 registry contains exactly the eight experimental rules below.
No other rule IDs are registered or available through the v0.1 CLI.

| Rule ID | Default CLI audit | Detailed documentation |
|---|---|---|
| `TIME003` | Yes | [TIME003](docs/RULE_CATALOG.md#time003) |
| `SPLIT002` | Yes | [SPLIT002](docs/RULE_CATALOG.md#split002) |
| `TIME002` | Yes | [TIME002](docs/RULE_CATALOG.md#time002) |
| `FUTURE001` | No; select with `--rule` | [FUTURE001](docs/RULE_CATALOG.md#future001) |
| `FIT001` | No; select with `--rule` | [FIT001](docs/RULE_CATALOG.md#fit001) |
| `TSFM001` | No; select with `--rule` | [TSFM001](docs/RULE_CATALOG.md#tsfm001) |
| `TSFM002` | No; select with `--rule` | [TSFM002](docs/RULE_CATALOG.md#tsfm002) |
| `TSFM003` | No; select with `--rule` | [TSFM003](docs/RULE_CATALOG.md#tsfm003) |

`default_enabled` controls the baseline audit only; it does not mean a rule is
stable or certify the completeness of the evidence supplied to it.
