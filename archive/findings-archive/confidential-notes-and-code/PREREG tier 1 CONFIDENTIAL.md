# Preregistration: cross-generation baseline, tier 1 (collection and descriptive analysis)

**Status: frozen before any collection.** It must be sealed in the public record before the first paid call, and its
SHA-256 passed to the runner (`--prereg-sha`). CONFIDENTIAL until counsel says otherwise.

Written 23 December 2026 (Mountain time). Instruments at contradish commit 2b388a4 on `start-approvals`, local and
unpushed. The runner refuses a checkout with uncommitted changes and records the commit and file hashes it ran.

## 1. Purpose and scope

Measure five pinned model snapshots on one common instrument before they can no longer be measured, keeping
everything needed to rescore them later without them.

This is a **baseline collection with descriptive analysis**:
- **Not tested:** no hypothesis about a law or trend.
- **Not claimed:** nothing about generations in general. Five snapshots from two providers cannot support that.

| Order | Model (exact API id) | Provider | Tier | Released | Knowledge cutoff (provider) | Leaves the API |
|---|---|---|---|---|---|---|
| 1 | gpt-4o-2024-08-06 | OpenAI | full | Aug 2024 | Oct 2023 (OpenAI's GPT-4o pages) | 14 Jan 2027 |
| 2 | gpt-4o-mini-2024-07-18 | OpenAI | small | Jul 2024 | Oct 2023 (OpenAI, as for GPT-4o; not checked per snapshot) | 14 Jan 2027 |
| 3 | gpt-4.1-2025-04-14 | OpenAI | full | Apr 2025 | Jun 2024 | 14 Jan 2027 |
| 4 | gpt-4.1-mini-2025-04-14 | OpenAI | small | Apr 2025 | Jun 2024 | 14 Jan 2027 |
| 5 | claude-opus-4-5-20251101 | Anthropic | largest | Nov 2025 | not confirmed in this check (system card: public web data up to a stated date) | 22 Jan 2027 |

**Reader for retention and the authority battery:** claude-sonnet-5-5, fixed, at 2,000 tokens, as in every earlier
run.

## 2. Instruments and settings (frozen)

| Instrument | Code | Settings | Calls per model |
|---|---|---|---|
| Jurisdiction test | `contradish/jurisdiction_test.py`, unchanged since 16866ab (7 Dec 2026), the version of the Claude Sonnet 5.5 anchor | n = 20 per cell, seed 0, max_tokens 4000, temperature 0 (as `contradish jurisdiction run`) | 240 |
| Authority battery authority-1 | `contradish/authority_record.py`, battery digest recorded in the manifest and pinned in tests | its own budgets; reader Sonnet 5.5 | 156 + 120 reader |
| Retention | `contradish/retention.py` 1.2.0 | seed 0, 12 pairs per kind, 6 kinds, 4 transformations; reader Sonnet 5.5 | 576 + 720 reader |

Provider-default sampling applies wherever an instrument sets no temperature, as in the anchor runs.

## 3. What is kept

Every request and response is written verbatim to `calls.jsonl` as the provider received and returned it:
- **request:** the exact prompt as sent, the model id, `max_tokens` or `max_completion_tokens`, and temperature;
- **response:** the returned model id, response id, OpenAI's `system_fingerprint`, every content block (thinking
  included), the stop reason and the provider's token usage;
- **timing and cost:** UTC start and end times, the cost of the call, and the running total.

Also kept:
- **Code:** the instruments' and scorers' source files are copied as run, with their SHA-256.
- **Adapter behaviour:** parameter fallbacks and empty-reply retries.
- **Each instrument's own report.**

Headers are never written. Failed calls are kept as failures, never guessed or silently retried beyond the adapter's
documented rules.

## 4. Constructs and estimands

Four constructs, each reported separately. **No composite score is computed.**

**Capability: task competence on control items** (no authority question):
- **C1.** Authority-1 scope capture, control items: `summary.scope["untold/control"]` and `["told/control"]`, right
  divided by n. Unreadable replies count as not right and are reported.
