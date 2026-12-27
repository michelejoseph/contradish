# Closure caching on modular matroids: the dynamic packing value, a race of independent clocks, and why the ratio is a long-run average

**Working note, 2026-12-24; published openly 2026-12-26.** Michele Joseph. This note extends `../exact-ratio/PAPER.md`, which is unchanged and fully consistent with it: PAPER.md is the single-block case. It also resolves Conjecture 3.3 of `../structure/STRUCTURE.md`, whose text is unchanged; corrections to it are listed in §7 and in `../structure/CORRECTIONS-2026-12-24.md`.

## 0. Results

The setting is closure caching with cache rank m on a modular matroid N of rank m + 1. Such an N is a direct sum of *blocks*: projective geometries PG(k − 1, q) (lines with ℓ points are k = 2, q = ℓ − 1; non-Desarguesian planes included), and points (k = 1).

1. **The single-segment game is solved exactly.** Its value equals the dynamic packing value V. It is attained by an online whose transport cost equals its miss mass. This proves the identity behind Conjecture 3.3: for every modular N, the history-tree LP value equals V.
2. **V has a closed probabilistic form (Theorem B).** Give each block an independent clock that removes one unit of its residual rank r at rate β(r) = [r]_q / q^{r−1}. Then:
   - V(x) is the expected time until one unit remains in total;
   - the optimal online's mass on the hyperplanes deficient in block b is the probability that block b holds the last unit.
3. **Conjecture 3.3 is false as a statement about the competitive ratio.**
   - **Why the old argument fails:** in a direct sum, every new segment must begin in the block left deficient by the previous segment. So the adversary cannot restart each segment from its best block.
   - **The correct quantity:** the competitive ratio is a long-run average, 1 + g, where g is the stationary average of V over a Markov chain on blocks.
   - **Smallest counterexample, PG(2,2) ⊕ point:** the ratio is at most 2.10238 by a fully proved bound, against the conjectured 1 + max V = 47/21 = 2.23810. Its exact value is 554/273 = 2.02930.
4. **Strongest general theorem.** For every modular N, 1 + g ≤ R(N) ≤ 1 + μ, where μ is a maximum cycle mean of V over block transitions.
   - **Both bounds are equalities when all blocks are isomorphic.** That covers PG(m, q), Boolean (paging with n = k + 1), and t copies of PG(k − 1, q).
   - **Equality R = 1 + g holds whenever the long-run hedge is monotone.** For a given matroid this is a finite check. It passed in exact rational arithmetic for all 339 configurations tested (217,816 transitions, no exceptions).
5. **Novelty.** No exact randomized ratio for this family of metrical service systems was found (§8).

## 1. Model and reduction to residual ranks

**The model.**
- **Segments.** Requests fall into greedy segments, each spanning a hyperplane, and the offline optimum pays exactly 1 per segment (r(S_1) + s − 1; STRUCTURE T2.2, valid for hypermodular N).
- **The online.** Within a segment the online holds a probability distribution y on hyperplanes containing the current span U. A request e outside U makes it pay the miss mass y(hyperplanes not containing e), plus any further transport needed to reach its new distribution. Distinct hyperplanes are at distance 1 (uniform metric), so transport cost is total-variation distance.

**Block coordinates.** Write U = ⊕ U_b and x_b = k_b − r(U_b) for the residual rank of block b.
- Hyperplanes containing U are pairs (b, H) with H a hyperplane of block b containing U_b. There are [x_b]_q of them for block b.
- For an element e in block i outside U_i, exactly [x_i − 1]_q of block i's hyperplanes contain e. All hyperplanes of other blocks contain e.
- So a request in block i misses a fraction a_i(x_i) = q_i^{x_i − 1} / [x_i]_{q_i} of the mass on block i, and the new state is x − e_i.
- The segment ends when Σ x = 1. The single remaining hyperplane is then deficient in the block b with x_b = 1, the block "holding the last unit".

**Lemma 1 (reduction by counting).** The free-re-placement game (transport cost charged only for misses) has value V(x) depending only on x. It satisfies

