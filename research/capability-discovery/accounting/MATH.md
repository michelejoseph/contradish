# When can acquired representations make later discovery cheaper?

Part of the offline accounting study (`../census/PROTOCOL_ADDENDUM_2.md`, section 7). Public. Every claim carries one of four labels: **identity** (true by the definitions), **known** (cited), **restatement** (a known result in other words, original cited), or **not found in search** (a search was run and no statement of it was found; this is not a claim of novelty). Checks for P1, P3 and P4 are in `math_checks.py`, output in `math_checks_output.txt`. Verification by a separate agent is recorded in `VERIFICATION.md`.

## Setup

A system faces a sequence of problems t = 1, …, H. Before problem t it holds a representation state L (a library, prior, heuristic set or learned model). Solving problem t with state L costs c_L(t) ≥ 0, including retrieval from L, checking the answer, and the per-period storage and maintenance of L (charged into c_L(t) so that the protocol's Store component is counted). Moving from L_{k−1} to L_k (the k-th acquisition) costs a_k ≥ 0, including search that failed, construction, training, consolidation and verification of candidates. The frozen baseline keeps L_0 throughout. All costs are in one computational unit; human labor is a separate ledger and is not modelled.

Two readings of "later discovery gets cheaper" must be kept apart:

- **(R1) Counterfactual.** For the same later target, discovery with the earlier acquisitions costs less than without them. This is claim C in the protocol.
- **(R2) Absolute.** Later discoveries cost less than earlier ones did.

(R1) can hold while (R2) fails, because later targets are usually harder (P3).

## Identity 0: net savings

If acquisition k happens before problem t_k, then over the horizon

NS(H) = Σ_t [c_{L_0}(t) − c_{L(t)}(t)] − Σ_k a_k,

where L(t) is the state in force at problem t. **Label: identity.** It is the accounting framework of the protocol written out, and is analogous to the bookkeeping of amortized analysis ([Tarjan 1985](https://doi.org/10.1137/0606031) (not read in full)), with acquisitions as deposits; it is a plain sum, not a potential argument. It is a number only when the frozen cost c_{L_0}(t) is finite at matched correctness; when the frozen system fails a task, its cost is censored and the identity must be read with the protocol's brackets (section 5). It asserts nothing about when NS(H) > 0, and it is not presented as a law.

## P1: no reduction on a uniform target

**Statement** (corrected after verification). Suppose the next target is uniformly distributed over N candidates, independently of the current state L, of the history and of the strategy's own randomness. Suppose the only way to test a candidate is a verifier query of unit cost, and discovery requires a verified "yes". Then every strategy that always finds the target, deterministic or randomized, adaptive or not, has expected cost **at least** (N+1)/2, with equality exactly for strategies that never query a candidate twice, whatever L contains. If consulting L costs anything, the library's net effect on this discovery is negative.

**Proof.** A verifier query returns only "yes" or "no", and the search stops at the first "yes". So a deterministic strategy is fully described by the sequence it would query while every answer is "no". Without repeats that is a permutation π, and the cost is the target's position in π. For a uniform target independent of π, the expected position is (1 + … + N)/N = (N+1)/2; repeated queries only add cost. A randomized strategy is a distribution over such sequences that is independent of the target, so its expected cost is an average of these values. The state L can influence only which sequence is chosen. Any positive retrieval cost is added on top. ∎

If identifying the target is enough (after N − 1 "no" answers the last candidate is known without a query), the optimum is (N+1)/2 − 1/N; the statement uses the verified-"yes" convention.

**Check.** Every permutation for N ≤ 7 (exact rationals).

**Label: known.** This is a special case of the no-free-lunch theorems for search and optimization ([Wolpert and Macready 1997](https://doi.org/10.1109/4235.585893) (not read in full)). It is also the limitation that OOPS states for itself: earlier tasks help only if they are related to later ones, and uniformly random problems gain nothing ([Schmidhuber 2004](https://doi.org/10.1023/B:MACH.0000015880.99707.b2)).

**Consequence** (the first version was withdrawn). The first version said that dependence between the acquired state and the next target is necessary for (R1). The verifier gave a counterexample, now in `math_checks.py`. Targets are drawn independently from a fixed non-uniform distribution (1/2, 1/4, 1/8, 1/8). The frozen order is fixed. A library that orders candidates by their frequency in three past targets is independent of the next target, yet it lowers expected cost from 25/8 to 1047/512 ≈ 2.04. The no-help result comes from uniformity, which makes every frozen order already optimal, not from independence. The corrected condition: **a library can lower expected discovery cost only if the frozen search order is not already optimal for the distribution of targets, and the library carries information about that distribution.** Under a Bayesian reading in which the distribution is unknown, past and future targets are dependent and the original wording holds, but only under that assumption. The statement covers black-box (verifier-only) search; a solver that reads the task specification can save computation in other ways.

## P2: the Levin-search form of the condition

**Statement** (corrected after verification). Under Levin-style search with a prior P_L over programs, a verifiable solution p with run time t_L(p), including verification, is found within time on the order of t_L(p)/P_L(p), up to a constant factor for time-sharing. A library changes both the prior and the run time (library calls alter t). The **bound** on the (k+1)-th discovery improves if min_p [t_{L_k}(p)/P_{L_k}(p)] plus the cost of consulting the library is below min_p [t_{L_0}(p)/P_{L_0}(p)], with both minima over solving programs. Because these are upper bounds, and the first solution found may be another program, this is a sufficient condition for a better bound, not a characterization of the actual cost. The first version said "exactly when", which overclaimed.

**Label: restatement** of Levin search and of OOPS's incremental use of it ([Schmidhuber 2004](https://doi.org/10.1023/B:MACH.0000015880.99707.b2)), where earlier solutions shift the prior on later programs. In Kolmogorov terms, the relevant quantity is t·2^{K(p|L)}, not conditional description length alone. Two known limits frame it. Hutter's algorithm is at most a factor of 5, plus a huge additive constant, slower than any program whose correctness and time bound are provable in the formal system used ([Hutter 2002](https://doi.org/10.1142/S0129054102001199) (not read in full)); for such programs, recursive savings live in the constant factors and additive constants. Blum's speed-up theorem shows that some computable functions have no fastest program at all ([Blum 1967](https://doi.org/10.1145/321386.321395) (not read in full)), so "keep improving" is possible in principle for some problems, though not effectively in general.

## P3: a sufficient construction, and why (R1) does not imply (R2)

**Construction.** Alphabet of b symbols. The level-k target w_k has length 2^k and is the concatenation of two level-(k−1) targets (here w_{k−1}w_{k−1}). The frozen system enumerates strings by length. The adaptive system keeps every target it has found and searches ordered pairs from its library L_{k−1} = alphabet ∪ {w_1, …, w_{k−1}}. Verifying a candidate of length n costs n. Maintenance costs the library's total length once per level.

**Costs** (corrected after verification). Adaptive marginal cost is at most (b + k − 1)^2 · 2^k (every pair tried, each of length at most 2^k) plus maintenance. Frozen marginal cost is at least Σ_{l<2^k} l·b^l + 2^k, the cost of verifying every shorter string at its own length plus the target. That is the frozen best case, and here also the actual cost, since a^{2^k} is the first string of its length. The first version charged every shorter string at the full length 2^k, which overcounts, and so it was not a valid lower bound. For b = 2 and k = 1 to 4: adaptive 10, 40, 136, 416; frozen 4, 38, 1,546, 917,522. So:

- the adaptive marginal cost **rises** with k: (R2) fails;
- its ratio to the frozen cost falls towards 0: (R1) holds, and increasingly so;
- cumulative net savings, including every acquisition and maintenance cost, are −6 and −8 at levels 1 and 2, turn positive at **level 3** (not level 2, as first stated), and then grow without bound.

The frozen comparator is a length enumerator, not the protocol's matched baseline. The matched baseline, the same pair search with acquisition switched off, never finds w_k for k ≥ 2. A different frozen enumerator (for example, one that tries doublings) would find these targets cheaply. So the size of the saving depends entirely on the choice of frozen baseline, which is assumption (i) below.

**Check.** Exact integers for b = 2, k = 1, …, 12 (`math_checks.py`), with the corrected values asserted.

**Label: restatement.** It is the logic of OOPS's Towers of Hanoi curriculum and of DreamCoder's library bootstrapping, reduced to a counting example. It is included because it shows exactly which assumptions make D possible: (i) a curriculum whose difficulty grows, chosen so that each target decomposes into earlier ones; (ii) a cheap verifier; (iii) a library small enough that pairwise retrieval stays polynomial. All three are supplied by the designer of the curriculum, not discovered by the system.

## P4: on a stationary task distribution, cost-reducing acquisitions have summable savings

**Statement.** Let problems be drawn from a fixed distribution with finite expected frozen cost C_0. Let acquisitions never raise expected cost, so C_0 = c_0 ≥ c_1 ≥ c_2 ≥ … ≥ 0, where c_k is the expected cost per problem with L_k. Let each acquisition cost at least a > 0, and let H problems remain after it. Then:

1. the number of acquisitions whose saving over H problems exceeds their cost satisfies #{k : H(c_{k−1} − c_k) > a} ≤ C_0 H / a;
2. the total net value of all acquisitions is at most H·C_0 − Σ_k a_k;
3. for any δ > 0, at most C_0/δ acquisitions save δ or more per problem.

Here H is the largest number of problems remaining after any acquisition, and c_k includes retrieval and maintenance.

**Proof.** The per-problem savings Δ_k = c_{k−1} − c_k are non-negative and telescope: Σ_{k≤K} Δ_k = C_0 − c_K ≤ C_0 for every K. If m acquisitions each had Δ_k > a/H, their savings alone would sum to more than m·a/H, so m < C_0 H/a, which gives (1). Part (2): the net value is Σ_k (HΔ_k − a_k) ≤ H Σ_k Δ_k − Σ_k a_k ≤ H C_0 − Σ_k a_k. Part (3) is the same counting argument with threshold δ. ∎

**The monotonicity assumption is needed** for (1) and (3), as the verifier showed. If costs alternate C_0, 0, C_0, 0, …, alternately breaking and repairing, then 200 of 400 acquisitions are individually "worthwhile" against a bound of 142.9. Part (2) survives, because the signed sum still telescopes.

**Check.** 20,000 random monotone instances with exact rationals, plus the non-monotone counterexample (`math_checks.py`).

**Label: not found in search, and elementary.** The bound is a direct consequence of telescoping. Searches for it (amortized analysis, the utility problem, lifelong learning) found the empirical phenomenon but not this statement; I do not claim novelty for it. The empirical precedent is the **utility problem** of explanation-based learning: learned control rules that each helped could slow the problem solver as their matching cost grew ([Minton 1990](https://doi.org/10.1016/0004-3702(90)90059-9) (not read in full)). AM's stall, which Lenat and Brown attributed to its inability to discover new domain-specific heuristics, is a historical instance of discovery running out ([Lenat and Brown 1984](https://doi.org/10.1016/0004-3702(84)90016-X) (not read in full)).

**What P4 does and does not say** (corrected after verification). On a stationary distribution with bounded frozen cost, per-problem savings from cost-reducing acquisitions are **summable**: only finitely many can be large, and they tend to zero. That is diminishing returns in the per-problem sense. It is not a claim that savings decline step by step: a large saving can come late (for example 1, 1, 1, 87). It does not say savings stop. Part (1) adds that, with a finite horizon and a positive acquisition cost, only finitely many acquisitions pay for themselves. Applying P4 to discovery itself, treating the "find the next representation" problems as a stationary stream, is an **assumption**, not a property shown here: the next discovery problem depends on the library held.

## When diminishing returns can be avoided

Corrected after verification. Two senses must be separated: per-problem savings shrinking, which is part (3), and acquisitions failing to pay for themselves, which is part (1).

| Assumption removed | Per-problem diminishing returns, part (3) | Acquisitions paying for themselves, part (1) | Example |
|---|---|---|---|
| bounded frozen cost C_0 (stationarity) | avoidable: savings can grow without bound when later problems are harder | avoidable | P3; OOPS's growing curriculum |
| finite horizon H | **not avoided**: (3) does not involve H | the bound becomes vacuous; any positive saving eventually repays its cost | an unbounded deployment |
| positive acquisition cost a | **not avoided**: (3) does not involve a | every acquisition is worthwhile | no real system |
| acquisitions never raise cost | the counting bounds (1) and (3) no longer hold; only the total-value bound (2) survives | same | the utility problem (Minton 1990) |

So per-problem diminishing returns can be avoided only by removing stationarity: a task stream whose frozen cost grows, for example by decomposing into earlier results. An unbounded horizon or free acquisition makes more acquisitions worthwhile, but does not stop per-problem savings from shrinking. A finite experiment on a growing curriculum can show savings that do not diminish over the measured range, as P3 does for 12 levels. No finite experiment can show that they never diminish. On a fixed benchmark, which is a stationary distribution with bounded cost, part (3) applies.

## Withdrawn or not claimed

- **Withdrawn:** P1's original consequence, that dependence is necessary (counterexample above); P2's "exactly when"; P3's frozen figure as a lower bound and its "positive from level 2"; and the claims that an unbounded horizon or free acquisition avoid per-problem diminishing returns.
- No "law of recursive discovery" is stated. Identity 0 is bookkeeping; P1 and P2 are known; P3 is a restatement; P4 is elementary.
- Retrieval cost growing with library size (the m^d term of a depth-d search over a library of m items) is treated as known through the utility problem, not proved here.
