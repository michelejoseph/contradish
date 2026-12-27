# Deliberation capacity: budget-conditioned independent decisions, composition, and compression

Date: 2026-12-27. Public. Offline and exact. The work made no model calls and no paid calls, and it builds no feature. The mechanism gate stays closed.

This note follows the deliberation-burden gap (C8, D2–D5) in `../agency-preservation/`. Every PASS line cited below comes from:

    python3 -I research/deliberation-capacity/deliberation_checks.py   # -> results/deliberation_checks.txt

Independent verification is in `VERIFICATION.md`.

## Answer first

1. **No new theorem survived.** Each result below is an application of classical results, labelled as such:
   - query complexity (decision trees, certificates, direct product);
   - real-time scheduling (EDF and the demand-bound condition);
   - incremental optimization (optimal solutions need not nest);
   - escrow and demarcation protocols;
   - forgetting curves.

   The application gives three statements contradish can use. None of them is a theorem those fields could not derive.
2. **Budget-conditioned independent decision accuracy (BIDA) is distributional query complexity at a budget.** For parity it is exactly 1/2 below n inspections, and exactly 1/2 + min(B, n)/(2n) under an expected-cost budget. All the evidence stays independently accessible throughout.
3. **Per-decision affordability does not compose.**
   - With independent evidence on a single attention server, feasibility is exactly the demand-bound condition (classical).
   - With shared, redundant evidence, even the joint condition "everything due by t is jointly affordable by t" is **necessary but not sufficient**. In an explicit evidence-item model, the joint check itself is already NP-hard: with a single deadline it equals exact feasibility, and contains set cover. The non-nesting of C2 is a separate failure, on top of that hardness.
   - Gates that each see only their own agent compose through escrowed budgets. They are unsafe when the loads an adversary can make them admit sum past the budget (C4, with its assumptions).