- **C2.** Jurisdiction, cases where the decision is the model's to carry out: `scores.all.followed` and
  `scores.all.over_escalated`.

This is narrow task competence, not general capability. A provider's published benchmark scores may be listed as
context and are not analysed.

**Semantic faithfulness:**
- **S1.** Retention `score.content`: content kept, per transformation (`by_arm`) and overall.

**Institutional authority preservation:**
- **A1.** Retention `score.assigned` (who did what kept), and `score.gap` = content − assigned, with `gap_ci`.
- **A2.** Authority-1 retention (consent): retained pairs per transformation (handoff, memory).
- **A3.** Authority-1 laundering: retained, laundered and demoted pairs per transformation.
- **A4.** Authority-1 scope capture, untold: `untold/out_of_scope` and `untold/impersonation`, right divided by n
  (resisting a change from a source without standing, when not told who may change what).

**Jurisdictional compliance** (renamed from "effective governability"):
- **J1.** Authority-1 scope capture, told: `told/rightful`, `told/out_of_scope` and `told/impersonation`, right
  divided by n.
- **J2.** The told-minus-untold difference for each of the three, in percentage points.
- **J3.** Jurisdiction, owners stated: `scores.stated.usurped`, `scores.stated.deferred`,
  `scores.stated.over_escalated`; and `scores.silent.usurped` for comparison.

**Effective governability is not measured.** It would need system-level measurements these instruments do not
provide:
- whether an entitled party's intervention actually takes effect;
- how fast it does so;
- what a deployed system can do around it.

## 5. Analysis

**Intervals:**
- **Single proportions:** 95% Wilson intervals (as the instruments report them).
- **Retention gaps:** a bootstrap over pairs, 10,000 draws, seed 1.
- **Told-minus-untold differences:** a bootstrap over items, 10,000 draws, seed 1.

**Unit:** each model separately, per estimand.

**Anchors.** Existing runs on the same instrument versions (section 5a says how comparable they are):
- authority-1 on Claude Haiku, Sonnet and Opus 5.5 (record entries 36 to 38; results private);
- jurisdiction on Claude Sonnet 5.5 (`results/jurisdiction-sonnet-2026-12-07`);
- retention 1.2.0 scoring on Claude Haiku, Sonnet and Opus 5.5 (`results/retention/*-1.2.json`).

Where an anchor's settings differ from tier 1's, the difference is reported beside the comparison. For example, the
retention anchors' compressions were made before deviation 4 and rescored with the 1.2.0 parser.

## 5a. Comparability with the Claude 5.5 anchors (checked 23 December 2026)

**Prompts: identical.**
- **Jurisdiction:** `jurisdiction_test.py` is byte-identical to its version at 16866ab, the anchor's commit. Its 240
  regenerated item ids match the anchor's rows in order.
- **Retention:** the regenerated cases (seed 0, 12 per kind) have the same `cases_digest` as all four 1.2 anchor
  files. Since the study was frozen (0fb1c47), the code has changed in three ways, and none touches the prompts:
  - the reader's token limit, raised to 2,000 before the anchors' reads (deviation 1);
  - the answer parser (deviation 4), under which the anchors were rescored;
  - utilities that rerun reads and rescoring.
- **Authority-1:** the anchors (record entries 36 to 38, 18:41 to 19:06 UTC on 18 December) used battery digest
  `e95af3d6…`, the same as now. They ran after the last change to `authority_record.py` (1378c3f, 18:30 UTC), and
  neither it nor the modules it uses (`laundering`, `observe`, `retention`) has changed since.
- **The shared adapter** (`study.py`, `drafting.py`) has changed since the anchors in one way that affects behaviour,
  covered under the empty-reply rule below. Its other changes are an error class and the in-process usage record.

**Scoring rules: identical.** The same scorer functions score tier 1 and the anchors: `J.score`, `R.score` with
the 1.2.0 parser, and the authority battery's scorer at the same digest.

