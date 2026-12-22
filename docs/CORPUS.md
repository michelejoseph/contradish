# The development corpus

`contradish/corpus.py` builds one record per observed model output from the recorded results, offline. No model call
is made, and no frozen experiment is changed: nonsub is read from its branch through git; authcert is excluded.

```
python3 -m contradish.corpus build      # corpus/build/records.jsonl.gz (rebuilt, not committed), and the files below
corpus/MANIFEST.json                    # counts and a hash of the built records
corpus/INVENTORY.json                   # every result set, adapted or not, and why not
corpus/AUDIT.json                       # missing information, independence, contamination, selection, data rights
```

Purpose: step 1 of the capability assessment (project note "capability-moat-2026-12-22"). It turns past experiments into material from which failure
mechanisms could be learned and tested for transfer. It is development data only.

## What a record keeps

| Field | Holds |
|---|---|
| study, instrument | module, schema, version, seed, the digest recorded by the run, and whether regenerating the inputs reproduces it |
| source | file, its SHA-256, the commit that added it and when (also when it became public) |
| kind | real (a model's output), deterministic (contradish's own compressor), scripted, derived |
| models | the subject exactly as recorded, its role, the reader or judge |
| condition | transformation, control arm, intervention (repair, ledger, relevance, context) |
| unit | family (the generated item, shared across runs and models), case, twin, sample, run |
| input | SHA-256 of the exact regenerated input (the text itself with `--with-inputs`) |
| output | the subject's exact output where it was kept; the reader's reply |
| truth, outcome | ground truth and its source (construction, rule, judge), and the class of what happened |
| mechanism | constraint kind, family, transformation, twin role, position, surface difference, domain |
| cost | tokens where recorded |
| rights | who wrote the input, whose model produced the output, and the terms that govern it |

Nothing is filtered for being negative: correct outcomes, null results, superseded instrument versions, partial runs
and control arms are kept and labelled.

## What is in it (build of 2026-12-22)

**Adapted study families:** retention, fragility, vendors (GPT-5.5), laundering, permission, lease, salience, nonsub
and CAI-Bench. Every adapted run's inputs regenerate to its recorded digest, except nonsub (whose inputs live in its
frozen module) and CAI-Bench (which has no generator).

| Level | Count | Meaning |
|---|---|---|
| records | 28,996 | every observation, samples included |
| observations | 22,372 | distinct run, case, twin and condition |
| items | 16,176 | the same item re-run in another file or version collapses |
| families | 784 | generated items |
| clusters | 2,220 | family × subject model: the unit for any claim about a model |
| mechanism cells | 196 | (study, constraint kind, transformation) with ground truth |

The corpus spans 45 constraint kinds, 22 transformations, 10 subject models and 5 providers.

**Per subject** (scored observations, generated items, design effect from failure correlation within items, effective
sample size):

| Subject | Observations | Items | Design effect | Effective n |
|---|---|---|---|---|
| Claude Haiku 5.5 | 6,024 | 324 | 4.26 | 1,416 |
| Claude Sonnet 5.5 | 4,932 | 324 | 3.04 | 1,620 |
| Claude Opus 5.5 | 4,248 | 324 | 2.82 | 1,505 |
| GPT-5.5 (2026-04-23) | 576 | 72 | 2.39 | 241 |
| Mistral Small (CAI-Bench) | 588 | 336 | 1.49 | 395 |
| Llama 3.3 70B (CAI-Bench) | 372 | 348 | 1.07 | 348 |
| Claude Sonnet 4.6, GPT-4o-mini, gpt-oss-120b (CAI-Bench) | 48, 48, 36 | one each | 1.0 | 48, 48, 36 |
| contradish deterministic compressor | 288 | 72 | 2.54 | 114 |

The nonsub records are not in this table, because their correctness is defined per scenario. They are counted in the
families as 48 scenario families, the preregistered independent unit.

## Audit

**Missing information.**
- Token counts are missing for every study except nonsub: 20,932 records.
- Permission, lease and CAI-Bench kept only the reader's or judge's verdict, not the subject's own output: 8,244
  records.
- Exact inputs can't be regenerated here for nonsub (they are in its frozen module) or CAI-Bench (no generator): 9,156
  records.

