# Regeneration under use: capabilities, their foundations, and the pressures on each

Confidential. Local only. No paid calls; tier 1 untouched. All simulations ran in the cloud workspace, not on Michele's Mac.

Labels: **[F]** formally established (derived here, or standard); **[S]** shown in this simulation only (S7 lineages, 6 seeds per condition unless stated); **[H]** hypothesized, not tested.

## 0. Answer to the central question

Within this model, yes, but only partly, and less valuably than hoped.

1. **Regenerative debt is systematic whenever use reads a cached result instead of its derivation [F within the model, S confirmed].** Capabilities run on stored artifacts. The documentation that would regenerate them is never read by ordinary work, so its corruption has no effect on performance and receives no selection at all. Debt then grows with exposure (error rate × length of the derivation chain × time) and goes to 1.
2. **Debt can be measured for almost nothing while the artifacts still exist [F, S].** Each documented step can be checked locally against the stored artifacts of its parts. A full local check cost 105 to 283 symbol operations per lineage; a 10-element sample cost 80 to 120 and estimated the debt to within 0.03 to 0.065. Rebuilding from the ground cost 261,000 to 605,000, and expanding stacked derivations cost up to 2.7 × 10^8.
3. **Making work exercise its foundations removed the debt entirely [S]**: checking the whole derivation chain of every generator used (the "derive on use" reorganization). But it cost 6 to 7% of the steady net rate for stacked documentation, and nearly all of that cost was *repair*, not checking.
4. **Maintaining foundations was usually not worth it [S].** With a strong recovery strategy (rebuild what is derivable, then search for the rest using what survived), maintenance paid for itself only if artifacts were lost more often than about once every 14 to 85 periods (2 to 0.5 generations). Carrying the debt and repairing lazily was the better policy at lower hazards.
5. **Debt predicted one kind of shock and not another [S].** It predicted the damage from losing artifacts (Spearman −0.47, p ≈ 1e-6) when conventional capability showed nothing (net-rate trend −0.045, p = 0.66). It said nothing about a change in the task distribution (−0.04, p = 0.69).

So maintaining the conditions of regeneration can be folded into ordinary work, and detection can be nearly free. That makes maintenance *possible*. It does not make it a source of capability. In this world it is insurance, worth buying only when loss is frequent.

## 1. Use, detection, selection and decay (Q1)

**Model [F].** A node z (one documented derivation step) has word length ℓ_z. Each generation every symbol is corrupted with probability ε, so a node is damaged with probability p_z = 1 − (1 − ε)^ℓ_z. Each generation the node is checked and repaired with probability d_z. Its stationary probability of being damaged is

π_z = (1 − d_z) p_z / (d_z + p_z − d_z p_z),

and over a finite age a it follows the recursion π ← (1 − d)(π + (1 − π)p). An element e is regenerable only if every node in its derivation closure cl(e) is intact, so with independent damage

P(e regenerable) = Π_{z ∈ cl(e)} (1 − π_z) ≈ exp(−Σ_z π_z).

