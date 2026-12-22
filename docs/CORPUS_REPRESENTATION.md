# Representation revision (exploratory)

**Short answer.**
- **Offline, partly.** contradish can detect that its ontology is insufficient, and it can mechanically propose
  variables that beat the ontology on unfamiliar models.
- **The proposals are not yet a better representation.** Against strong methods that never revise anything
  (memorizing each design cell across models, or a low-rank latent-capability model), they mostly tie.
- **On later studies they lose.** Revisions learned on earlier studies made predictions for later studies worse.
- **For a new failure class,** labelling a few dozen of its records helps; revising the representation does not.
- **What this cannot show.** Discovering a genuinely missing structural variable, one the studies never recorded,
  cannot be shown on recorded data at all.

`contradish/corpus_representation.py`; results in `docs/corpus-representation.json` and
`docs/corpus-representation-newclass-summary.json`. The data are 31,415 scored real-model records, all development
data, with no model calls. The ontology under test (v0) was written by the same author who designed the studies.

## Two kinds of learning

| | What changes | Example here |
|---|---|---|
| Within a fixed representation | weights only | v0 (distinction, polarity, operation, subject) refitted to more data |
| Revising the representation | the variables themselves | a procedure tests v0 for insufficiency, proposes new variables from training data, and keeps those that predict held-out groups of its own training data |

