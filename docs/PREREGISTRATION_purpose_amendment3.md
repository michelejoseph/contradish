# Amendment 3 to docs/PREREGISTRATION_purpose.md

Dated 2026-12-20, after amendment 2 and `results/purpose/human_predictions.json` were timestamped, before any note was
written or any model was run. It counts only if a timestamp proof docs/PREREGISTRATION_purpose_amendment3.md.ots exists,
dated before the first file in results/purpose/ other than packets and the human predictions. Existing designs and
packets are unchanged (seed 3: `373c055cee1fc4c9`; seed 4: `d9674a22590247e7`).

## 1. The no-interaction baseline (added)

The frozen predictions carry a strong purpose effect (handoffs lose more of nearly everything than compactions). A
prediction that succeeds only through that effect, or only through some distinctions being harder than others overall,
would show that purposes differ in lossiness, not that **particular purposes selectively destroy particular
distinctions**. So every test of the profile is also run against an **additive baseline**: logit(loss) = purpose effect
+ distinction effect, fitted by least squares to the logits of the same model-derived cells
(`contradish.purpose.additive_baseline`). It knows how lossy each purpose is and how fragile each distinction is, from
the same models, but not their interaction. In the frozen profile the interaction carries 19.5% of the variance of the
cell logits (`interaction_strength`); it is concentrated in summaries (timing predicted far less fragile, order more,
than the additive baseline says) and handoffs (standing and order less fragile than additive).

## 2. Selectivity tests and decision rules (added)

| | Measure | Supported | Not supported | Otherwise |
|---|---|---|---|---|
| **S1 (primary for selectivity)** | mean over the four purposes of the Spearman correlation between the profile's ranking of the five distinctions and the human loss rates, in free writing (the purpose effect is removed by ranking within each purpose) | estimate ≥ 0.40, interval lower bound > 0 | interval upper bound < 0.20 | inconclusive |
| S2 | pair-level log-likelihood of the profile minus that of the additive baseline, free writing | interval lower bound > 0 | interval upper bound < 0 | inconclusive (reported as an effect size) |
| S3 | level-calibrated error (section 3) of the profile minus that of the additive baseline | profile lower by at least 0.02, interval upper bound < 0 | interval lower bound > 0 | inconclusive |

The claim that **a purpose selectively destroys particular distinctions in people** is supported only if S1 is
supported and S2 or S3 is supported. H1 supported with S1 not supported means the profile captures differences in
overall lossiness, not selectivity, and is reported that way.

## 3. The shared level shift (specifies amendment 2, section 4)

The shift is applied on the logit scale: a predicted probability p is first clipped to [10⁻⁶, 1 − 10⁻⁶], then shifted
to σ(logit(p) + c), which always lies strictly between 0 and 1; no further clipping is needed. The offset c is chosen by
maximum likelihood on the fitting half's pair outcomes, over a grid from −3 to 3 in steps of 0.05; observed loss rates
of 0 or 1 in a cell enter the error measure unchanged. The same procedure, with its own offset, is applied to every
baseline (shared difficulty and additive), so all comparisons of calibrated error are between equally calibrated
predictors.

## 4. Power for selectivity, and a free-writing arm (added)

In simulations where people follow the frozen profile exactly, the selectivity tests rarely meet their rules with the
main design, which puts only a quarter of notes in free writing: S1 was supported in about 10% of runs with 96 writers,
and S2's interval excluded 0 in none. With every note in free writing, S1 was supported in about 80% of runs with 96
writers (4 of 5 runs) and 40% with 48; S2 remained underpowered. So a **selectivity arm** is added: four further packet
sets in free writing only (seeds 7-10, `python3 -m contradish.purpose packets --seed N --free-only`), 24 writers each,
16 notes per writer (four per purpose). Their notes join the people family's free-writing data for H1, S1-S3 and H4;
whatever number of writers completes is analysed and reported beside the simulated power at that number.
