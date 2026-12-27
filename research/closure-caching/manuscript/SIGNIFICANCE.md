# Does the uniqueness theorem reveal a general principle? Gap assessment (working note, 2026-12-24; published openly 2026-12-26)

**Verdict: no new principle and no concrete gap.** The uniqueness theorem (Lemma 8.7) is a sequential instance of a classical fact about completely mixed games. Uniqueness of optimal retention is special to the incidence structure of projective geometries, not a general law of how limited resources should be allocated. I found no previously unresolved problem outside closure caching that the machinery solves. Its one genuine computational benefit is modest. No model was built and no experiment was run; the manuscript's claims are unchanged.

## 1. Is the equalizing adversary with a unique optimal retention strategy a general principle?

It is a known one.
- **The classical fact.** In a completely mixed matrix game, one in which every optimal strategy of each player has full support, the matrix is square and nonsingular, and each player has a unique optimal strategy ([Kaplansky 1945](https://doi.org/10.2307/1969164); see also [Shapley and Snow 1950](https://doi.org/10.1515/9781400881727-004); neither read in full).
- **What Lemma 8.7 adds.** It applies this node by node, through backward induction on the request tree:
  - the equalizing adversary is the full-support optimal strategy;
  - the nonsingular point-hyperplane incidence matrix is what forces uniqueness within each block.
- **Decision theory.** The equalizing adversary is a least-favourable prior, and the optimal hedge is the Bayes response to it. Equalizer rules and least-favourable priors are standard in Wald's minimax decision theory.
- **What is specific to this paper:**
  - that the least-favourable prior is the jump chain of a q-weighted clock race;
  - that the forced response is its last-finisher probability.

## 2. Does optimality uniquely determine how limited representational resources should be distributed?

**Only under strong symmetry.** Uniqueness needs both of the following:
- **(a)** the adversary's optimal strategy is completely mixed at every reachable situation;
- **(b)** the incidence between requests and retained states is nonsingular.

**It fails in general.** For paging with more than k + 1 pages, PARTITION ([McGeoch and Sleator 1991](https://doi.org/10.1007/BF01759073)) and EQUITABLE ([Achlioptas, Chrobak and Noga 2000](https://doi.org/10.1016/S0304-3975%2898%2900116-9)) are different algorithms, both attaining the optimal ratio H_k. Neither paper has been read in full here. More broadly, minimax strategies in online learning and in metrical task systems are typically not unique.

**The answer.** No: optimality determines the allocation uniquely only in highly regular structures such as projective geometries.

## 3. Can the link between geometry and optimal randomized retention be generalized beyond matroids?

**Not in any way that yields new instances.**
- **What the proofs of Sections 3 to 6 need** is a product of components with uniform kills, in which each request removes a fixed number of the alive states of its component (§9.1 of the manuscript).
- **Which structures have this at every depth.** Repeated contraction must keep the incidence structure uniform. That is the regularity that classical characterizations single out as projective spaces among symmetric designs ([Dembowski and Wagner 1960](https://doi.org/10.1007/bf01236976); not read). We have not proved that uniform kills at every depth force a projective geometry, and do not claim it. We know of no example outside points and projective geometries.
- **"Information geometry" does not apply.** The geometry here is incidence geometry. No statement about information geometry in the Fisher-metric sense follows, and none is claimed.

## 4. The strongest unresolved problem the machinery could plausibly address

**Outside closure caching: none found.** Each candidate fails a hypothesis of the machinery (`GENERALITY.md` §3):
- the exact randomized ratio of uniform metrical task systems;
- the randomized k-server problem;
- generalized k-server on uniform metrics;
- structured paging variants.

**Inside closure caching, in order of strength:**
1. Conjecture 8.1 for three or more blocks.
2. Problem 8.10: whether optimal algorithms may be taken span-respecting. A yes would make R = 1 + g equivalent to the conjecture for all algorithms.
3. Hypermodular but non-modular matroids, and graphic matroids, where Θ(log m) for general graphs is open (STRUCTURE §5).

These are genuine open problems, but they are internal to the paper.

## 5. Comparison with established theory

| Area | Counterpart here | Status |
|---|---|---|
| Minimax theory | Uniqueness of optimal strategies in completely mixed games; equalizer rules; least-favourable priors | Lemma 8.7 is an instance |
| Optimal experimental design | The Kiefer-Wolfowitz equivalence theorem: a design is optimal exactly when the variance function attains its maximum on the support ([Kiefer and Wolfowitz](https://doi.org/10.1007/978-1-4615-6660-1_5); not read) | Same equalization principle; no new consequence |
| Online learning | Minimax regret and equalizing strategies; multiplicative weights on simplices | No exact-ratio content transfers |
| Randomized online optimization | Yao's principle; linear programs over histories (Lund and Reingold, SODA 1994); free re-placement relaxations (Fiat et al., Theorem 4) | Theorems 4.1, 6.2 and 8.8 are instances |
| Information geometry | Fisher metric on statistical manifolds | Not related, despite the word "geometry" |
| Discrete choice | Williams-Daly-Zachary theorem; Hessian of the expected maximum | Proposition 8.2 is an instance (§9.1) |

## 6. Is there an actual computational advantage?

**There is one modest gain: computing the optimal policy.**
- **Without the race.** The history-tree linear program has a variable for every request history, and that number grows super-exponentially with the rank.
- **With the race.** The clock race replaces it with a recursion over the Π_b (k_b + 1) residual-rank vectors, together with an n-state Markov chain. For a fixed number of blocks this is polynomial in the ranks.
- **What kind of gain.** This is a real algorithmic simplification, but of a standard kind: it is a dynamic program on a symmetry quotient.

**The gain in performance is limited.**
- **For PG(m, q):** randomization improves on the deterministic ratio m by at most the factor q/(q − 1), which is 2 over GF(2), because H_m^{(q)} = (1 − 1/q)(m + Σ_{j ≤ m} 1/(q^j − 1)).
- **For direct sums of many small blocks:** the gain is large, Θ(k + log t) against m, but that regime is close to paging.

**What this does not support.** No claim of an advantage for intelligent systems in general.

## Outcome

There is no concrete mathematical gap, so the direction is closed. The manuscript is unchanged apart from the review guide and a status table that classifies its results.