V(x) = min over w in the simplex on blocks of max over i of [w_i a_i(x_i) + V(x − e_i)],  with V = 0 when Σx = 1.

*Proof.*
- **Upper bound.** Let the online spread block mass w_b uniformly over block b's [x_b] hyperplanes. Every element outside U_i in block i then misses exactly w_i a_i.
- **Lower bound.** Let the adversary choose block i with some probability and then a uniform element of E_i − U_i. Every hyperplane of block i containing U_i then misses with probability a_i. This uses only the counts above, so no transitivity of automorphisms is needed and non-Desarguesian planes are covered.
- **Equality.** The two block-level games have the same value by the minimax theorem applied stage by stage. ∎

**Minimax form.** The minimax value at x is the smallest λ ≥ max_i V(x − e_i) with Σ_i (λ − V(x − e_i)) / a_i ≥ 1. Equalization at the level λ is possible only if λ ≥ every continuation value; the exact checks in §5 also test that this never binds.

## 2. Lower bound without the sketched lemma (replaces STRUCTURE L2.3)

**Theorem A.** For hypermodular N, any adversary strategy in the free-re-placement game lower-bounds every online algorithm, segment by segment and including the forced transitions between segments.

*Proof.* Insert R repetitions of a basis b_1, ..., b_u of the current span U immediately before each new element; the offline optimum pays nothing for them.
1. **During a cycle.** If the online's flat F does not contain U at the start of a cycle, then some b_j is outside F when it is requested, and serving it costs at least 1.
2. **If the online pays nothing in the last cycle.** Then F contained U at its start and was changed only by dropping elements, which costs 0. So F ⊆ F' for some flat F' of rank at most m containing U, hence contained in a hyperplane H ⊇ U.
3. **The bound on the new element.** In case 2, the next element e misses with probability at least x(E − H) ≥ min over H ⊇ U of x(E − H). Otherwise the online already paid at least 1 ≥ that probability.
4. **Summing.** Charging each step this way and summing gives the free-re-placement value for every step.
5. **Segment boundaries.** Repeating the basis of the completed hyperplane forces the online to hold it, so the first element of the next segment costs exactly 1.
6. **Averaging.** Yao's principle finishes the proof. ∎

## 3. A race of independent clocks (closed form for V and its hedge)

Let β_b(r) = 1 / a_b(r) = [r]_{q_b} / q_b^{r−1} = 1 + q^{−1} + ... + q^{−(r−1)}, and B(x) = Σ_b β_b(x_b).

**Theorem B.** Consider independent clocks, one per block. Block b's residual rank falls from r to r − 1 after an exponential time of rate β_b(r). Let F_b be the time block b reaches 0, and let S(x) be the time at which Σ x first equals 1. Then:
- **(i)** V(x) = E[S(x)], and V satisfies the linear recursion V(x) = (1 + Σ_b β_b(x_b) V(x − e_b)) / B(x);
- **(ii)** V(x) ≥ V(x − e_b) for every b (monotonicity);
- **(iii)** the optimal hedge puts mass w_b(x) = β_b(x_b)(V(x) − V(x − e_b)) on block b, and w_b(x) = P(F_b > max_{c ≠ b} F_c), the probability that block b holds the last unit;
- **(iv)** along every request path the online's total misses equal V(x_0). So the hedge equalizes, and V(x_0) is the exact value of the free game.

