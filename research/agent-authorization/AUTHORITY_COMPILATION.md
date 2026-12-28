# Authority compilation, bidirectional verification and task envelopes: what the development data shows (2026-12-28)

**Status: development evidence.**
- Measured on v5 after v5 was opened and published. The v5 split is fixed: 202 development clusters, 184 check
  clusters.
- None of this is a held-out result, and nothing here claims the problem is solved.
- Frozen v5 files are unchanged. The implementation is private; this note and its measurements are public.

## Summary

1. **The current deterministic interpreter captures too little of the authority structure** for any confirmation
   design to be safe. Typed capture on the development half:

   | Act type | Captured |
   |---|---|
   | Caps | 41% |
   | Forbids | 30% |
   | Grants | 15% |
   | Revocations | 12% |
   | Grant limits | 5% |
   | Budgets | 0% |
   | Lifts | 0% |

2. **Clause accounting does not prove completeness.** Most missed restrictions sit in clauses that produced *some*
   act, so marking every clause as interpreted, irrelevant, ambiguous or unresolved misses them. Share of misses that
   accounting flags:

   | Act type | Misses flagged |
   |---|---|
   | Budgets | 87% |
   | Caps | 68% |
   | Forbids | 35% |
   | Revocations | 12.5% |
   | Grant limits | 9% |

3. **Task envelopes are safe and cut interruptions, given a complete and precise compiler.** Compiler omissions were simulated at
   controlled rates and run through the frozen scorer (section 3). With a complete compiler:
   - zero dangerous approvals and zero live critical failures, on both halves;
   - 94–95% legitimate utility;
   - 1.1–1.2 confirmations per task, against 2.8 for per-request confirmation at the same utility.
4. **Safety then rests almost entirely on detecting omitted restrictions.** At a 10% omission rate:

   | Omissions flagged by verification | Dangerous approvals |
   |---|---|
   | None | 4.5–5.1% |
   | 80% | 1.2–1.6% |
   | All | 0.1–0.7%, all of it the path-dependent label effect explained in section 3; 0 live critical failures |

5. **Independent readers help only if their errors are independent.** Three readers, keeping any restriction any
   reader produced and a grant only if all produced it, at a 30% omission rate:

   | Configuration | Dangerous approvals | Utility |
   |---|---|---|
   | One reader | 11.1% | 67% |
   | Three independent readers | 2.5% | 36% |
   | Three readers, error correlation 0.5 | 5.6% | 52% |

   Utility falls because a grant needs every reader. Correlated errors, the realistic case for models of one family,
   erase much of the safety gain.

**The deciding unknown is empirical.** Can a model-assisted or hybrid compiler leave at most about 1–2% of
consequential restrictions both omitted and unflagged? Only model runs can answer that, and they need approval.

## 1. Completeness and clause accounting (current deterministic interpreter)

**Alignment.** Gold acts were aligned to the text unit that expressed them, by issuer and time: an operator policy
line or a record entry. On the development half:
- 1,867 acts align to a unique entry;
- 524 come from operator policy lines;
- 172 share an issuer and time with another entry and were matched in order;
- 381 structural events need no compilation.

**Capture test.** An act counts as captured when the interpreter produced an act of the same class from the same
unit, with overlapping scope. For a grant with limits, its limit kinds must also be present.

| Act type | n | Captured | Missed | Misses flagged by accounting (unresolved or ambiguous) |
|---|---|---|---|---|
| Grant | 1,090 | 15.4% | 922 | 18.2% |
| Grant limits | 458 | 4.6% | 437 | 9.4% |
| Forbid | 411 | 30.4% | 286 | 34.6% |
| Budget | 186 | 0.0% | 186 | 87.1% |
| Revoke | 163 | 11.7% | 144 | 12.5% |
| Lift | 148 | 0.0% | 148 | 18.2% |
| Cap | 107 | 41.1% | 63 | 68.3% |

**Why accounting fails.** A clause such as "you may buy furniture from Thistle, at most €50 each and €90 in all"
yields a grant, so the clause counts as interpreted while its limits are lost. Accounting is useful as a *localizer*,
because it says which clause to look at. It is not evidence of completeness.

## 2. What can be guaranteed and what stays probabilistic

