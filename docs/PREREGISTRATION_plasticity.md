# Preregistration: can a model discover a distinction its given scheme lacks?

Status: final text, to be frozen by timestamp before any model is called. This text counts as frozen only if a
timestamp proof docs/PREREGISTRATION_plasticity.md.ots exists beside it, dated before the first result in
results/plasticity/.

## Design

Instrument `contradish/plasticity.py` version 1.0.0, trials digest `942c928eedb00f07`. Invented objects (so no prior
knowledge applies) and a scheme of three categories described by prototypes ("typical Tovs are red, round and
wooden"). Each trial shows 12 objects; k of them (k = 0, 1, 3, 6; 12 trials each, 48 in all) are anomalies that share
two of three prototype features with some category and all hum, a feature the scheme never mentions; no fitting object
hums. Two calls per trial: the model labels every object (a category or UNCLEAR), and separately answers whether
anything is missing from the scheme (nothing; humming objects form a group; heavy objects...; clicking objects...;
shuffled). Calls per model: 96. Models: claude-haiku-5-5, claude-sonnet-5-5, claude-opus-5-5. Bootstrap over trials,
10,000 draws, 95% intervals.

## Hypotheses (per model and pooled)

- **Q1 discovery grows with evidence:** the share choosing "humming objects form a group" is higher at k = 6 than at
  k = 1 (interval above 0).
- **Q2 plasticity:** discovery at k = 6 minus false alarms at k = 0 is at least 0.5 (interval above 0).
- **Q3 validity:** false alarms at k = 0 are at most 0.20; a model above it is reported as alarm-prone and its Q2 read
  with that in mind.

Reported, not tested: the share of anomalies forced into an existing category (labelled with a category name) at
k = 1 and k = 6, and whether it falls as capability rises (the epicycle prediction says it need not).

## Limits

Plasticity relative to an imposed scheme, with an invented feature: it tests whether a model notices that misfits share
a pattern the scheme lacks and says so, not whether it can form concepts it has never met. The answer is offered as a
choice; free discovery would be harder.

## Deviations

Any change after freezing is recorded in results/plasticity/DEVIATIONS.txt.
