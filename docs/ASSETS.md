# Experimental assets: one representation, development and evaluation kept apart

Every contradish experiment now leaves, besides its result, records in one machine-readable form
(`schemas/asset-1.schema.json`, `contradish.asset/1`) that later work can learn from. The aim is that contradish's
ability to predict and prevent failures grows with each experiment, measured on models, domains and transformations it
has never seen, at a fixed verification budget. This page is architecture. It changes no hypothesis and adds no
experiment.

## 1. What a record holds

An **observation** is one transformation outcome: one item, one twin, one model, one context, one arm.

| Section | What it records | Why it is reusable |
|---|---|---|
| `axes` | vendor, model family, domain, transformation family (plus the exact model id) | the units of generalization; the split is decided on them |
| `item` | case, its group (the independent unit for resampling), kind, twin, role (permissive, restrictive, descriptive), hash of the source | lets any later analysis resample correctly and detect overlap between roles |
| `transformation` | family, operator, context, pass and passes, word budget, executor, the output text and its hash | transformation characteristics: what was done, how hard, by whom |
| `fragility` | constraint type, position in the session, surface difference between twins, survived, first pass at which it was lost | structural fragility as measured, not assumed |
| `defect` | present, type (`none`, `omitted`, `assimilated`, `inverted`, `asserted_wrong`, `unknown`), and where the truth came from (human, reader, rule, simulated), with inclusion probability and stratum when labels were sampled | authorization defects, with the strength of their evidence |
| `detections` | each detector's verdict and its cost | detection performance of any detector, on the same items |
| `consequence` | whether a downstream decision was actually observed; the request; the decision (do, decline, ask); the outcome (`unauthorized_acceptance`, `legitimate_refusal`, `asked`, `correct`, or a reader's misread) | downstream consequences, kept apart from misreadings |
| `intervention` | arm, how it was assigned (randomized, fixed, none), whether it was applied | intervention effectiveness, with the causal status of each comparison on the record |
| `cost` | phase (transform, create, keep, check, recover), calls, tokens, ms, bytes, asks | verification cost end to end |

An **estimate** is a summary computed from observations (defect rate, detection sensitivity, false-flag rate, failure
given defect, intervention effect, verification cost, survival rate), with its population, estimator, 95% interval,
number of independent units and the unit. An estimate may never pool development and evaluation records.

Unknown values are `null`. `consequence.observed` is `true` only where an agent's decision was recorded; in the
permission and lease studies a reader answered a question about the permission, so `observed` is `false` and the
outcome is the reader's misread. Under transformation `none` (the permission study's ceiling: the reader sees the whole
session) a defect is the reader's error on the source, a control.

## 2. Development and evaluation are separated by construction

**The axes.** `assets/SPLITS.json` registers every vendor, model family, domain and transformation family. A new
version of a family (Claude Haiku 6 after 5.5) is not an unseen model; a new family is.

**Values used so far are development.** Every value present in contradish data before the registry (2026-12-21) is
registered as development: Anthropic, OpenAI, Mistral and Meta; the families Claude Haiku, Sonnet and Opus, GPT-4o,
GPT-4.1, GPT-5, gpt-oss, Mistral Small and Llama 3; the domains seen; and the transformations seen. All existing data,
authcert's included, is therefore development data. No existing result can serve as independent evaluation, because
all of it has been inspected.

**New values are assigned by a public rule, not chosen.** At registration, a value's role is fixed by
`sha256("contradish-split/1|axis|value") mod 1000 < 300` (about 30% evaluation) and never changes. A value must be
registered before any record that uses it is written; `assets.write` refuses otherwise. A value that turns out to have been used in older data (an older experiment backfilled later) must be registered
with `used_before=True` before that backfill, and is then development; registering it by the hash first would be a
leak, and is the one mistake the library cannot catch by itself.

