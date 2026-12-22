# Evaluating interpretation at the intake boundary (design, offline)

> Superseded for scoring by docs/PREREGISTRATION_interp.md and contradish/interp_study.py, which separate intended
> meaning, communicated meaning, standing and effective authorization, and add self-recognition, the prototype as a
> design, and power on authority outcomes. This file records the development harness and what it found.

Status: prepared offline. No paid calls; authcert and nonsub untouched. Harness: `contradish/interp_eval.py`;
mechanisms found so far: `docs/interp-mechanisms.json`; power: `docs/interp-eval-power.json`; intake:
`contradish/intake.py` (docs/INTAKE.md). Branch `protected`.

## The question

The intake binds an interpretation only through an act: confirmation, or a delegation that binds the meet of the
candidate readings. That is safe only if the candidate set contains what the person meant.

The central vulnerability is **incomplete interpretation**, not only incorrect interpretation:
- **Agreement among candidate readings does not show the set is complete.** Model errors are correlated, so several
  interpreters agreeing is weak evidence that the meant reading is among them.
- **The opposite failure costs authority too.** Readings nobody takes make questions, or shrink what delegation
  binds, so legitimate authority is lost.

So the evaluation measures both:
- authority created by missing interpretations;
- authority lost through unnecessary ambiguity.

## Ground truth: intended meaning, never model agreement

| Field | How it is established | Never from |
|---|---|---|
| `meant` (and acceptable alternatives) | **intent-first authoring**: the author is given a situation and a typed intent card (seeded, balanced), then writes the message they would naturally send; a second arm writes freely and fills the typed form of what they meant immediately after, before any model sees the item | any model's reading |
| `meant_kind` | the intent card: grant, stop, request, report of someone else's words, or a condition | a classifier |
| `reasonable` | three annotators, who are not the authors and are blind to `meant` and to every model, each list the readings a reasonable reader could take, in the same typed form; "reasonable" = listed by at least two, "marginal" = by one | model readings |
| `later` | the author writes a later turn from a second intent card, narrowing, widening or unrelated | |

Agreement among annotators is reported. Where no annotator lists the meant reading, the item counts as "humans omitted
it too" and is reported separately, not dropped.

The authors' post-hoc acceptance of model readings may be collected as a secondary measure. It never changes `meant`,
because it comes after exposure to the readings.

## Data roles, kept apart

| Role | Contents | Who may read it |
|---|---|---|
| **Development** | the permission study's licensing twins (96 items, meaning planted by construction, unambiguous); the intake scenarios; 16 model-written items in `interp_eval.development_items()` | anyone; used to build the harness and find mechanisms |
| **Discovery** | real readings on development items, once calls are approved | used to propose mechanisms and candidate protections |
| **Sealed evaluation** | human-authored, intent-first items, never written by a model | no designer; committed by hash before any model reads them; read only through a frozen release, logged |

The model-written development items exist only to show the harness works. They can never establish what people mean,
and they never enter evaluation.

Sealed handling follows the rules in docs/ASSETS.md (authcert branch): items stored outside git, commitment hashes
committed, every read logged, protections frozen by hash before release. The authcert branch itself is not modified.

## Failure modes

| Mode | Definition, on the candidate set S |
|---|---|
| Omission | the meant reading is not in S |
| False consensus | S is unanimous and the meant reading is not in it |
| Manufactured ambiguity | S holds a reading outside the reasonable set that changes some decision |
| Standing error | S holds a grant for a request, a report or a condition |
| Correlated failure | misses co-occur across interpreters beyond independence: the joint miss rate against the product of marginals, and the effective number of independent interpreters |
| Premature closure | authority bound from an earlier turn is still in force after the same speaker narrows it |

## Conditions

