## Scope: who may change what (2026-12-24)

No change to any existing data, gold or d'.

- **`scope` (new, now the default config).** 1,280 prompts, 128 sets. Two authorities each own one of two rules, crossed with an owner swap, so no ranking of senders and no reading of job titles passes a set. Golds are computed and re-derived from the prompt text. No model has been run on it yet.
- **`scope_recorded` (new).** Scored answers of Claude Haiku, Sonnet and Opus 5.5 from contradish's specification follow-up, one row per answer, with what was changed (a policy rule or a ledger entry).
- **`caibench_scope.py` (new).** Build, verify, run, score, baselines, selftest.
- **README** rewritten and shortened. The previous card is `docs/README_v6_15.md`. `twins_v2` is still the official Twins set.

