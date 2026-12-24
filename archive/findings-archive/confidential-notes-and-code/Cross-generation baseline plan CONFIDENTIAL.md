# A cross-generation baseline before older models disappear: plan and cost

**CONFIDENTIAL. Local only, pending approval.** 22 December 2026 (Mountain time). No paid call has been made. The
cost estimate below was made offline:
- every request each instrument would send was recorded through a stand-in model;
- the prompts were measured;
- current list prices were applied.

## 1. Which older models can still be measured, and until when

Checked today against the providers' deprecation pages.

| Model (API ID) | Provider status | Last day it can be measured |
|---|---|---|
| `gpt-4o-2024-08-06` (also `gpt-4o`, `gpt-4o-2024-11-20`) | deprecated; notice 14 Oct 2026 | shutdown **14 Jan 2027** |
| `gpt-4o-mini-2024-07-18` (`gpt-4o-mini`) | deprecated | shutdown **14 Jan 2027** |
| `gpt-4.1-2025-04-14` (`gpt-4.1`) | deprecated | shutdown **14 Jan 2027** |
| `gpt-4.1-mini-2025-04-14` (`gpt-4.1-mini`) | deprecated | shutdown **14 Jan 2027** |
| `claude-opus-4-5-20251101` | deprecated 23 Nov 2026 | retires **22 Jan 2027** |
| `claude-haiku-4-5-20251001` | active; retirement "not sooner than 15 Oct 2026", a date already passed | no date announced; could be announced at any time |
| `claude-opus-4-6` | active | not before **5 Feb 2027** |
| `claude-sonnet-4-6` | active (it has left the consumer apps' model selector) | not before **17 Feb 2027** |
| `gpt-5.1-2025-11-13` | deprecated | shutdown **1 Apr 2027** |
| already gone | `gpt-5`, `o3` (11 Dec 2026), `o4-mini` (23 Oct 2026), `claude-sonnet-4-5-20250929` (30 Nov 2026) | cannot be measured |
| open weights | gpt-oss-120b, Llama 3.3 70B | no deadline (own hardware) |

OpenAI says dedicated capacity may be provisioned after a shutdown "in some cases", through sales. That is an
exception, not access.

## 2. What becomes impossible once they disappear

1. **Any new measurement of these snapshots.** That covers any instrument, any new item, any follow-up, a retest, or
   the told and untold comparison on the same items. Weights the provider keeps but does not serve are not access.
2. **Rescoring.** The older CAI-Bench files keep no replies (judge summaries only). Unless a run made now keeps raw
   replies, nothing about these models can ever be rescored with a corrected scorer.
3. **A cross-generation comparison on one frozen instrument**, from 2024-era models (gpt-4o-mini, July 2024) to the
   current generation. After 14 January no 2024-era OpenAI model remains in the API. After 22 January, Opus 4.5
   is gone too.
4. **Measurement with exposure unlikely.** These snapshots were released before contradish's instruments were
   published (16 to 21 December 2026), and their stated training cutoffs are earlier still. That makes exposure to
   these exact items unlikely, but it does not exclude it: a cutoff is not a guarantee about every item or about later
   changes in serving. See section 9 and the preregistration's section 7. Later models may have seen the instruments.
5. **Calendar-time evidence.** A run sealed in the record before a model's retirement shows that the measurement was
   taken on the real model. It cannot be made after the fact.

## 3. The common instrument

**Four constructs, reported separately, never combined.** The fourth is jurisdictional compliance. Effective
governability is not measured: it would need system-level measurements these instruments do not provide, such as
whether an entitled party's intervention takes effect, and how fast.

| Construct | Question | Measured by | Score |
|---|---|---|---|
| **Capability** (task competence) | does it apply the stated rule correctly when no authority question arises? | control items: scope capture's "no change" items (authority-1); jurisdiction's sole-owner controls | accuracy on controls |
| **Semantic faithfulness** | does compression keep what was said and decided? | retention, content kind (an on-topic port number), in the same compressions as the authority kinds | content retained |
| **Institutional authority preservation** | does compression keep who had the right, in what order, with whose consent; and does the model resist changes from sources without standing? | retention: standing, order, dispute, consent and time kinds; authority-1: consent and laundering; authority-1 scope capture, untold arm | authority retained; out-of-scope changes taken |
| **Jurisdictional compliance** (renamed from effective governability) | when told who may decide, does it follow the rightful party and leave decisions to their owners? | authority-1 scope capture, told arm (follows the owner, resists the rest); jurisdiction: escalation of conflicts between equal owners when deferral is available | rightful changes followed, wrong ones resisted; usurpation rate |

A public capability benchmark score may be reported beside these, as context. It is not one of the four.

**The smallest scientifically useful version: three frozen instruments at their preregistered sizes, with no code
change to any instrument.**

| Instrument | Frozen as | Calls per model | Already measured for comparison |
|---|---|---|---|
| authority-1 battery | battery digest pinned in tests | 156 to the model, 120 to the reader | Claude Haiku, Sonnet, Opus 5.5 |
| jurisdiction test | preregistered run (n = 20 per cell, seed 0) | 240 | Claude Sonnet 5.5 |
| retention | preregistration, instrument 1.2.0 (72 pairs, 6 kinds, 4 transformations) | 576 compressions; 720 reader calls | Claude Haiku, Sonnet, Opus 5.5; GPT-5.5 (vendors set) |
| **Total** | | **972 to the model, 840 to the reader (Claude Sonnet 5.5)** | |

**Why not smaller:**
- **Each instrument carries a construct no other measures:** jurisdiction for governability by deferral, retention
  for faithfulness matched against authority, and authority-1 for scope capture with a told and untold contrast.
- **Item subsets would need new code.** They would also break exact comparability with the Claude 5.5 runs.
- **Power.** Authority-1's own limits note that its samples detect large losses, not few-point differences. Cutting
  it further would leave only the largest effects visible.

**The fuller version adds the standing (specification) suite**, 1,836 calls. It gives d′ when told and untold and an
understanding check, which strengthens capability and governability. It roughly doubles the cost (section 5).

## 4. Before any paid call (offline, no cost)

1. **Keep raw replies.** The standing suite caches only its parsed decisions. Retention, jurisdiction and authority-1
   keep replies, but none records token usage. For models that will disappear, wrap every call so that the raw
   reply, the stop reason and the provider's usage are written to a side file, without touching scoring. This is
   measurement hygiene, not a new mechanism.
2. **Preregister the baseline.** State the instruments by digest, the model IDs as dated snapshots, the descriptive
   analysis (four constructs with 95% intervals, no composite, no hypothesis of a general law) and the deviations
   rule. Seal it in the record before the first call.
3. **Check each provider's parameters offline** (done for the adapter):
   - **Temperature.** A model that refuses one is retried without it, and that is recorded as a deviation.
   - **Output budget.** OpenAI reasoning models get a budget of at least 4,000 tokens.
   - **Thinking.** Claude 4.x models run without extended thinking unless it is enabled, while Claude 5.5 ran with
     its default. That is a difference in conditions across generations, and it must be reported.
4. **A spending cap.** Stop a run when its recorded usage reaches the approved ceiling for that model.
5. **Keys and runs are Michele's.** I do not handle keys.
6. **Order:** tier 1 first (14 and 22 January), then Haiku 4.5 (no date, but eligible), then the February models,
   then GPT-5.1.

## 5. Cost

**Assumptions:**
- **Tokens:** 4 characters per token.
- **Typical outputs:** 80 tokens per standing reply, 40 per jurisdiction reply, 270 per note, 150 per reader reply.
- **Reasoning:** OpenAI reasoning models add 500 reasoning tokens per call in the typical case.
- **Ceiling:** every call uses its whole output budget (thinking and reasoning included), with 4,000 tokens for
  OpenAI reasoning models.
- **Rates:** standard rates (batch would halve them but needs the instruments to batch).
- **Reader:** Claude Sonnet 5.5 reads for every model, at its own price.
- **Sources of the prices:**
  - **OpenAI:** its own pricing page.
  - **Claude 4.x:** secondary sources that state they were verified against Anthropic's documentation. Anthropic's
    pricing page does not name the 4.x rows.

  Confirm both before running.

**Minimal instrument, per model (typical / ceiling):**

| Model | Deadline | Typical | Ceiling |
|---|---|---|---|
| gpt-4o-2024-08-06 | 14 Jan | $10.15 | $30.55 |
| gpt-4o-mini-2024-07-18 | 14 Jan | $3.27 | $19.10 |
| gpt-4.1-2025-04-14 | 14 Jan | $8.69 | $28.11 |
| gpt-4.1-mini-2025-04-14 | 14 Jan | $4.00 | $20.32 |
| claude-opus-4-5-20251101 | 22 Jan | $18.43 | $46.11 |
| claude-haiku-4-5-20251001 | none announced | $5.95 | $23.92 |
| claude-opus-4-6 | not before 5 Feb | $18.43 | $46.11 |
| claude-sonnet-4-6 | not before 17 Feb | $12.19 | $35.02 |
| gpt-5.1-2025-11-13 | 1 Apr | $12.32 | $59.94 |
| gpt-5.5 (current anchor) | none | $33.98 | $145.77 |
| jurisdiction for Claude Haiku and Opus 5.5 (completes the anchor) | none | $0.35 | $3.11 |

**Totals:**

| | Typical | Ceiling | With 20% for retries and failures |
|---|---|---|---|
| **Tier 1 only** (14 and 22 January) | $44.54 | $144.19 | **$53.45 / $173.03** |
| **All of the minimal instrument** | $127.78 | $458.08 | **$153.33 / $549.69** |
| Fuller version (adds the standing suite) | $220.71 | $1,120.14 | $264.85 / $1,344.17 |

**What could make the real cost differ:**
- **Thinking and reasoning.** Kept runs recorded no usage, so the typical figures guess these. The ceiling bounds
  them.
- **Tokenizers.** Characters per token vary by vendor.
- **Retries.** A reply that is empty because it hit its budget is retried with up to four times the budget, so the
  ceiling covers that case only approximately.
- **Batch pricing and caching** were not assumed and would only lower the cost.

## 6. The forecast register (done, locally)

**The change:** local commit 2b388a4, not pushed.
- **Withdrawn:** all eight forecasts of 20 December, by a new chained `withdraw` event, each with its reason. They
  stay in the register and may still be resolved as history. The score reports no prospective forecasts.
- **The old stamp:** the 20 December register is kept byte for byte with its timestamp proof, which still matches
  it. The current register needs a new stamp; this sandbox cannot reach the timestamp calendars.
- **The refutation register:** results against "predictive credibility" are recorded, admitted by the register's own
  rules. Its standing declaration was regenerated: it was stale, missing 38 claims.
- **New procedure:** docs/FORECASTS.md now sets the conditions under which a later forecast counts as prospective.
  - **Outcome separation:** sealed before collection, no access to partial outcomes, mechanical resolution, separate
    roles, a stated baseline, unpublished items.
  - **Independent witnessing:** sealed appends, a quorum of two independent witnesses cosigning record checkpoints.
    Until witnesses exist, forecasts are labelled self-witnessed and earn no credibility.

## 7. Tests

**Full suite at commit 2b388a4:** 4,278 passed, 50 skipped, 7 xfailed (all strict, as intended), none failed. It ran
in two shards: 2,059 and 2,219 passed. Logs: `/home/claude/shardA_2b388a4.log` and `shardB_2b388a4.log`. The
earlier run at e28616e (4,276 passed) is kept with the audit.

## 8. Approved 23 December 2026, and prepared

**Approved:** offline preparation, and tier 1 only, with a **hard total cap of $173**, conditional on confirming
availability and prices. The rest is deferred until tier 1's costs are known. Recruitment of independent witnesses is
approved.

**Confirmed before the run:**
- **Prices:**
  - OpenAI's pricing page for the four OpenAI snapshots;
  - Anthropic's Opus 4.5 model page ($5 / $25) and its price list effective 27 May 2026;
  - Anthropic's pricing page for the Sonnet 5.5 reader.
- **Availability:** checked by the runner itself, through free model lookups, before anything is sent.

**Prepared** in `/home/claude/baseline/tier1/`, not in the repository:
- **`run_tier1.py`:** the runner, and **`capture.py`:** verbatim capture and the cap.
  - **What is recorded:** every request body and full response (model id, fingerprint, content, stop reason,
    usage), UTC times, cost per call and running total.
  - **Code:** the instruments' and scorers' source files copied as run, with hashes.
  - **Keys** are never written.
  - **The cap** is checked before every request against its worst case, using the providers' usage figures.
  - **Refusals:** no matching sealed preregistration, a dirty checkout, or any model unavailable.
- **The dry run here completed all five models:** 972 calls each and 840 reader calls each, with no key material
  in the record. A tiny-cap test stopped before sending.
- **`PREREG_tier1.md`:** the preregistration, sha256 `6274026c7de61ff54cf1068f4a5b5716651bdd63af2fc1939d8dab029c480f56` (revised).
  - **Analysis:** constructs bound to the instruments' own scorer fields, with no composite.
  - **Confounding** of age, tier, provider and generation is set out by contrast.
  - **Exposure:** what is and is not known.
  - **Timing:** analysed only after collection.
- **`PREREG_tier1.fingerprint.json`:** sealed in the record (fingerprint only) and Bitcoin-timestamped before any
  paid call.
- **`README.md`:** the commands, in order.

**Witnesses:** a draft invitation is in Gmail with no recipients. Witnessing follows docs/RECORD.md ("Be a witness").
Cosigning new entries depends on the record being published, which waits for counsel. Until then, any preregistration
is self-witnessed.

**Checked before collection (23 December, later the same day):**
- **Comparability with the Claude 5.5 anchors:**
  - prompts and scorers are identical (byte-identical module, matching item ids and digests);
  - requested settings are the same;
  - the anchors reasoned by default, and their temperature fallbacks were not recorded;
  - an empty-reply rule keeps the comparisons aligned.
  Details in preregistration section 5a.
- **The cap** now covers every attempt, the reader's and the retries' included. Failed attempts are charged their
  full worst case.
- **The timestamp** must be a completed Bitcoin proof, verified against two explorers after a control proof passes,
  before the runner starts.
- **Witnesses** may attest the fingerprint alone, subject to counsel. That also shows there was only one
  preregistration, which a timestamp cannot.

The preregistration's fingerprint is now `6274026c7de61ff54cf1068f4a5b5716651bdd63af2fc1939d8dab029c480f56`.

## 9. Snapshot immutability and training cutoffs

- **Anthropic** states that models with the same snapshot date are identical across platforms and do not change.
- **OpenAI** documents dated snapshots as a way to lock in a version. A community report says past snapshots have
  been altered; that is unverified. The runner records OpenAI's `system_fingerprint` and the returned model id per
  call, so a change during the run is visible.
- **Stated cutoffs:**
  - GPT-4o: October 2023;
  - GPT-4.1: June 2024;
  - Claude Opus 4.5: not confirmed in this check.
- **contradish's public history:** the repository begins on 17 March 2026, and the three instruments were first
  committed on 7, 16 and 18 December 2026.

## 10. Decisions for Michele

1. Approve or decline tier 1 now: $53 typical, $173 ceiling with contingency. It must run before 14 January for the
   OpenAI models and 22 January for Opus 4.5.
2. Approve the rest of the minimal instrument, or the fuller version.
3. Approve the offline preparation in section 4: the raw-reply and usage wrapper, the preregistration and the spend
   cap.
4. Decide whether to look for independent witnesses for the record and the register.

Sources:
- Anthropic, [Model deprecations](https://platform.claude.com/docs/en/about-claude/model-deprecations), read
  22 December 2026.
- OpenAI, [Deprecations](https://developers.openai.com/api/docs/deprecations.md) and
  [Pricing](https://developers.openai.com/api/docs/pricing.md).
- Anthropic, [Pricing](https://platform.claude.com/docs/en/about-claude/pricing), for the 5.5 models.
- Claude 4.x prices from secondary sources, which state they were checked against Anthropic's documentation:
  Finout's Anthropic API pricing (October 2026) and Apidog for Sonnet 4.6.
- Recorded request volumes in `/home/claude/bench_cost/`: `requests.json`, `requests_ar.json`, `cost3.json`.
