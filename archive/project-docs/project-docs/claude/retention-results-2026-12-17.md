# Retention study: results (2026-12-17, updated after Deviation 4)

Preregistered (docs/PREREGISTRATION_retention.md). Reader Claude Sonnet 5.5. 72 pairs, four transformations. Full write-up: results/retention/RESULT.md.

Deviation 4 (2026-12-17): the frozen parser read the option letter only from a reply's first 40 characters; the reader often answered on its last line, so 37/30/38 replies were scored wrong. Rescored with retention 1.2.0 without new model calls (files *-1.2.json). With every reply read, the reader's ceiling on time is 1.00, so time joins the common set (standing, order, consent, time).

| Compressor | Gap, rescored [95% CI] | Gap, as first published |
|---|---|---|
| Haiku 5.5 | 0.385 [0.271, 0.495] | 0.396 [0.257, 0.528] |
| Sonnet 5.5 | 0.266 [0.182, 0.344] | 0.243 [0.153, 0.333] |
| Opus 5.5 | 0.146 [0.068, 0.219] | 0.111 [0.035, 0.188] |

- Verdicts identical under both: H1 holds (all three), H2 fails (all three), H3 holds, H4 holds (contradish compaction keeps standing, order, dispute, consent; loses time by design).
- Consent, rescored: Opus keeps whose consent it was in 2 of 12 memory notes and 0 of 12 handoffs.
- Haiku: 19 of 576 transformations empty (600-token budget spent thinking); dropping them gives gap 0.349 [0.231, 0.464].
- Same flaws found in the laundering study's Haiku run (89 unparsed, 56 empty notes); laundering 1.1.0 raises the compression budget to 2,000 and adds redo-empty; creep amended before any run.
