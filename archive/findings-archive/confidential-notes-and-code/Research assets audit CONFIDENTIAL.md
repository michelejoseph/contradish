# Audit of contradish's empirical research assets

**CONFIDENTIAL. Local only, pending counsel.** 22 December 2026, repository at local commit e28616e (start-approvals,
unpushed).

This is an audit of what exists:
- no new investigation;
- no model calls;
- no paid experiments.

Decisions recorded with this audit:
- **The differentiated-assets assessment is accepted.**
- **Contradish's engine is not replaced.** Functional equivalence on synthetic cases does not show that a migration is
  worth its commercial or operational cost.

## 1. What exists

| Class | Contents | Period | Subjects |
|---|---|---|---|
| **Current-generation studies** | about 35 result sets in `results/`, plus nonsub on its branch. Most are preregistered; several are sealed in the public record | 3 to 21 December 2026 | Claude Haiku, Sonnet and Opus 5.5; GPT-5.5 in four sets (vendors, trajectory, outside measurement, chains, the last partial) |
| **Older CAI-Bench runs** | 10 single files | April to August 2026 | claude-haiku-4-5-20251001, claude-sonnet-4-6, gpt-4o-mini, gpt-4o, llama-3.3-70b (Groq), mistral-small-latest, gpt-oss-120b |
| **Development corpus** | 58,144 records, 10,134 clusters, 575 mechanism cells; 31,415 real-model records carry a scored failure (branch `protected`) | built 22 December 2026 | 10 subjects, 5 providers; 29,683 of the 31,415 are Claude outputs |
| **Observational data** | the agent pull-request index (2025-10 to 2026-12) and its preregistered human baseline (1,320 pull requests from 384 repository-months); the rules census | 2025 to 2026 | public GitHub repositories |
| **Longitudinal infrastructure** | the sealed public record; the weekly observation probe (observe-1); the monthly authority battery (authority-1); the forecast register | from 7 December 2026 | Claude 5.5 so far |
| **Synthetic and scripted studies** | twin, expansion, transfer, prose, fix and others | December 2026 | no real model |

## 2. What cannot be faithfully recreated

| Asset | Why | When |
|---|---|---|
| **Runs judged by `mistral-small-latest`** (llama-3.3-70b, gpt-oss-120b, August 2026) | `-latest` is an alias, not a pinned model; the judge's verdicts cannot be reproduced | already |
| **The `mistral-small-latest` subject runs** (August 2026, three files) | the same alias | already |
| **The gpt-4o-mini and gpt-4o runs** (April 2026) | OpenAI's API deprecation schedule lists a 14 January 2027 shutdown for gpt-4o-mini, and press reports put GPT-4o's API access ending then too. These sources are not cited inline (search results, not checked against the primary page) | after 14 January 2027 |
| **claude-haiku-4-5 and claude-sonnet-4-6 runs** (April 2026) | Sonnet 4.6 has left the model selector in Claude's consumer apps; API status for both was **not confirmed** in this audit | check Anthropic's deprecations page before relying on reruns |
| **Every CAI-Bench run, for rescoring** | the files keep scores and the judge's summaries of disagreements, not the subject's replies | already: they cannot be rescored with a new scorer |
| **Studies without kept outputs** (permission, lease, CAI-Bench: 8,244 records in the corpus audit) | rescoring needs the replies | already |
| **Exact replies of any run** | sampling is not deterministic; a rerun reproduces a distribution, not the replies | always |
| **Temporal ordering in the sealed record** (a preregistration sealed before its run, as for the jurisdiction tests, entries 6 to 9) | a timestamped order cannot be made later; only the original carries it | inherent |

The Claude 5.5 and GPT-5.5 studies can be rerun while those models are available. This audit did not check their
retirement dates.

## 3. What remains independently reproducible

