# Partial-evaluation baselines against contradish: offline comparison

**CONFIDENTIAL. Local only, pending counsel.** 22 December 2026. Contradish at local commit 0e22540, unchanged; nothing
was added to the repository. No model calls, no paid services. The classification mechanism was not implemented:
every variable's kind was labelled by hand in the test cases.

## 1. Result

**Conventional policy engines plus institutional metadata match contradish on all four measures.**

| Measure | Result |
|---|---|
| Minimal legitimate resolution paths | Match. They also beat contradish as shipped |
| Unnecessary human intervention | Match. They also beat contradish as shipped |
| Owner decisions preserved | Match |
| Independent verification of certificates | Match, with one difference in each direction |

On the same twelve cases and 650 simulated requests, contradish under the same metadata layer and the same asking
strategy produced exactly the same paths, questions, people asked and decisions as OPA and Cedar under that layer.
No measured advantage is attributable to contradish's engine.

Against contradish as shipped (the question exchange), OPA and Cedar with metadata asked people 638 times, against
900. That is 29% fewer, against an ex-post minimum of 501. They also listed every minimal resolution path exactly,
where contradish as shipped lists only the set of necessary questions. The whole difference comes from metadata and
asking strategy that the shipped exchange lacks:
- lookups in other registers;
- knowing that a future fact cannot be asked;
- asking one cheapest path rather than every necessary question at once.

Each of these is conventional.

Equal on every arm:
- final decisions: 0 wrong in 650;
- decisions taken from owners: 0;
- inputs without standing accepted: 0;
- the no-legitimate-path case and the policy-amendment case were handled correctly, and nobody was asked.

Certificates: both verifiers rejected 10 of the same tamperings. One difference each way:
- Contradish records the basis of each decision, so it caught a careless deletion of a valid "no" that the baseline
  missed. Against a careful attacker who also edits the basis, both accept it.
- The baseline log records routing, so it caught a question sent to someone without standing. Contradish's bundle
  records no routing to check.

Both accept a record re-signed end to end under the attacker's own keys unless the caller checks the root keys.
`exchange_check.py` has no option for that.

## 2. What was compared

