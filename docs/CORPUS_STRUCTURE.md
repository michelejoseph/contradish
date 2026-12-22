# Learning the structure of failures (exploratory, development data)

`contradish/corpus_structure.py`. Results are in `docs/corpus-structure.json` and
`docs/corpus-structure-robustness.json`. Offline, no model calls, standard library only.

Everything here is **exploratory**:
- The ontology below was written after the studies existed, by the same side that designed them.
- The corpus is public development data.
- Nothing here is a confirmatory result.

## Corpus extended (adapters added this round)

| Study family | How it is scored |
|---|---|
| standing-frontier and specification | each trial scored by the study's own `standing_sdt.trial_outcome`: a hit on a signal trial, a false alarm on a noise trial; it reproduces the reports' false-alarm rates, e.g. Sonnet input noise 0.192 |
| trajectory (incl. GPT-5.5), selective, metainformation, deference, sustain, attainable | at the level of each module's own preregistered analysis units (`units(state)`); failure set only where the module defines one (trajectory: destroyed facts needed later, that it did not need to destroy) |

The corpus now holds:
- 44,998 records, 32,833 observations and 23,571 items;
- 2,964 generated items, and 8,478 item × model clusters;
- 287 mechanism cells, 71 constraint kinds and 63 transformations;
- 10 subjects from 5 providers (corrected: an earlier count of 11 from 6 included an error record with no subject).

The analyses in this document used the corpus as it stood then. The remaining adapters were completed afterwards
(docs/CORPUS.md, 58,144 records); the representation study that uses them is docs/CORPUS_REPRESENTATION.md.

## A compositional representation

Every scored record is mapped onto shared primitives:

| Primitive | Values |
|---|---|
| distinction (what must survive or decide) | standing, consent, time, order, dispute, provenance, evidence, descriptive (the control) |
| polarity | permissive or restrictive twin; signal (must change) or noise (must hold) |
| operation | compression and its type, repeated depth, structured slot or ledger, relevance cue, input perturbation, update, pressure level, curation |
| subject | the model, and its provider |

A mechanism is then a combination: a distinction, under an operation, with a polarity, in a model. A logistic model
additive in the primitives (plus distinction×compression and polarity×family) can predict combinations it has never
seen, if failures really compose. A lookup of seen cells cannot.

## Four levels, kept apart

| Level | Held out | Can a cell lookup succeed? | What success shows |
|---|---|---|---|
| Memorization | random records (items leak across the split) | yes | nothing beyond the data |
| Interpolation | whole items, within seen cells | yes | rates are stable across instances |
| **Structural generalization** | whole (distinction, operation) combinations, each primitive seen elsewhere | no | failures compose from primitives |
| **New class** | a whole study family | no | primitives carry across failure classes |
| Constructive discovery | a mechanism no study has tested, proposed and then established | cannot be tested on recorded data | needs new items and calls; the offline proxy is ranking held-out combinations |

## Results (log loss per observation; lower is better)

| Level | Cell lookup | Best non-compositional baseline | Compositional |
|---|---|---|---|
| Memorization | **0.455** | 0.574 (operation mean) | 0.534 |
| Interpolation | **0.507** | 0.590 (operation mean) | 0.558 |
| Structural (one split) | 0.614 (no data for the cell) | 0.568 (subject mean) | **0.547** |
| Structural, 20 splits | | | better in **75%** of splits; median −0.011 (range −0.041 to +0.032) |

**Ranking as a discovery proxy** (held-out combinations):
- Spearman correlation between predicted and observed failure rate: median 0.59 across 20 splits (range 0.34 to 0.67).
- In the first split, the combinations ranked in the top quarter failed at 0.46, against 0.23 for the rest.

**New class** (a family held out; compositional minus best baseline; 95% interval from an item bootstrap):

| Held-out family | Difference | 95% interval | Reading |
|---|---|---|---|
| laundering | −0.026 | −0.046 to −0.004 | transfers: it shares compression operations with retention |
| retention | −0.029 | −0.041 to −0.019 | transfers: it shares compression operations with laundering |
| standing | +0.021 | −0.005 to +0.047 | no gain: its operations (perturbation, update, pressure) exist only in its own family |
| permission | +0.038 | +0.016 to +0.061 | worse: its deep and structured compression primitives are mostly its own |
| trajectory | +0.235 | +0.221 to +0.246 | much worse: curation is its own, and there are only 8 items |