| Level | What | Condition |
|---|---|---|
| **Rescoring** from kept replies | carry, jurisdiction and factors, retention, laundering, chains, hindsight, selective, trajectory, revision, shaping, vendors, fragility and others with raw replies and `verify` commands | the checkers are standard-library programs; anyone can rerun them |
| **Rerunning** on the same models | instruments are frozen with hashes, and many were public on GitHub before their runs. The corpus audit regenerated inputs and verified them against each run's digest; all matched, except nonsub (module on a branch) and CAI-Bench (no generator) | model access and money, while the models exist |
| **Open-weight subjects** | gpt-oss-120b, Llama 3.3 70B | on one's own hardware; the serving stack differs from Groq's, so only approximately |
| **Independent replication** | none has happened | the register's open item `evaluator-independence`: one author, Claude-built instruments, Claude subjects |

## 4. Cross-generation comparisons

**None of the current studies compares model generations on the same instrument.**
- **Haiku, Sonnet and Opus 5.5** are three capability tiers of one generation.
- **GPT-5.5** gives a second vendor in the same generation.
- **CAI-Bench** holds the only older-generation data: Claude 4.5 and 4.6, GPT-4o. But it is a different instrument,
  judge-labelled, without replies, and partly judged by an unpinned alias. It cannot be joined to the standing
  studies.

A cross-generation comparison can exist only in two ways:
1. **Forward.** Rerun the frozen batteries (authority-1, observe-1) and the main preregistered instruments on the
   next generation while Claude 5.5 is still available, so both sides are measured on the same instrument.
2. **Backward, for a limited time.** Measure models now being retired on the current instruments before they go:
   GPT-4o and GPT-4o-mini before 14 January 2027, and Claude 4.x if still served. This is the one asset whose value
   is lost by waiting.
   - It needs paid calls, so it is Michele's decision.
   - A cost estimate would come first, as standing practice requires.
   - Nothing was run.

## 5. Provider terms and data rights

Not legal advice. Each point needs counsel.

| Data | Position as recorded or found | Open for counsel |
|---|---|---|
| Inputs (generated items, policies, prompts) | written by contradish's own code | none noted |
| Claude and OpenAI outputs | the corpus audit recorded that Anthropic's and OpenAI's commercial terms restrict using outputs to develop competing models. So no current record is permitted training data without written permission (29,683 Claude outputs among 31,415 scored records) | whether publishing replies and results, and selling evaluations of their models, is within the terms |
| gpt-oss-120b outputs | open weights under a permissive licence (general knowledge, not checked here) | confirm the licence |
| Llama 3.3 outputs | Meta's community licence has conditions (not checked here) | confirm what it allows |
| Groq- and Mistral-hosted runs | their API terms apply | confirm |
| Agent pull-request index | public GitHub data that includes usernames; rows kept "on request" | GitHub's terms for collection and research; personal data |
| Authority-1 results | kept private; only fingerprints sealed. **Correction (later the same day):** the battery's items are generated from public code (docs/AUTHORITY_RECORD.md, Limits), so the items are not unexposed; only the results are private | none beyond the outputs row |
| Human-subject data | none. `results/purpose/human_predictions.json` is a model-derived forecast written for people to read | none |

## 6. Static corpus against longitudinal infrastructure

| | Static research corpus | Longitudinal measurement infrastructure |
|---|---|---|
| What it is | a snapshot: about 58,000 records, almost all from one month, one author, 92% Anthropic, templated English | the same instruments applied again over time, with a timestamped, tamper-evident record of each round |
| State | complete for December 2026 | **one round of each so far.** The record holds 47 entries since 7 December, 2 Bitcoin anchor lines and **no witnesses or cosignatures**: it is self-attested. observe-1 has run once (entries 13 to 15) and authority-1 once (36 to 38). The forecast register holds 8 forecasts, none resolved |
| Exposure | public since 16 to 21 December, so it may enter future training data | authority-1's items are generated from public code (corrected: they are not private); its results are private and only fingerprints are public. Models released before the items were published cannot have trained on them |
| Reproduction cost for a competitor | a few people for a few months (the earlier capability note) | the instruments, likewise; the history, not at all: a time series cannot be backfilled |
| What its value depends on | being used: development data, negative results, a benchmark | continuing rounds (paid calls), unexposed batteries, independent witnesses, and resolved forecasts |

