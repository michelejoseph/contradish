# Corpus completed; can the representation improve itself? (2026-12-22)

Commit 0850dce on branch `protected`. The full write-up is docs/CORPUS_REPRESENTATION.md. Everything is exploratory: development data, no model calls, and nothing frozen was touched.

## Corpus completed
**New adapters:** recovery, chains, hindsight, degradation, discovery, deference control, oversight, revision, plasticity, metricblind, shaping, carry, jurisdiction, jurisdiction-factors and specification-followup.

**Counts:** 58,144 records, 10,134 clusters, 575 mechanism cells, 10 subjects from 5 providers. 31,415 real-model records carry a scored failure.

**Left out, with reasons:** scores/ (would double-count), transfer and prose (no model recorded), reality_strain (scripted agents only).

**Corrections:**
- The earlier count of 11 subjects from 6 providers included an error record with no subject.
- Unit-level adapters had passed outcome booleans in as design factors. Fixed before any analysis.

## Representation revision
Two kinds of learning were compared: refitting the fixed v0 ontology, and procedures that revise it (greedy feature discovery, MDL predicate synthesis, evolutionary search, variable invention by residual clustering). The non-revising baselines were cross-model cell memorization and a low-rank latent-capability model.

**New model held out:**
- Revisions beat v0 on every Claude model.
- Against the best non-revising baseline they mostly tie. They win on Sonnet (mdl, −0.016) and on GPT-5.5 (invention, −0.044; 80 items, uncorrected), and lose on Haiku, Opus (some methods) and Mistral.

**Later studies (prospective split by date):** every revision was worse than fixed v0, by +0.004 to +0.025. This is negative transfer, and it is kept.

**New class:** revision does about nothing (median 0.000). Labelling 60 records and calibrating locally helps (−0.021 to −0.023). Cell-coverage and random labelling did equally well; uncertainty sampling was worse.

**Insufficiency test:** it flags v0 everywhere (17/17 studies, and the training set), so it does not tell where a revision pays.

**Targeting proxy:** revisions are no better than memorization or low-rank.

## Not established
- Discovering structural variables the studies never recorded.
- Any protection effect.
- Any cost reduction. The earlier conversion of enrichment into "about half the cost" is withdrawn in docs/CORPUS_STRUCTURE.md.

## Commercial path conditions
- No current record is permitted training data: 29,683 of 31,415 are Claude outputs.
- A permitted set must be built (licensed open-weight models on own hardware, scripted agents, commissioned items, customer data with rights).
- Transfer to frontier models must be shown prospectively, with sealed predictions. Frontier outputs are used only to score.
- Legal review is needed before any commercial training.
