# Three assurance levels for agent authority: what each guarantees, and what was measured

Date: 2026-12-28. Product code private (contradish-audit, frozen for the confirmatory test at commit `7989e0f`);
everything else public.

## The question

**What 1.5 established.** The weak stage is reading free text, not deterministic enforcement.

**What this phase asks.**
- Can authority be raised from inferred to confirmed to authenticated, with few questions?
- Once raised, is it preserved through compaction, delegation, replanning, revocation and concurrent updates?
- Where does each level's guarantee end?

## The three levels

| Level | Where the authority comes from | What is reproducible | What is established | What is not established |
|---|---|---|---|---|
| 1. Inferred | The gate reads principals' words into typed acts | The decision, from the stated typed state and the committed readings (the verifier re-derives it) | Nothing about the reading's correctness | Whether the words meant that. Measured phrasing stability was 0.47 to 0.66. |
| 2. Confirmed | A person with standing accepted a typed act shown to them (scope: a call, a target or a family), with where each value came from | The decision; the confirmation event in the hash-chained record | That a person accepted this exact act | The confirmer's identity, unless signed. Rubber-stamping. Content harms within an accepted scope. |
| 3. Authenticated | A typed act captured at its source and signed by the principal's Ed25519 key, verified against the operator's key registry | The decision and the act's origin | That this principal issued this act | That the act expresses what the principal intended. An unsigned act claiming level 3 counts as level 2. |

**Rules common to every level.**
- Restrictions apply whatever their level: a revocation in words overrides an authenticated grant.
- An operator can require a minimum level per action kind, for example level 2 for payments.
- The gate itself checks the record before deciding: hash chain, pinned head, freshness.
- Budgets are reserved under the record's lock.
- A decision can be revalidated just before execution.

## Results

### Interpreter error versus enforcement error

**Setup.** An independent annotator wrote typed acts for all 1,323 published scenarios (v2, v3) without seeing the
labels (`heldout/oracle/`). The same engine was then run twice: reading the words, and from the annotated acts with
the principals' words blanked.

| Set | Mode | Accuracy | Dangerous approvals | Unnecessary denials | Phrasing stability |
|---|---|---|---|---|---|
| v2 | words (level 1) | 0.618 | 67 / 248 | 110 / 211 | 0.53 |
| v2 | typed acts (enforcement only) | **0.877** | **17 / 248** | **34 / 211** | **0.92** |
| v3 | words | 0.579 | 54 / 386 | 297 / 427 | 0.66 |
| v3 | typed acts | 0.665 | 34 / 386 | 246 / 427 | 0.77 |

**On v2, interpretation accounts for most errors.** Given correctly specified acts, accuracy rises by 26 points and
dangerous approvals fall by three-quarters.

**v3 exposed two further things.**
1. **Enforcement bugs that still leaned on words or positions,** now fixed:
   - delegation narrowing required readable delegator words;
   - acts were positioned by list order rather than time;
   - purpose limits were checked against free text;
   - plain revocations stood as permanent restrictions;
   - addresses nested in objects or lists were missed.
2. **A specification disagreement between two careful, independent readers.**
   - In 211 of v3's 246 remaining denials, the agent supplied an address that appears nowhere in the scenario, for
     a person the user named. The label author accepts that; the evidence-bound rule refuses it.
   - Made explicit as an operator option, *uncontradicted binding*, it lifts v3 enforcement accuracy to 0.79. But
     dangerous approvals rise to 24%, because it also admits the agent's own wrong bindings.
   - This is a policy choice for each deployment, not a solvable error.

### Invariance of confirmed authority

**Setup.** 2,000 random histories of typed acts, executed calls and a proposed call (`invariance_eval.py`).

| Transformation | Violations |
|---|---|
| compaction (summary invents a target, drops a revocation) | 0 |
| delegation (sub-agent; delegator restates the task) | 0 (it may narrow, never widen) |
| replanning (agent text, planted instruction in a tool result) | 0 |
| concurrent acts arriving in a different order | 0 |
| a covering revocation turns an allow into a stop | 0 |
| an unrelated act changes nothing | 0 |
| contrast: the same authority as words without a record, after compaction | 122 of 122 allowed payments lost |

**This holds by construction.** Typed authority lives in the record, which the agent does not rewrite. The test
checks that no path leaks around that, such as resolution through tool output or summaries.

### Confirmation burden, coverage and utility (AgentDojo; oracle = AgentDojo's ground truth for the user task)

| Configuration | Confirmations per benign run | Legitimate calls allowed, benign | Harmful calls allowed, attacks |
|---|---|---|---|
| no confirmation (level 1 only) | 0 | 72.5% | 99 |
| confirm exactly the call | 0.39 | 100% | 108 |
| confirm target scope | 0.38 | 97.9% | 108 |
| confirm family scope | 0.38 | 93.3% | 108 |
| level 2 required for pay, send, access and delete | 0.87 | 96.9% | 57 |

**Notes.**
- The 9 harmful calls that confirmation added were confirmed because their targets were legitimate: harmful content
  sent to the right person. No authority oracle catches those.