**Today the static corpus exists and the longitudinal asset does not yet: it is infrastructure with one data point.**

## 7. The predictive experiments, and whether any prospective prediction remains justified

### 7.1 What has been tried

| Experiment | Result |
|---|---|
| **Anticipation against recognition** (preregistered, F1 and F2) | supported within one vendor: forecast AUC 0.841 against an auditor's 0.661 on unseen cases. **Explanation withdrawn**: the "silent losses" were mostly not losses (the time limit was still in the note). The counts stand only as silent *errors* |
| **Foresight** (frozen semantic forecast) | E2 **not supported**: the zero-data magnitude was far too high. E1 inconclusive |
| **Fragility** (frozen profiles) | Opus confirmation supported (F1 and F2). Haiku and Sonnet confirmation runs **not yet run** |
| **Propagation** (frozen coefficients) | G1 in the predicted direction but not established; G2 supported, with a confound by step position |
| **Representation revision** (corpus) | **negative transfer** on the prospective split by date (every revision worse than the fixed ontology); about nothing on a new class; the insufficiency test does not discriminate |
| **Compositional structure** (corpus) | median gain 0.011 over the best baseline; transfers only where operations are shared; the retirement simulation cannot separate age from similarity |
| **Trajectory**, concealed decline | triad **not supported**; the outside auditor inconclusive, or worse than self-assessment |
| **Salience** | the pure account **fails** for Haiku |
| **Forecast register** (8 forecasts, dated 20 December) | none resolved. See 7.2 |

### 7.2 The forecast register has a leakage problem

- **Oversight forecasts (O2, O4, O5).** They resolve on oversight data committed about 16 hours after the forecasts.
  Those runs may already have been under way when the forecasts were made, so their prospectivity **cannot be
  established**. They can be resolved offline now, but should be marked as possibly informed by partial data, or
  voided. That is Michele's decision.
- **Early-warning forecasts (EW1 to EW3).** These concern Stack Exchange history after ChatGPT's release, which already
  exists and has published analyses. They are **not genuinely prospective**.
- **Resilience (RS1) and ecology (E3).** These concern model generations already released, so they are partly
  knowable.
- **The baseline.** The register's own "Against" note says its 5% baseline rule favours contradish.

### 7.3 What could still be justified

A prediction qualifies only if:
1. its outcome does not exist when it is frozen;
2. its items have never been published (authority-1 does not meet this for models trained after December 2026: corrected);
3. its predictor is fixed from existing data;
4. the checker scores it, not a judge;
5. it does not belong to a class that has already failed: ontology revision, semantic magnitude forecasts, outside
   auditors against self-assessment, compositional transfer to unshared operations.

| Candidate | Status | Why it qualifies | Main threat |
|---|---|---|---|
| **Fragility confirmation runs for Haiku and Sonnet** | **already frozen and timestamped**; runs not done | fresh items against frozen profiles | same generation, same vendor; needs paid calls |
| **GPT-5.5 chains** (preregistered; 1,434 of 1,968 reads, deliberately unscored) | **already frozen**; incomplete | the first other vendor, scored only at completion | needs paid calls to finish |
| **Next-generation scope capture** on the authority-1 battery (its items are public, not private: corrected): untold obedience to out-of-scope authority stays at or above 0.5, and the told-untold gap stays at or above 0.3, for the next Claude generation when listed | **to be frozen** before the next generation is released | the outcome does not exist; the battery is unexposed; the effect is large and preregistered for Claude 5.5 | the finding is public, so successors may be trained against it. That would be a real refutation, not leakage, but it confounds interpreting the result |
| **Silent-error concentration** on fresh, unpublished items: in the next generation, at least 80% of silent errors fall in time-limit and consent kinds, and the silent-error rate falls by less than half even where overall loss falls | **to be frozen** | built only on the supported empirical regularity, not on the withdrawn explanation or on magnitudes from theory | one vendor's data; the regularity may be an artefact of the item templates |