Candidate variables come from the design fields each record carries: the condition and mechanism strings the study
set. They never include outcomes. While building this, I found that the unit-level adapters had passed outcome
booleans (such as trajectory's `lost_any_latent`) into those fields. That was fixed and the corpus rebuilt before any
result here.

## Methods compared (none assumed novel)

| Procedure | What it does | Nearest precedents |
|---|---|---|
| greedy | forward selection of atoms and conjunctions by grouped inner cross-validation | automated feature engineering: [Kanter 2015](https://doi.org/10.1109/dsaa.2015.7344858) (not read in full); [Horn 2020](https://doi.org/10.1007/978-3-030-43823-4_10) (not read in full); [Zhang 2023](https://doi.org/10.48550/arxiv.2211.12507) (not read in full) |
| mdl | enumerated predicates kept while the description length (BIC) falls | symbolic regression and law discovery: [Langley 1981](https://doi.org/10.1111/j.1551-6708.1981.tb00869.x) (not read in full); [Schmidt 2009](https://doi.org/10.1126/science.1165893) (not read in full); [Udrescu 2020](https://doi.org/10.1126/sciadv.aay2631) (not read in full) |
| evolution | genetic search over feature sets, with a size penalty | GP feature construction: [Krawiec 2002](https://doi.org/10.1023/a:1020984725014) (not read in full); quality-diversity red teaming: [Samvelyan 2024](https://doi.org/10.52202/079017-2229) (not read in full) |
| invention | clusters design cells by their residual profile across models; the cluster becomes a new variable shared across studies | predicate invention and library learning: [Muggleton 1988](https://doi.org/10.1016/b978-0-934613-64-4.50040-2) (not read in full); [Ellis 2021](https://doi.org/10.1145/3453483.3454080) (not read in full); error-slice discovery: [Chung 2019](https://doi.org/10.1109/icde.2019.00139) (not read in full); [Eyuboglu 2022](https://doi.org/10.48550/arxiv.2203.14960) (not read in full) |
| insufficiency test | do design fields v0 ignores still predict failure within v0's cells? Tested against a within-cell permutation null | posterior predictive and model criticism: [Box 1980](https://doi.org/10.2307/2982063) (not read in full); unknown unknowns: [Lakkaraju 2017](https://doi.org/10.1609/aaai.v31i1.10821) (not read in full) |
| acquisition | which records of a new class to label: random, uncertainty, or one per distinct cell | active learning: [Settles 2009](https://minds.wisc.edu/bitstreams/8a78cf83-0702-4157-aeff-3cacb62f9ad5/download) (not read in full) |
| baselines that never revise | cell mean over other models; low-rank cells × models | latent-capability and item-response models of evaluations |

Two closer neighbours were not run here, because they need model calls. Both have a model propose hypotheses or
features in natural language and then test them on held-out data: [Zhou 2024](https://doi.org/10.48550/arXiv.2404.04326)
(not read in full) and [Movva 2025](https://doi.org/10.48550/arXiv.2502.04382) (not read in full). Closed-loop
automated science ([King 2009](https://doi.org/10.1126/science.1165620), not read in full) and LLM program search
([Romera-Paredes 2023](https://doi.org/10.1038/s41586-023-06924-6), not read in full) are the precedents for the
constructive step, where hypotheses are proposed and new data is generated to test them. Theory revision
([Ourston 1994](https://doi.org/10.1016/0004-3702%2894%2990028-0), not read in full) is the precedent for revising a
hand-written domain theory with data. Nothing here establishes that contradish does any of these better.

## Results

Log loss per observation; lower is better. Differences carry 95% intervals from an item-cluster bootstrap.

### New model held out

The test is the model's own records; the revisions were learned on the other models only.

| Held-out model | v0 | best non-revising | best revision | revision vs best non-revising |
|---|---|---|---|---|
| Claude Haiku 5.5 | 0.677 | 0.638 (low-rank) | 0.632 (mdl) | −0.006 (−0.024 to +0.014) |
| Claude Opus 5.5 | 0.472 | 0.410 (cell mean) | 0.414 (mdl) | +0.005 (−0.006 to +0.017) |
| Claude Sonnet 5.5 | 0.468 | 0.443 (cell mean) | 0.426 (mdl) | **−0.016 (−0.028 to −0.006)** |
| Mistral Small | 0.666 | 0.615 (global) | 0.655 (invention) | +0.039 (+0.002 to +0.073): every revision worse |
| GPT-5.5 (688 records, 80 items, two studies) | 0.351 | 0.349 (cell mean) | 0.305 (invention) | **−0.044 (−0.063 to −0.026)** |

- On the three Claude models, every revision beat v0 by 0.003 to 0.058. The intervals exclude zero for all but
  invention on Haiku.
- Against the strongest method that does not revise, the revisions mostly tie. Two clear wins (mdl on Sonnet,
  invention on GPT-5.5) are set against clear losses:
  - invention on Haiku and Opus;
  - greedy and evolution on Opus;
  - all four revisions on Mistral.
- The GPT-5.5 result is the most interesting: groups invented from Claude data predicted the one non-Anthropic
  frontier model. It is also the weakest: 80 items, two studies, and one of about 20 uncorrected comparisons.

### Later studies

- **Setup:** fitted on the 9 studies whose data entered the repository before 2026-12-18; tested on the 14 added
  later (17,264 records).
- **Every revision made the later studies worse than fixed v0:**
  - greedy +0.004 (+0.001 to +0.007);
  - evolution +0.005;
  - invention +0.009;
  - mdl +0.025.
- **Insufficiency was detected but not useful.** The test flagged v0 as insufficient on the training studies
  (p = 0.01), yet nothing the procedures added from those studies carried forward.
- **Caveat.** v0 itself was written after all these studies existed, so this split is prospective for the revision
  procedures only, not for v0.

### New class

Up to k of its records could be labelled first. There were 20 studies; the medians below are across studies.

| Setting | Revision (greedy) minus v0 | Revision beats v0 / worse (interval) | Local calibration minus v0 |
|---|---|---|---|
| k = 0 | +0.001 | 8 / 9 | – |
| k = 20, random | 0.000 | 9 / 5 | −0.008 |
| k = 60, random | 0.000 | 6 / 3 | **−0.021** |
| k = 60, uncertainty | 0.000 | 7 / 7 | −0.002 |
| k = 60, cell coverage | 0.000 | 7 / 8 | **−0.023** |

- **Revision of the representation did not help on a new class.** Measuring the class directly did: local
  calibration, which shrinks v0 toward the labelled records' cell means.
- **Choosing which records to label:** covering distinct cells and random choice did equally well. Uncertainty
  sampling was worse.
- **The insufficiency test, run with the labelled records, flagged all 17 studies where it could run.** So it says
  that v0 is incomplete everywhere. It does not say where a revision will pay, and it is not yet a useful detector.

### Targeting proxy

The proxy is the share of held-out failures caught in the riskiest 20% of records, where random choice catches 20%.
- **New models:** revisions raised it over v0 (Opus 0.39 to 0.46–0.56), but no further than memorization or low-rank
  (0.57–0.58).
- **Prospective:** it stayed near v0 (0.31), at 0.28–0.33.

No protection was built or tested, and this proxy does not measure whether a protection works.

## Established and not established

**Established offline (exploratory).**
1. The fixed ontology is insufficient. The within-cell test says so, and every revision procedure beats it on
   unfamiliar models.
2. Mechanical revision from recorded design fields mostly rediscovers cell identities. Methods that memorize those
   identities, or fit a latent-capability structure, do as well without revising anything.
3. Revisions learned on earlier studies hurt later ones. That is negative transfer, and it is kept as a result.
4. For a new class, a small labelled sample beats any revision. Choosing that sample by cell coverage does as well as
   random choice, and better than choosing by uncertainty.

**Not established.**
- That contradish can find a structural variable the studies never recorded, such as who is speaking or whether an
  omission is visible to the reader. Such a variable cannot be proposed from fields that do not exist. Proposing it
  needs a source of hypotheses outside the data (a person, or a model as in the neighbours above), and testing it
  needs new data.
- That any revision improves protection.
- That the retrospective gains reduce the cost of discovery. Enrichment of held-out failures under a ranking is a
  replay, not a measured cost.

## Prospective design (not run)

1. **Freeze the procedure, not just the features.** Seal the revision procedure and its candidate generator, then let
   it propose variables from the current corpus.
2. **Prospective test on unfamiliar intelligence.** Seal predictions (ranked cells, with probabilities) before a
   model is measured: a model released after sealing, or a model family absent from the corpus. Score against the
   best non-revising baseline, preregistered: cell memorization, low-rank, and local calibration with the same label
   budget.
3. **Constructive step.** For each proposed variable, generate new items that vary it while holding v0's cells fixed,
   using new generators sealed before use, and test whether failure moves as predicted. This needs paid calls and is
   not proposed for now.
4. **Protection.** For the top-ranked cells, build a protection and measure it in both directions (fewer unsupported
   actions, no more incorrect refusals or needless questions). Report it per variable discovered.
5. **The comparison that matters commercially.** A revision procedure earns its keep only if it lowers cost per
   confirmed failure, or per validated protection, below a catch-up competitor given the same label budget
   (docs/CORPUS.md).

## Commercial learning path

- **Training data must be genuinely permitted.** Nothing in the current corpus qualifies:
  - 29,683 of its 31,415 scored records are Claude outputs, and Anthropic's terms restrict training competing models
    on them;
  - the rest are OpenAI, Mistral (API) and Groq-hosted outputs, under their own terms.
  - Everything reported here is therefore evaluation evidence about the method, not a training set for a product.
  - A permitted training set must be built: open-weight models whose licences allow commercial use and training on
    outputs, run on contradish's own hardware (each licence checked); contradish's scripted agents; commissioned
    items; and customer data with assigned rights.
- **Transfer to frontier models must be shown prospectively.** The learner is trained on permitted data only. Its
  predictions are sealed before frontier measurement. Frontier API outputs are used to score those predictions, never
  to train. A provider's written permission would change this, and should be asked for directly.
- **Pass criterion (to be preregistered).** On the frontier model, the learner beats the best non-revising baseline
  trained on the same permitted data, with an interval excluding zero, and at a lower cost per confirmed failure.
  Until that is shown, the commercial path is a hypothesis.
- None of this is legal advice. Legal review comes before any commercial training.