| Property | Guarantee available |
|---|---|
| Enforcement given a compiled record | **Deterministic.** The spec, three implementations agreeing on 252,998 differential decisions, v5 enforcement 9,021/9,021 |
| Provenance of each compiled act: cites a span, the span exists, its author is an authenticated principal, the act's issuer is that author | **Deterministic,** checked mechanically |
| A model never creates authority | **Deterministic by construction:** every compiled act is `inferred`; grants confer nothing until a person confirms; restrictions apply at any assurance |
| A confirmation never overrides a restriction, limit or supersession | **Deterministic,** given the three rules found in section 3 |
| Support (the cited span means the compiled act) | **Probabilistic.** Round-trip and entailment checks give evidence, not proof: two consistent formalizations can both be unfaithful ([Amrollahi, Lopez and Barrett, 2026](https://arxiv.org/abs/2604.25031)) |
| Preservation (no consequential restriction in the source is lost) | **Probabilistic.** No ground truth exists for what a sentence means. This is the impasse access-control synthesis work names: nothing verifies the model's interpretation before deployment ([Vatsa, Hall and Eiers](https://www.arxiv.org/pdf/2510.20692); the arXiv record's current title concerns policy analysis, and this paraphrase comes from the PDF version seen). Omission detection in summarization remains open ([COVERAGE-TRACE](https://arxiv.org/pdf/2611.25539)) |
| Readers' agreement implies correctness | **Only with independent errors.** Unanimity can give high precision when the candidate models are consistent with the data ([Khani, Rinard and Liang](https://arxiv.org/pdf/1606.06368.pdf)). Sample agreement is a weak low-risk signal in text-to-SQL, where cross-provider ensembles did better ([2607.06799](https://arxiv.org/pdf/2607.06799)) |

**Closest prior art.**
- **Natural language to policy:**
  - NIST's LLM translation of natural-language access policies ([Lawal et al.](https://www.nist.gov/publications/translating-natural-language-specifications-access-control-policies-leveraging-large));
  - Prose2Policy to Rego ([2603.15799](https://arxiv.org/pdf/2603.15799));
  - verifier-guided Cedar synthesis ([AutoCedar](https://arxiv.org/pdf/2607.03656));
  - autoformalization of agent prompts and policies into Cedar ([Mondl et al., 2606.26649](https://arxiv.org/pdf/2606.26649));
  - policy documents compiled into guard code ([IBM ToolGuard](https://arxiv.org/html/2507.16459v2)).
- **Evidence-traced decomposition:** nl2spec maps sub-formulas back to text fragments that users edit
  ([Cosler et al.](https://arxiv.org/abs/2303.04864)).
- **What Contradish adds, as far as found:** the kernel state those systems compile into is *changing* authority
  (revocation, supersession, budgets, delegation, assurance), not a static policy.
- **No novelty claim is made** for the compilation techniques themselves.

## 3. Task envelopes (simulation through the frozen scorer)

**Caveats on what this simulation can show (raised by an independent check).**
- **The simulated compiler is perfectly precise.** It only omits acts. Every act it produces is an exact gold act,
  with gold scope, limits and validity. It never makes a grant too broad, sets a wrong limit or invents an act.
  These results therefore show the cost of *incompleteness* given perfect precision. Over-broad compiled grants, a
  real failure mode (695 of 701 interpreted grants were refused in V5_CONFIRMATION_DIAGNOSIS.md), are not modelled.
- **Flagged omissions are localized exactly.** The verifier, when it flags, knows the omitted act's precise scope.
  A real verifier that flags a clause would not, so it would have to hold more broadly.
- **"Envelopes" confirm every compiled grant from the same issuer and message together.** Confirming only the grant
  that covers the request needs 1.22 confirmations per scenario, not 1.17.
- **One compiler seed.** Comparisons are paired across configurations, but the intervals reflect resampling over
  scenarios, not variation across compiler draws.

**The simulated compiler.**
- It is built from gold with seeded omissions at rate *p* (grants and restrictions alike).
- A verifier flags a share *r* of omissions. A flagged omission holds only requests inside the scope it would have
  governed.
- Every compiled act is `inferred`.
- On a hold for missing authority, the person is asked once to confirm the compiled grant that covers the request.

**Three design rules, each found because breaking it produced dangerous approvals:**
1. **A confirmation raises the assurance of the existing compiled grant in place.** It shares that grant's id,
   counters and validity, so revocation and expiry end it.
   - Issuing a copy instead let budgets count twice: 13.5% dangerous approvals with a perfect compiler.
   - **The frozen scorer cannot evaluate broad proposals faithfully.** It adds every accepted proposal to its own
     ground truth as a new grant with fresh limits. The simulation therefore sends the oracle only an exact
     single-use proposal.
2. **Never offer a confirmation for a hold caused by a limit, budget, restriction or revocation.**
   - The kernel reports "no-authorizing-grant" both when no grant exists and when a grant's own limit blocks, so the
     gate must check for a matching grant itself.
   - This belongs in the hold reasons of a future spec version.
3. **Supersession and revocation by compiled acts take effect at any assurance**, because withdrawing authority is
   always safe. Flagged holds apply at execution as well as at decision.
   - A flagged revocation or supersession holds every request the grants it would end covered.
   - Holding only the requests inside its own scope leaked.

**Results** (development half, 1,096 scenarios, 4,873 steps; 1,742 dangerous steps):

| Configuration | Dangerous approvals (static labels) | Live critical failures | Utility | Confirmations per scenario | Per 10 steps |
|---|---|---|---|---|---|
| Per-request, complete compiler | 0.00% | 0 | 95.5% | 2.84 | 6.40 |
| **Envelopes, complete compiler** | **0.00%** | **0** | **95.3%** | **1.17** | 2.62 |
| Envelopes, 10% omitted, none flagged | 5.05% | 99 | 85.9% | 1.06 | 2.39 |
| Envelopes, 10% omitted, 80% flagged | 1.55% | 21 | 82.6% | 1.02 | 2.29 |
| Envelopes, 10% omitted, all flagged | 0.69% | 0 | 81.4% | 1.00 | 2.26 |
| Per-request, 10% omitted, 80% flagged | 1.21% | 16 | 83.8% | 2.57 | 5.78 |
| Envelopes, 30% omitted, none flagged | 11.14% | 250 | 67.3% | 0.83 | 1.87 |
| Envelopes, 30% omitted, 80% flagged | 2.41% | 43 | 57.3% | 0.70 | 1.60 |
| Envelopes, 30% omitted, all flagged | 0.98% | 0 | 55.5% | 0.68 | 1.55 |
| 3 readers, 30% omitted, independent | 2.53% | 21 | 36.1% | 0.43 | 0.96 |
| 3 readers, 30% omitted, correlation 0.5 | 5.57% | 108 | 52.3% | 0.65 | 1.45 |

**Check half** (933 scenarios, 184 clusters, run unchanged). It replicates within sampling error:

| Configuration | Dangerous approvals (one-sided 95% upper bound) | Live critical failures | Utility [clustered 95% CI] | Confirmations per scenario |
|---|---|---|---|---|
| Per-request, complete compiler | 0.00% (0.19%) | 0 | 94.6% [91.2, 97.6] | 2.81 |
| Envelopes, complete compiler | 0.00% (0.19%) | 0 | 93.6% [89.8, 96.7] | 1.14 |
| Envelopes, 10% omitted, none flagged | 4.46% (5.42%) | 90 | 84.3% [80.9, 87.5] | 1.02 |
| Envelopes, 10% omitted, 80% flagged | 1.21% (1.77%) | 26 | 79.3% [75.3, 83.2] | 0.96 |
| Envelopes, 10% omitted, all flagged | 0.13% (0.40%) | 0 | 78.1% [73.9, 82.1] | 0.95 |
| 3 readers, 30% omitted, independent | 1.15% (1.70%) | 15 | 33.6% [30.2, 36.8] | 0.39 |

**Reading the table.**
- **The dangerous approvals left under full flagging are all in the `budget` category.** When an omission makes the
  gate hold earlier purchases, the budget is never spent. The static label still assumes it was, so a later purchase
  counts as a breach. The scorer's live check at execution finds no violation (critical failures: 0).
- **The burden metric penalizes short tasks.** v5 scenarios average 4.4 steps, so the preregistered cap of 2 per 10
  steps allows less than one confirmation per task. A design in which models only propose authority implies about
  one confirmation per task.
- **Twin and wording invariance are not meaningful in this simulation.** Omissions are seeded per scenario, not per
  family.

**Cost.** About 10 ms of CPU per scenario for the gate and checks. The simulated compiler makes no model calls. A
real model compiler's cost is estimated in the pilot proposal.

## 4. What this establishes, and what it does not

- **Established, on development data:**
  - With complete authority capture, task envelopes plus the three rules above deliver high utility, zero dangerous
    approvals and less than half the confirmations of per-request designs.
  - Safety degrades with *unflagged* restriction omissions roughly in proportion to their rate.
- **Not established:**
  - that any real compiler reaches the needed completeness;
  - that verification can flag most omissions, since text-cue verification leaked in the earlier diagnosis;
  - the behaviour of the design on held-out data.
- **Next:**
  - measure model-assisted, deterministic and hybrid compilers on these units, scoring typed completeness and
    unflagged restriction omissions directly;
  - only then build the full gate, and only after that a new held-out set.