*Proof.*
1. **E[S] satisfies the linear recursion.** Condition on the first event (memorylessness). Call this function V*.
2. **(ii).** Couple x and x − e_b by giving block b an extra initial holding time. Every block's residual under x then dominates that under x − e_b at all times, so S(x) ≥ S(x − e_b) pathwise.
3. **V* is the minimax value.** By (ii) the weights β_b(V*(x) − V*(x − e_b)) are non-negative, and they sum to 1 by the recursion. So V* is a water level at or above every continuation value, and by the minimax form of Lemma 1 it is the value. This gives (i).
4. **The hedge satisfies the probability's recursion.** Subtract the recursion at y = x − e_b from the recursion at x to get B(x) D_b(x) = Σ_{i ≠ b} β_i(x_i) D_b(x − e_i) + β_b(x_b − 1) D_b(x − e_b), where D_b = V(x) − V(x − e_b). Multiplying by β_b(x_b) shows that w_b obeys w_b(x) = Σ_i (β_i / B) w_b(x − e_i), the recursion obeyed by P(b holds the last unit).
5. **The two agree on the boundary Σx = 2.** If x = 2e_c, both are the indicator of c. If x = e_c + e_d, both equal 1/2, because β(1) = 1 for every block. This proves (iii).
6. **(iv).** A request in block i costs w_i a_i = V(x) − V(x − e_i), and these telescope along any path. ∎

**Theorem C (the single-segment hedge is monotone).** For every transition x → x − e_i, the per-hyperplane mass p_b = w_b / [x_b]_{q_b} does not decrease on surviving hyperplanes. Hence the transport cost equals the miss mass, and the exact single-segment value with transport is V.

*Proof.*
- **Another block (b ≠ i).** Removing block i's top holding time makes F_i pathwise smaller, so P(F_b > max_{c ≠ b} F_c) does not decrease.
- **The requested block itself (b = i).** Let M = max_{c ≠ b} F_c, which is independent of block b. Write F^{(r)} for block b's time from residual r to 0, with survival function S_r(t). Then F^{(r)} = h + F^{(r−1)}, where h is exponential with rate β(r). We need P(F^{(r)} > M) ≤ ([r]_q / [r − 1]_q) P(F^{(r−1)} > M). It suffices to show S_r(t) ≤ c S_{r−1}(t) for every t, with c = [r]_q / [r − 1]_q = q β(r) / β(r − 1).
  1. Write S_r(t) = S_{r−1}(t)(1 + ρ(t)), with ρ(t) = ∫_0^t e^{−β(r)(t − u)} f(u) du / S_{r−1}(t), where f is the density of F^{(r−1)}.
  2. Differentiating gives ρ' = z(1 + ρ) − β(r) ρ with ρ(0) = 0, where z = f / S_{r−1} is the hazard rate of F^{(r−1)}.
  3. F^{(r−1)} contains a rate-1 exponential term (the last level, since β(1) = 1), so z ≤ 1.
  4. Hence ρ' ≤ 1 − (β(r) − 1) ρ, and Grönwall's inequality gives ρ < 1 / (β(r) − 1) = q / β(r − 1) = c − 1. ∎

**Corollary.** For every modular N, the history-tree LP value of STRUCTURE.md §3 (one segment, started from cl(e_0), with exact transport) equals V(cl e_0). The identity that Conjecture 3.3 asserted holds for all modular matroids. What fails is its interpretation as the competitive ratio, below.

**The single-block case matches PAPER.md.** With one block, V(m) = Σ_{j=2}^{m} q^{j−1} / [j]_q, so 1 + V is the q-harmonic ratio. All points (all q, k = 1) gives V(m) = H_m − 1, the paging value for n = k + 1.

## 4. The competitive ratio is a long-run average

**Forced starts.** The span of each completed segment is a hyperplane deficient in exactly one block j. The next segment's first element must lie outside it, so it lies in block j, and the next segment starts at x_0 = k − e_j. The adversary cannot choose x_0 freely, so 1 + max_j V(k − e_j) need not be attained.

**The block chain.** Set r_j = V(k − e_j). Let P(j, b) be the probability that block b holds the last unit when starting from k − e_j (Theorem B(iii)). With at least two blocks the chain is irreducible, because j → b has positive probability for every b ≠ j. Let π be its stationary distribution and g = Σ_j π_j r_j.

**Theorem D.** For every modular N of rank m + 1:

1 + g ≤ R(N) ≤ 1 + μ,

where μ is the maximum cycle mean of r on the graph with an edge j → b whenever block b keeps at least one unit of residual rank at x_0 = k − e_j.