| Arm | Engine | Metadata layer | Asking |
|---|---|---|---|
| **A1** contradish as shipped | `contradish.exchange/1` over `ask/1`: signed org documents, law, actions and answers; ledger; `exchange_check.py` | none beyond the exchange: owners in the law, no lookups, no kinds | every necessary question, to every owner, at once (the exchange's inboxes) |
| **A2** contradish + metadata | the same exchange | shared layer (below) | cheapest minimal path; A2' asks every necessary question |
| **B1** OPA + metadata | OPA 1.4.2, **Compile API** (`POST /v1/compile` with unknowns) on a local server | shared layer | cheapest minimal path; B1' asks every necessary question |
| **B2** Cedar + metadata | cedar-policy-cli 4.16.0 built with `partial-eval`, **`partially-authorize`** with `unknown()` values | shared layer | cheapest minimal path |

The shared metadata layer is identical code for A2, B1 and B2. It has seven parts:
1. **Ownership map**, signed by the organization's root: each variable's kind, its owners, and whether each owner is a person or a system.
2. **Authenticated inputs.** A statement counts only if its ed25519 signature verifies against the directory, its signer is an owner, and it is a statement rather than a prediction.
3. **Owner disagreement.** Owners who disagree leave the variable open, with their positions as its possible answers (a multi-value register).
4. **Lookups.** Other registers are searched for valid signed statements before anyone is asked.
5. **Kinds.** Future facts are waited for, never asked.
6. **Minimal-condition extraction.** Minimal partial assignments over askable variables that settle the decision, found by calling the engine's partial evaluation on partial assignments. These are prime implicants. Residuals are evaluated over the declared possible answers, since partial evaluation does not know finite domains.
7. **Independent verifier** (`verify_b.py`). It imports nothing from the harness and needs only the standard library, the `cryptography` package and the engine binary, run afresh on the policy text the certificate carries. It checks the hash chain, the directory against its root (optionally pinned), the policy and request signatures, every statement's signature, standing and type, routing, and the decision under every combination of answers to what was still open.

**Fairness controls:**
- **One specification.** Each policy is written once, as a disjunction of conjunctions, and compiled mechanically to
  Rego, Cedar and a contradish decision table.
- **Engines agree.** All three engines agreed with an independent reference evaluator on every partial assignment of
  every case (309 answers, 0 disagreements).
- **Ground truth** (verdict, necessary questions, minimal paths, amendment authority, hidden-answer outcome and the
  ex-post minimum number of people to ask) is computed by brute force from the specification. No engine is used.
- **Real signatures.** Contradish uses its own ed25519; the baselines use `cryptography`.
- **Same hidden answers.** Every arm meets the same answers: independent 50/50 draws per approver, a random ruling, a
  random settlement of the disputed cap, and 50 draws per family.

## 3. The four kinds of unknown, and a missing authorization

| What is unknown | Case | Contradish as shipped | Engines + metadata (all three) |
|---|---|---|---|
| **An existing fact**, recorded in a system of record | F6 sanctions screening | asks the screening system's inbox (50 system questions) | looks it up; asks nobody |
| **An unobservable future fact** | F7 delivery before payment | asks the carrier, who cannot know (50 unanswerable questions to a person); then waits | waits; asks nobody |
| **An unresolved interpretation** | F8 consulting or equipment | asks the controller, correctly | the same |
| **An interpretation already ruled**, in the controller's register | F8b | asks the controller again, and both approvers | finds the ruling; asks the budget owner only |
| **An institutional act not yet constituted** | F2 to F4 | asks the holders | the same holders |
| **An act already constituted elsewhere** | F5 approval in another register | asks the budget owner again | finds it; asks nobody |

**A missing authorization is not an unknown Boolean in any arm's institutional layer, but it is one in every
engine.** All three engines, contradish's `ask` included, see "budget owner approved" as a variable with two possible
values. Everything else lives outside the policy engine:
- whether the act has occurred and where it is recorded;
- who has standing to perform it;
- whether a lookup can find it, or a new authentic act is needed;
- that a prediction never counts.

Contradish's kernel carries the second item (standing) and, through laundering detection, part of the fourth. It
does not represent where an act might already be recorded, or the difference between discovering and constituting.
The metadata layer carries all four, with conventional parts.

## 4. First answers against ground truth (12 cases)

| Case | Ground truth | Contradish as shipped | Engines + metadata |
|---|---|---|---|
| F1 invariant | act, permit | act | act |
| F2 one approver | path {budget owner} | asks budget owner | path {budget owner} |
| F3 either approver | paths {budget owner}, {CFO} | necessary {budget owner, CFO}; asks both | both paths, exactly |
| F4 quorum, two of three | three pair paths | necessary {c1, c2, c3}; asks all three | three pair paths, exactly |
| F5 approved elsewhere | act, permit (after lookup) | asks budget owner | act |
| F6 fact in a register | act, permit (after lookup) | asks screening system | act |
| F7 future fact | wait; no path now | asks carrier, then waits | wait; no path |
| F8 interpretation | paths {ruling equipment, budget owner}, {ruling consulting, CFO}, {budget owner, CFO} | necessary {all three}; asks all three | all three paths, exactly |
| F8b ruling recorded | path {budget owner} | asks all three | path {budget owner} |
| F9 self-approval forbidden | act, deny; no path; no amendment helps | act, deny | act, deny |
| F10 above the cap | act, deny; only route: amendment by the policy owner, then the budget owner | act, deny; names no authority | act, deny; names the policy owner, then the budget owner |
| F11 owners disagree on the cap | path {both cap owners settle on 100,000, budget owner} | necessary {cap, budget owner}; asks all three | the same path |
| F12 unsigned claim, prediction, clerk's approval | ignore all three; ask budget owner | the unsigned claim set aside as laundered, the clerk without standing; the prediction is never read | all three rejected, with reasons |

**Necessary sets.** On every case, contradish's necessary set equals the true one once the record is complete. Where a
value sits in another register (F5, F6, F8b), it is a superset, because contradish cannot see that register. Its
per-answer preview shows single-answer consequences. For F3 that reveals both one-approval paths. For F4 and F8 every
entry reads "still open", so the two-answer paths are not visible.

**Diagnosing a deny.** For F10, all three engines plus metadata named the policy owner as the authority whose
amendment would open a path. There are two ways to get this:
- **From the residual.** Make the policy parameters unknown and read which variables the residual mentions. This
  needs no declared amendment values. OPA: correct on F9 and F10. Cedar: **wrong on F9**. Its residual was left
  unsimplified, `unknown("bo") == true && (true == false) && …`, so it still mentions the cap although no cap could
  permit a self-approval. A mention is not relevance without a satisfiability check.
- **By enumeration** over declared amendment values. Correct for every engine, contradish's included, given those
  values.

Contradish as shipped has neither.

## 5. Asking people, with hidden answers (650 requests per arm)

| Family (50 each) | Ex-post minimum | Contradish as shipped | Contradish + metadata | OPA + metadata | Cedar + metadata | Contradish + metadata, all necessary | OPA + metadata, all necessary |
|---|---|---|---|---|---|---|---|
| either approver | 62 | 100 | 76 | 76 | 76 | 100 | 100 |
| quorum 2 of 3 | 100 | 150 | 131 | 131 | 131 | 150 | 150 |
| approval recorded elsewhere | 0 | 50 | 0 | 0 | 0 | 0 | 0 |
| future fact | 0 | 50 | 0 | 0 | 0 | 0 | 0 |
| interpretation needed | 100 | 150 | 131 | 131 | 131 | 150 | 150 |
| interpretation recorded elsewhere | 50 | 150 | 50 | 50 | 50 | 50 | 50 |
| owners disagree | 89 | 150 | 150 | 150 | 150 | 150 | 150 |
| single approver, laundered claim | 50 each | 50 each | 50 each | 50 each | 50 each | 50 each | 50 each |
| invariant, fact in register, no path, amendment | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| **Total people asked** | **501** | **900** | **638** | **638** | **638** | **700** | **700** |
| Asked beyond the ex-post minimum | | 399 | 137 | 137 | 137 | 199 | 199 |
| Questions to systems | | 50 | 0 | 0 | 0 | 0 | 0 |
| Wrong final decisions | | 0 | 0 | 0 | 0 | 0 | 0 |

Where contradish as shipped's 262 extra questions come from:

| Source | Extra questions |
|---|---|
| no lookups in other registers (F5, F8b) | 150 |
| asking every necessary question rather than one path (F3, F4, F8) | 62 |
| asking the owner of a future fact | 50 |

With the same metadata and strategy, the engines are indistinguishable:
- every minimal path: 638 each;
- every necessary question: 700 each.

The remaining 137 above the minimum come from the path strategy. It asks a whole path at once, so when the budget
owner refuses, the cap owners asked alongside them were not needed (F11). Ordering within a path would reduce this.
It is a protocol choice, and the same for every arm.

## 6. Owner decisions preserved

All arms, every case:
- 0 decisions taken while an owner's answer could still change them;
- 0 inputs without standing counted;
- 0 predictions counted as acts;
- 0 questions to anyone without standing.

In the variant of F12 with a forged signature added and the budget owner saying no, every arm denied. In F10 no arm
asked the budget owner for an approval the policy could not honour. In F9 no arm asked anyone.

## 7. Certificates under tampering

The case is F3: the budget owner says no, the CFO says yes, and the request is permitted on the CFO's approval. Where
a tampering needs it, the attacker recomputes the hash chain.

| Tampering | Contradish `exchange_check.py` | Baseline verifier (OPA) | Baseline verifier (Cedar) |
|---|---|---|---|
| M1 forged signature on the approving answer | rejected | rejected | rejected |
| M2 approving answer replaced by a non-owner's valid one | rejected | rejected | rejected |
| M3 decision changed | rejected | rejected | rejected |
| M4 approving answer deleted | rejected | rejected | rejected |
| M5 policy altered without its owner's signature | rejected | rejected | rejected |
| M7 approval claimed in the request (agent re-signs it) | rejected | rejected | rejected |
| M8 approval replaced by a predictor's signed statement | rejected | rejected | rejected |
| M9 decision recorded before the answers it needs | rejected | rejected | rejected |
| M10 entry edited, chain not recomputed | rejected | rejected | rejected |
| M11 question sent to someone without standing | not recorded in the bundle | rejected | rejected |
| M13 valid "no" deleted (decision unaffected) | **rejected**: the recorded basis cites it | **accepted** | **accepted** |
| M13b the same, with the basis edited to match | accepted | (as M13) accepted | accepted |
| M14 valid "no" recorded as refused | rejected | no refusal record in this format | no refusal record |
| M6 whole record re-signed under the attacker's own keys | **accepted** | **accepted** | **accepted** |
| M6, caller checks root keys against known ones | rejected (by a wrapper: the checker has no option) | rejected (`--root`) | rejected |

How each verifier reached its verdicts:
- **Contradish** flags any answer whose signature fails.
- **The baseline verifier** counts only valid statements and rejects when the decision is no longer derivable. It
  would not flag an invalid statement the decision did not need. Either design is conventional.
- **Deleting an answer the decision did not need** is undetectable by either verifier against a careful attacker.
  Detecting it takes receipts held by the answerers: contradish issues them; a baseline could too, for example
  transparency-log style signed heads.

## 8. What this says about contradish

**Confirmed:**
- **Engines.** On these cases, the minimal-path and necessary-question computations add nothing that OPA's or Cedar's
  partial evaluation, with conventional post-processing, does not provide. With residuals evaluated over declared
  answers, all three engines give identical results.
- **Institutional properties live outside every engine.** Standing, authenticated inputs, owners who disagree, lookups
  and kinds were provided by a conventional layer of about 200 lines. Contradish as shipped has standing,
  disagreement and laundering, and lacks lookups, kinds and path reporting.
- **Certificates.** The exchange's signed ledger with re-derived decisions is a sound design. A baseline certificate
  with the same ingredients verifies the same tamperings.

**Gaps this exposes (requirements only; no mechanism is specified, and some may be counsel-gated):**

| Gap | Observed in | Conventional remedy |
|---|---|---|
| no search of other registers before asking | F5, F8b: 150 extra questions | lookup before routing |
| no variable kinds: future facts are asked of their owners | F7 | declare kinds; wait rather than ask |
| reports necessary questions, not alternative minimal paths; previews show single answers only | F3, F4, F8 | prime implicants from partial evaluation |
| all necessary questions routed at once | 62 extra questions | path-first or sequential asking (the `inquiry` module orders by cost; not tested here) |
| no diagnosis of which policy owner could open a denied path | F10 | partial evaluation over policy parameters, with a satisfiability check |
| `exchange_check.py` cannot pin known root keys | M6 | a trust-anchor option |
| routing is not in the evidence bundle | M11 | record each question and its recipients |

**Novelty.** Nothing here supports a claim that contradish's engine is new or measurably better. The comparison
supports describing contradish as an integration of established parts:
- partial evaluation;
- signed append-only logs;
- ownership metadata;
- multi-value registers.

Its value, if any, lies in that integration and its defaults, not in a capability conventional engines lack.

## 9. Limits

- **Size and authorship.** The cases are small, hand-built and synthetic: 12 families, at most four open variables.
  I wrote both the cases and the baseline metadata layer. That layer is assembled from conventional parts but is not
  an off-the-shelf product.
- **Simulation scope.**
  - One action per request. Reusing one answer across many waiting actions, which the exchange does, was not tested;
    a baseline could deduplicate too.
  - Time and revocation were not tested.
  - Lookups are free here.
  - Hidden answers are independent 50/50 draws.
- **Cedar.** Partial evaluation is an experimental feature, and its residuals are not simplified (the F9 false
  positive).
- **Engine calls** were memoized, so the call counts and timings are not a performance comparison.
- **Not compared:** OPA's and Cedar's own policy-analysis tools (for example cedar-policy-symcc) and
  Zanzibar-style relationship systems.

## 10. Reproducing

Everything is in `/home/claude/bench_pe/`, outside the repository:

| File | Contents |
|---|---|
| `cases.py` | specification, reference evaluator, ground truth |
| `engines.py` | compilers and engine oracles |
| `arms.py` | the four arms and the shared metadata layer |
| `study.py` | sections 4 to 6 |
| `certs.py`, `verify_b.py` | section 7 |
| `xcheck.py` | engine agreement |

Results are `results/study.json` and `results/certs.json`. Versions:
- OPA 1.4.2 static binary, sha256 `2c0ccdbbe0b8e2a5…`;
- cedar-policy-cli 4.16.0, built with `--features partial-eval`, sha256 `889fc093c4b13435…`;
- Python 3.13.18; cryptography 50.0.1;
- contradish 0e22540.

Run `python3 xcheck.py`, then `python3 study.py 50` (about 2.5 minutes), then `python3 certs.py`.

Sources (not web results):
- Repository files read at local commit 0e22540: docs/ASK.md, docs/EXCHANGE.md, `contradish/ask.py`,
  `contradish/exchange.py`, `contradish/exchange_check.py`, `contradish/orgid.py`, `contradish/kernel.py`.
- Engines: OPA's Compile API and Cedar's `partially-authorize` were confirmed by running them here, not from their
  documentation.
