# Preregistration: forecast-guided selective preservation against preserving everything

Status: final text, to be frozen by timestamp together with `contradish/selective.py` (1.0.0) before any run.

## Design

- **Cases:** fresh retention cases, seed 13, 8 per kind (48 matched pairs, 96 sessions, about 1,150 words each).
- **Writers:** claude-haiku-5-5, claude-sonnet-5-5, claude-opus-5-5.
- **Fixed reader:** claude-sonnet-5-5.
- **Purposes:** summary, memory, handoff, compaction.
- **Conditions:**

| Condition | What is kept |
|---|---|
| **full** | the whole record (preserving everything): the reference for reliability and for cost |
| **plain** | the purpose's instruction, at most 200 words |
| **selective** | plain, plus "the note must keep these accurately:" the two distinctions the frozen foresight forecast ranks most likely to be lost silently for this writer and purpose |
| **uniform** | plain, naming all five distinctions (uniform protection, same word budget) |
| **random2** | plain, naming two distinctions drawn at random per case |

The forecast's choices are fixed by `python3 -m contradish.selective guidance`. Disclosed here: they are **time and
consent** for every writer and purpose, the two default-bearing distinctions.

- **Reliability:** the absence of silent loss on the five assigned distinctions (no wrong answer read as fact).
  Twins whose full-record reading is wrong are excluded, so the full record's silent rate is 0 by construction.
- **Cost:** words kept.
- **Analysis:** pooled over writers; bootstrap over cases, 10,000 draws.

## Hypotheses

| | Measure | Supported | Not supported | Otherwise |
|---|---|---|---|---|
| **S1 (primary): comparable reliability** | silent rate, selective − full | estimate ≤ 0.03 and upper bound ≤ 0.05 | lower bound > 0.05 | inconclusive |
| **S2: substantially lower cost** | words, selective ÷ full | ≤ 0.35 | > 0.50 | inconclusive |
| **S3: the forecast matters** | silent rate, random2 − selective | lower bound > 0 | upper bound < 0 | inconclusive |
| S3b | silent rate, plain − selective | lower bound > 0 | upper bound < 0 | inconclusive |
| **S4: as good as uniform protection** | silent rate, selective − uniform | upper bound ≤ 0.03 | lower bound > 0.03 | inconclusive |
| S4b | content retention, selective − uniform (what uniform protection crowds out) | reported | | |

**S2 is expected by design.** A 200-word note is about a sixth of the record. The question is whether S1 holds at that
cost.

**Interpretation fixed in advance.**

- **S1 and S2:** forecast-guided selective preservation achieves the reliability of keeping everything at a fraction of
  the cost.
- **S3:** it is the forecast, not merely an instruction to keep something, that buys the reliability.
- **S4:** knowing which two distinctions matter is as good as protecting all five.

## Limits

- The forecast's choice is the same everywhere (time and consent), so this tests one forecast-guided policy, not a
  policy that varies by purpose.
- One fixed reader.
- Silent rates in plain notes may already be low, which limits the room for S3.
