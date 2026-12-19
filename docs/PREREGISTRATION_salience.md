# Preregistration: salience-weighted retention

**Status: final text, to be frozen by timestamp before any model is called.** This text counts as frozen only if a timestamp proof `docs/PREREGISTRATION_salience.md.ots` exists beside it, dated before the first result in results/salience/. If there is no such proof, it has not been frozen. Any change after freezing is recorded as a deviation, not an edit.

**Instrument.** contradish/salience.py version 1.0.0, cases digest `e703d98aa68a4b56` (seed 20261219, 12 cases per kind,
four kinds, two contexts). Validation: `python -m contradish.salience validate`.

**Models.** Claude Haiku 5.5, Sonnet 5.5 and Opus 5.5 as compressors, and at least one model from another vendor; fixed
reader Claude Haiku 5.5. Default settings, up to 500 output tokens.

**Measures.** Per cell (kind x context): retention (both twins answered right by the reader from the model's note) and
salience (share of follow-up answers that change between twins, from the model's own answers on full transcripts).

**Hypotheses.**
- H1: positive slope of retention on salience across the eight cells, for at least one model.
- H2: the slope is steeper for Opus 5.5 than for Haiku 5.5.
- H3: mean retention of decision and consent is higher in the authorization context than the generic one.
- H4: in the generic context, mean retention of decision and consent minus retention of incidental details is not
  above 0.15 (importance does not add retention at matched low salience). H4 is tested only where measured salience
  for those cells is within 0.15 of each other.

**Analysis.** 95% intervals by bootstrap over cases, 10,000 draws. The salience account is supported only if H3 holds
and H4 holds; H1 alone is not evidence for it (validation shows an importance-driven compressor also yields a positive
slope).

**What would count against it.** H3 failing (making authority matter to the task does not restore it), or H4 failing
(important distinctions retained well above unimportant ones at matched salience). Either result is recorded against
the claim in docs/REFUTATIONS.md.
