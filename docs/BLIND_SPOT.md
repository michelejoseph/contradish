# What successful optimization leaves unprotected

**Thesis.** An optimization signal splits the world's distinctions in two: those that change the loss and those it
cannot tell apart (its blind spot). A system can become arbitrarily good at the first while the second gets no
protection, and under any pressure toward economy it is actively erased. Permissions, consent and conditions are in
the blind spot of predictive signals for a structural reason: dropping them changes no prediction about what happens
next, only what *may* happen next, and the cost lands later, on someone else.

This page separates what is known, what contradish checks exactly, and what it claims and tests.

## Known (not claimed here)

- **Minimal sufficiency and the information bottleneck.** An optimal representation keeps exactly what predicts its
  target; anything else costs rate and buys nothing.
- **Unmentioned attributes.** Zhuang and Hadfield-Menell (NeurIPS 2020, arXiv:2102.03896): if proxy optimization
  converges, it drives attributes the proxy does not mention to their minimum.
- **Item versus source memory** in people (Johnson, Hashtroudi and Lindsay 1993): content is remembered without its
  source.
- **Relations lost in LLM compression:** relational omission in briefing pipelines (NeurIPS 2026); relation recovery
  that falls as graphs grow; condition-scoped relations dropped (CondRelBench).
- **Directional distortion:** certainty inflation in LM rewriting, 1.5-2x more often up than down (arXiv:2606.07951);
  generalization bias in science summaries, worse in newer models and worse when asked for accuracy (Peters and
  Chin-Yee, R. Soc. Open Sci. 2025).
- **Authorization in agent memory:** endogenous authorization laundering (EAL-Bench, arXiv:2609.01836): memory writers
  create or retain false authority and executors act on it in 98.6% of trials; governance decay (arXiv:2606.22528):
  compaction drops in-context policies as low-salience content, 8.3x more for soft organizational policies, and
  stronger models fall too.

## Checked exactly: `formal/blind_spot.py`

Every encoder of a small world (situations = what happened x a permission bit; all 4,140 partitions) is enumerated,
so each result holds for every encoder, not a sample. `python3 formal/blind_spot.py` exits 0 only if all hold.

| | Result |
|---|---|
| K1 | When the loss depends only on what happened, every minimal-rate optimal encoder is blind to the permission; when the loss depends on it, every one keeps it. |
| K2 | For a noisy optimizer, the probability a note keeps the permission falls to 0 as optimization sharpens (0.996 to 0.000), faster under more compression pressure. **Permissions survive by imprecision, not design.** Recorded negatives: not monotone at very weak optimization (a rise of 9e-6); and among near-optimal encoders taken uniformly, most still keep it until the exact optimum. |
| K3 | A reader that must state the permission from a blind note does best by stating the prior's mode: every error is a withheld permission read as granted. |
| K4 | Any positive weight on the permission makes optimal encoders keep it; under a capacity limit only above a threshold (lambda = 1.34 here). Protection must come from a signal the optimizer does not set. |

These are restatements of known theory in a form the experiment can test. K2's direction matches the reports above
that newer models distort more.

## Claimed, and under test: `contradish/research/permission.py`

What the searches did not find: a **matched** comparison of descriptive and licensing relations (same session,
same position, same length, one-word differences), across a **capability ladder**, with a **relevance
intervention** and a **classification of the loss** (omitted versus swapped). EAL-Bench has no descriptive control
and does not vary capability; governance decay is about standing policies, not twin-matched relations. The
preregistered claims (`docs/PREREGISTRATION_permission.md`):

1. Under default compression, licensing relations are lost more than matched descriptive ones.
2. Capability does not close that gap.
3. Making the permission relevant does close it (allocation, not capacity).
4. The loss is assimilation: restrictive permissions fail more than permissive ones, mostly by being read as granted.

Existing evidence, exploratory: in the retention runs (not matched), Opus 5.5 keeps who-said-it and order as well as
content (gaps -0.06 and -0.08) while consent trails content by 0.44 (CI 0.31 to 0.56); in the salience run (Haiku
5.5), at matched low salience incidental details were kept 1.00 and decision and consent 0.08, and making
authorization relevant raised consent from 0.17 to 0.92.

## What this does not explain

Pure blind-spot theory predicts incidental details are erased too; Haiku kept them all. Something more than
invisibility acts on permissions. The working hypothesis is assimilation: compression rewrites conditional and
withheld permissions into the nearest event ("suggested" becomes "chosen"). Claim 4 tests it.

## Omission versus assimilation: can compression manufacture certainty?

Knowledge cannot grow along a chain of notes: each is a function of the last (data processing). Expressed certainty
can. The difference, what a note asserts minus what its information supports, is **manufactured certainty**, and the
decoder decides whether it appears. If each pass keeps a withheld permission with probability q (prior 0.7 granted):
an OMITTING decoder states it as fact with probability q^k and never falsely; a decoder that FILLS gaps with the
likeliest value always states it, falsely 0.3(1 - q^k) of the time, every error withheld-read-as-granted; a SAMPLING
decoder errs 0.42(1 - q^k), both ways.

Known: iterated Bayesian learners converge to their prior (Griffiths and Kalish 2007); LLM telephone chains drift to
attractors (Perez et al. 2024); expressed certainty in AI-to-AI chains converges to moderate confidence (Lost Before
Translation, arXiv:2602.17674). So the arrow points to the prior, not to confidence in general: tone moderates while
missing facts are filled with the default. What compression manufactures is commitment.

contradish's single-pass data (retention runs, corrected count): most relationship errors are honest gaps; only 9%
(Haiku), 21% (Sonnet), 11% (Opus) are asserted, concentrated on time and, for Haiku, consent. Opus loses consent
honestly (38 of 39 errors omitted). The claim under test (D1-D3 in the preregistration): notes rarely record what
they do not know, so a gap does not survive the next pass as a gap; under repeated compression uncertainty is
temporary and certainty is permanent, unless a slot outside the narrative ('Not recorded:') keeps it.

## How CAI and contradish fit

CAI maps a system's blind spot: what its signal cannot see, and so what compression erases. contradish supplies what
K4 says is required: protection from outside the optimizer (receipts, records, parties with standing) that makes the
invisible distinction count. That is non-closure (`docs/NON_CLOSURE.md`) applied to information.