**Independence.**
- Replies are not evidence units. Samples, twins, conditions and re-runs of the same item are correlated.
- Within-item correlation of failure gives design effects of 2.4 to 4.3 for the Claude 5.5 models.
- For learning mechanisms, the binding limit is the 196 mechanism cells and 45 constraint kinds, not the 29,000
  records. A claim about transfer is supported by the number of distinct kinds and transformations it was tested
  across.

**Contamination.**
- Every result and every generator is in a public repository. The files were added between 2026-12-16 and 2026-12-21.
- Any model trained after those dates may have seen the items, the outputs and the right answers.
- Held-out seeds of a public generator are unseen *instances*, not unseen *mechanisms*. Transfer must be tested on
  unseen kinds, transformations or vendors, under new generators sealed before use.

**Selection.**
- One author chose every study, kind and transformation.
- 92% of records are Anthropic models; one OpenAI frontier model appears, in one study.
- The readers are mostly Claude models, so reader error is shared across subjects.
- The inputs are templated English sessions with no real users.
- Instrument versions were revised after early runs (1.0, 1.1, 1.2). These are not independent replications and must
  not be pooled.
- One run is partial: `retention/sonnet.json`, 16 rows.

**Data rights.**
- **Inputs:** all were generated by contradish code; rights are held.
- **Outputs:**
  - Anthropic's Commercial Terms (D.4) bar using the Services to build a competing product or service, including to
    train competing AI models. Its guidance lists using Outputs as training targets among uses needing written
    permission, and allows training non-competing models.
  - OpenAI's terms restrict developing competing models. Earlier Business Terms allowed classifiers that are not
    distributed or made commercially available.
- **Implication:** training a commercial predictor or generator on these outputs, or on labels derived from them,
  needs legal review and possibly the providers' written permission. This is not legal advice.

**Not yet adapted: 24 real-model result sets**, almost all Claude 5.5 (trajectory also has GPT-5.5). Each needs its
own module's scorer for ground truth. In order of value:
1. trajectory (two providers);
2. standing-frontier and specification (scope capture);
3. hindsight, selective and metainformation (each about 5,000 units);
4. chains and degradation;
5. the rest.

## Designed for mechanisms, not examples

- **Grouped splits only.** A learner is evaluated leave-one-kind-out, leave-one-transformation-out and
  leave-one-provider-out, grouping by `unit.family`, never by random records. Twins, samples and conditions of one item
  stay on one side.
- **Features describe mechanisms.** Constraint kind, transformation, twin role, position, surface difference and
  intervention are recorded explicitly, not left implicit in the text. Text is available for learners that need it,
  but a learner that only matches text cannot transfer to an unseen kind.
- **Controls are kept.** Ceiling arms establish that an item was answerable. A failure without a passed ceiling is not
  a transformation failure.

## For the eventual capability evaluation (design only; no experiment)

This adds two arms to the head-to-head in the capability note.

**A catch-up competitor.**
- **Setup:** the same architecture and checker, starting with none of the accumulated corpus, and allowed to generate
  fresh training data against current models with a budget B.
- **Measure:** its performance on the sealed unseen axis as a function of B: calls, dollars, GPU hours, and calendar
  time including rate limits and human labelling.
- **Reproduction cost:** the smallest B at which the catch-up system matches the accumulated system within a preset
  non-inferiority margin.
- **Second variant:** the catch-up system also gets every published contradish document. This separates what the
  documents carry from what the data carries.
- **Reading:** if B is small (a few hundred dollars and days), the accumulated corpus is not a moat, whatever it beats.

**Historical data from retired models against fresh data.**
- **Setup:** two systems trained on equal amounts of evidence. Equal means equal independent clusters and mechanism
  cells, not equal replies.
  - One includes data from models no longer available.
  - The other replaces that data with fresh data from current models.
- **Measure:** both on a sealed new-model axis.
- **Advantage:** historical data has one only if the first system wins.
- **Feasibility today:** limited. The only older-model data here is CAI-Bench, which is a different failure class,
  judge-labelled and without the subjects' outputs. The test becomes possible once the current Claude 5.5 and GPT-5.5
  models are retired and their recorded behaviour can no longer be regenerated. Until then, it can be piloted only by
  treating one current model's data as "historical" and withholding fresh calls to it, which tests the method, not
  the advantage.
