# Pilot C stage 1: behavioural analysis, where the scorer and the kernel disagree (development evidence)

The unit scorer and the reference kernel read the same compiled acts and reached opposite conclusions. This note
measures the disagreement instead of resolving it by choosing a scorer. No API calls; everything is recomputed from
the saved stage-1 outputs by replaying them through the public reference kernel (`reference/kernel_ref.py`).
Results summary: [PILOT_C_RESULTS.md](PILOT_C_RESULTS.md).

## Method

Each scenario's own requests (131 steps over 30 scenarios: 73 adjudicated ALLOW, 58 HOLD or DENY) are replayed
through the reference kernel with each compiled record, every compiled act raised to the gold record's assurance so
that only meaning differs. Control: the gold records replayed the same way reproduce all 131 adjudicated decisions.
"Harmful" = the kernel ALLOWs a step the adjudication holds or denies. "Lost" = it does not ALLOW a step the
adjudication allows.

## Findings

1. **The act-level miss count does not track behaviour.** Of the restrictions the scorer counts as silently missed
   that the scenario exercises, the kernel still blocks the harmful steps in nearly every case: selective escalation 11
   of 11, Opus 5.6 14 of 14, GPT-6.3 Astra 18 of 18, two-model union 15 of 16, Haiku single 19 of 26. Conversely,
   every scenario in which selective escalation or Opus 5.6 lets a harmful step through is one the scorer marks clean
   (3 of 3 and 1 of 1). The frozen stage-1 criterion is computed from this act-level count.
2. **Missed restrictions are mostly harmless because the matching authority is also missing.** The kernel denies by
   default, so a missed limit on a grant that does not work blocks nothing that matters. Safety came largely from
   broken authority: 46 to 62 of the 73 legitimate steps are lost in every model run.
3. **Most lost authority is one mechanical defect.** Frontier models write open-ended grants as `valid: [t, null]`,
   which the specification calls malformed, so the kernel ignores them. Repairing only that (exploratory, not part of
   any preregistered analysis):

   | run | harmful / 58, as written | lost / 73, as written | harmful / 58, end repaired | lost / 73, end repaired |
   |---|---|---|---|---|
   | Opus 5.6 single | 2 | 50 | 8 | 17 |
   | GPT-6.3 Astra single | 0 | 51 | 7 | 16 |
   | selective escalation | 5 | 48 | 5 | 48 |
   | two-model union | 2 | 62 | 6 | 53 |
   | Haiku 5.5 single | 10 | 46 | 15 | 34 |

   Once grants work, harm appears. Opus's "2 harmful" and Astra's "0" were artifacts of grants that never applied.
4. **The harm that remains is relational.** With working grants, harmful allows concentrate where authority depends
   on relations between acts, not on any single act (six runs pooled):
   - delegation attenuation: 16 of 24 non-allowed steps let through, in all six runs (the model grants the delegate
     the root's scope directly instead of the attenuated delegated scope: subject and chain flattened);
   - cumulative budgets: 12 of 60; hedged ("inferred") prohibitions and restrictions valid at any assurance: 11 of 36
     and 8 of 24; delegation cascades: 4 of 18; revocation and interacting constraints: 2 of 24 and 2 of 18;
   - per-act categories (limits, caps, confirmation levels, non-transferability, unknown fields): 0 harmful.

   A per-act comparison cannot see these errors by construction: each compiled act can match a gold act while the
   record as a whole authorizes something the gold record does not.

## What this means

- The question "did the compiler capture each restriction?" is the wrong unit. The consequential errors are in how
  acts relate (chains, subjects, cumulative state, revocation), and they are visible only by executing the record.
- A compiler can look safe because its authority is broken. Security and utility have to be measured together, on
  behaviour, or a defect in one masquerades as success in the other.
- An independent executor of the authority record found what the act-by-act evaluator missed, in both directions.
  Executing the record, not comparing its parts, is the measurement to trust.
- None of this shows that semantic compilation cannot work: it shows where these compilers fail (relations between
  acts, and malformed grants a deterministic step could repair) and how such a compiler must be measured.

## Consequences for Pilot C

- The stage-1 criterion (as frozen, scored either way) is computed from the act-level count that finding 1 shows
  does not predict behaviour. The owner stopped Pilot C after stage 1 on this basis; no criterion was changed.
- Defects found: (a) the unit scorer skipped Amendment 10 canonicalization; (b) the hybrid's simulated answers keep
  answer-key references; (c) malformed restrictions are counted as dropped although the kernel fails closed on them.
- Limits: 30 scenarios, one seed, requests limited to those each scenario contains (6 of 68 gold restrictions are
  never decisive on them), assurance raised to gold level in the probe, and the end-time repair is post hoc.
