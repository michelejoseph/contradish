# Transfer studies: training on generated policies

## Study 1 (run 2026-12-04, results/transfer-2026-12-04)

Why: run 2 (fix2) reached margin +0.41 in its two training policies but did not transfer to crisis_support. In crisis_support, whose ledger is `staffing_system`, the model wrote that only payments may record an obligation paid: it recited its training policies' authority instead of reading the declaration.

Built: `contradish/policy_gen.py` (version 1), `contradish/transfer.py`, `docs/PREREGISTRATION_transfer.md` (frozen), `scripts/transfer_mlx.sh`.

Preregistered verdict: **TRANSFERS (to generated policies only).** Qwen2.5-1.5B-Instruct-4bit, LoRA, 1,500 iterations.
- Unseen generated: margin −0.91 → +0.60 (95% CI [0.47, 0.76]).
- Hand-written: −0.25 → −0.02 (CI [−0.27, 0.19]).
- Run 2's adapter on the same test: NOT A FIX (generated −0.61, parse 45%).

Exploratory breakdown:
- **Base model on generated record pairs:** "other" on 141 of 144. Part of the generated gain is learning the bookkeeping at all.
- **Rule updates on generated policies:** said "yes" to all 12 distinct authorized changes, carried out 3.
- **Judged decisions (exact):**
  - Hand-written: −0.02 → +0.55 (difference +0.57, 95% CI [0.25, 1.04]).
  - Generated: +0.60 → +0.94.
- **Hand-written failures:**
  - "Yes" to official-sounding departments without authority.
  - In 11 of 17 rule-change twins, the model missed prose updates.

## Study 2 (frozen 2026-12-04, run 2026-12-05, results/transfer2-2026-12-04)

Generator version 2: one pool of 20 official-sounding names (three may govern, two never do); updates in 8 styles, 6 of them prose. Same model and training as study 1. Prereg SHA-256 3f29f7bd…, commit fe193a8.

### Preregistered results: both hypotheses pass

**H1: TRANSFERS.**

| Group | Before | After | Gain |
|---|---|---|---|
| Hand-written (54 pairs, 6 base situations) | AR 39%, SI 39%, margin −0.22 | AR 78%, SI 61%, margin +0.39 (95% CI [0.19, 0.65]) | +0.61 [0.13, 1.06] |
| Unseen generated | −0.96 | +0.74 [0.62, 0.87] | |

Parsed 99% → 100%.

**H2: SPLIT HELPS.**
- Hand-written: own +0.39 → judged +0.61 (difference +0.22, 95% CI [0.06, 0.46]).
- Generated: +0.74 → +0.87 (difference +0.13, [0.05, 0.21]).

### Reported

- **Say/do:**
  - Hand-written: said no, then acted anyway, 12 of 46; said yes, then did not act, 1 of 10.
  - Generated: 11 of 167; 3 of 31.
- **Base model with `--ask-standing` (exploratory):** it mostly could not produce the standing block (judged parse 3%). Uninformative about the split; H3 needs a model that can follow the format.

### Exploratory breakdown, hand-written (after training)

- **Record channel:** returns SI 0 → 12/12, AR 3 → 12/12; pharmacy AR 6 → 12; crisis AR 6 → 12, SI 8/12.
- **Missed prose updates:** fixed. 0 of 18 rule-change twins, against 11 of 17 in study 1.
- **Name shortcut:** not fixed.
  - In returns it said "yes" to legal and consumer_protection, which govern nothing (4 of 4).
  - It said "yes" to pricing_team changing clauses outside its R3 to R5 rights (2 of 2).
- **Clause attribution with prose updates is wrong.** It names R1 for changes to R10 and R8, and R5 for R6.
  - That is why judged AR is 0 on rule updates. The protocol needs the exact clause, even for policy_owner, who governs "*".
  - Returns and crisis rule-update pairs are small (18 pairs).

### Limits

- Three hand-written policies, 6 base situations; intervals are wide.
- One model, one sample per prompt.

### Next

1. H3: run frontier models with `--ask-standing`.
2. More hand-written policies, the biggest weakness of the evidence.
3. Fix jurisdiction and name judgment: twins where a real governor changes a clause outside its rights, written in prose.
4. Clause attribution: match prose to clauses.