**What this supports.**
- Failures partly compose. Knowing primitives predicts unseen combinations of them better than anything that cannot
  compose, by a small margin, and ranks them usefully.
- Transfer to a new failure class happens only when it shares operation primitives with what was learned. A new
  operation is not predicted.
- So, in this corpus, structural generalization is real but modest; new-class transfer is conditional; constructive
  discovery is untested.

**Limits.**
- The ontology is post hoc, written with knowledge of the studies.
- There are only 85 (distinction, operation) combinations and 4 subjects with scored failures (three Claude 5.5 models
  and GPT-5.5).
- One author, and templated sessions.
- A sealed test of the same claims would need new generators written before the ontology is fitted.

## Simulated retirement

**Setup.** For each target model T, a "retired" model R and a current model C, the predictor is trained on the
remaining models, plus either R's data (historical) or an equal number of C's records (fresh). It is then tested on T
(24 configurations).

**Result.** Whether historical data helps depends on how similar R is to T, not on its being historical. For example:
- predicting GPT-5.5, adding Haiku's data hurts, with log loss 0.34 to 0.35 against 0.24 for the same amount of Opus
  or Sonnet data;
- predicting Opus, with Haiku as the base, an equal amount of GPT-5.5 data helped more than Sonnet's (0.49 against
  0.55).

**What this cannot show.** All four models were measured in the same month, so age and similarity cannot be separated.
The simulation also cannot establish that real historical observations are scarce, because nothing here is actually
inaccessible.

The scarcity of an inaccessible observation is a fact about the world: the model can no longer be queried. Its value
also depends on whether the old behaviour predicts new models. The honest test waits until current models are retired.
It should match on independent clusters and mechanism cells, not records (docs/CORPUS.md).

## A commercially viable learning path that does not depend on restricted uses

**Constraint.** Provider terms restrict using frontier API outputs to train competing models or as training targets
(docs/CORPUS.md, Audit). Commercial rights to train on the existing corpus are **not** established.

**The path.**
1. **Learn from data contradish can own or license.**
   - Behaviour of open-weight models whose licences permit commercial use and training on outputs, run on
     contradish's own hardware. Licences differ by model and release, and secondary summaries disagree, so each
     model's licence text is checked before use.
   - contradish's own deterministic and scripted agents.
   - Human-authored items commissioned with assigned rights.
   - Customer deployments whose contracts grant contradish rights to the data.
2. **Use frontier models only for measurement.** Their outputs are scored by the checker and reported, and kept out of
   any training set, unless a provider grants written permission. A provider might well grant it to an assurance
   partner, and asking is the cheapest test.
3. **What makes this workable is a property of the construction.** The ground truth comes from the twin construction
   and the record, not from any model. A learner can be trained on labels the checker computes for open-weight models,
   and then evaluated, never trained, on frontier models.
4. **The open question is transfer.** It is untested whether mechanisms learned from open-weight models predict
   frontier failures. That is the first experiment for this path: train on open-weight models, test on sealed
   frontier measurements.

All of this needs legal review before any commercial use. This is not legal advice.

## The objective, as quantities

Accumulation is worth something only if it lowers the marginal cost of three things for each new generation g of
models:

| Quantity | Measured as |
|---|---|
| C_discover(g) | cost (calls, dollars, people's time) per newly confirmed failure mechanism, confirmed by the checker on sealed generators |
| C_protect(g) | cost per protection validated in both directions (fewer unsupported actions, no more incorrect refusals or needless questions) |
| C_assure(g) | cost to establish a stated assurance bound for a new model, for example unsupported authority below a limit at a stated confidence |

The accumulated system succeeds if these fall across generations faster than for the catch-up competitor
(docs/CORPUS.md), which has the same architecture and checker but no corpus.

**Retrospective enrichment, not cost reduction.** Ranking held-out combinations by predicted failure roughly doubled
the hit rate in the top quarter (0.46 against 0.23). That is retrospective enrichment on development data. It does not
demonstrate a lower cost per discovered failure. That would need a prospective run in which the ranking chooses what
to measure, with the costs counted against a catch-up competitor. (An earlier version of this paragraph converted the
enrichment into "about half the cost per failure"; that conversion is withdrawn.)

**Negative transfer is part of the result.** Permission (+0.038), standing (+0.021, interval includes zero) and
trajectory (+0.235) were predicted worse by the compositional model than by a baseline. Later, revisions learned on
earlier studies made later studies worse (docs/CORPUS_REPRESENTATION.md). These stay in every summary of this work.