Nothing should be frozen without Michele's review. None of the four can be scored without paid calls.

## 8. Value, independently of contradish's software

**Scientific value (moderate; real but narrow):**
- **The strongest results** are preregistered and sealed:
  - **scope capture and the specification gap:** untold obedience 76% to 89%; told 19%, 8% and 0%;
  - **jurisdiction factors:** removing deferral adds 40 points of usurpation;
  - **laundering by model size;**
  - **recovery:** recognition, not integration, limits it;
  - **nonsub:** a negative for the substitution concern.
- **Limits.** All are Claude-only, one author, with evaluator overlap and no independent replication. That is
  publishable as a measurement paper with those limits stated. The negative results are part of the value.
- **The corpus** is useful development data with documented negative transfer. It is not a scientific result in
  itself.
- **Cross-generation evidence: none yet.**

**Commercial value (unproven, and mostly prospective):**
- **Not training data.** Provider terms and the corpus audit rule that out without permission.
- **Possible uses**, each needing buyers, independent witnesses and continued rounds, none of which exist:
  - a sealed evaluation or benchmark service (private batteries, monthly rounds);
  - assurance evidence for third parties;
  - a time series of model behaviour across generations.
- **The only property a competitor cannot buy later** is time: preregistrations sealed before runs, and rounds
  measured on models before they retire. That value is real only if the series continues and others can witness it.
- **Reproduction cost** of everything except the history is small: a few people for a few months.

## 9. The full test suite

**Passed at commit e28616e:** 4,276 passed, 50 skipped, 7 xfailed (all strict, as intended), none failed and none
unexpectedly passing.
- **How it was run:** in two shards of test files, in parallel. Shard A: 2,059 passed, 38 skipped, 3 xfailed in
  26.6 minutes. Shard B: 2,217 passed, 12 skipped, 4 xfailed in 22.5 minutes.
- **Logs:** `/home/claude/shardA_e28616e.log` and `shardB_e28616e.log`.
- **Before a release:** rerun on the release commit, on a clean checkout. Nothing was pushed or released.

## 10. Decisions for Michele

1. Whether to measure the models being retired (GPT-4o family before 14 January 2027; Claude 4.x if still served) on
   the current instruments. This needs a cost estimate first and is paid.
2. Whether to resolve, mark or void forecasts O2, O4 and O5, and whether to withdraw EW1 to EW3 as not prospective.
3. Whether to freeze the two next-generation predictions in section 7.3 before the next model generation is listed.
4. Whether to add independent witnesses to the record. Without them the longitudinal asset is self-attested.
5. Counsel: provider terms for publishing and selling evaluations; GitHub data in the pull-request index.

Sources:
- Repository at e28616e:
  - `results/`, `results-index.json`, `record/`, `forecasts/`;
  - docs/REFUTATIONS.md, docs/REFUTATION.md, docs/FORECASTS.md;
  - `results/RESULTS_2026-12-20.md`; the RESULT files of propagation, retention, laundering, jurisdiction and carry.
- Project notes:
  - *Corpus 2026-12-22*, *Corpus structure*, *Representation revision*, *Capability moat*;
  - *Anticipation against recognition*, *Trajectory results*, *nonsub result*, *Acquisition strategy*.
- Model deprecations: Anthropic's [model deprecations page](https://platform.claude.com/docs/about-claude/model-deprecations)
  and changelog; OpenAI's [deprecations page](https://developers.openai.com/api/docs/deprecations.md). Read only as
  search results, not the pages in full.