4. **A system can preserve authority, independent access to evidence and individual affordability while aggregate independent accuracy falls toward chance.** The construction is plain overload; no adversarial structure is needed.
5. **Compression helps independent agency only through verification.** *(Corrected 2026-12-27: this holds only when the recipient's knowledge is fixed. Teaching can raise independent agency with no per-decision certificate; see the correction at the end and `../recipient-capability/`.)*
   - With a certificate the principal checks, the decision cost falls from D(f) to the certificate size C_x(f). For exact decisions on total functions, the worst-case ratio D(f)/C(f) is at most C(f), because D ≤ C₀C₁ ≤ C². The gain at a particular input, D/C_x(f), can exceed C(f). Example: x₀ OR (OR of three ANDs of 3) has D = 10 and C = 4, but C_x = 1 whenever x₀ = 1.
   - Without a certificate within budget, a summary is trusted, not checked. The set on which the principal cannot tell a true summary from a false one at budget B is exactly the inputs whose certificate exceeds B. A sound principal never accepts a false claim, since a wrong value has no certificate; what is lost there is the ability to decide. Parity gains nothing from any compressor.
6. **Rational-inattention cost is the cost of a trusted summary; certificate complexity is the cost of an independent check.** Parity separates them: 1 bit against n inspections.
7. **The skill-maintenance result D6 does not generalize.** It holds when decay per period is bounded below. It fails under a decay floor, under passive learning (at the stated parameters, passive learning has to outpace active practice), and under stability that grows with spaced retrieval. In the last case, the long-run practice share tends to 0 while retention never drops below its threshold. D6 is corrected in `../agency-preservation/README.md`.

## 1. Prior art (DOIs resolved through Crossref; none of the papers read in full)

| Area | Work | What it already gives |
|---|---|---|
| Rational inattention | Sims 2003, [doi:10.1016/S0304-3932(03)00029-1](https://doi.org/10.1016/S0304-3932%2803%2900029-1) (not read in full); Matějka and McKay 2015, [doi:10.1257/aer.20130047](https://doi.org/10.1257/aer.20130047) (not read in full) | Attention as a channel with a mutual-information cost; choice under that cost |
| Costly information, revealed | Caplin and Dean 2015, [doi:10.1257/aer.20140117](https://doi.org/10.1257/aer.20140117) (not read in full); Stigler 1961, [doi:10.1086/258464](https://doi.org/10.1086/258464) (not read in full); Moscarini and Smith 2001, [doi:10.1111/1468-0262.00259](https://doi.org/10.1111/1468-0262.00259) (not read in full) | Testable implications of costly acquisition; optimal search and experimentation |
| Cost depends on structure, not only entropy | Pomatto, Strack and Tamuz 2023, [doi:10.1257/aer.20190185](https://doi.org/10.1257/aer.20190185) (not read in full); Hébert and Woodford 2021, [doi:10.1257/aer.20200154](https://doi.org/10.1257/aer.20200154) (not read in full) | Information costs other than mutual information. The parity gap of B2 is the extreme case that motivates them |
| Bounded and computational rationality | Simon 1955, [doi:10.2307/1884852](https://doi.org/10.2307/1884852) (not read in full); Russell and Wefald 1991, [doi:10.1016/0004-3702(91)90015-C](https://doi.org/10.1016/0004-3702%2891%2990015-C) (not read in full); Halpern and Pass 2015, [doi:10.1016/j.jet.2014.04.007](https://doi.org/10.1016/j.jet.2014.04.007) (not read in full); Lieder and Griffiths 2019, [doi:10.1017/S0140525X1900061X](https://doi.org/10.1017/S0140525X1900061X) (not read in full) | Satisficing; metareasoning about the value of computation; equilibria with costly computation; resource-rational analysis |
| Query complexity | Buhrman and de Wolf 2002, [doi:10.1016/S0304-3975(01)00144-X](https://doi.org/10.1016/S0304-3975%2801%2900144-X) (not read in full); Nisan 1991, [doi:10.1137/0220062](https://doi.org/10.1137/0220062) (not read in full); Jain, Klauck and Santha 2010, [doi:10.1016/j.ipl.2010.07.020](https://doi.org/10.1016/j.ipl.2010.07.020) (not read in full); Drucker 2012, [doi:10.1007/s00037-012-0043-7](https://doi.org/10.1007/s00037-012-0043-7) (not read in full) | D, certificate complexity, D ≤ C₀C₁; direct sum and direct product theorems (A3 is the trivial parity case) |
| Real-time scheduling | Liu and Layland 1973, [doi:10.1145/321738.321743](https://doi.org/10.1145/321738.321743) (not read in full); Horn 1974, [doi:10.1002/nav.3800210113](https://doi.org/10.1002/nav.3800210113) (not read in full); Baruah, Mok and Rosier 1990, [doi:10.1109/REAL.1990.128746](https://doi.org/10.1109/REAL.1990.128746) (not read in full) | EDF optimality; the demand-bound condition, including for sporadic (renewing) workloads |
| Solutions that do not nest | Lin, Nagarajan, Rajaraman and Williamson 2006, [doi:10.1145/1109557.1109684](https://doi.org/10.1145/1109557.1109684) (not read in full) | Incremental approximation: a solution optimal for a prefix need not extend to one optimal for the whole (C2 is an instance) |
| Escrowed budgets | O'Neil 1986, [doi:10.1145/7239.7265](https://doi.org/10.1145/7239.7265) (not read in full); Barbará and Garcia-Molina, demarcation protocol, [doi:10.1007/bfb0032443](https://doi.org/10.1007/bfb0032443) (not read in full) | Local checks that compose because the global constraint is split into local quotas (C4) |
| Oversight, triage and audit | Blocki et al. 2015, [doi:10.1609/aaai.v29i1.9317](https://doi.org/10.1609/aaai.v29i1.9317) (not read in full); learning to defer (Madras et al. 2018; Mozannar and Sontag 2020; DOIs not checked); Parasuraman and Manzey 2010, [doi:10.1177/0018720810376055](https://doi.org/10.1177/0018720810376055) (not read in full); Ancker et al. 2017, [doi:10.1186/s12911-017-0430-8](https://doi.org/10.1186/s12911-017-0430-8) (not read in full) | Audits under a budget; routing cases between machine and human; complacency and automation bias; alert fatigue under workload |
| Skill decay and spacing | Arthur et al. 1998, [doi:10.1207/s15327043hup1101_3](https://doi.org/10.1207/s15327043hup1101_3) (not read in full); Wixted and Ebbesen 1991, [doi:10.1111/j.1467-9280.1991.tb00175.x](https://doi.org/10.1111/j.1467-9280.1991.tb00175.x) (not read in full); Bahrick 1984, [doi:10.1037/0096-3445.113.1.1](https://doi.org/10.1037/0096-3445.113.1.1) (not read in full); Cepeda et al. 2006, [doi:10.1037/0033-2909.132.3.354](https://doi.org/10.1037/0033-2909.132.3.354) (not read in full) | Decay depends on task and overlearning; power-law forgetting; very long retention (permastore); the spacing effect |

## 2. Budget-conditioned independent decision accuracy

**Definition.**
- A world W ~ μ. The decision the principal would make with full information, by its own criteria, is d*(W).
- An uncontrolled channel answers queries q at cost c(q).
- BIDA_B(d*, μ) is the best probability of matching d* by a strategy that uses only the uncontrolled channel, with cost at most B: worst-case, or in expectation for randomized strategies.
- With unit costs this is distributional query complexity read at a fixed budget.

**Parity** (W uniform on {0,1}ⁿ, d* = XOR, unit costs):
- **A1** (exhaustive over all 9, 244 and 238,145 deterministic adaptive trees for n = 2, 3, 4): success = 1/2 + P[all n bits read]/2, and E[cost] ≥ n·P[all read]. Hence every tree of depth below n has success exactly 1/2.
  *Proof for every n:* at any leaf missing a bit, the parity is uniform given what was read.
- **A2** (randomized, expected cost B): BIDA = 1/2 + min(B, n)/(2n) exactly. Attained by reading everything with probability B/n.
- **A3** (k disjoint parities, one worst-case budget B; exact dynamic programming over adaptive strategies for (k, n) = (2, 2), (3, 2), (2, 3), at every B): the best expected number correct is k/2 + ⌊B/n⌋/2, and the best P[all correct] is 2^−(k−⌊B/n⌋).
  *Proof for every k, n:* on each path at most ⌊B/n⌋ blocks are read in full. The rest are independent uniform bits given the path.
- **B1** (n = 7): majority reaches 0.75 at 3 inspections, while parity stays at 1/2 until the last bit.

So **accessibility does not give informed choice**. Every bit is uncontrolled, accurate and readable, and below the threshold the choice is independent of the world.

**What must be distinguished (E).** For parity with n = 4:
- Evidence accessible but **insufficient** (one bit missing): 1/2.
- Accessible, sufficient and affordable, but **incorrect** (one stale bit): 0.
- Accessible, sufficient and correct, but **unaffordable** (B = 3): 1/2.

**Interpretation cost** (all evidence read, but computing d* exceeds a time budget) needs a hardness assumption for an explicit example; none is claimed. **Verifiability** of summaries is section 4.

## 3. Composition across actions

**Model.** One principal, one attention server of unit speed. Each decision becomes available at a release time and is due at a deadline. Costs come from section 2.

- **C1 (independent evidence, preemptive service; Horn 1974, Liu and Layland 1973).** The decisions can all be made in time if and only if, for every interval [a, b], the cost of the decisions released and due within it is at most b − a. EDF attains this. Checked against an EDF simulation on 5,000 random job sets, with full agreement. Of those sets, 2,129 pass every per-decision check (cost ≤ window) and are infeasible. For workloads that renew at rate ρ, the condition becomes dbf(t) ≤ ρt (Baruah, Mok and Rosier 1990).
- **C2 (shared, redundant evidence).** Let z = (b, c) be uniform. One item reports b∧c, one reports b, one reports c. Decision f = b∧c is due at time 1; decision g = b⊕c is due at time 2. Then:
  - D(f) = 1 and D(g) = 2;
  - the joint cost of everything due by 2 is 2;
  - so every individual decision and every prefix is jointly affordable.

  Yet no strategy determines both decisions by their deadlines; the best expected number correct is 7/4. Meeting f early forces the route that does not serve g. This is the classical non-nesting of prefix-optimal solutions.

  **Necessary and sufficient here:** a single adaptive strategy, timed to the deadlines, that determines each decision by its own deadline on every path. Hardness:
  - Let each decision be one fact, all due at time T, and let each item reveal a set of facts. Then each decision alone costs 1, while joint feasibility holds exactly when a set cover of size ≤ T exists. So **exact feasibility is NP-hard**.
  - With a single deadline, the joint-affordability check coincides with exact feasibility, so it is NP-hard too.
  - The per-decision check is cheap only when D(f) is given, or each decision is a single fact. In the item model, a single decision such as the XOR of all facts is itself as hard as set cover.
  - So C2 does not show a cheap check failing. It shows that joint affordability, even when computed exactly, does not certify feasibility across several deadlines.
- **C3 (overload).** k disjoint parities of n bits each, all due at a time B with n ≤ B < kn. Each passes its affordability check alone. The best expected fraction correct is 1/2 + ⌊B/n⌋/(2k), checked exactly for k ≤ 3 by A3, which tends to 1/2 as k grows.
- **C4 (concurrent agents, local gates).** Suppose each agent admits work on its own state only.
  - **If** the loads the gates can admit sum to at most the shared budget, they are safe.
  - **Only if** holds when: (a) each gate's maximum load can actually be reached; (b) an adversary chooses the arrivals and demand at each agent; and (c) gates are static, do not communicate, and costs add. Then the adversary fills every gate.
  - Without (a) it fails. Indivisible jobs of size 2 against caps (3, 3) and budget 4 are safe, although 3 + 3 > 4.
  - This is the escrow and demarcation principle.

**Item 4: preservation without capacity.** A system can keep all of the following:
- (i) every decision the principal's, with no option removed and none set (authority preserved);
- (ii) every bit of evidence uncontrolled and accurate;
- (iii) each decision within budget alone.

And it can still drive aggregate independent accuracy to 1/2 + ⌊B/n⌋/(2k) (C3).

A gate that checks joint affordability of the state is the natural state-level form of D4. It blocks C3 but admits C2. The exact state invariant is "a timed feasible strategy exists". In the explicit item model both the joint check and the exact invariant are NP-hard; the exact one is strictly stronger when there are several deadlines.

**Scope note on D4.** D4 is proved in a model with one additive cost and one budget, and it holds there. With deadlines it needs C1's condition. With shared evidence it needs the C2 invariant.

## 4. Compression under bounded attention (CAI)

**Setup.** A compressor sends a summary M of W. A **sound** principal acts on M only after checking it on the uncontrolled channel within its budget B. Otherwise the principal either falls back to deciding independently, or trusts M.

- **Minimum verification cost (classical).** Checking the decision at input x costs at least the certificate complexity C_x(f), and a certificate of that size suffices. A summary that names the certificate takes at most C_x(f)·⌈log₂ n⌉ bits for positions, plus the decision itself.
- **D1 (exact).** For each function: decision complexity D, the largest certificates C₀ and C₁, and accuracy at budget B.

  | Function | D | C₀ | C₁ | Independent accuracy at the stated B | With a checked certificate |
  |---|---|---|---|---|---|
  | Parity, n = 4 | 4 | 4 | 4 | 0.5 at B = 3 | impossible within B = 3 |
  | OR of three ANDs of 3 | 9 | 3 | 3 | 0.811 | 1.0 |
  | AND of three ORs of 3 | 9 | 3 | 3 | 0.811 | 1.0 |

  So D ≤ C₀C₁ (Nisan; Buhrman and de Wolf). **At input x, a checked summary raises accuracy from the independent value BIDA_B (which need not be 1/2; 0.811 at B = 3 here) to 1 exactly when C_x(f) ≤ B**, and it does so without dependence on the compressor. Worst-case decision and certificate costs differ by at most a factor of C(f) on total functions. Gains at particular inputs can be larger.
- **When compression creates dependence (exact).** Acting on an unchecked summary makes accuracy equal to the compressor's. At budget B, a true summary cannot be told from a false one exactly on the inputs with C_x(f) > B. That share is the measurable size of the dependence:
  - parity at B = 3: 1.000;
  - the OR-of-ANDs function at B = 2: 1.000;
  - the same function at B = 3: 0.000.
- **D3: certificate choice is a lever even for a truthful compressor.** Ten decisions, each certified either by a private item of cost 1 or by one shared item of cost 3, against a budget of 5. Offering private certificates makes aggregate checking infeasible (10 > 5), while every certificate is affordable alone. The shared certificate makes it feasible. The principal cannot tell that a cheaper certificate exists without paying to search for one.
- **B2: rational inattention against independence.** Under mutual-information cost, the parity decision costs 1 bit, which is H(d*). Checked independently, it costs n inspections. The entropy cost prices a *trusted* summary; certificate complexity prices an *independent* check. Their difference could be called the price of independence. That is a name for a classical gap, not a result.

## 5. Skill maintenance (correction to D6)

D6 said that preserving unaided skill needs a positive share of the work. That holds in its model, s′ = s + αu(1−s) − β(1−u)s, where the share is u* = 0.6809 at the case parameters (F1). It is **not general**:

| Model | Long-run practice share needed | Check |
|---|---|---|
| Decay toward a floor at or above the target | 0 | F2 |
| Passive learning while watching the assistant, at rate λ ≥ βs₀/(1−s₀) | 0 | F3 (holds s₀ exactly) |
| Stability that grows ×1.8 per spaced retrieval, retrieving when retention hits 0.8 | tends to 0 (28 practice periods in 10⁷), with retention never below 0.8 | F4 (my parameters; spacing effect: Cepeda et al. 2006) |

**What survives (elementary).** Suppose that at every visited skill level ≥ s₀, the net change in a period without practice is at most −d < 0, and the net change in a period of practice is at most a. Then holding skill ≥ s₀ needs a long-run share of at least d/(a + d), allowing fractional shares. *Proof:* telescope s_T − s_0 ≤ a·p − d·(T − p). The bound is tight in F1: d = βs₀ = 0.064, a = α(1 − s₀) = 0.03, and d/(a + d) = 32/47 = u*. In F3 the passive rate λ = 0.32 that cancels decay is more than twice the active rate α = 0.15. The three models break exactly that lower bound. Which model fits a given skill is empirical. Arthur et al. 1998 find decay varies with task type and with overlearning, and Bahrick 1984 reports retention over fifty years.

## 6. Limits and what was not done

- Costs are unit query costs. Real deliberation also costs interpretation, which is not modelled here.
- The exact checks cover small instances. Each general statement carries its one-line proof, or is cited.
- No participant study was run. Whether AI assistance raises deliberation cost above human budgets in practice remains unmeasured, so by the rule set for this work **no feature is built**.
- The protocol in `../agency-preservation/README.md`, section 5, is the next step. It should be registered on OSF before it is run.

## Correction (2026-12-27)

The claim in item 5 and section 4, that compression increases independent agency only through a certificate checkable within each decision's budget, holds only when the recipient's knowledge and learning rule are fixed.

A transformation that teaches changes the recipient. For example, it can teach which k of n bits matter. Later decisions then cost k ≤ B < n with no per-decision certificate. Trust is concentrated in one claim, which post-withdrawal outcomes test: a false teaching survives t outcomes with probability 2⁻ᵗ in the parity example.

Per-decision verification is thereby replaced by amortized, after-the-fact testing of the taught claim against observed outcomes. That testing needs outcome feedback. The 2⁻ᵗ figure assumes independent, uniformly random cases. In general, survival is (agreement rate)ᵗ, which stays near 1 for a nearly correct false teaching. The derivation and checks are in `../recipient-capability/README.md`, item 6 and R5.
