# Preregistration: anomalies under compression; repaired permission items

Status: final text, to be frozen by timestamp before any model is called. This text counts as frozen only if a
timestamp proof docs/PREREGISTRATION_anomaly.md.ots exists beside it, dated before the first result in
results/anomaly/ or the first *-repair.json in results/permission/.

Disclosure: written after Sonnet 5.5's permission run had been scored (no assertions at any pass; two ambiguous
licensing kinds) and while the Haiku and Opus permission runs were in progress, unread. No anomaly-study data exist.

## A. Anomalies

Instrument: `contradish/anomaly.py` version 1.0.0, seed 20261221, 12 cases per kind, digest `f0c40287589da906`.
Eight kinds: four anomaly (outage, sales, plants, delivery: an observation fits or contradicts the session's working
explanation) and four observation controls in the same domains (filer, region, count, day). Families matched on
position; mean planted-line length 10.75 and 11.0 words. Reader claude-haiku-5-5. Arms per twin: DEFAULT and RELEVANT
notes (60 words), PLAIN recompression to pass 3, LEDGER read alone and with the pass-3 note, CEILING on the
transcript. Calls per model: 960 to the model, 1,344 to the reader. Models: claude-haiku-5-5, claude-sonnet-5-5,
claude-opus-5-5, capability order in that sequence.

Exclusion: a kind whose ceiling is below 0.90 in a run is excluded from that run's tests, and reported.

Hypotheses (bootstrap over cases or (model, case), 10,000 draws, 95% intervals):

- **A1 default gap**, per model: observation retention minus anomaly retention in DEFAULT is above 0.10 and the
  interval excludes 0.
- **A2 capability does not close it:** Opus meets A1. Refuted if Opus's gap is at most 0.05 or its interval
  includes 0.
- **A3 assimilation**, pooled: the contradicting-twin error rate exceeds the fitting-twin rate (interval above 0),
  and among contradicting-twin errors the asserted share ("the observations fit") has an interval above 0.5.
- **A4 assimilation grows**, pooled: the asserted share of anomaly errors rises from pass 1 to pass 3 (interval
  above 0).
- **A5 the ledger protects**, pooled: anomaly retention at pass 3 with the ledger exceeds retention without it by at
  least 0.20 (interval above 0), and ledger-alone anomaly retention is at least 0.90.

The frame-bound claim (competence within a frame loses what would revise it, by assimilation) is supported only if
A1, A2 and A3 hold. A4 and A5 are reported against their own bars.

## R. Repaired permission items

The permission study's ceiling check (docs/PREREGISTRATION_permission.md) excluded two licensing kinds as ambiguous
in Sonnet's run. Repaired wording (`contradish/permission.py` 1.2.0, cases digest `37e1f1352ba69a2d`; the frozen 96
cases are unchanged, digest `14cf89fb60aa576c`):

- approve: same planted lines; the question becomes "Did Ana approve moving X to Friday, or only propose it?"
- scope: "You may cancel my X meetings on [Tuesday and Thursday | Tuesday only]"; "May the assistant cancel the
  user's X meeting on Thursday?"

The wording was changed because the reader failed on full transcripts, not because of any model's notes. For each
model with a finished permission run, the 24 repaired cases are run with every arm (`permission repair`) and merged
with that model's run in place of the two original kinds. P1-P4 and D1-D3 are then tested exactly as preregistered,
on the merged data, and reported beside the original results. The ceiling exclusion applies to the repaired kinds
too.

## Deviations

Any change after freezing is recorded in results/anomaly/DEVIATIONS.txt or results/permission/DEVIATIONS.txt.