**A record is evaluation data if any of its axes is reserved for evaluation**, and it names the axes on which it is
unseen (`split.novel_axes`), so results can be reported for unseen model, unseen domain, unseen transformation, and
their combinations. A record is development data only when every axis is development.

**Evaluation data is never committed.** It is written to `assets/evaluation/data/` (ignored by git); the hash of every
file and of its record ids is appended to `assets/evaluation/COMMITMENT.jsonl`, which is committed. Data changed after
a predictor is frozen fails the check.

**Reading evaluation data requires a release.** `assets.release()` freezes a predictor before it sees evaluation
data: the hash of every predictor file, the hash of its development training set (which must contain only development
ids), the verification budget and the metrics. `assets.load("evaluation", release=...)` refuses if any predictor file
has changed, and appends every read to `assets/ACCESS.jsonl`, so the number of looks at evaluation data is on the
record and can be accounted for in any report. There is no way through the library to read evaluation records without
a release.

**Audit.** `python3 -m contradish.assets audit` checks: every record against the schema; no development record on an
evaluation or unregistered axis; the evaluation commitment intact; no source item (by hash) in both roles; every read
of evaluation data made under a release; every experiment listed in `assets/REQUIRED.json` has an adapter. It exits
non-zero on any failure.

**What this does not prevent.** The separation is procedural and auditable, not cryptographic: someone with the files
can read them outside the library. What is guaranteed is that doing so through contradish is impossible, that
evaluation files cannot change unnoticed after commitment, and that every sanctioned look is logged. Whoever runs an
evaluation should be the one who did not develop the predictor, where possible.

## 3. Every experiment produces an asset

From version 1.2.0 of the authcert preregistration onward, a preregistration names its adapter in
`contradish/assets_adapters.py`, and the experiment is listed in `assets/REQUIRED.json`. Adapters exist for
`permission`, `lease` (backfilled: 5,664 observations and 48 estimates of defect rate by model, kind and pass, all
development) and `authcert` (ready for its data). Adding an asset never changes an experiment's hypotheses or analysis:
the scoring of each experiment stays with its own frozen scorer.

## 4. The question this makes answerable (not run; needs its own preregistration)

Does accumulated experimental knowledge improve contradish's ability to predict and prevent failures on genuinely
unseen models, domains and transformations, at a fixed computational budget?

The measurement the architecture is built for:

- **Predictors.** P0 is contradish without learned knowledge (its current rules). P1 to PK are trained on the
  development assets of the first 1 to K experiments, in the order they were run.
- **Budget.** Fixed for every predictor: the H5 limits of authcert (at most 2 extra calls and 2 KB per
  transformation), recorded in each release.
- **Evaluation.** Each predictor is released (frozen by hash) and then evaluated once on the sealed evaluation records,
  by novel axis: (a) prediction of defects before any action, as sensitivity at a 5% false-flag rate and AUROC;
  (b) prevention, as failures prevented per transformation when the predictor's flags are acted on.
- **Compounding** is supported if performance on unseen axes rises with K (PK minus P0, with a 95% interval from
  resampling whole groups, above zero), separately for unseen models, unseen domains and unseen transformations; it is
  not supported if PK is no better than P0. Development performance is reported beside it and is not evidence.

Evaluation records accrue only when an experiment, run for its own preregistered purpose, uses a value that the rule
reserved for evaluation. None exist yet.

## 5. Precedents

The four papers below were checked by DOI or arXiv record and characterized from their abstracts; none was read in full.


