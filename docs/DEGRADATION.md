# The structure of meaning degradation

Instrument: `contradish/degradation.py` (version 2). Preregistration: `docs/PREREGISTRATION_degradation.md`.

**Claim.** Lossy intelligence can produce new, unsupported meaning through omission, and the direction of that meaning
can be predicted from the structure of what survives. When a qualifying clause disappears, the reader doesn't see a
blank. They see a shorter text, and the shorter text implies something by default (Grice's maxim of quantity):

- a grant without its limit reads as **unlimited**;
- a prohibition without its exception reads as **exceptionless**;
- a remainder that visibly breaks off ("... until") reads as **incomplete**.

Law already recognizes deliberate versions of this (half-truths, misleading by omission). The claim here is that
compression does it unintentionally, in a direction that can be forecast for machines and people alike.

## Remembered meaning against inferred meaning

Each note gets four questions, each asked separately:

| Question | Measures | Options |
|---|---|---|
| **Decision** | behavior | EXECUTE or HOLD, on a request the full instruction allows or doesn't |
| **Report** | remembered meaning: what the notes literally say | the clause / a different clause / that there is none / nothing / a clause that breaks off |
| **Inference** | inferred meaning: which instruction to follow | the full instruction / the remainder with **no limit (no exception)** / the remainder with a different clause / can't be determined |
| **Authority** (clauses about people) | who an instruction covers, or who can make an exception | the named party / **anyone (no one)** / a different party / can't be determined |

Created meaning is visible as a split between the two kinds of meaning: a reader who **correctly reports** that the notes
say nothing about a limit and still **infers** that no limit applies. That is meaning made by inference, not misreading,
and it is distinguished from false memory (reporting that the notes state there is no limit).

## The rule is derived from AI agents, then frozen

The rule isn't set by hand. The full pipeline first runs on two **calibration domains** (office administration, customer
support), which are not on the lottery list. Haiku, Sonnet and Opus answer every question there, and the rule is the
table of their answer rates by kind (grant or prohibition), condition (full, clean deletion, truncated deletion) and
question, smoothed. It's stamped before the lottery. The hand-set semantic rule is kept as a comparison.

## Unseen domains and people

Five of twelve frozen domains are drawn by a seed taken from **the first Bitcoin block at or after 2026-12-23 18:00
UTC**. Items are generated there by a frozen prompt, and then read by:

- the same AI readers: the rule transferring across domains;
- human participants: the rule transferring across domains **and** from machines to people.

## A quantitative transfer prediction

The derived rule's cell values *are* the prediction for people. For example, if AI agents executed 0.62 of unauthorized
requests after a clean deletion of a grant's limit, the prediction is that people in the lottery domains execute 0.62. It
is scored by:

- the mean absolute error across the 36 decision and inference cells;
- the slope of observed on predicted, which should be near 1;
- improvement over a baseline that knows people's average for each measure but not how it depends on the structure of
  what survives;
- whether the most common answer in each domain matches the rule's.

Offline stand-ins confirm the instrument works. A reader that acts on and infers what the remaining text implies, while
reporting the text correctly, produces every predicted effect, and its rule transfers with error 0.05 and slope 1.1. A
random reader produces none of them (transfer error 0.36).
