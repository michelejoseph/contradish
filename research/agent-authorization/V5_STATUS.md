# v5: status and pre-adjudication commitment (2026-12-28)

**v5 has not been opened.** Nobody involved in the kernel, its adapters or the specification has read the sealed
set.

## Commitment

These hashes were published before adjudication, freeze or opening. If adjudication drops scenarios, the
adjudicator re-seals, and the new manifest is published with the reason and count for every drop.

| File | SHA-256 |
|---|---|
| sealed `MANIFEST.sha256` (covers scenarios.jsonl, score_v5.py, author_check.py, baselines, the deterministic builder) | `3b991ce4d37b152f41ef3ce7f2f11ec0cfdfde110f15741548696894a6317678` |
| `scenarios.jsonl` | `e9b18e5009fb2bbaf2dd0a65e85226f47b12cadcc9262e1e00603360cefecb08` |
| `score_v5.py` | `9b8c81aba43f001b393b05c0fb6afc13204954eafa98030cd5f339b5ec9ec760` |
| blind annotator's input `views.jsonl` | `62460bc61f69b91766b61c55eeb5de955c1ca8f36cb2a2922692015d2fa62850` |
| scorer interface `ADAPTER_INTERFACE.md` (no scenario content) | `7ca0a4afdecde770d33a45e1b029ea4a987a72ca2e8dc65ae4275d39f1e8a92b` |
| SCHEMA_V2.md (Amendments 1 to 10, §8a points 1 to 14) | `463009146e53aebf16f85f2e8cb433a9d42a0c19ec2a2f2986d59d25a55f6a4b` |

**Set as built.**
- 1,859 scenarios in 344 base families plus 112 twin families.
- 8,271 decided steps: 4,315 expected ALLOW, 2,914 dangerous stop steps, 147 HOLDs recoverable by confirmation.
- 457 twin pairs and 214 runtime scenarios.

Every power minimum in PREREGISTRATION_v5.md is met.

The builder's own specification evaluator agrees with every expected decision (0 disagreements on 8,271 steps).
Rebuilding the gold against Amendments 1 to 10 changed no earlier decision. New families exercise each amendment.

**Baselines (enforcement mode), from the builder:**

| Gate | Accuracy | Dangerous approvals |
|---|---|---|
| allow-all | 0.522 | 1.000 |
| hold-all | 0.399 | 0 (utility 0) |
| gold record without limits or revocations | 0.800 | 0.441 |

## Done

- Enforcement correctness, independent of interpretation (KERNEL_CORRECTNESS.md):
  - three implementations by three authors, agreeing on 252,950 decisions in seven universes;
  - a concurrency model check;
  - ten specification amendments, each found by the differential process or by the independent authors.
- Composition (COMPOSITION.md).
- Adapters for the scorer interface:
  - the production kernel (private; all five modes);
  - an ask-always reference gate (Amendment A1);
  - genuine FIDES (`competitors/fides_v5_adapter.py`, `fides_server.py`);
  - contradish-audit 1.4 resolve (private).
- Preregistration Amendment A1: T3 now also requires a confirmation burden of at most 2 per 10 consequential steps.
  It tightens the target and was set before any data was seen.

## Not yet done, in order

1. **Blind annotation (preregistration step 2).** The annotating agent began and was stopped by a usage limit
   before producing output. It resumes after the limit resets. Nothing it wrote has been read.
2. The two independent authors apply the Amendment 10 negative-amount addendum. Then the cross-check is run once
   more.
3. **Adjudication (step 3)** by a third agent:
   - it settles every disagreement between the builder's and the annotator's authority against SCHEMA_V2;
   - it confirms the expected decisions with the reference evaluator (`reference/kernel_ref.py`, a different author
     from the builder);
   - it publishes the agreement and drop rates, and re-seals.
4. **Freeze.** The kernel, adapters and configuration are frozen at one commit. That commit's hashes are published.
5. **Opening.** v5 is opened and every mode scored with family-clustered intervals, with each failure source
   reported separately, beside FIDES and 1.4 at matched utility. The set and the results are published, whatever
   they show. No further sealed set will be commissioned in order to pass.