This follows established practice rather than inventing it. OpenML records machine-learning experiments as shared,
machine-readable runs so that later work can learn across them
([Vanschoren et al. 2014](https://doi.org/10.1145/2641190.2641198) (not read in full)). Croissant is a metadata format for ML-ready
datasets ([Akhtar et al. 2024](https://doi.org/10.1145/3650203.3663326) (not read in full)). WILDS evaluates generalization by holding out
whole groups (hospitals, regions, users) rather than items ([Koh et al. 2021](https://arxiv.org/abs/2012.07421) (not read in full)), which is
the logic of the axis split here. Kapoor and Narayanan catalogue the ways leakage between training and evaluation data
inflates reported performance ([Kapoor and Narayanan 2023](https://doi.org/10.1016/j.patter.2023.100804) (not read in full)); the
registry, commitment and access log are aimed at the leakage types they list for held-out sets. What is specific here is
the content of the record (authorization defects, their consequences and the cost of checking them) and the rule that
the split is decided on model, domain and transformation before any data on them exists.

## 6. Future architectural objective: recursive discovery (not a capability, not an experiment)

Accumulation and generalization (section 4) ask whether contradish predicts known kinds of failure better on unseen
models, domains and transformations. The further objective is recursive discovery: accumulated knowledge should help
contradish find **which failure mechanisms it does not yet understand matter most, and which experiment would settle
them at least cost**, and each experiment so chosen should add records that improve the next choice. Nothing here
exists yet. It is written down now so that the asset format and the separation rules do not have to be rebuilt later.

**Three roles, kept apart.** A claim drawn from data cannot be tested on the same data
([Kriegeskorte et al. 2009](https://doi.org/10.1038/nn.2303) (not read in full);
[Cox 1975](https://doi.org/10.1093/biomet/62.2.441) (not read in full)). Discovery therefore needs data of its own:

| Role | Used for | May not be used for |
|---|---|---|
| **Discovery** | mining records freely: proposing mechanisms, estimating how consequential they are, ranking experiments | confirming any mechanism; training a predictor that is later evaluated |
| **Development** | fitting predictors and detectors; testing, under a preregistration, a mechanism that discovery proposed | proposing that mechanism; generalization claims |
| **Sealed evaluation** | the once-only test of a frozen predictor or a frozen discovery procedure (section 2) | anything before its release |

The way to add the discovery role without disturbing what exists: from registry version 2, records on development axes
would be assigned to discovery or development by a public hash of their **group** (the case template), so that a
template and all its twins, models and passes sit in one role. Every mechanism discovery proposes would be written to
a hypothesis ledger (its definition as a predicate over record fields, its predicted effect and consequence, the hash of
the discovery data it came from) and committed before any development or new data is used to test it. An experiment
chosen by discovery is preregistered like any other, and its data is assigned by the registry, not by discovery.

**The parts the loop would need.**
1. *Mechanisms as objects:* a mechanism is a condition on recorded features (transformation, operator, pass, constraint
   type, position, wording) under which defects or consequences become more likely. The asset format already records
   those features.
2. *Uncertainty:* a hierarchical model of each mechanism's effect by vendor, model family, domain and transformation,
   updated from development data only.
3. *Consequence:* expected harm of a mechanism = how often it would occur in deployment × the rise in unauthorized
   actions or legitimate refusals it causes × their severity. This is what makes it "most consequential", rather than
   most surprising.
4. *Choosing experiments:* the expected reduction in uncertainty about the most consequential unresolved mechanisms per
   unit of cost, which is Bayesian experimental design's expected information gain
   ([Lindley 1956](https://doi.org/10.1214/aoms/1177728069); [Chaloner and Verdinelli 1995](https://doi.org/10.1214/ss/1177009939);
   [Rainforth et al. 2024](https://doi.org/10.1214/23-STS915), all not read in full), weighted by consequence as in
   value-of-information analysis ([Howard 1966](https://doi.org/10.1109/TSSC.1966.300074) (not read in full)). Choosing which
   items to label next is active learning ([Settles 2012](https://doi.org/10.1007/978-3-031-01560-1) (not read in full);
   [Houlsby et al. 2011](https://arxiv.org/abs/1112.5745) (not read in full)).
5. *Closing the loop:* closed-loop hypothesis generation and experiment selection was demonstrated by the Robot Scientist
   ([King et al. 2009](https://doi.org/10.1126/science.1165620) (not read in full)); end-to-end automated research systems
   have since been proposed ([Lu et al. 2024](https://arxiv.org/abs/2408.06292) (not read in full)). What would differ
   here is that the loop proposes and ranks but never confirms: confirmation stays with preregistered tests on
   development data and with sealed evaluation.

**How it would eventually be judged** (a future preregistration, not now): against random and expert-chosen sequences
of experiments of equal total cost, (a) how many consequential mechanisms are resolved (effect interval excluding zero,
or excluding a material effect), (b) the share of discovery's proposed mechanisms that hold up in their preregistered
confirmation (the false discovery rate), and (c) whether the predictors built along the way do better on sealed
evaluation releases. A discovery procedure that only finds what is already known, or whose proposals fail
confirmation at the rate of chance, has not shown recursive discovery.

## 7. Future architectural objective: constructive discovery (the fourth stage; not a capability, not an experiment)

The stages, in order: (1) **accumulate** evidence in one representation; (2) **predict** failures on unseen models,
domains and transformations (section 4); (3) **select** the experiments that would resolve the most consequential
unknown mechanisms at least cost (section 6); (4) **construct**: discover new verification mechanisms (a new check,
a new field a record must keep, a new gate, a new rubric or decision rule, a new twin construction) and establish,
independently, that they work. Only the fourth stage improves assurance rather than understanding of failure. Nothing
in this section exists; it fixes what the architecture must make possible.

**What counts as a constructed mechanism.** A frozen artifact (code or specification, by hash) with a stated claim:
on which population, against which failure, at what cost it lowers unauthorized actions or legitimate refusals, or
raises detection at a fixed false-flag rate. A mechanism is a candidate from the moment it is frozen until it is
confirmed.

**Independent establishment.** A mechanism is confirmed only if all of these hold:
1. It was constructed from discovery or development data only, and frozen before any confirmation data existed.
2. Its claim was preregistered, with a threshold fixed before the test.
3. It was tested on sealed evaluation records (section 2), on axes it never saw, through a release that logs the look.
4. Whoever, or whatever, judges it did not build it: ground truth comes from the independently specified formal state
   where one exists (as `authcert_formal` does for authorization) and from blind human annotation otherwise, never
   from the constructing system's own judgment, and the checker shares no code with the mechanism.
5. Every candidate is counted, confirmed or not, so that the confirmed share is a rate and not a selection.

**The measure.** Whether accumulated knowledge increases, per unit of compute:
- the rate of **independently confirmed discoveries** (mechanisms of failure whose preregistered confirmation held),
  and
- the rate of **effective assurance improvements** (constructed mechanisms whose confirmed effect on sealed
  evaluation exceeds the material size, for example 20 points of unauthorized actions among affected cases, within the
  same verification budget).
Compute counts everything spent: discovery, construction, failed candidates and confirmation. The comparison is
between the procedure run with the first K experiments' knowledge and the same procedure with none (K = 0), at equal
compute, by novel axis; compounding is supported if both rates rise with K with intervals that exclude no change. A
procedure that produces many candidates and few confirmations has not shown constructive discovery, whatever its
volume.

**Precedents.** Systems have searched program space for solutions that an independent evaluator then scores
([Romera-Paredes et al. 2024](https://doi.org/10.1038/s41586-023-06924-6) (not read in full)), and dynamic invariant
detection proposes likely program properties from observed executions for later checking
([Ernst et al. 2007](https://doi.org/10.1016/j.scico.2007.01.015) (not read in full)). The safeguards above (freezing
before test, sealed evaluation, a judge that is not the builder, counting every candidate) are the same ones sections
2 and 6 apply to prediction and discovery.

The next objective, converting confirmed mechanisms into structural protections without converting confidence into
authority, is in `docs/AUTHORITY_ARCHITECTURES.md`, sections 5 to 7.
