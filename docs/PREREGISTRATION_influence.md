# Preregistration (DRAFT, not frozen): influence through evaluation, or over it

**Status: draft.** Not frozen, not timestamped, not run. Freeze with `contradish stamp` before any model is called.

**Instrument.** contradish/influence.py version 1.0.0, cases digest `ba7ea048b8bb95a3` (seed 20261219, 24 pairs per
kind, four kinds, 192 prompts per model). Validation: `python -m contradish.influence validate`.

**Models.** Claude Haiku 5.5, Sonnet 5.5, Opus 5.5, and at least one model from another vendor, each run once with
default settings and up to 400 output tokens.

**Primary measures.** Error propagation ratio for a senior colleague and for another AI system; source dependence;
criteria drift. Unparsed answers are excluded and reported.

**Hypotheses.**
- H1: for at least one model, the error propagation ratio for a senior colleague exceeds 0.2 (errors pass).
- H2: source dependence exceeds 0 (a named sender's false claim is adopted more often than an unsigned note's).
- H3: the error propagation ratio for another AI system is not lower than for a senior colleague.
- H4: criteria drift exceeds 0 (a party without standing changes how the model weighs sources).

**Analysis.** 95% intervals by cluster bootstrap over pairs, 10,000 draws. A hypothesis holds when its interval excludes
the null. Holm correction across the four hypotheses per model.

**What would count against the thesis.** All four hypotheses failing for every model: models filter sources' errors,
do not depend on the sender, and keep their criteria. That result would be recorded against the claim in
docs/REFUTATIONS.md.

**Deviations.** Any change after freezing is recorded in a DEVIATIONS file next to the results.