**Bound [F].** Keeping P(e regenerable) ≥ 1 − δ requires Σ_{z∈cl(e)} π_z ≤ ln(1/(1 − δ)). For small p_z this means Σ_z ε ℓ_z (1 − d_z)/d_z ≲ ln(1/(1 − δ)). Each node therefore needs a detection rate that grows with its error exposure εℓ_z *and with the number of nodes in the chain*. With d_z = 0, regenerability decays as exp(−ε Σ_z ℓ_z a_z): exponentially in total exposure. This is Eigen's error threshold with *selection replaced by detection* (in Eigen's single-peak case the critical rate scales with ln W0 / N ([Eigen 1971](https://doi.org/10.1007/bf00623322) (not read in full)); a later analysis warns that this inverse dependence on length is not general across fitness landscapes ([arXiv 1405.6411](https://pdf.arxiv.org/pdf/1405.6411) (not read in full))).

**Where selection enters.** If detection comes only from exercise, d_z = 1 − (1 − q_z)^{f_z}, where f_z is how often z is exercised and q_z is the chance that an exercise reveals damage. Frequency of use f_z helps only through q_z. In the cached architecture q_z = 0 for every documentation node, because work reads the stored artifact and never the derivation. Then d_z = 0 however often the capability is used, and debt → 1. That is the systematic effect asked about: it arises not from infrequent use but from use that does not *read* the foundation. Biology calls the analogue relaxed selection, the decay of traits once the selection that maintained them is removed ([Lahti et al. 2009](https://doi.org/10.1016/j.tree.2009.03.010) (not read in full)).

**When the bound does not hold.** Correlated errors (the product formula then understates survival or failure, depending on the sign of the correlation); damage that reveals itself; repair that introduces errors; and architectures with no cache, where foundations are exercised whenever capabilities are.

**Measured [S]** (`regen_maintenance.json`): predicted versus observed regenerable share across 12 conditions had mean absolute error 0.041, and 10 of 12 were within 0.05. Examples: stacked docs, ε 0.01, no maintenance: 0.144 predicted, 0.150 observed; re-grounded, ε 0.02: 0.624 and 0.646. The worst miss was stacked docs with d = 0.3 and ε 0.01 (0.549 predicted, 0.373 observed), which I attribute to nodes shared between closures and to repairs that change closures.

**Did capability measures register the decay? [S]** No. Net rate at generation 3 was 13.46 (ε 0) against 16.19 (ε 0.02) for stacked lineages, with debt 0 and 0.79 (`regen_dynamics.json`). I do not claim decay *raises* capability: the cost breakdown (`regen_costs.json`) shows the difference is in search cost, not in the cost of holding foundations (which was higher at ε 0.02), and the copying step changes the random stream, so I read this as trajectory noise. The safe statement is that conventional capability carried no signal of debt.

## 2. Estimating debt cheaply (Q2)

**[F].** While the stored artifacts exist, regenerability of the whole closure is decided by local checks: each node's word, multiplied out over its parts' stored artifacts, must equal the node, and the dependency graph must reach the ground without a cycle. By induction on the dependency order, all nodes locally consistent and acyclic ⇔ every element regenerable. Cost: Σ_{z∈cl} |doc_z|, linear. No expansion or reconstruction is needed. Once the artifacts are lost this shortcut disappears: then only expansion or rebuilding can tell.

**Measured [S]**, per lineage and snapshot (late generations, `regen_maintenance.json`):

| method | cost (symbol operations) | what it gives |
|---|---|---|
| sample of 10 elements, local closure checks | 80 to 120 | debt estimate, absolute error 0.03 to 0.065 |
| local check of every node | 105 to 283 | exact debt, and where it is |
| stored-hash comparison per node (idealized) | 18 to 50 | which nodes changed, not whether they still derive |
| expansion of every element to the ground | 202 to 2.7 × 10^8 | exact, exponential for stacked docs |
| rebuilding every element from the ground | 261,000 to 605,000 | the reconstruction itself |

This is the logic of storage auditing. Provable data possession samples random blocks so that a client can check possession without retrieving the data; with 1% corruption about 460 challenged blocks give 99% detection ([Ateniese et al. 2007](https://doi.org/10.1145/1315245.1315318) (not read in full); figures as reported in a later coding-theory analysis, [arXiv 1210.7756](https://arxiv.org/pdf/1210.7756) (not read in full)). Proofs of retrievability add error-correcting codes so that spot checks also guarantee recovery, which plain spot-checking cannot do for small corruption ([Juels and Kaliski 2007](https://doi.org/10.1145/1315245.1315317) (not read in full)). Disk scrubbing exists because latent sector errors go undetected until the sector is read ([Bairavasundaram et al. 2007](https://doi.org/10.1145/1254882.1254917) (not read in full)). My local-check result is incremental verification of a derivation graph; nothing about it is new.

## 3. Can ordinary work maintain foundations? (Q3, Q4)

Policies, all charged in full (`regen_maintenance.json`, stacked docs ε 0.02 unless noted):

| policy | debt | net rate | maintenance cost (10 gens) |
|---|---|---|---|
| none | 0.948 | 15.74 | 0 |
| check-on-use: each used generator's own step | 0.067 | 14.60 | 401,300 |
| derive-on-use: whole chain of each used generator | 0.000 | 14.59 | 414,900 |
| local audit of everything, each generation | 0.000 | 14.69 | 330,800 |
| random challenges, d = 0.3 | 0.600 | 14.78 | 177,300 |
| random challenges, d = 0.1 | 0.868 | 15.00 | 51,300 |

- Checking only the step that use touches left debt in the deeper chain (0.067 here, 0.088 at ε 0.01). Checking the whole chain of what is used, the von Neumann arrangement in which the description is both the instructions read for construction and the data that is copied ([von Neumann 1966, as summarized](https://wikipedia.com/wiki/Von_Neumann_universal_constructor) (not read in full)), removed debt completely.
- Derive-on-use was no cheaper than a full audit, because almost every retained generator is used (36.3 of 37.2 capabilities were used in the next generation, `regen_dynamics.json`). The model's review step already discards unused generators, so "only what is used" is nearly everything.
- **The cost is repair, not detection.** Checks cost a few hundred symbol operations per generation. Each repair was a ground search of about 12,500. Random challenges at d = 0.1 or 0.3 were cheap but left most of the debt in place, as the bound predicts for long chains.
- With re-grounded documentation (one-step derivations), every policy that checks used elements removed all debt and cost 1 to 2% of net rate.

**Was it worth it? [S]** (`regen_costs.json`). Maintenance costs every period; its benefit comes only after a loss. Break-even loss rates per period (40 periods per generation, 20-period recovery window):

- stacked, ε 0.02, against naive recovery from documentation alone: 0.0128; against recovery that then searches for the rest: 0.0706
- stacked, ε 0.01: 0.0117 and 0.0197
- re-grounded, ε 0.02: 0.0368 and 0.0409

Unless artifacts are lost at least about once every 14 to 85 periods, it is cheaper to carry the debt, keep measuring it (section 2), and repair when a loss happens.

## 4. Challenging the loss ablation itself

The earlier loss tests rebuilt only what the surviving documentation could derive, and read the result as lost capability. Separating the representation from the capability (stacked, ε 0.02, no maintenance; `regen_maintenance.json`):

| recovery strategy after artifact loss | share of old basis rebuilt | net rate in window |
|---|---|---|
| no loss | 1.00 | 14.91 |
| documentation only (the earlier measure) | 0.076 | 8.81 |
| documentation, then search seeded by survivors | 0.681 | 12.48 |
| method kept, everything else lost | 0 | 8.84 |
| fresh start, same window, all costs counted | 0 | 7.19 |

Losing 92% of a particular representation cost 16% of capability once recovery was allowed to find the same elements, or substitutes, by search. The earlier measure was close to the method-only baseline, which shows it was measuring the loss of a *representation*. Strong recovery and equal-resource fresh starts belong in every such test from now on.

## 5. Which foundations can disappear (do not assume preservation is good)

At generation 8 (stacked, ε 0; `regen_dynamics.json`), of 88.7 documented nodes per lineage:

- **42.8 (48%) are needed by no current capability**: safe to delete outright.
- **31.2 of the 45.8 needed nodes (68%)** can be deleted and every element that depended on them re-found by search within budget: *reconstructible from alternatives*.
- **14.7 (32% of needed)** are *indispensable within the search budget*: deleting them makes some element unrecoverable after artifact loss.

With re-grounded documentation, 47.5 of 48.7 needed nodes were reconstructible and 1.2 indispensable. *Every* documentation node is indispensable only conditionally: it matters only if the artifacts are lost or the ground is reinterpreted, never during ordinary work. My test of conditions on the future (old versus new task distribution) found almost no difference (0.67 capabilities used only under the new distribution), so this world cannot show foundations that matter only under particular futures. That remains **[H]**.

## 6. Unpredictable change: does debt warn before capability does? (Q5)

96 runs per shock type, shock time drawn from generations 4 to 7 (`regen_dynamics.json`). Outcome: first post-shock net rate over the pre-shock rate.

| predictor at the generation before the shock | artifact loss | change of task distribution |
|---|---|---|
| exact debt | ρ = −0.471 (p = 1.3e-6) | ρ = −0.042 (p = 0.69) |
| sampled debt (10 elements) | ρ = −0.473 (p = 1.2e-6) | ρ = −0.034 (p = 0.75) |
| net-rate trend | ρ = −0.045 (p = 0.66) | ρ = 0.043 (p = 0.68) |
| net-rate level | ρ = −0.334 (p = 0.0009) | ρ = −0.018 (p = 0.86) |

Debt is an early warning for one failure mode, the one in which artifacts have to be regenerated, and only there. The cheap sample works as well as the exact count. The level correlation for artifact loss reflects that higher-debt runs also had higher pre-shock rates, not that capability measures carry information about debt.

## 7. Capabilities that strengthen later acquisition (Q6)

Four task distributions in sequence, 4 generations each, 6 seeds (`regen_dynamics.json`). First-generation net rate after each shift:

| shift | experienced | fresh | basis kept, method reset | method kept, basis reset |
|---|---|---|---|---|
| 1 | 15.60 | 13.03 | 14.97 | 12.64 |
| 2 | 15.39 | 10.27 | 16.29 | 11.41 |
| 3 | 15.74 | 11.58 | 16.75 | 11.29 |

Acquired capabilities transfer (experienced over fresh 1.20, 1.50, 1.36). But the advantage did not grow steadily, new elements per first generation were the same as for fresh lineages (6.8 to 8.7 against 6.7 to 8.7), and the lineage that kept its basis but reset its search method did *better* than the experienced lineage (mean over 4 generations at the third shift: 18.25 against 15.21). The transferable thing is the inherited basis. The inherited method was neutral to harmful. No evidence that acquisition strengthened later acquisition beyond adding tools.

## 8. Rebuilding from smaller fragments (Q7)

**[F].** If a random share f of documentation nodes survives and an element needs its whole closure, the expected recovered share is mean_e f^{|cl(e)|}. With r independent derivations of closure c: 1 − (1 − f^c)^r. Single-step derivations give f.

**[S]** (`regen_dynamics.json`). The formula fitted: stacked, generation 4, f = 0.25: observed 0.029, predicted 0.028. Mean closure grew from 4.7 to 10.7 nodes (ε 0) between generations 2 and 8, so **stacked lineages became less able to rebuild from fragments as they matured**. Re-grounded documentation stayed at about f. When survivors seeded a search, the stacked lineages recovered 0.48 to 0.75 of their basis at f = 0.1 to 0.5 at every generation, and re-grounded ones 0.94 to 0.97 at f = 0.25, flat over generations. A lineage did not become able to reconstruct itself from progressively smaller fragments. What regenerates it from a fragment is the fragment plus the search method plus the ground, not the fragment alone.

## 9. Maintaining each other without circular trust or common dependencies (Q8)

Two independent lineages with derive-on-use maintenance; when a node fails its check, repair comes from the lineage's own ground search, or from the partner (`regen_dynamics.json`):

| repair source | maintenance cost | false accepts | copied partner nodes | debt | net rate |
|---|---|---|---|---|---|
| own ground search (stacked) | 330,500 | 0 | 0% | 0 | 15.46 |
| partner sends a ground word, receiver multiplies it out | 215,400 | 0 | 0% | 0 | 13.94 |
| partner's chain copied without a check | 184,600 | 2.17 per lineage | 29.7% | 0.074 | 15.58 |
| own ground search (re-grounded) | 455,400 | 0 | 0% | 0 | 14.55 |
| partner, checked (re-grounded) | 336,100 | 0 | 0% | 0 | 14.62 |

Checked help from an independent partner cut maintenance cost by 35% (stacked) and 26% (re-grounded) with no false accepts and no shared dependencies. The repaired node is a ground word, which depends on nothing the partner holds, and the receiver verifies it against its own stored artifact. That removes circular trust **[F]**. Trusting help was cheaper but imported broken chains and made 30% of the closure a copy of the partner's. For stacked lineages, checked help lowered net rate (13.94 against 15.46), because expanded ground words are long and cost more to hold. The mechanism works; its value depends on how verbose the received certificate is.

## 10. Prior art and novelty

Nothing formal here is new. The decay model is Eigen's error threshold with detection standing in for selection. The selection argument is relaxed selection. Cheap detection is storage auditing and scrubbing, and the local-consistency induction is incremental verification. Derive-on-use is von Neumann's arrangement, in which the description is used both as instructions and as data. Self-stabilization ([Dijkstra 1974](https://doi.org/10.1145/361179.361202) (not read in full)) is the closest notion of "returning to a legitimate state from any state". My lineages are not self-stabilizing in that sense: they return to regenerability only through checks and repairs that someone pays for. Cumulative culture models predict maladaptive skill loss when imitation is imperfect and the pool of learners shrinks ([Henrich 2004](https://doi.org/10.2307/4128416) (not read in full)), with an archaeological dispute over whether Tasmania is an example. Genetic redundancy theory ([Nowak et al. 1997](https://doi.org/10.1038/40618) (not read in full)) bears on section 8's redundancy formula; I did not check it.

What may be worth keeping, as framing only:
1. The distinction between frequency of use and whether use *reads* the foundation.
2. "Detect eagerly, repair lazily": while artifacts exist, debt is cheap to measure and usually cheaper to carry than to pay down.
3. Loss tests must separate the loss of a representation from the loss of a capability, with strong recovery and equal-resource fresh starts as baselines.

## 11. Limits

One finite world (S7 permutations); copying error is the only form of damage; repair is always a ground search or a partner's ground word; 6 seeds; recovery windows of 20 periods; "indispensable" means within the search cap; no test of correlated damage. The model's review step deletes unused generators, which makes "maintain what is used" nearly equivalent to "maintain everything" and may not hold elsewhere.

## Files

- `regen_maintenance.json`: maintenance policies, debt prediction, estimator costs, loss tests
- `regen_dynamics.json`: shocks, sequential shifts, fragments, mutual repair, foundation classes
- `regen_costs.json`: cost breakdown by error rate and maintenance break-even
- `regen-under-use-code.py`: the code of these runs (needs the earlier `regen_base.py` and the Lineage2 cell)
