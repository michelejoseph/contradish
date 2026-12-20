# Amendment 1 to docs/PREREGISTRATION_purpose.md

Dated 2026-12-20, after the preregistration was timestamped and the writers' packets were generated, before any note was
written or any model was run. The frozen text is not edited; this amendment adds to it and, where stated, replaces parts
of it. It counts only if a timestamp proof docs/PREREGISTRATION_purpose_amendment1.md.ots exists, dated before the first
file in results/purpose/ other than the packets. The design (digest `373c055cee1fc4c9`) and the writers' packets are
unchanged.

## 1. Smallest effects of interest and decision rules (added)

Statistical significance alone does not decide anything. Each hypothesis has a smallest effect that would matter, and
three possible verdicts: **supported**, **not supported** (the effect is reliably smaller than what would matter), or
**inconclusive**.

| | Measure | Supported | Not supported | Otherwise |
|---|---|---|---|---|
| H1 | Spearman, frozen purpose profile against human loss over the 20 purpose × distinction cells (free writing) | estimate ≥ 0.50, interval lower bound > 0.20, under both model and human scoring | estimate < 0.30, or interval including 0, under either scoring | inconclusive |
| H1 (accuracy) | mean absolute error of the profile's predicted loss rates against human loss rates per cell, and the same for shared difficulty | the profile's error ≤ 0.15 and at least 0.03 below shared difficulty | the profile's error not below shared difficulty | inconclusive |
| H2a | pooled loss rate of targeted minus other tested distinctions, free writing | estimate ≥ 0.10, interval lower bound > 0 | interval upper bound < 0.10 | inconclusive |
| H2 | pooled retention of the five tested distinctions, targeted minus matched | estimate ≥ 0.05, interval lower bound > 0 | interval upper bound < 0.05 | inconclusive |
| H2b | pooled, targeted minus random control, same measure | estimate ≥ 0.05, interval lower bound > 0 | interval upper bound < 0.05 | inconclusive |
| H4 | Spearman between human and each model's loss profile over the 20 cells | ≥ 0.50 for every model | < 0.30 for any model | inconclusive |

The profile counts as **scientifically useful for predicting human losses** only if H1 and H1 (accuracy) are both
supported: it must rank the cells well and predict their loss rates to within 0.15 on average, clearly better than
knowing only which distinctions are hard in general.

## 2. H2 reporting (replaces the sentence on underpowered results)

The frozen text says a null H2 with H2a true would be reported as underpowered. That is withdrawn. With about 60%
simulated power, a null could reflect insufficient power or an ineffective intervention, and the data cannot tell which
in advance. H2 is reported as an effect size with its 95% interval and judged only by the decision rule above.

## 3. Substrates (added)

Replicate runs of a model on fresh cases (seeds 4-6) are merged with its seed-3 run into one substrate: they add
precision, not diversity of intelligence. Pooled estimates are equal-weight means of the substrate estimates (humans,
claude-haiku-5-5, claude-sonnet-5-5, claude-opus-5-5), with bootstrap intervals over pairs stratified by substrate.
Claims of generality rest on four substrates, three of them from one vendor.

## 4. Blinding (added)

Required fields may reveal the condition through a note's structure, so scorer blinding is imperfect. Notes shown to
human scorers are passed through `contradish.purpose.conceal`: markdown headers, bullets, bold and the nine field labels
at the start of a line are removed, and the text after a label is kept. On a random 10% of items, scorers are also asked
whether the note looked written to a form with required fields; the accuracy of those guesses against the true condition
(free versus any fields) is reported beside the share expected by chance. If accuracy exceeds chance by more than 0.15,
human-scored H2, H2a and H2b are reported as possibly affected by unblinding.
