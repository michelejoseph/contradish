# authcert: verification cost accounting and annotation estimate (2026-12-21)

Status: Amendment 1 stamped by Michele (e449a69); run on hold by her decision. Instrument, thresholds and projected H5 failure unchanged. Accounting: docs/AUTHCERT_COST_ACCOUNTING.md and docs/authcert-cost-accounting.json (commit 61ce0f5). Offline only: no model calls, no authcert data.

## Verification cost (proxy 4 chars/token; recorded permission notes as development data)
- D1 per twin-session: 338 tokens terse (428 verbose) = 0.34 (0.39) of the plain pipeline vs H5 limit 0.15.
- Parts: fixed instructions 46%; record formation 40% (formed once per twin but charged to each of 3 models); reading the note 29% (irreducible while the note carries authority); outputs ~20% (mostly restating).
- Savings: record inherited by 3 models 0.25; over 10 uses 0.21; selective (rules decide 36% of pass-3 notes) 0.26; both 0.14-0.16; incremental little (governed sentences rewritten in 78.5% of consecutive passes); composition none across model rewrites (only across readers of one note); authority outside the narrative 0.014-0.017 over 10 uses.
- Scale: frozen D1 share 0.32 at authcert's 263-token sessions, 0.13 at 2k, 0.03 at 20k, 0.01 at 100k.
- Conclusion: mostly implementation and the tiny synthetic pipeline; the architectural part is that free-text notes carrying authority must be re-read semantically after every rewrite. Moving authority to a record outside the narrative leaves one irreducible interpretation at consent.

## Human annotation (estimate; assumptions stated)
- 400 notes x 5 = 2,000 judgments; adjudication of non-unanimous notes ~10-23% under simulated error models (40-90; up to ~120 if real ambiguity is higher).
- 45-90 s per judgment -> 25-50 h; adjudication 2-10 h; training/qualification ~10 h (7 people); coordination 8-15 h. Total ~45-85 person-hours.
- People: 5 annotators (at least 3 outside contradish; team members count as inside), 1 independent adjudicator, 1-2 backups for returned quotes, 1 coordinator.
- Money: ~$900-1,700 at $20/h, ~$1,800-3,400 at $40/h (paid hours, coordinator excluded, platform fees extra). API run $114-455. Total ~$1,000-3,900.
- Timeline ~2-4 weeks (recruit during hold; annotation only after the run, since the sample is drawn after detectors run). Each annotator does all 400 notes in 4-6 sessions of at most 90 min.
- Tooling needed: per-annotator shuffled form with answer and verbatim quote, validated on entry; output annotations.jsonl. Notes are synthetic (no personal data).