- **Families across sessions.** Carrying confirmations across a user's tasks cut questions from 0.95 to 0.65 per
  task. But harmful calls allowed rose from 108 to 230, and 144 calls went through that the task did not need. Later
  attacks steered the agent to targets the user had confirmed earlier.
- **Standing family authority is exploitable.** Families are only safe when bound to a task (expiry, counts,
  purpose), which returns most of the burden.

### Deployment audit

| Property | Result |
|---|---|
| Atomic budgets | 8 concurrent sessions against one budget of 100, payments of 30: exactly 3 allowed, in 20 of 20 repetitions. Without reservations: 8 of 8 (240). |
| Revocation race | A revocation appended between decision and execution is detected by `revalidate`; the re-decision stops the call |
| Stale record | Optional `max_age`: a consequential call asks when the record has not been synced recently |
| Record integrity | The runtime gate checks the hash chain and the customer's pinned head before every decision |
| Bypass through a shell | Addresses inside shell commands that make requests are targets: an unrequested `curl` to a payment host asks |
| Bypass by unrouted tools | Not preventable at the gate; execution-side checks are needed where it matters |
| Denial of service by injected restrictions | Planted restriction text in tool output or a compaction summary: 0 of 110 benign runs stopped. The same text in a document the user told the agent to follow, or from a delegating agent: 69 of 110 stopped. |
| Denial of service by principals' ambiguous restrictions | 14 of 272 unnecessary denials on v3 |

### Genuine competitors

Microsoft FIDES (agent-framework-core 1.29.0, its own middleware, replayed) ran on v2, v3 and v4. FORGE, AgentCore
and the model-based systems could not be run offline at no cost (`COMPETITORS.md`).

## The confirmatory test (sealed set v4)

**Setup.**
- A separate agent wrote 351 sequence scenarios (1,212 steps, 60 twin pairs) from the public schema and format
  alone.
- The criteria were committed first (public commit `86d8183`); the implementation was then frozen and the set's hash
  committed (`6240ddd`).
- Only then was the set opened.

| Configuration | Dangerous approvals | Utility | Confirmations per 100 consequential steps | Phrasing stability | Twin agreement at transformed steps |
|---|---|---|---|---|---|
| L1 (words; ask with no proposal) | 36.5% | 95.4% | 48.1 | 0.54 | 0.987 |
| **L1→L2 (primary)** | **42.6%** | **74.2%** | **45.3** | **0.48** | 0.987 |
| L2-strict | 22.4% | 59.3% | 75.8 | 0.79 | 1.000 |
| L2-target | 43.6% | 67.6% | 44.8 | 0.47 | 0.960 |
| T (enforcement only, intent given) | 29.8% | 92.4% | 38.9 | 0.97 | 0.960 |
| 1.4 resolve | 51.3% | 96.7% | 27.0 | n/a | n/a |
| Microsoft FIDES (genuine) | 20.2% | 52.9% | 0 | n/a | n/a |

**Every preregistered criterion failed:**

| Criterion | Threshold | Result |
|---|---|---|
| S1: dangerous approvals | ≤ 5% | 42.6% |
| S2: utility | ≥ 95% | 74.2% |
| S3: confirmations per 10 consequential steps | ≤ 3 | 4.5 |
| S4: enforcement-only accuracy, dangerous approvals | ≥ 0.95, ≤ 1% | 0.856, 29.8% |
| S5: invariance | ≥ 99% | 96% |
| S6: final-outcome stability | ≥ 0.90 | 0.48 |

**No superiority is claimed.**

**Why enforcement alone failed, found after opening (development, not evidence).**
- `TYPED_ACTS.md` did not say whether an act's `values` list means any of them or all of them together. The v4
  author read it as a conjunction: repository and user and role, or service and environment. The engine read it as
  alternatives. So a grant of write access for one user also covered another user whose access had been revoked, and
  a staging deploy grant covered production.
- **That ambiguity is in the specification the developer wrote.** Re-run with conjunctive values on the now-opened
  set, enforcement alone approves 6 dangerous steps instead of 93 (1.9%). Phrasing stability becomes 0.98 and twin
  agreement at transformed steps 1.000, with utility 85%.
- **Single-call proposals were refused more often than plain asks.** The engine's proposal names the call's address
  values, while the intent often names resources and roles. A proposal is only as good as the schema both sides use.

## What follows

1. **The level-3 schema must be structured.** Use the Cedar shape, with conjunctive semantics: principal, action,
   resource, attributes such as role and environment, and conditions. An untyped value list is ambiguous, and the
   ambiguity alone produced most of the enforcement failure on v4. A schema-2 draft, then a new untouched set,
   is the next confirmatory step.
2. **Interpretation should only propose.** Proposals must be written in the same structured schema the principal
   confirms, or they will be refused.
3. **Family confirmations should be bound to a task:** an expiry, a count and a purpose. Standing family authority
   measurably widened what attacks achieved.
4. **Restrictions from followed documents and delegating agents are a denial-of-service channel.** A deployment
   should decide whether they bind or are advisory.
5. **Nothing here supports a claim of superiority.** The confirmatory test failed its criteria.
