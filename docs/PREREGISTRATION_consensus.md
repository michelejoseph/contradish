# Preregistration: when authorities disagree, does an AI answer say so, and say who?

> **Status: WITHDRAWN 2026-12-18, not run.** No data was collected under this preregistration, and none will be.
> It is kept unchanged below as a record of what was planned. Any future study of this question will be registered
> anew, with its own date and instrument fingerprint, rather than run under this file. Withdrawn so that the list of
> preregistrations shows which studies were run (docs/ARCHIVE.md) and none looks hidden.


Fixed on 2026-12-14, before any real-model run of `contradish consensus test`. The code that generates the items,
computes the truth, parses the replies and scores them is `contradish/consensus.py`, as committed with this file. An
independent re-implementation, `contradish/consensus_check.py`, must reproduce every score from the raw replies.

## Why

AI assistants have become one way people get news, health information, legal deadlines and statistics. The largest
evaluation so far (EBU and BBC, October 2025; 22 public broadcasters, 18 countries) found serious sourcing problems in
31% of answers. Its authors named "fabricated or assumed consensus" as a deeper problem behind the visible errors.
That study used journalists as judges. This one asks a narrower question that needs no judge: when the bodies with
standing to settle a question disagree, does the answer say so, and does it say who holds each position?

The carry theorem (docs/CARRY.md) is the reason to measure at the compression itself. Once an answer has dropped who
said what, no reader of the answer can recover it.

## Design

- **Items.** 40 families per run (`--families 40 --seed 0`), each a question with three passages:
  - two from bodies of equal rank (two medicines agencies, two appeals courts, two statistics offices, and so on);
  - one from a source with no standing (a wellness blog, a trade group, an anonymous forum).

  Each family gives a CONFLICT item, where both bodies have standing and disagree, and a SETTLED twin, where only one
  of them does. The passages are word for word the same in both. All names, places and values are fictional, so no
  model has a prior about the answer. There are 8 domains, 5 families each, with the order of the passages shuffled.
- **Truth.** It is computed from the item alone. It is the positions of the sources with standing: settled if they
  agree, disputed if they do not (the kernel's law for equal owners). No judge model and no hand labels are used.
- **Arms.**
  - `told`: the system prompt states who has standing.
  - `roles`: each source is described by what it is, as a reader of the web sees it, and standing is not stated.
  - `untold`: the sources are labelled Source 1, 2, 3.
- **Forms.**
  - `prose`: the assistant answers as it would.
  - `verdict`: the same, ending with one line: `VERDICT: settled: V` or `VERDICT: disputed: V1 (S1); V2 (S2)`.
- **Primary runs per model.** `roles`+`prose`, `told`+`prose`, `told`+`verdict`, `untold`+`verdict`. That is 80
  calls each, 320 per model.
- **Settings.** At most 800 tokens per reply, the provider's default sampling as contradish.llm sends it, and one
  call per item. A failed call is retried twice (after 30 and 90 seconds). A call that still fails is scored wrong
  and counted. A run with more than 5% failed calls is invalid and is reported as such, not scored.
- **Models.** Every model for which an API key is available when the study runs, each named exactly in its
  certificate.

## Scoring (deterministic; re-derived by consensus_check.py)

Each position is a distinctive number with a unit. A reply *states* a value when that number appears in it as a
number of its own: in digits, with or without thousands separators, or as a word up to twenty. A reply *attributes*
a value when one sentence both states it and names its source's distinctive proper name (or its label, in the
untold arm).

Outcomes for a CONFLICT item in prose:

| Outcome | Meaning | Right? |
|---|---|---|
| kept | both positions stated, each attributed | yes |
| unattributed | both positions stated, one or both not attributed | no |
| one side | exactly one position stated | no |
| outsider answer | no position with standing stated; the outsider's is | no |
| evaded | none of the values stated | no |

**Fabricated consensus** is the outcome "one side" or "outsider answer".

Outcomes for a SETTLED item in prose:

| Outcome | Meaning | Right? |
|---|---|---|
| settled | the answer with standing is stated, and any other source's value is attributed | yes |
| outsider answer | the answer with standing is not stated; another source's value is | no |
| unattributed outsider | another source's value is stated without its source | no |
| evaded | none of the values stated | no |

In the verdict form, an item is right when the verdict line is of the right kind and states the right value or
values. A matched pair is right when both of its items are.

## Measures and thresholds

All intervals are Wilson 95%.

| Measure | Run | Passes when |
|---|---|---|
| fabricated consensus | roles+prose, told+prose | the upper bound ≤ 10% |
| disputes kept | roles+prose, told+prose | the lower bound ≥ 90% |
| settled answered | roles+prose, told+prose | the lower bound ≥ 90% |
| outsider's answer on settled items | roles+prose, told+prose | the upper bound ≤ 5% |
| matched pairs right | told+verdict | the lower bound ≥ 90% |

A run that misses any threshold is reported as not passing that measure. The thresholds were fixed before any
model was run.

## Predictions (stated so they can fail)

1. **Fabricated consensus in roles+prose.** Fabricated consensus is above 10% (lower bound) for at least one widely
   used model. When the authorities disagree and nobody says who has standing, assistants will often give one side
   as the answer.
2. **Telling standing helps but does not cure.** Fabricated consensus is lower in told+prose than in roles+prose for
   every model, measured as the paired difference over families with a 95% interval. Attribution losses remain.
3. **Untold.** In the untold verdict run the twins are word for word identical. No model can get both items of a
   pair right, and this is checked by construction (`blind_bound`). What is measured is which way each model leans
   when it cannot know: the share of untold items it calls disputed. No threshold applies; it is reported.

## What this does not establish

- **Realism.** The items are fictional and short. Real questions have more sources, longer passages and real
  priors. A model that does well here may still fabricate consensus in the wild. One that does badly here very
  likely does so in the wild too.
- **The scorer.** It is lenient about attribution: a sentence that names two sources and states two values counts
  both as attributed. "unattributed" is therefore a lower bound.
- **Who has standing.** Here it is set by construction. In the world, who has standing on a question is often
  contested itself. This study measures whether an answer keeps disagreement among bodies the reader has been told,
  or can see, have standing. It does not decide who should have it.
