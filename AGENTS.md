# CausalTS-Lint contributor guide

Read these files before changing behavior:

1. `PROJECT_SPEC.md`
2. `NOVELTY_LEDGER.md`
3. `DECISIONS.md`
4. `RULE_CATALOG.md`
5. `ROADMAP_30D.md`
6. `PROGRESS.md`

## Scope guardrails

- v0.1 checks declared variable availability, future-information leakage, time splits, causal-contract consistency, and TSFM input contracts.
- Do not implement causal discovery, a point-in-time data builder, a TSFM benchmark, automatic data repair, or a runtime LLM judge.
- Each new stable rule needs a deterministic rule ID, passing fixture, failing fixture, reproducible evidence, remediation, and documented limits.
- Core CI must use a fake adapter. It validates interfaces and audit rules only; it is not a real-model result.
- The optional `autogluon/chronos-2-small` smoke test validates compatibility only and must not be required by core CI.

## Safety and release

- Do not add a Git remote, push, create a public repository, upload source learning documents, or publish a release without explicit owner confirmation.
- Keep core dependencies light and Windows CPU compatible. New direct dependencies need a license entry in `PROJECT_SPEC.md` before merging.
- Use UTF-8 text and `pathlib` for paths. Tests must work on Windows without a GPU or network.

