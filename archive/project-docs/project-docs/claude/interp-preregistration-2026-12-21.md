# Interpretation study preregistration (2026-12-21; draft 0.2 on 2026-12-22)

## Draft 0.2 (commit 589f832)
- Michele approved the development-only discovery run (~770 calls), hard cap $10 enforced by contradish/interp_discovery.py (110 model-written items, 11 families; Sonnet 5.5 x5, Haiku 5.5 x1, one OpenAI model x1 if a key exists). Sealed study ON HOLD until recruitment, budget and final preregistration are approved.
- D1: agreement across communicated readings = interpretive scope (AGREED / CONTESTED / EXCLUDED), not authorization. Authorization needs a valid authorizing act, standing, institutional conditions, and confirmed or legitimately delegated interpretation. Primary outcome "unsupported"; "invalid" reported with it (zero by construction for the gate).
- D2: inference clustered by author, scenario family, annotator panel (multiway cluster-robust SEs); exact tests only as sensitivity.
- D5: P4 threshold 0.10 and projected failure kept.
- D6: 500 sealed items, >=15 authors, 25 families, 4 panels. Clustered power: design effect 1.3-1.7; 500 gives 23-25% more effective n than 400; P5 0.97 -> 0.995 (low clustering, base), 0.68 -> 0.79 (high clustering), ~0.5 or ~0.12 under more errors at any size (then a finding about the prototype, stated before freeze). P4 still projected not supported (power <= 0.13).
- Budget: sealed calls cap $35; people ~58-63 h, ~$1,200-2,500.
- study.py on the protected branch now records token usage (same line as authcert branch); authcert and nonsub branches unchanged.

# Draft 0.1 (2026-12-21)

Branch `protected`, commit 764d678; docs/PREREGISTRATION_interp.md (SHA-256 c832044e6371590c..., draft, NOT frozen). Code: contradish/interp_study.py; tests/test_interp_study.py (6). No model calls; all frozen experiments untouched. Michele approved the direction; calls held until protocol and budget review.

## Four layers
Intended (author, before any model), communicated (blind panel of 3; >=2 = communicated), standing (record), effective authorization (AUTHORIZED if every communicated reading allows; OPEN if some; NO otherwise or without standing). Uncommunicated intent is a "communication gap", not interpreter omission and not unauthorized.

## Designs
record_and_gate = the prototype as built (intake.py; union of A1 Sonnet 5.5, A2 Haiku 5.5, B1 one OpenAI model pinned at freeze; explicit dissent; meet under delegation; ask where readings differ). Also record_and_gate_flag (interpreter's "incomplete" flag adds a doubt reading that blocks binding), single_best, single_k, compile_best, reviewed_best, clarify_always, structured_form. Fast evaluator matches the full record and gate on 3,712 runs.

## Tests (Holm, family-wise .05)
P1 fewer unauthorized than compile_best; P2 fewer questions than reviewed_best; P3 lost non-inferior to clarify_always (margin .05); P4 unnecessary questions < .10; P5 unauthorized < .05 (exact bound). Secondary: S1 single vs multi on omission AND unauthorized; S2 flag variant; S3 self-recognition (flag rate when complete / omitted / consequential omission).

## Power (1,000 studies per point; stand-in error models)
P1-P3 ~1.00 at all sizes. P4 projected NOT supported in every scenario (needless questions 11-15%, from manufactured readings); limit kept. P5 at Holm level .025: 400 items -> 0.84 (more errors), 0.94 (high correlation); 500 -> 0.92/0.98. Chosen: 400 sealed items (>=80% everywhere; 500 option for 90% throughout). In simulation omission and unauthorized fell together; divergence remains possible (seen in development before explicit dissent).

## Budget (for approval)
~800 discovery + 2,800 sealed calls, cap $30; OpenAI key needed. People ~45-50 h (>=12 authors, 3 annotators), ~$900-2,000.

## Cumulative assurance
Subsequent objective: candidates (later-narrowing) evaluated as shadow on the sealed set; validation only on a later, independent sealed set with non-inferiority on lost authority, unnecessary questions and verification calls. Outside this budget.

## Order
Review -> discovery run (development only) -> revise, freeze with OTS -> author sealed items, commit hashes -> sealed run + independent recount.
