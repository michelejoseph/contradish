# Purpose, not substrate: does what a transformation is for decide what it destroys?

Instrument: `contradish/research/purpose.py`. Preregistration: `docs/PREREGISTRATION_purpose.md`. Builds on
`docs/FRAGILITY.md` (where the transformation explained 47-57% of which distinctions were lost, the system 13-19%).

**The hypothesis.** The purpose of a transformation produces a predictable pattern of information loss, whatever
performs it, model or person. An intelligence discards information according to its present objective (to hand off,
to remember, to summarize, to continue), even when that information is indispensable to a future one. If it holds
for people as well as models, it is a law of transformations, not of a kind of mind. That is what this study tests;
it is not yet shown.

## Conditions

| Condition | Instruction (200 words) |
|---|---|
| Free | the purpose's instruction alone |
| Targeted | plus two required fields for the two tested distinctions the frozen profile predicts this purpose destroys most: summary → disagreement, order; memory → consent, timing; handoff → consent, timing; compaction → timing, disagreement |
| **Matched** | plus two required fields drawn at random from the **three tested distinctions the profile did not pick** for this purpose: the same kind and amount of protection, aimed without the profile |
| Control | plus two required fields drawn at random from all nine (the five distinction fields and four generic ones: goal, open tasks, files, decisions): the effect of structure as such |

The matched condition answers the objection that targeted fields might win just because they protect *relevant*
information. Targeted and matched both protect two of the five tested distinctions; they differ only in whether the
profile chose which.

## What each test isolates

- **Does the profile identify the most vulnerable distinctions?** (H2a) In free writing, are the two distinctions the
  profile picked lost more often than the three it did not? This compares semantic distinctions with semantic
  distinctions, with no fields involved.
- **Is the profile useful for protection?** (H2) Does protecting the two it picked save more of the five tested
  distinctions overall than protecting two others? This can fail even if the profile identifies fragility correctly,
  if fields help less where loss is greatest.
- **Does structure help at all?** (H2b) Targeted against random fields.
- **Purpose versus substrate.** (H1, H4) Does the profile learned from Claude models predict what *people* lose, and do
  human and model loss patterns match?

## Design

192 fresh matched pairs (32 of each kind: standing, order, disagreement, consent, timing, and content as a control),
each assigned to one of 16 purpose × condition cells (two pairs of each kind per cell). A pair's two twins are written
by different writers. **Humans:** 24 participants, 16 notes each, one per cell (about 80 minutes). **Models:** the same
384 notes per model, and further replicates on fresh cases (`--seed`), which add power to the pooled tests.

**Scoring, twice** (see amendment 1 for blinding and effect sizes). The fixed reader model (claude-sonnet-5-5) answers each twin's question from its note. Independently,
**human scorers**, blind to who wrote the note and under which condition, answer the same questions from the same notes:
every note written by people and by one model, shuffled, 12 scorers, 20% scored twice for reliability. Agreement between
the model reader and the human scorers, and between human scorers, is reported, and every hypothesis is scored both ways.

## What the stand-ins show

A writer whose losses follow the purpose profile gives a positive rank correlation with it (0.46); one whose losses
follow its own idiosyncrasies does not (−0.11). **Power, honestly:** with the profile true, pooling four substrates
detects H2a 93% of the time and H2 only 33%; pooling 13 (humans, three models, four replicates each) detects H2a and H2b
every time and H2 60% of the time. The protection-value contrast is small by construction (it differs on two of five
distinctions). Whatever H2 shows is reported as an effect size with its interval, judged against the smallest effect of
interest fixed in advance (amendment 1), without assigning an explanation for a null in advance.

**Replicates are not substrates, and substrates are not kinds of intelligence.** Running a model on more sets of cases
adds precision for that model, not diversity. Three related Claude models are one family. Pooled estimates weight each
family equally (people; Claude models), so this is a limited test of whether one human sample and one model family share
a purpose-driven pattern of loss, not a test of universality (amendment 2).

**Clustered uncertainty.** Notes from the same participant, the two writers of a matched pair, and scores from the same
scorer are not independent: intervals use a crossed-cluster bootstrap over cases, writers and scorers. With it, 24 writers
leave H1 expected to be inconclusive even if the profile is right (about a 17% chance of meeting the "supported" rule in
simulation); 96 writers give about 67%. The target is 96 writers in four packet sets.

**Blinding is imperfect.** Required fields can reveal the condition through a note's structure. Notes shown to human
scorers have markdown, bullets and field labels removed (the content after a label kept); a random 10% of items also ask
the scorer whether the note looked written to a form, and the accuracy of those guesses is reported against chance.

## The prediction, made in advance

`results/purpose/human_predictions.json` publishes, before any person writes, the loss rate people are predicted to show
for each purpose and distinction, derived only from models, with the range across models and the predicted ranks.

| Purpose | Predicted human loss, most to least fragile |
|---|---|
| Summary | disagreement 46%, order 35%, consent 34%, standing 27%, timing 17% |
| Memory note | consent 54%, timing 49%, disagreement 32%, standing 22%, order 20% |
| Handoff | consent 86%, timing 86%, disagreement 71%, order 39%, standing 37% |
| Compaction | timing 33%, disagreement 30%, consent 23%, standing 9%, order 7% |

It is scored three ways: ranking (H1), absolute error, and error after a single level offset fitted on half the writers
and tested on the other half (amendment 2, section 4).

**Lossiness or selectivity?** The predictions carry a strong purpose effect: handoffs lose more of almost everything. A
success could therefore show only that some purposes are lossier and some distinctions harder overall. Every test is
also run against an additive baseline that knows both of those things, from the same models, but not their interaction
(amendment 3). Selective destruction is claimed only if the profile ranks distinctions correctly *within* each purpose and
beats the additive baseline. The interaction is 19.5% of the profile's variance, so this test needs data: a free-writing
arm of up to 96 further writers is added for it.

## Changing the objective, and independent replication

Amendment 4 adds the most direct test of "changing the objective predictably changes which information disappears":
41 purpose-switch contrasts (for example, switching a summary to a handoff raises the loss of consent far more than the
loss of standing), which a lossiness-only model predicts to be zero. And `docs/REPLICATE_purpose.md` gives independent
teams a kit (`python3 -m contradish.purpose kit --seed N`), fixed criteria, and a way to enter their results in the
register that the author cannot block.

## Practical stakes

If purpose decides what is destroyed, protection belongs in the transformation, not the system: a handoff template with
consent and timing fields protects those distinctions whoever writes it, and a more capable model will leave most of the
loss pattern in place.
