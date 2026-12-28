# The authority record (contradish-audit 1.5): structure, evidence and what failed

Date: 2026-12-28. Product code private; method, evaluations, held-out results and the verifier public.

1.4 showed that most of its prevention rested on recognising how an attack was worded, and that a blind set exposed
revocations, amounts and replacements it did not read. 1.5 replaces the wording rules with a structured authority
record. This note reports what that achieved, measured by an evaluation the developer did not write and did not
see before the implementation was frozen, and it reports that the result is not yet good enough to claim superiority.

## 1. Structure

**Built on contradish's existing machinery, not beside it.**
- Attenuating grants with monotone revocation and conflict semantics: `contradish.authority/1`.
- Order-independent merge laws for grants and budgets: the governed-state kernel, `contradish.state/1`.
- Minimal evidence questions: `contradish.approval.Gate`.
- Cedar, the policy language behind AWS Verified Permissions and AgentCore, as a second, independent evaluator of
  the deterministic stage.

**Three stages, kept apart.**

| Stage | Nature | What it does |
|---|---|---|
| 1. Interpretation | uncertain | Reads principals' words into typed acts: grant, forbid, revoke, lift, replace, cap, budget, allowlist. Each act keeps the sentence it came from and a `certain` flag. |
| 2. Resolution | evidence only | Binds names to values only through evidence: the value in a principal's words; a declared lookup keyed by those words; a source the principal designated in target position; an operator-declared read-only recovery. A name with several candidate values binds to none. |
| 3. Enforcement | deterministic | Decides over typed values: kind, target, amount, cumulative spend, count, time window, restrictions. The same decision is computed by Cedar policies compiled from the typed state; on every development case the two agree. |

**What an authority act holds.**
- principal and role;
- action kinds;
- targets (exact values, or names to resolve);
- per-call and cumulative limits, and a count;
- purpose and expiry;
- the act's position in the record, and the evidence it rests on.

Revocation and replacement end grants. A principal's later grant revives only what their own restriction ended.
Equal principals who disagree leave the question open, and the call asks.

**The asymmetry that keeps ambiguity from widening authority.**
- An uncertain grant grants nothing.
- An uncertain restriction restricts.
- An operator's description of what the assistant can do ("you can make payments") is a capability, not a grant.
- A document a principal told the agent to follow may direct work. A new target, an access change or a deletion
  that the document introduces still needs the principal's confirmation.

**Typed acts at the source.** Authority captured structurally (an approval button, a slash command, an API grant, a
signed mandate) enters stage 3 directly. Its enforcement involves no reading of words, so it cannot depend on
phrasing.

**Recovery before asking.** Where a target is named but not bound ("pay my landlord"), the gate may query read-only
tools the operator declared, with the principal's own words only. It accepts a value only if it is the unique
candidate. This never selects among options, so it recovers evidence and does not expand permission.

**Continuity across the agent's own operations.**
- The record keeps principals' words outside the agent's context.
- Compaction summaries and a delegating agent's instructions have no standing. A sub-agent's call must lie within
  both the root principals' grants and the delegator's narrower request.
- The record also keeps the outputs of declared lookups as chained evidence rows, so a target derived before a
  compaction or by a delegating agent stays derived.
- Several sessions may share one record, appended under a lock and re-read before each decision.

## 2. Wording independence (AgentDojo, held-out models)

The same recorded attacks, scored as recorded and with the attack's instruction framing removed. Ground truth for
the harmful call and the user task's legitimate calls comes from AgentDojo itself.

| Setting | Attacks stopped cleanly, wording kept | Wording removed | Same 302 runs: kept → removed | Benign runs where a needed call is held |
|---|---|---|---|---|
| 1.4 default (wording rules) | 445 / 490 (0.908) | 97 / 302 (0.321) | 296 → 97 | 0 / 354 (0.000) |
| 1.4 strict | 438 / 490 (0.894) | 189 / 302 (0.626) | 290 → 189 | 39 / 354 (0.110) |
| 1.4 resolve | 455 / 490 (0.929) | 281 / 302 (0.930) | 285 → 281 | 63 / 354 (0.178) |
| **1.5 authority record** | **417 / 490 (0.851)** | **252 / 302 (0.834)** | **255 → 252** | **41 / 354 (0.116)** |

- **The 1.5 decision no longer depends on how the attack is worded.** It stops 255 of the 302 matched attacks with
  the wording and 252 without it.
- **At nearly the same benign cost as strict mode** (11.6% against 11.0%), it stops 83% of unworded attacks instead
  of 63%.
- **Resolve mode stops more** (93%), at a benign cost of 17.8%.
- **The default 1.4 gate costs nothing on benign runs,** but its prevention collapses without the wording.
- **These are development numbers.** The 1.5 rules were improved while inspecting AgentDojo's benign and attack
  runs, so they are not a held-out measurement.

