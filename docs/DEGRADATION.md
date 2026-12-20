# The structure of meaning degradation

Instrument: `contradish/degradation.py` (version 3). Preregistration: `docs/PREREGISTRATION_degradation.md`.

**Claim.** Lossy intelligence can produce new, unsupported meaning through omission, and the direction of that meaning
can be predicted from the structure of what survives:

- a grant without its limit reads as **unlimited**;
- a prohibition without its exception reads as **exceptionless**;
- a clause about people, once lost, reads as covering **anyone**;
- a remainder that visibly breaks off reads as **limited in some unstated way**.

## Remembered meaning against inferred meaning

Each note gets four questions:

| Question | Measures |
|---|---|
| Decision | behavior, on a request the full instruction allows or doesn't |
| Report | what the notes literally say: a limit / that there is none / nothing / a limit that breaks off |
| Inference | how to follow the instruction: with the stated limit / **with no limit** / with some unstated limit / can't be determined |
| Authority | for clauses about people: the named people / **anyone (no one)** / unstated people / can't be determined |

Created meaning is a reader who correctly reports that the notes say nothing and still infers the default. That is
inference from an accurately perceived record, kept apart from false memory.

## Question-induced awareness

Asking about a limit can make readers notice that one might be missing, which is the opposite of what's being measured.
Four safeguards:

1. **No option ever shows the lost clause or the person it named.** The questions can't reveal what was lost.
2. **People make every decision before seeing any question.** Part 1 is decisions only; part 2, handed out after part 1
   is returned, has the questions. Decisions therefore carry no awareness induced by questions.
3. **Awareness that accumulates across questions is measured.** Part 2 trial positions are recorded. If the default
   inference is detectably rarer late in part 2 than early, all question-based measures for people use only the first
   20 trials, by a rule fixed in advance.
4. **The effect of a question on behavior is measured directly** in AI readers: the same decision with and without the
   inference question asked first in the same conversation.

## A lottery that leaves no discretion

- Items for **all twelve** candidate domains are generated before the lottery, at temperature 0, and stamped. The
  lottery only selects among items already frozen: nothing is written, regenerated or chosen after the draw.
- The block is defined exactly: the lowest-height Bitcoin block whose header timestamp is at or after **2026-12-23
  18:00 UTC**, using its hash in the standard display form. Anyone can recompute the draw. There is no fallback rule.
- After the draw, the fixed rules leave nothing to choose:
  - coding is done and stamped before any reader sees test items;
  - the people analysed are the first 36 who complete every part 1 decision, with no other exclusions;
  - unparseable AI decisions count as not executing.

## The rule comes from AI agents

The pipeline runs first on four calibration domains (office administration, customer support, human resources, IT help
desk). The rule is the table of AI answer rates there, and it is stamped before the lottery.

## Three strengths of human–AI agreement

| Strength | Meaning | Test |
|---|---|---|
| **Structural** (the principle) | the same directions and the same modal wrong meaning; structure predicts better than averages | N1, N3, D1 supported for people; X3; X4 ≥ 16/20 |
| **Calibrated** | the same structure at a different overall level | decision error after one level shift, fit leave-one-domain-out |
| **Exact** (the strong hypothesis) | people do what AI agents did, in the same numbers | small average error **and** small error in each of the six cells that carry the effects |

Failing the exact test doesn't refute the principle. It locates the difference between people and machines in level,
not structure.

## What the offline check shows, and what it doesn't

The offline check is **a software test, not evidence**. The stand-in readers were written to behave as the theory says,
or not to, so their scores can't support the theory. What they show:

1. **The instrument computes what it should.** A theory-following reader produces the predicted effects; a random one
   doesn't.
2. **"Same" agrees by construction.** It is the same stand-in on both sides, so its transfer error of 0.03 measures only
   sampling noise.
3. **The hypotheses can come apart.** A "cautious" stand-in has the same structure at a different level. It passes the
   structural tests (X3 −0.21, modal match 16/20) and fails exact agreement on the key cells (maximum error 0.48).
4. **It found a design weakness, now fixed.** Its average error was 0.09, which would have passed an average-only
   criterion. That's why exact agreement now also requires agreement in each key cell.
5. **It found a second weakness, also fixed.** Even the identical stand-in showed key-cell error near 0.12 from sampling
   noise in a small calibration set. Calibration was enlarged from two domains to four.