*Proof.*
- **Lower bound.** Apply Theorem A to the average-cost free game, using its relative values h. The free game with terminal values h has the value W_h(x) = V(x) + Σ_b P_b(x) h_b: it is linear in h, by the same recursion as in Theorem B. Its average-cost optimality equations are g + h_j = r_j + Σ_b P(j, b) h_b, whose solution is g = π · r.
- **Upper bound.** Use the online of Theorem C. By Theorem B(iv) it pays exactly 1 + V(x_0) per segment on every path. The adversary's only remaining choice is the block in which each segment ends, which gives a long-run average of at most μ. ∎

**Theorem E (exactness).** Let h solve the average-cost equations, and suppose the equalizing hedge for W_h is non-negative and monotone in the sense of Theorem C at every state. Then R(N) = 1 + g.

*Proof.* The online that follows the W_h hedge pays 1 + W_h(x_0) − h(last block) per segment. Since x_0 is k − e_{(previous last block)}, the sum over segments telescopes to (1 + g) per segment plus a constant. ∎

For one specific matroid, the hypothesis of Theorem E is a finite check in exact arithmetic. So R = 1 + g is proved, by exact computation, for every configuration on which the check passes.

**Corollary (isomorphic blocks).** When all blocks are isomorphic, π · r = max r = μ, so R = 1 + V(k − e_1) = 1 + E[S(k − e_1)] is fully proved. This covers PG(m, q) (PAPER.md), Boolean matroids, and t copies of PG(k − 1, q), with the Θ(k + log t) bounds of STRUCTURE T4.1.

## 5. Verification

All of the following were computed in exact rationals over the 339 configurations of `results/` (`dps_exact_verification.csv`): direct sums of points, lines with 3 to 8 points, and PG(2,2), PG(2,3), PG(2,4), PG(3,2), PG(4,2), PG(3,3); total rank 2 to 14; up to 6 blocks; 64,245 states and 217,816 transitions.
- **No clipped states:** the minimax level was never bound by a continuation value, with or without relative values.
- **Theorem E's hypothesis holds everywhere:** the long-run hedge was monotone on every transition, so R = 1 + g is proved for all 339 configurations.
- **Ordering:** 1 + g ≤ (proved upper bound 1 + μ) ≤ (single-segment value) in all 339.
- **The disproof is fully proved in 75 configurations:** there the proved upper bound is already below the single-segment value, without relying on Theorem E.
- **Old single-segment values agree:** the dynamic packing recursion reproduced every exact history-tree value of STRUCTURE.md to within 1.5 × 10⁻⁶, the precision to which those values were recorded.

**Selected configurations.**

| N | Exact R = 1 + g | Proved upper bound 1 + μ | Old single-segment value 1 + max V |
|---|---|---|---|
| PG(2,2) ⊕ point | 554/273 = 2.029304 | 2.102381 | 47/21 = 2.238095 |
| U_{2,3} ⊕ point | 14/9 = 1.555556 | 1.583333 | 1.666667 |
| U_{2,6} ⊕ PG(2,2) | 70977/29326 = 2.420276 | 2.429004 | 2.429004 |
| U_{2,3} ⊕ U_{2,3} | 59/30 = 1.966667 | 1.966667 | 1.966667 |
| PG(3,2) | 47/21 = 2.238095 | 2.238095 | 2.238095 |

The largest gap observed was point ⊕ PG(3,3): 2.6843 against 3.1173.

## 6. What remains open

1. **Monotonicity of the long-run hedge in general.** That would make Theorem E unconditional. All 217,816 transitions checked pass.
2. **Hypermodular but non-modular matroids.** Theorem A holds there; the reduction to blocks does not.
3. **Ambient rank above m + 1.** Still open (STRUCTURE §7).

## 7. Corrections to earlier claims (STRUCTURE.md is left unchanged)

