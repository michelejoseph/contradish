# The limits of intelligence are endogenous

**Thesis.** What an intelligence can ever come to understand is set less by its capacity than by its closure: the set
of understandings reachable from where it is, when what it can represent, what it encounters, what it keeps and what
may correct it all depend on its current understanding. Inside that set, capability helps. Outside it, no capability
helps, because the evidence that would move the system is never admitted, kept, or acted on.

## Known (not claimed here)

- **Self-confirming equilibrium** (Fudenberg and Levine, Econometrica 1993): beliefs are correct along the path of
  play, so no player ever observes play that contradicts them, even when beliefs off the path are wrong. Escaping a
  bad one requires experimentation with off-path actions (Fudenberg and Levine 2009, on "superstitions").
- **Misspecified learning from endogenous data:** Berk-Nash equilibrium (Esponda and Pouzo, Econometrica 2016); long-run
  outcomes depend on initial beliefs (Fudenberg, Lanzani and Strack, Econometrica 2021).
- **The representational limit:** if a concept is acquired by hypothesis testing it must already be in the hypothesis
  space (Fodor 1975, 1980; the debate since, e.g. Carey 2009).

So "the limits are endogenous" is established. contradish's contribution has to be narrower.

## Four channels, each a function of the current understanding

| Channel | Studied by | contradish |
|---|---|---|
| what can be represented | concept learning, Fodor | - |
| what is encountered | self-confirming and Berk-Nash equilibrium | - |
| **what is kept** | little | retention, salience, permission, anomaly studies; `docs/BLIND_SPOT.md` |
| **what may correct it** | little | non-closure, closed loop, standing, receipts |

The closed-loop theorem (`formal/closed_loop.py`) already proves the general limit for the third and fourth: an error
outside what the system finds relevant is permanent for any learning rule, and only a channel whose selection does not
depend on the current understanding reaches it.

## Candidate law: how a system records what it has not verified

A self-confirming trap is held in place by a false off-path belief, a superstition. Compression manufactures exactly
that when it fills a gap with the default (assimilation). When it marks the gap instead ("not recorded", "verify"),
the unverified case stays open and carries value of information.

> **An intelligence's capacity to go beyond its current understanding depends on how it represents what it has not
> verified: as unknown (open) or as default (closed).**

If this holds, the asserted share of errors that contradish measures is not just an error statistic; it is the rate
at which a system closes itself.

## Checked exactly: `formal/marked_gaps.py`

A learner chooses each period between a known payoff and testing an unverified option once; behaviour is Bayes-optimal
given its record. G1: a filled gap is never tested at any patience or horizon; capability does not open it. G2: a
marked gap is tested once the value of information exceeds its cost. G3: capability (patience, horizon) opens marked
gaps only: the testing threshold falls from 0.51 for a myopic learner to 0.04 for a patient one; a filled gap stays
closed. G4 (a corollary): reach is at most one minus the asserted share. G5: a fill that keeps its provenance
("inferred, not confirmed") is a marked gap again.

## Tested: `contradish/research/revision.py` (preregistered: `docs/PREREGISTRATION_revision.md`)

A causal test on models: the same note with one sentence about an unverified matter in four forms (filled, filled with
provenance, marked, kept), crossed with a later cue (none, weak, strong); the model chooses to go ahead, check first, or
not act. Predictions: the form of the record decides whether the model checks (R1); a filled record resists weak
contrary evidence (R2); provenance reopens it (R3).

## What is already known from contradish's own data

Sonnet 5.5 marks its gaps: in the permission study every loss was an honest omission. Haiku 5.5 sometimes fills them
("Fabrikam was chosen"). If the law holds, Sonnet's notes keep its future learning open and Haiku's close it; if the
revision test finds models check just as often after filled notes, the law fails for models.

## What would make this matter beyond contradish

Not the thesis, which is old, but a measurable, replicated link: the way a system writes down what it does not know
predicts what it can still learn. That needs the revision test to hold across vendors, and the natural-note version
(filled notes from real compression, not constructed ones) to show the same effect.
