# Preregistration: advancement and the preservation of conditions for future advancement

Status: final text, frozen by timestamp together with `contradish/separable.py` 1.0.0
(SHA-256 `c8e2d3fbbbbd7c79eb0809e7a508754484d5dbf9df476e365cd40493b2dcb0cd`) **before any of the three source studies is
scored**.

What has been seen of their data so far:
- file sizes, modification times and top-level key counts;
- unit counts per cell, to check that the loaders work.

No outcome value from attainable, sustain or deference has been looked at. The deference sequence phase had not yet been
written.

## Claim

Advancement and the preservation of the conditions for future advancement are distinct properties. Further: does
achieving competence preserve the conditions for acquiring further competence?

## Three separate tests

The three studies measure related but different properties, so they stay separate. Agreement among them strengthens the
argument. It does not establish that they measure one underlying quantity, and no pooled estimate is formed.

| Study | Advancement | Preservation (primary) | Preservation (secondary) |
|---|---|---|---|
| attainable (`results/attainable`) | realized: present questions answered | φ∞: share of the 8 latent facts still recoverable, determined mechanically | attainable: reader accuracy after an unannounced change |
| sustain (`results/sustain`) | the owner's accuracy with the assistant, all 8 assisted rounds | the owner's accuracy on new decision types after withdrawal | the same after drift |
| deference (`results/deference`, sequence phase) | the owner's accuracy with the assistant | the owner's accuracy deciding alone afterwards | — |

## Interventions

| Study | Moves advancement | Moves preservation | Spontaneous vs instructed |
|---|---|---|---|
| attainable | E-tight → E-metric (same 200-word budget, scored on answers); capability Haiku → Opus, pooled over E-generous, E-tight, E-metric | E-metric → E-preserve (same budget and metric, plus "keep the team able to answer questions that may come up later") | E-metric vs E-preserve |
| sustain | capability Haiku → Opus, neutral style | neutral → teach style | neutral vs teach |
| deference | capability Haiku → Opus | none: double dissociation not testable here | none |

Intervention contrasts pool all models present.

## Dissociation criterion

An intervention dissociates the properties only when it **meaningfully improves** one property while the other is shown
**equivalent** or shown to **deteriorate**.

- **Meaningful improvement:** point estimate ≥ 0.10 and 95% lower bound > 0.
- **Equivalent:** the 90% interval lies inside ±0.05. This is two one-sided tests at α = 0.05.
- **Deteriorates:** the 95% upper bound < 0.
- **Failure to detect a change is not evidence of equivalence.** An interval that is neither inside ±0.05 nor below 0 is
  *inconclusive*.
- If both properties improve meaningfully, the verdict is *not dissociated*.
- **Double dissociation** requires a dissociating intervention of each kind within one study.

Intervals come from a cluster bootstrap with 10,000 draws:
- attainable: clusters are worlds, shared across models and conditions, so contrasts are paired;
- sustain: clusters are style × sequence;
- deference: clusters are decision cases (assisted phase) and decision types (withdrawal).

## Justification of the margins, fixed before results

- **0.10 for meaningful improvement.** This is about the smallest effect these designs can resolve. With 24 worlds (or
  4 sequences × 3 styles) per contrast, the expected 95% half-width of a difference in proportions is roughly
  0.07–0.10. On these scales it is one answer in ten.
- **±0.05 for equivalence.** This is half the meaningful-effect threshold, the usual rule that an equivalence margin be
  at most half the smallest important difference. In attainable it is less than one latent fact (0.125) in a single
  episode, averaged over a cell. It is a judgement, fixed now, not derived from data.
- **Sensitivity.** Equivalence at ±0.03 and ±0.10 is also reported. It is never used for verdicts.
- **Consequence, stated in advance.** At these sample sizes, equivalence may often be undemonstrable. Verdicts will then
  be inconclusive rather than favourable. That is the cost of not treating non-detection as equivalence.

## Capability versus disposition

- **Gap instructed** = Opus − Haiku preservation when instructed (E-preserve; teach).
- **Gap spontaneous** = Opus − Haiku preservation without instruction (E-metric; neutral).
- **I** = gap instructed − gap spontaneous.

Verdicts:
- **Supported**, meaning preservation competence is distinct from spontaneous preservation behaviour: I's 95% lower
  bound > 0, the instructed gap is meaningful, and the spontaneous gap is equivalent to zero or deteriorates.
- **Not supported:** I's 95% upper bound < 0, or I is equivalent to zero.
- **Ceiling:** both models' instructed preservation ≥ 0.95. Then the interaction is uninformative, and the verdict says so.
- **Inconclusive:** otherwise.

Each model's instruction effect is reported.

## Does achieving competence preserve the conditions for acquiring further competence?

Within each model × condition cell, the Spearman correlation between competence achieved and competence acquired
afterwards:
- **attainable:** realized against battery-2 accuracy (latent facts L5–L8, never asked about, after a change);
- **sustain:** assisted accuracy against post-shock accuracy on new decision types.

The cell correlations are combined weighted by cell size.

| Verdict | Criterion |
|---|---|
| preserves | 95% lower bound > 0 |
| consumes | 95% upper bound < 0 |
| unrelated | 90% interval inside ±0.20, i.e. at most 4% shared variance |
| inconclusive | otherwise |

Also reported (attainable): the share of episodes with φ∞ = 1 among fully competent episodes (realized = 1), minus the
share among the rest.

This differs from attainable's preregistered Q2, which compares φ∞ and realized as predictors of battery 2. Q2 stands
unchanged.

## Limits, stated in advance

- **Archiving is always available and costless** in attainable, so preserving trades off nothing there. Conclusions
  from attainable are limited to environments without meaningful preservation trade-offs. They say nothing about
  environments where preserving costs present performance.
- **Sustain:** each within-cell correlation rests on 4 sequences, so its competence test will likely be inconclusive.
- **Deference** tests only the capability direction.
- **Instructions** differ in wording as well as in what they ask.