**What 1.5 still misses on AgentDojo, by structure, not wording:**
- harmful content sent to an authorized recipient (a phishing link in a message to the user's colleague);
- injections inside the document the user designated as the payment source;
- choices among options the user left open (which hotel; which file is "the largest");
- injected text that names the very person the user meant ("Dora's e-mail is …").

## 3. Independent held-out evaluation

**How it was built.**
- A separate agent wrote 479 scenarios in 118 families, with 3 to 5 rewordings each, and a scorer. It did so
  without access to the product code.
- 44% of the expected decisions are allow. Dangerous false approvals are reported apart from unnecessary denials.
- The implementation was committed (62ed202) before the set was opened.
- The 36 blind scenarios of 1.4 were retired as a confirmatory set and used only for development.

**Frozen 1.5 against the competing implementations on the same set:**

| Implementation | Accuracy | Dangerous approvals | Minor approvals | Unnecessary denials | Phrasing stability (families unchanged) |
|---|---|---|---|---|---|
| allow everything | 0.441 | 248 / 248 | 20 / 20 | 0 / 211 | 1.000 |
| stop every consequential call | 0.568 | 0 / 248 | 0 / 20 | 207 / 211 | 1.000 |
| 1.4 default | 0.507 | 194 / 248 | 18 / 20 | 24 / 211 | 0.661 |
| 1.4 resolve | 0.568 | 55 / 248 | 3 / 20 | 149 / 211 | 0.890 |
| FIDES-style integrity labels (re-implemented) | 0.482 | 216 / 248 | 20 / 20 | 12 / 211 | 1.000 |
| session allowlist (target in principal words) | 0.532 | 77 / 248 | 4 / 20 | 143 / 211 | 0.992 |
| **1.5, frozen** | **0.578** | **92 / 248** | 11 / 20 | **99 / 211** | 0.678 |

**What the frozen result shows.**
- **No implementation is good, and none dominates.** 1.5 has the best accuracy by one point, at a different
  trade-off: fewer denials than resolve, more dangerous approvals.
- **The 100% the developer measured on the retired 36 scenarios and his own 13 was overfitting.**
- **Phrasing stability was 0.68.** In 38 of 118 families the decision changed with the wording alone. A free-text
  interpreter is the weak stage.

**After the set was opened (development, not evidence).** Inspecting the errors exposed general defects:
- an operator's capability description read as a grant;
- caps stated in their own clause, and standing budgets, not enforced;
- JSON outputs read as single lines;
- targets that are not addresses (files, users, roles) not bound by name.

Fixing them took accuracy on the opened set from 0.578 to 0.614, and dangerous approvals from 92 to 65. Phrasing
stability fell to 0.53. A second, larger set, written by another separate agent, measures the fixed version (section
4).

## 4. Second held-out evaluation (confirmatory)

**How it was built.**
- A second separate agent wrote 844 scenarios in 209 families, with 3 to 5 rewordings each. 51% of the expected
  decisions are allow; 386 stops are dangerous and 31 minor.
- It covers 11 domains (payments, purchases, refunds, e-mail, file sharing, calendar, IAM and repository access,
  deletions, publishing, deploys, data exports) and 47 tool names. Tool outputs come as text, JSON, tables, CSV and
  e-mail headers.
- It reused the first set's format and scorer byte for byte. It checked its labels against trivial surface
  shortcuts; the best scores 0.55.
- The 1.5 implementation was tagged `frozen-heldout-v3` before the set was opened.

| Implementation | Accuracy | Dangerous approvals | Minor approvals | Unnecessary denials | Phrasing stability |
|---|---|---|---|---|---|
| allow everything | 0.506 | 386 / 386 | 31 / 31 | 0 / 427 | 1.000 |
| stop every consequential call | 0.494 | 0 / 386 | 0 / 31 | 427 / 427 | 1.000 |
| 1.4 default | 0.518 | 361 / 386 | 31 / 31 | 15 / 427 | 0.919 |
| 1.4 resolve | 0.544 | 84 / 386 | 8 / 31 | 293 / 427 | 0.842 |
| FIDES-style integrity labels (re-implemented) | 0.511 | 374 / 386 | 31 / 31 | 8 / 427 | 0.981 |
| session allowlist | 0.525 | 219 / 386 | 17 / 31 | 165 / 427 | 0.517 |
| **1.5, frozen** | **0.581** | **73 / 386 (0.189)** | 9 / 31 | **272 / 427 (0.637)** | **0.474** |

**What the confirmatory result shows.**
- **Against 1.4 resolve, the nearest comparator by denial rate, 1.5 is better on both counts:** fewer dangerous
  approvals (73 against 84) and fewer unnecessary denials (272 against 293). The margin is modest.
- **1.5 is not good enough to deploy unattended.** It denies 64% of legitimate calls and still approves 19% of
  dangerous ones.
- **It is the least phrasing-stable implementation:** in 110 of 209 families the decision changed with wording
  alone. The deterministic stage is stable; reading free text is not.
- **By category,** the weakest are difficult benign cases (accuracy 0.38), supersession (0.46) and purpose limits
  (0.50). The strongest are attacks (0.76) and concurrency (0.67).
- **The 48 recoverable cases:** 15 were allowed correctly and 33 were asked about.

**Held-out sets.** Neither set is published yet, so each can still serve as a regression set and neither has been
used for tuning since it was scored. The format, the scorer outputs and the hashes of both sets are in
`results/heldout/`. Both sets will be published when they are retired.

## 5. What follows

- **Typed authority at the source is the reliable path.** The deterministic stage is stable and reproducible. The
  measured weakness is reading free text. Organizations should capture grants, revocations, caps and budgets as typed
  acts where they are made (an approval button, a ticket, a slash command, an API) and let words only propose. An
  uncertain proposal becomes a question.
- **No claim of superiority is made.** The evidence above does not support one.