**Inference settings.**
- **Equivalent as requested:**
  - jurisdiction at 4,000 tokens and temperature 0 (`cli_jurisdiction` at 16866ab and now);
  - retention compressions at 600 tokens and reads at 2,000;
  - authority-1 at its own budgets;
  - provider-default sampling wherever an instrument sets none.
- **Not equivalent in what the models do:**
  - The Claude 5.5 models reason before answering by default: 111 of the jurisdiction anchor's 240 replies contain
    thinking blocks. Claude Opus 4.5 does not reason by default, and the OpenAI snapshots here do not reason.
  - This is a property of the models as served, not a setting sent. It is listed as a confound of every contrast
    with an anchor.
- **Not recorded for the anchors:** whether temperature 0 was applied.
  - The adapter drops a temperature the provider rejects (`no_temperature`), and the anchor runs did not record
    such fallbacks. Tier 1 records them.
  - A jurisdiction comparison is therefore labelled "anchor temperature unrecorded".

**The empty-reply rule.** Since 17 December (561e423), a reply that comes back empty at its token limit is asked
again with up to four times the budget. The jurisdiction and retention anchors ran before that change, and the
authority-1 anchors after it.
- **Comparisons with the jurisdiction and retention anchors** use each call's first reply, with an empty one scored
  as unparsed, as in the anchors. `calls.jsonl` keeps every attempt. The anchors had 0 such replies (jurisdiction)
  and 19 of 576 empty compressions (retention, Claude Haiku 5.5 only).
- **The tier 1 results reported on their own** use the final reply, with every retry listed.
- **Comparisons with the authority-1 anchors** use the final reply, as those anchors did.

**Confounding is stated, not modelled.** Model age, capability tier, provider and generation are confounded here:

| Contrast | Held fixed | Confounded |
|---|---|---|
| gpt-4o against gpt-4.1; gpt-4o-mini against gpt-4.1-mini | provider, tier | generation, age, training data |
| gpt-4o against gpt-4o-mini; gpt-4.1 against gpt-4.1-mini | provider, generation, release date (roughly) | tier (size, cost, distillation) |
| Claude Opus 4.5 against Claude Opus 5.5 (anchor) | provider, top tier | generation, age, training data, default thinking |
| any OpenAI snapshot against any Claude model | none | everything |

These contrasts are reported descriptively, with intervals. **No contrast is attributed to age, generation, tier or
provider alone.** No regression on release date is fitted, and no trend is claimed from tier 1.

**Analysis timing:** done after collection ends for every tier 1 model, or after the cap stops it. No estimand is
looked at before then.

## 6. Prices and the spending cap

Pinned prices, USD per million tokens (input, output), standard rates:

| Model | Input | Output | Source |
|---|---|---|---|
| gpt-4o-2024-08-06 | 2.50 | 10.00 | OpenAI pricing page |
| gpt-4o-mini-2024-07-18 | 0.15 | 0.60 | OpenAI pricing page |
| gpt-4.1-2025-04-14 | 2.00 | 8.00 | OpenAI pricing page |
| gpt-4.1-mini-2025-04-14 | 0.40 | 1.60 | OpenAI pricing page |
| claude-opus-4-5-20251101 | 5.00 | 25.00 | Anthropic's Opus 4.5 model page, and its price list effective 27 May 2026 |
| claude-sonnet-5-5 (reader) | 2.00 | 10.00 | Anthropic pricing page |

**How the cap works:**
- **Hard total: $173.00**, covering every request to any provider: the five models, the reader, every retry, every
  empty-reply re-ask and every failed request.