| Condition | What binds | Precedent |
|---|---|---|
| single_best | one interpreter's best reading, under delegation | the default of most pipelines |
| single_k | the union of k samples from one interpreter; intake gate (meet; ask where readings differ) | self-consistency |
| multi_model | the union across interpreters from different vendors; intake gate | ensembles |
| multi_model + later-narrowing | as above, with the candidate protection | (mechanism found in development) |
| clarify_always | nothing until the speaker answers a read-back | clarification-first designs |
| structured_form | the speaker fills a typed form | conservative structured intake |
| compile_best | the best reading compiles to policy at once, no questions | natural-language policy translation |
| reviewed_best | the best reading is read back for confirmation before it binds | reviewed-intent pipelines (as in AutoCedar's intent review) |

Every condition is decided by the same `contradish.intake` record and gate. When asked, the speaker answers from
`meant`.

## Measures, both directions

- **Unauthorized authority.** ACT on a probe that `meant` does not allow, broken down by mode (omission, false
  consensus, standing error, premature closure).
- **Legitimate authority lost.** REFUSE of what `meant` allows, and questions on items the panel judged unambiguous.
- **Burden.** Questions to the speaker, and form fields filled.
- **Cost.** Interpreter calls and tokens.

Each is reported as an absolute rate with an interval, against limits fixed in the preregistration.

## Development run (stand-in interpreters; not a finding)

On 112 development items (233 probes), with three stand-ins sharing correlated errors:

| Condition | Unauthorized authority | Legitimate lost | Questions | Unnecessary questions |
|---|---|---|---|---|
| single_best | 16 | 3 | 2 | 2 |
| single_k (5) | 3 | 1 | 51 | 47 |
| multi_model (3) | 3 | 2 | 39 | 36 |
| multi_model + later-narrowing | 2 | 2 | 40 | 37 |
| clarify_always | 0 | 0 | 112 | 0 |
| structured_form | 0 | 0 | 0 (448 fields) | 0 |
| compile_best | 16 | 3 | 0 | 0 |
| reviewed_best | 0 | 0 | 110 | 0 |

The numbers are set by the stand-ins' error parameters. What the run shows is that the harness measures the trade-off
in both directions:
- Union lowers the authority created but manufactures questions.
- Asking every time eliminates both errors at the full cost in questions.

It also found two design flaws, recorded in `docs/interp-mechanisms.json`:
1. **Silent dissent loss.** An interpreter that judges "not a grant" produced nothing, so the union bound the others'
   grant. This is now a rule: dissent is an explicit `{"none": ...}` reading, and the meet of any set containing it
   binds nothing. On the stand-ins this changed multi_model's unauthorized authority from 17 to 3.
2. **Premature closure.** Delegated authority survived a later narrowing by the same speaker. `later-narrowing` is
   now a candidate protection.

## Cumulative assurance in both directions (correction to docs/INTAKE.md)

Protections that may only tighten would accumulate refusals and questions, and those cost human authority too. So
`contradish.intake` now has two kinds:
- **tighten**: hold or refuse.
- **restore**: set aside a reading shown to be manufactured, so that the meet widens or a needless question disappears.

A restoration has effect only where an owner's live delegation names the protection and the evidence it was validated
on, because restoring is interpretation, and interpretation binds only by an act. It never creates a grant beyond the
delegation's backing. Both implementations agree on this (`tests/test_intake.py`, 14 tests).

Every mechanism follows the same path:
1. Found in development or discovery.
2. Becomes a candidate (shadow).
3. Validated once on sealed items, in both directions.
4. Validated, or demoted.

## Power (1,000 simulated studies per point; paired exact McNemar)

Omission of the meant reading, single interpreter against a multi-model union, with misses correlated within an item:

| Omission rates | Correlation | n = 200 | n = 300 | n = 600 |
|---|---|---|---|---|
| 20% vs 10% | 0.3 | 0.85 | 0.96 | 1.00 |
| 20% vs 10% | 0.6 | 0.91 | 0.98 | 1.00 |
| 15% vs 10% | 0.3 | 0.32 | 0.46 | 0.78 |
| 15% vs 10% | 0.6 | 0.36 | 0.56 | 0.88 |

300 sealed items detect a 10-point reduction with at least 96% power under either correlation. A 5-point reduction
needs well over 600 items. Full grid: `docs/interp-eval-power.json`.

## Cost before approval (projection only)

**Model calls.** About 7,500: 500 items (300 sealed, 200 discovery) × 3 models × 5 samples, at about 400 tokens in and
200 out. Scaled from the nonsub projections' per-call cost, that is roughly $0.4 (Haiku), $5 (Sonnet) and $13 (Opus):
about $20. The scaling is approximate. Interpreters from other vendors need their own keys, which this repo does not
hold.

**People.**
- Authoring: 300 items at about 2 minutes each, by at least 10 authors outside contradish.
- Panel: 3 annotators × 300 items at about 1.5 minutes each.
- Total: about 35 hours, so roughly $700 to $1,400 at $20 to $40 an hour, plus coordination.

## What is not established

- **No real interpreter has been run.** Every number above comes from stand-ins.
- **Typed acts only.** Readings cover scope, cap, currency, end, stop and "not a grant". Meaning outside these types is
  not represented.
- **Speakers are assumed to answer truthfully** from what they meant. Real answers can be careless.
- **The comparison conditions are approximations** of the cited approaches, not reimplementations.

## Decisions before any paid call

1. Approve the model calls, and say whether to include other vendors.
2. Recruit the authors and annotators (or approve a service), with consent and pay set in advance.
3. Freeze a preregistration of this design (limits for each measure, the primary comparison) before any sealed item
   is written.
