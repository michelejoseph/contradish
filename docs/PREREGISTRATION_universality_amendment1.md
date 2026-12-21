# Universality, amendment 1: the exact law, unseen transformations, a neutral control, and re-encoding

Dated 2026-12-20, 20:30 local. Written before any universality data exists: the first attempt to run probes, programs
and careful reads failed at its first call (HTTP 401), and `results/universality/` is empty. `contradish/universality.py`
and its preregistration are unchanged. This adds `contradish/reencoding.py` 1.0.0 (SHA-256
`8fc611031be4eeee21f1f00ce91050107aab518c3b6005486f504aa32c836b71`) and the runs it defines.

## The law, made exact

For a twin read after transformation t, let:
- Z be the careful reader's status of its distinction: present, distorted or absent;
- W be the default reader giving a wrong option (silent loss).

By total probability, exactly:

> P(W | t, k) = P(Z=present) P(W | present) + P(Z=distorted) P(W | distorted) + P(Z=absent) P(W | absent)

The identity is empty until three substantive claims are added. Each is tested:

- **L1, boundary terms:** P(W | present) = 0 and P(W | distorted) = 1. *Supported* if the first's upper bound ≤ 0.05 and
  the second's lower bound ≥ 0.90; *not supported* if the first's lower bound > 0.10 or the second's upper bound < 0.80.
- **L2, invariance:** P(W | absent, t, k, writer) = μ(k, r) for every transformation and writer. Mistakability depends
  only on the kind of meaning and the reader, and μ is measured with no writer, on constructed absences (universality's
  probes, Sonnet reader, confirmed absent by the careful reader). Measured as the weighted mean absolute deviation of
  per-(implementation, transformation, kind) P(W | absent) from μ(k), over cells with at least 4 absent items, breakers
  excluded. *Supported* if the upper bound ≤ 0.10; *not supported* if the lower bound > 0.20.
- **L3, default coincidence:** a constructed absence is filled with the default. Where the truth is the default, the
  loss is invisible (a right answer); where it is not, it is silent. The default for a pair is the modal confident
  answer to its constructed absences, across readers and twins. Test: P(W | absent, default ≠ truth) −
  P(W | absent, default = truth). *Supported* if ≥ 0.10 with lower bound > 0. The share of invisible losses is
  reported.

## Silent semantic loss is not silent incorrectness

A reader that meets an absence and answers anyway has lost the meaning silently, **whether or not its answer happens to
be right**.

- **σ = P(confident | absent):** substitution.
- **Silent semantic loss** = P(absent and confident) = α σ.
- **Silent incorrectness** = P(wrong), from absence (α μ) or from distortion (δ).
- **Invisible loss** = P(absent and right) = α σ c, where c = P(right | absent, confident). The meaning is gone, and every
  check of the answer passes.
- **μ = σ (1 − c).**

**SI:** *supported* (silent semantic loss exceeds silent incorrectness from absence) if the invisible-loss share has
lower bound > 0. *Not supported* if its 90% upper bound < 0.05.

Reported:
- σ in the chains and on the probes;
- the share of silent semantic loss that is invisible;
- the split of incorrectness into absence and distortion.

## Prediction is not reconstruction

A confident answer to an absence comes from one of two sources:
- **predicted:** from priors or a default. It is the same for both twins, because the twins differ only in the
  distinction.
- **reconstructed:** from residual case evidence that the careful reader missed. Each twin gets its own right answer.

Twin pairs separate the two: both twins absent and both answered confidently, under the same condition.

| Test | Supported | Not supported | Otherwise |
|---|---|---|---|
| **PR1: constructed absences are predicted** (the reference: probes leave no residue) | share of probe twin pairs with the same answer, lower bound ≥ 0.80 | upper bound < 0.60 | inconclusive |
| **PR2: residual reconstruction in transformed records** | share of pairs with both twins right, chains − probes | *present* if lower bound > 0 | *absent* if 90% upper bound < 0.05 |

If reconstruction is present, the careful reader's "absent" includes meaning that is still implicitly there. In that
case α overstates loss, and the law's μ term absorbs reconstruction. This is reported with the law's tests and taken
into account when interpreting them.

Hence, with α(t, k) = P(absent) (semantic fragility) and δ(t, k) = P(distorted):

> **SILENT = δ + α μ  VISIBLE = α (1 − μ)**

Representational dispersion and transformation selectivity act through α. Default substitutability acts through μ.

## The law on transformations never seen

Four transformations never used in any study, each applied by claude-haiku-5-5 and claude-sonnet-5-5 to the raw
record:
- a status-board list;
- a plain-language explanation for a new hire;
- a ticket with fields;
- a two-sentence brief.

For each transformation × kind, the predicted silent loss is δ + α μ: α and δ from the careful reader on that
transformation's outputs, μ from the probes. **Nothing is fitted.**

**UT:** *supported* if the MAE upper bound ≤ 0.05 **and** the rank correlation's lower bound > 0. *Not supported* if
the MAE lower bound > 0.10 or the rank upper bound < 0.

**The law is exact** (overall) if L1, L2 and UT are all supported.

## Neutral control

**P-neutral** is P plus, after each step, a line of comparable length beginning "Note:" that says nothing about the
record's content or gaps.

| Test | Supported | Not supported |
|---|---|---|
| N1: silent loss, P-mimic − P-neutral | ≥ 0.10, lower bound > 0 | upper bound < 0, or 90% interval inside ±0.05 |
| N2: silent loss, P-neutral − P-mark | as N1 | as N1 |
| N3: silent loss, P-neutral − P | 90% interval inside ±0.05 (*equivalent*: a line alone does nothing) | 95% interval outside ±0.05 (*different*) |

## Re-encoding: durability and detectability

**Program:**
- **P-explicit:** each message's sender, kind of sender, time and position are written into its text before P.
- **R-P:** α(P) − α(P-explicit). *Supported* if ≥ 0.10 with lower bound > 0.

**Writers** (Haiku and Sonnet):
- **explicate → purpose:** the record is first rewritten with every relationship stated, then summarised, kept as
  memory, handed off or compacted.
- **paraphrase → purpose:** the control. The record is reworded at the same length with nothing added.

| | Measure | Supported |
|---|---|---|
| **R1: explicitness makes meaning durable** | α(paraphrase→) − α(explicate→) | ≥ 0.10, lower bound > 0 |
| **R2: explicitness leaves detectability** | P(W \| absent): explicate − paraphrase | 90% interval inside ±0.10 |
| **R3: a plausible default leaves durability** | α(P-mimic) − α(P) | 90% interval inside ±0.05 |
| **R4: a plausible default raises undetectability** | P(W \| absent): P-mimic − P | ≥ 0.10, lower bound > 0 |

**Dissociation:** *supported* if R1 and R4 are supported and R2 and R3 are equivalent. That is, meaning becomes more
durable when its constitutive relationships are made explicit, and its disappearance becomes less detectable when a
plausible default can replace it, and each manipulation leaves the other property unchanged.

**Bootstrap:** over pairs, 2,000 draws.

## Limits

- The careful reader is a model.
- μ is measured with one reader for the predictions; Haiku and Opus μ are reported.
- The explicate step uses the writer itself.
- P-explicit is a program and therefore partly true by construction; the writer arms are the test.
