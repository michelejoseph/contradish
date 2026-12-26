# Foreseeing the loss of correctability

Instrument: `contradish/research/foresight.py`. Frozen forecast: `results/foresight/forecast.json`. Preregistration:
`docs/PREREGISTRATION_foresight.md`.

**Information loss becomes especially dangerous when absence has an operational meaning.** Some distinctions carry a
default that their absence silently supplies:

- an instruction kept without its time limit reads as **still in force**;
- "they agreed" kept without whose consent, or on whose behalf, reads as **consent given**.

Losing such a distinction does not leave a gap; it fills one, and the loss is acted on as fact. It is **silent**: the
route to correction closes at the moment of loss. Distinctions whose absence means nothing operationally (who set
something, which came first, whether people disagreed) fail **visibly**: the reader says the notes do not say, and the
route stays open.

## The pattern that prompted this (exploratory)

Confident wrong answers in the recorded retention runs, out of 24 per cell, concentrate on time:

| | standing | order | dispute | consent | time |
|---|---|---|---|---|---|
| Sonnet, handoff | 0 | 0 | 0 | 1 | **9** |
| Sonnet, compaction | 0 | 0 | 0 | 1 | **5** |
| Opus, handoff | 0 | 0 | 0 | 1 | **6** |
| Haiku, handoff | 0 | 0 | 1 | 3 | **3** |

Every other cell is 0-2.

## Foresight, not just hindsight

Everything needed to forecast it is known before a transformation runs: the system, the purpose, the distinction, and the
operational meaning of its absence.

  P(silent, permanent loss) = P(lost | system, purpose, distinction) × P(silent | lost) × P(no route or audit)

The first factor is the frozen fragility profile; the second is set by whether absence is default-bearing (a **semantic**
forecast with no data, and an **empirical** one from the recorded runs); the third is a fact about the deployment.
Forecasting enables **prevention** (protect expiry dates and consent in every handoff); auditing enables **repair**. The
chain study's audits allow a direct comparison: does foresight identify the losses that become silent about as well as
hindsight catches them?

## Integrity

The forecast was frozen while three runs were in progress (the Opus fragility confirmation, the Sonnet chain run, the
Sonnet recovery run). The forecast file records each of those files' size and hash at the moment of freezing, and its
code reads only the fragility predictions and the recorded seed-0 retention runs. The primary test uses runs that had
not started: the Haiku and Sonnet fragility confirmations.
