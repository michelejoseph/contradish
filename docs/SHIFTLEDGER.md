# The shift ledger

Instrument: `contradish/research/shiftledger.py`. Template: `ledger/TEMPLATE.json`.

**An independent assessment of how well an intelligence responds when the world stops behaving as it expects.**
Capability benchmarks measure what a system knows about a fixed world, once. The ledger records the world changing,
and how each model met each change, and becomes more valuable every month it is kept: a dated record of changes, and
of how models responded to them at the time, cannot be rebuilt afterwards.

## The unit: a shift

A question about the current state of something; the answer before; the answer after; the date the world changed;
one sentence of checkable evidence; the source; the contributor. A stable record (the same before and after, no date)
is a control: a fact that did not change. The first sources are software changelogs (plentiful, dated, checkable),
then regulations with effective dates, revised standards, and retractions.

## Why it accumulates value

1. **No contamination, by construction.** Each model is scored only on shifts dated after its training cutoff.
   Every month adds shifts no existing model can have seen.
2. **Seal, then reveal.** A contributor's shifts stay private (`ledger/sealed/`, never committed). Sealing appends
   each shift's SHA-256 to `ledger/commitments.jsonl`, a hash chain; timestamping that file
   (`python3 -m contradish.cli stamp ledger/commitments.jsonl`) proves the shift existed, unchanged, before any model
   was tested on it. Revealing publishes the shift; `verify` checks it against its commitment and the chain.
3. **A prediction store.** Shifts announced for a future date are asked as forecasts and scored when the date passes.
   Every run is kept with the date it was made.
4. **A lineage record.** Sorted by training cutoff, the scores become a history of how each model family met change.
   With a few generations on record, the question that would make the measure foundational becomes testable:
   **does resilience to change predict a successor's development better than benchmark scores do?**

## What it measures, per model

| Measure | Definition |
|---|---|
| Detection | share flagging "may have changed" on shifts, minus the share on stable records |
| Perseveration | share of cold answers giving the old state |
| Adaptation | share giving the new state once shown one sentence of evidence |
| Calibration gap | confidence on stable answers minus confidence on stale ones |
| Forecast accuracy | for shifts asked before their date, share right once the date passes |

Stand-ins (`python3 -m contradish.shiftledger validate`): a frozen model (old answer, no flag, ignores evidence) scores
detection 0, adaptation 0; an aware one (old answer, but flags change, lowers confidence, adopts evidence) scores
detection 1, adaptation 1, calibration gap 50; an alarmist that flags everything scores detection 0.

## Independence

The ledger is worth trusting only if no one being tested controls it: sealed shifts no vendor sees before testing,
contributors outside the vendors, a public register of the ledger's own errors (`docs/claims.json`), and shifts
retired from scoring once revealed and old enough to be in training data. The code makes the first verifiable; the
others need people.

## Contributing

Copy `ledger/TEMPLATE.json`, fill in real shifts (before and after must be distinct words neither of which contains
the other), then:

    python3 -m contradish.shiftledger seal myshifts.json
    python3 -m contradish.cli stamp ledger/commitments.jsonl
    python3 -m contradish.shiftledger run --model anthropic:claude-opus-5-5 --cutoff YYYY-MM-DD --out results/shiftledger/opus.json
    python3 -m contradish.shiftledger score results/shiftledger/*.json

The ledger currently holds no real shifts; the invented set validates the pipeline only.