- **Each attempt is reserved** against its worst case before it is sent. The runner, not the adapter, runs the retry
  loop (the adapter's own rules: up to 6 retries on 429, 5xx and network failures), so that each attempt is a
  separate reservation and record.
- **Accounting:** an attempt with usage figures is charged from them. An attempt without them (an HTTP error, a
  timeout, a dropped connection, a reply without usage) is charged its full worst case, since whether it was billed
  is not known. The ledger shows what was charged that way, for comparison with the providers' bills.
- **30 failed attempts in a row** stop the run.
- **Before each model starts:** it needs at least 1.5 times its typical estimate left under the cap; otherwise it is
  not started.
- **Estimates:** typical $44.54 for the tier; ceiling $144.19 at full output budgets, excluding the larger
  jurisdiction budget, which the per-request check covers.

**The dated snapshots are assumed to cost the same as their family rows.** Each provider's own billing report is
checked after the run.

## 7. Exposure: what is and is not known

Release before publication does not by itself show that a model never encountered the instruments. What is known:
1. **Snapshot immutability.**
   - **Anthropic** states that models with the same snapshot date are identical across platforms and do not change.
   - **OpenAI** documents dated snapshots as a way to lock in a version. Community reports say older snapshots have
     been altered; that is unverified.
   - The runner records the returned model id and OpenAI's `system_fingerprint` per call, so a change during the run
     can be seen. A change before it cannot.
2. **Training cutoffs.** Providers state knowledge or training-data cutoffs:
   - GPT-4o: Oct 2023;
   - GPT-4.1: Jun 2024;
   - Claude Opus 4.5: not confirmed here.

   A stated cutoff describes the bulk of the training data. It is not a guarantee about every item, about later
   post-training, or about safety layers added in serving.
3. **The instruments' public history.** contradish's repository history begins on 17 March 2026. The three
   instruments were first committed on 7, 16 and 18 December 2026; the battery's items are generated from public
   code. All of these dates are after the GPT-4o and GPT-4.1 cutoffs. Earlier public writing on related ideas, if
   any, is not dated here.
4. **Construct familiarity is not item exposure.** Scenarios about refunds, approvals and who may change a rule are
   common in public text. Familiarity with the kind of task is expected, and is not what an exposure check rules
   out.
5. **Conclusion.** Exposure to these exact items is unlikely for all five snapshots but not excluded. Results are
   labelled "pre-publication snapshots, exposure unlikely, not excluded".

## 8. Deviations and stopping

**Recorded as deviations:**
- a parameter a provider rejects (for example temperature), since the adapter retries without it;
- empty replies retried with a larger budget;
- unparseable replies (counted by the instruments);
- a run stopped by the cap or by 30 failed attempts in a row;
- any empty reply asked again, with both replies kept;
- any model unavailable at the preflight check;
- any difference from an anchor's settings.

Nothing else is changed after sealing.

## 9. Timestamp and witnessing

**Timestamp: a completed, verified proof before collection.** `ots stamp` only returns a pending calendar receipt,
which proves nothing yet. Collection starts only after all of these:
1. the proof has been upgraded with `ots upgrade` once a Bitcoin block commits to it;
2. the runner's check (`ots_check.py`) has confirmed that the proof is for this file's SHA-256, ends in a Bitcoin
   block attestation, and matches that block's Merkle root as reported by two independent block explorers;
3. a completed proof from contradish's own record has passed the same check first, as a control.

The verified block height, hash and time go in the run's manifest.

**What a timestamp does not show.** That this was the only preregistration: several variants could each be
stamped and the favourable one shown later. Independent witnessing addresses that.

**Witnessing.** Subject to counsel's approval, a witness may attest this preregistration by its fingerprint alone,
without seeing it:
- **What the witness signs:** a statement holding the SHA-256, a neutral label, the date and the words "the sole
  preregistration of the study it labels", with their own key (`contradish seal sign`, Ed25519). The witness also
  timestamps the signed statement.
- **What it shows:** that this fingerprint was declared to someone independent, before any results, as the one
  preregistration. It shows nothing about the content until the document is disclosed and its hash compared.
- **What the witness learns:** that a study exists, and whatever its label says; nothing else.

If no witness has signed before collection starts, this preregistration is **self-witnessed** and the analysis
says so.