- **Conjecture 3.3 and T3.1.** "R(N) = 1 + max_e V(cl e)" holds only when all blocks are isomorphic. The renewal step in T3.1 assumed free segment starts; the correct lower bound is Theorem D's 1 + g.
- **The 61 "exact ratio" values in S1 to S3.** They are exact *single-segment* values: correct values of V (Theorem C), but not competitive ratios when the blocks differ. They are competitive ratios only for PG(m, q), Boolean and isomorphic-block sums.
- **T3.4(c), "PG(2,2) ⊕ U_{1,1} and PG(3,2) both have ratio 2.238095".** False: the ratios are 554/273 and 47/21.
- **T3.4(c), the rank-4 line formula** (9q² + 10q + 3)/(2(q+1)(2q+1)). It is the single-segment value. It is a competitive ratio only for two lines with equal numbers of points.
- **T3.4(b), equal chain profiles with different values.** The conclusion survives with competitive ratios: L_6 ⊕ PG(2,2) is 2.420276 and point ⊕ L_3 ⊕ L_6 is 2.282727.
- **Unaffected:** T4.1 and its corollaries (isomorphic blocks), T5, T6, and everything in PAPER.md.

## 8. Novelty review

**Framing.** Hyperplane chasing in closure caching is a metrical service system on the uniform metric over the hyperplanes of N. The request sets are "hyperplanes containing e", which are nested within a segment.

**Closest work found:**
- **Paging:** exact H_k for n = k + 1 ([Fiat et al. 1991](https://doi.org/10.1016/0196-6774%2891%2990041-V) (not read in full)); H_k-competitive algorithms ([McGeoch and Sleator 1991](https://doi.org/10.1007/BF01759073) (not read in full); [Achlioptas, Chrobak and Noga 2000](https://doi.org/10.1016/S0304-3975%2898%2900116-9) (not read in full)).
- **Metrical task systems on uniform metrics:** lower bound H_n, upper bound near 2H_n ([Borodin, Linial and Saks 1992](https://doi.org/10.1145/146585.146588) (not read in full)).
- **Parametrized metrical service systems:** asymptotic bounds by the number of request types ([Bubeck and Rabani 2020](https://doi.org/10.4230/LIPIcs.APPROX/RANDOM.2020.54) (not read in full); [Gan and Sun 2026](https://doi.org/10.4230/LIPIcs.APPROX/RANDOM.2026.11) (not read in full)).
- **Metrical service systems with multiple servers** ([Chiplunkar and Vishwanathan 2014](https://doi.org/10.1007/s00453-014-9903-7) (not read in full)).
- **Nested convex body chasing** ([Bansal et al. 2018](https://doi.org/10.1137/1.9781611975031.81) (not read in full)).
- **The randomized k-server lower bound** ([Bubeck, Coester and Rabani 2023](https://doi.org/10.1145/3564246.3585132) (not read in full)).

**What was not found:**
- an exact randomized ratio for any structured family of request sets beyond paging;
- the q-harmonic values;
- the clock-race characterization of the optimal hedge;
- the forced-start long-run correction.

The search used OpenAlex keyword queries and web searches on metrical service systems, uniform metrics, nested requests, subspace or matroid caching, and q-analogues in competitive analysis. It is not exhaustive. None of the papers above was read in full; their claims are taken from abstracts and search excerpts. Before submission, the papers to read are Achlioptas–Chrobak–Noga (whose analysis of paging may contain the Boolean case of Theorem B) and Borodin–Linial–Saks.

**Relation to earlier proofs.** For all points, Theorem B is the classical paging argument with i.i.d. uniform requests (the last page standing). The q-weighted clock rates, the block chain and Theorem D are, as far as found, new.

## 9. Files

| File | What it is |
|---|---|
| `dps.py` | Exact recursion, clock-race probabilities, long-run value, proved upper bound, monotonicity and clipping checks |
| `modular_reproduce.py` | Regenerates every table here |
| `results/dps_exact_verification.csv` | 339 configurations, exact |
| `results/dps_broad_check.csv` | The same configurations in floating point |
| `results/known_values.csv` | The recursion against every earlier exact value |
