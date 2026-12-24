# Endogenous conceptual restriction: what holds, what is known, and what might be new

**CONFIDENTIAL. Local only, pending counsel.** 22 December 2026. The ninth note in the series.

Each claim is labelled:
- **[math]**: elementary proof given;
- **[known]**: in the literature cited;
- **[measured]**: run here, offline, on a toy model;
- **[proposed]**: a hypothesis;
- **[rejected]**: a claim this note gives up.

## Verdict first

1. **The phenomenon is real in a model, but the general claim is not new [rejected as a novelty claim].** Successive
   generations that inherit representations and evaluation criteria can lose the capacity to form new concepts while
   measured capability holds or rises. That combination is already explained by:
   - exploration and exploitation in learning from an organizational code ([March 1991](https://doi.org/10.1287/orsc.2.1.71)
     (not read in full));
   - deceptive objectives, where pursuing a fixed objective harder finds less ([Lehman 2010](https://doi.org/10.1162/evco_a_00025)
     (not read in full));
   - loss of plasticity under continued training ([Dohare 2024](https://doi.org/10.1038/s41586-024-07711-7) (not read
     in full)) and warm-start effects ([Ash 2020](https://doi.org/10.48550/arxiv.1910.08475) (not read in full));
   - Goodhart effects under optimization against a proxy ([Gao 2023](https://doi.org/10.48550/arxiv.2210.10760) (not
     read in full)).
2. **The human version is measured already.** Across 41.3 million papers, Hao and colleagues found that AI adoption
   expands scientists' impact while contracting science's collective focus toward data-rich areas
   ([Hao 2026](https://doi.org/10.1038/s41586-025-09922-y) (not read in full)). Doshi and Hauser found the same
   individual-gain, collective-narrowing pattern in creative writing
   ([Doshi 2024](https://doi.org/10.1126/sciadv.adn5290) (not read in full)).
3. **What survives as a candidate [proposed, unconfirmed].** One specific, falsifiable prediction, which existing
   theories do not jointly make. Across AI generations, the provenance of evaluation criteria, not the provenance of
   data, governs the loss of new-concept formation. A single exogenous probe per generation reverses the sign of the
   effect of search budget on concept formation. Section 5 states it and the experiment that would refute it.
4. **A revision to our own framework.** In the model, restriction occurs with the raw world fully available every
   generation, so nothing was lost informationally. The attainable set was intact; restriction happened at the
   accessible and recognized levels, through selection. So information preservation, the centre of the
   memory-augmented and compression-aware functions, does not prevent it. CAI's compression framing is not the
   primary mechanism here, and should not be presented as one.

## 1. The model

**Setup [measured; toy; 300 runs per cell, 10 generations].**
- The world has 8 real concepts and 2 nuisance directions.
- A representation has 6 slots, each holding one concept or nuisance direction. A concept read through k slots is
  measured with less noise, so duplicating a known concept improves accuracy on it.
- **Generation 0 knows three concepts, and its benchmark is tasks on those three.** A concept that a generation's
  representation contains becomes part of the next generation's benchmark. So evaluation criteria are produced by
  earlier generations: endogenous.
- **Each generation proposes S candidate representations** ("search budget", standing in for reasoning or
  optimization effort) and keeps the one that scores best on its benchmark. The score is estimated with sampling
  noise.
- The raw world is the candidate pool every generation, so no information is ever lost.
- **Capability** is accuracy on the original benchmark. **Reach** is the share of the 5 initially unformed concepts
  that have entered the lineage by generation 10.

**Results** (capability / reach):

| Condition | Search 2 | Search 8 | Search 64 | Search 512 |
|---|---|---|---|---|
| inherited benchmark, warm start (candidates mutate the predecessor) | 0.80 / 0.28 | 0.80 / 0.39 | 0.79 / 0.44 | 0.80 / 0.34 |
| inherited benchmark, fresh start (candidates random) | 0.66 / 0.99 | 0.67 / 0.95 | 0.72 / 0.83 | 0.76 / 0.66 |
| inherited benchmark + 1 world task per generation | 0.78 / 0.43 | 0.76 / 0.60 | 0.76 / 0.68 | 0.76 / 0.72 |
| inherited benchmark + one slot left to chance | 0.74 / 0.75 | 0.73 / 0.78 | 0.74 / 0.74 | 0.74 / 0.72 |
| inherited benchmark + one slot by residual variance | 0.78 / 0.24 | 0.77 / 0.34 | 0.77 / 0.35 | 0.78 / 0.27 |

Two lineages with different starting concepts, each evaluated also on the other's benchmark: concepts 6 and 7 were
formed in 0.43 of runs, against 0.37 for one lineage, at search 8. The search-512 arm did not finish.

**What the results show:**
- **More search lowered concept formation when evaluation was inherited.** Fresh start: 0.99 to 0.66 while
  capability rose from 0.66 to 0.76. Warm start: a peak at 64, then a fall to 0.34 at 512.
- **One exogenous world task per generation reversed the direction.** Reach rose with search, from 0.43 to 0.72.
- **Leaving one slot to chance held reach at 0.72 to 0.78**, at a capability cost of about 0.06.
- **The residual-variance heuristic made things worse than nothing (0.24 to 0.35).** It spent the slot on
  high-variance nuisance. Unexplained variance is not a reliable pointer to unformed concepts.
- **Independent lineages helped only a little** at the budget that finished.

**What they do not show.**
- Fresh-start reach at low search is mostly random exploration: candidates contained new concepts by chance. That is
  the exploration side of March's trade-off, not intelligent concept formation.
- The warm-start operator changes two slots per candidate, so part of its low reach is a property of local search
  rather than of inheritance as such.
- The model was built so that duplicating known concepts pays. The result says that if spare capacity has positive
  marginal value under the inherited criterion, more optimization spends it there.

## 2. Distinguishing the phenomenon from its neighbours

| Phenomenon | Its mechanism | Present in the model? | Does it explain the result? |
|---|---|---|---|
| Catastrophic forgetting ([McCloskey 1989](https://doi.org/10.1016/s0079-7421(08)60536-8) (not read in full)) | new training overwrites old tasks | no: original-benchmark capability held or rose | no |
| Model collapse ([Shumailov 2024](https://doi.org/10.1038/s41586-024-07566-y) (not read in full)) | training on recursively generated data loses the tails of the distribution | no: every generation drew on the real world | no |
| Loss of plasticity / primacy bias ([Nikishin 2022](https://doi.org/10.48550/arxiv.2205.07802) (not read in full)) | parameters stop adapting | removed in the fresh-start arm, where the effect of search remained | partly, for the warm-start arm |
| Epistemic entrenchment ([Gärdenfors and Makinson 1988](https://openalex.org/W1481348708) (not read in full)) | ordering of beliefs for revision | not modelled | no; it concerns beliefs, not concepts |
| Overfitting | fitting noise in training data | no: accuracy was computed on the true process | no |
| Distribution shift | the world changes | no: the world was fixed | no |
| Representation collapse | features degenerate | partly: duplicated concepts are a mild form | partly |
| Computational limits | too little search | no: more search made it worse | no |
| Ordinary information loss | data discarded | no: nothing discarded | no |
| **Exploration and exploitation; deceptive objectives; Goodhart** | optimizing a fixed or proxy objective reduces discovery | **yes** | **largely yes** |
| Hardware lottery ([Hooker 2021](https://doi.org/10.1145/3467017) (not read in full)); monoculture ([Kleinberg 2021](https://doi.org/10.1073/pnas.2018340118) (not read in full)); "one funeral at a time" ([Azoulay 2019](https://doi.org/10.1257/aer.20161574) (not read in full)) | ideas favoured by fit to inherited tools, homogeneous decision-makers, incumbents' frameworks | analogous at the level of fields | as social precedents, yes |

The only element not fully covered: the criterion is itself the output of the predecessor's representation. The
benchmark grows only through concepts the lineage already captured. Kuhn's account of paradigms defining their own
problems is the philosophical precedent. Performative prediction ([Perdomo 2020](https://doi.org/10.48550/arxiv.2002.06673)
(not read in full)) covers models shaping their data, not their criteria.

## 3. Can more reasoning compensate?

**Proposition [math, elementary].** Suppose each generation selects the best of S candidates by an estimated
criterion. Let a concept c have zero marginal value under that criterion, while some use of the same capacity has
positive marginal value δ. Then the probability that the selected candidate contains c falls toward zero as S grows,
whenever the estimation noise is bounded.

*Sketch.* Among S independent candidates, the chance that at least one uses the capacity for the valued alternative
tends to 1. Such a candidate outscores any otherwise equal candidate holding c by δ in expectation. With bounded noise,
the chance that a c-holding candidate is the maximum tends to 0.

So more search cannot compensate for a concept the inherited criterion does not value. It concentrates selection away
from that concept.

**When reasoning does compensate [proposed]:**
- the missing concept lies in the compositional closure of inherited concepts, derivable from them (the
  composition note), so reasoning can construct it without new primitives;
- the criterion gives it positive marginal value, through an exogenous probe, a held-out world task, or an
  independent evaluator;
- capacity is deliberately left uncommitted, so selection cannot spend it.

**When it cannot:** the concept needs a new primitive the criterion does not reward, and the criterion is endogenous.
Measured: fresh-start reach fell from 0.99 to 0.66 as search rose 256-fold.

## 4. The opposite: representations that let successors exceed their originator

**What works in the model, without extra storage or external information:**
- **Uncommitted capacity.** One slot of six left to chance held reach at 0.72 to 0.78. This is ordinary exploration
  (epsilon-greedy, plasticity resets); prior art.
- **Plural lineages under shared evaluation** helped only a little.

**What fails:**
- the variance heuristic for "anomalies";
- warm inheritance of the best representation.

**What needs external information:** the strongest lever, a single exogenous world task per generation. That reversed
the sign of the effect of search. It is information from outside the lineage, not a representation the lineage could
build alone.

**So the honest answer:** within the model, a representation alone helps successors exceed their originator only by
withholding commitment, at a capability cost. The decisive lever is exposure to criteria the lineage did not produce.

## 5. A candidate prediction that existing theories do not make jointly

**Hypothesis (criterion provenance) [proposed].** Across successive AI generations trained or selected with matched
compute:
- **(a)** the loss of new-concept formation depends on whether evaluation criteria are generated by the lineage or
  supplied from outside it, more than on whether training data is real or model-generated;
- **(b)** under lineage-generated evaluation, more optimization strength (best-of-n, RL steps against the evaluator)
  lowers new-concept formation while raising benchmark capability;
- **(c)** a small fixed fraction of exogenous evaluation reverses the sign of (b).

**What other theories predict:**

| Theory | Data real, evaluation lineage-generated | Data generated, evaluation exogenous | Effect of more optimization on new-concept formation |
|---|---|---|---|
| Model collapse | little damage | damage | none specified |
| Loss of plasticity | damage only with warm start | damage only with warm start | none specified |
| Goodhart / reward overoptimization | gold score falls | gold score holds | gold score falls past a point |
| Exploration–exploitation (March) | less exploration with faster learning | not specific to criterion provenance | reduces exploration |
| **Criterion provenance (this note)** | **damage to new-concept formation even with real data; capability rises** | **little damage, even with generated data** | **falls under lineage-generated evaluation; rises with a small exogenous fraction** |

The distinguishing pattern:
- it is a double dissociation between data provenance and criterion provenance;
- the outcome is new-concept formation, not gold score or diversity;
- the sign of the optimization effect flips with a small exogenous fraction.

Goodhart predicts the gold score falls; here benchmark capability rises while concept formation falls. That is a
different, measurable outcome.

**Experiment that would refute it [proposed; not run; needs paid calls or local training].**

Design:
- 2 × 2 × 3: data real or generated, evaluation lineage-generated or exogenous, three optimization strengths.
- Five generations; fresh initialization each generation, which controls for plasticity.

Measures:
- benchmark capability on the inherited tasks;
- **new-concept formation**: few-shot acquisition of sealed concepts written by a separate team, outside every
  benchmark in the lineage, and never shown to any generation.

The hypothesis is refuted by any of these:
1. data provenance explains more variance in new-concept formation than criterion provenance;
2. optimization strength has no negative effect under lineage-generated evaluation;
3. a 5% exogenous fraction does not change the sign.

A small open-model run with fine-tuning would suffice. Cost to be estimated before any run.

## 6. What this changes in our framework

| Element | Revision |
|---|---|
| **CAI** | Compression is not the primary mechanism of restriction; selection on endogenous criteria is. CAI's attainable-set framing stays useful, but restriction happens with the attainable set intact. CAI should not claim this phenomenon. |
| **Substrate / Sensory Fusion** | the only source of exogenous probes in the model was the world itself: capture of tasks the lineage did not define |
| **Memory-Augmented Intelligence** | keeping everything does not prevent restriction; memory policy is not the lever here |
| **Contradiction-Aware Consciousness** | contradictions between independent lineages are a cheap source of exogenous criteria; contradictions within one lineage are not |
| **Agency-Aware Intelligence** | whoever writes the evaluation controls which concepts can form: strategic agency over formation |
| **Goal-Reinforced Intelligence** | the proposition in section 3 is a goal-reinforcement result: stronger optimization against inherited goals narrows formation |
| **Safety & Abstention** | abstaining from full optimization (uncommitted capacity) is a measurable preservation of formation, with a known capability cost |
| **Generative Independence** | independent evaluation matters more than independent representation; plural lineages helped little unless they supplied criteria |
| **Distinction formation** | formation needs criteria that reward a concept before it is recognized; the fifth note's six conditions omitted exogenous evaluation, which was the strongest lever here |
| **Compression note** | accessibility created by abstraction is selected on inherited criteria too, so compression and selection compound |
| **Governance elasticity, strategic agency** | evaluation provenance is a governance object: who may set the criteria that successive systems are selected on |
| **Composition** | restriction composes across generations: each selection is locally sound, and the cumulative result forecloses concepts |

## Negative results, kept

1. The general phenomenon is explained by existing theory; the novelty claim for it is rejected.
2. The human-science version is already measured (Hao 2026).
3. The residual-variance anomaly heuristic performed worse than no intervention.
4. Plural lineages had a small effect, and the larger-budget arm did not finish.
5. Fresh-start reach at low search reflects random exploration, not intelligent formation.
6. Within the model, no representation-only intervention beat leaving capacity to chance.
7. CAI's compression framing does not account for this phenomenon.

## For counsel

The candidate prediction is a research hypothesis, not a mechanism; it would be published as science if confirmed.
Nothing has been built or disclosed.

Sources (not web results):
- Measured: Claude Science run `run_27mmv6d2aqe8cm9d0q1zsf6sq0`, results transcribed to `endogenous_restriction.json`
  after the run was stopped before its last arm.
- Earlier notes 1 to 8.

Coverage:
- All cited papers are marked "not read in full"; the Hao and Doshi results come from their abstracts and search
  snippets, and March's model from its abstract and later summaries.
- DOIs were matched through OpenAlex; the Gärdenfors and Makinson record has no DOI and links to OpenAlex.
- No search was made for work that tests criterion provenance against data provenance directly. Such work may exist,
  and that search should come before any claim of novelty for section 5.
