# Referee 2 report: Lemma T, Theorem X, and R(N) = 1 + g

Adversarial second referee. I read MANUSCRIPT.md, THREE_WAY_TIE.md Sections 1 to 4, then formed this verdict; Section 5 was read only afterwards (comments on it below). No referee report was read. No file outside this folder was edited. All code here was written from scratch from the manuscript's definitions and shares no code with the project.

Notation: a block (k, q) is PG(k-1, q); a point is (1, 1).

## Verdicts

| Item | Verdict |
|---|---|
| 1. Bookkeeping of Theorem 6.4(2) | holds with fix (cosmetic) |
| 2. Same quantity R(N) in 6.2 and 6.4(2) | holds |
| 3. Analytic steps of Theorem X and Lemma T | holds (one remark on Section 5.1) |
| 4. Computational attack | no violation found |
| Overall | the proof is correct: R(N) = 1 + g for every modular N of rank m + 1, m >= 2 |

## 1. Bookkeeping that turns monotonicity into R <= 1 + g

Re-derived:
- **Miss mass does not depend on the element.** With block mass w^h_i spread uniformly over the [x_i] hyperplanes deficient in i, a request e in E_i - U_i kills exactly [x_i] - [x_i - 1] = q^(x_i - 1) of them. So the miss mass is w^h_i a_i = W_h(x) - W_h(x - e_i) for every such e, not only on average. Adversarial element choice cannot exceed it.
- **Transport equals misses.** The surviving hyperplanes are all those deficient in b != i, plus [x_i - 1] of those deficient in i. Under (S) and (O) no surviving hyperplane loses mass. The total deficit then equals the killed mass, since w^h(x - e_i) sums to 1. Moving killed mass onto the deficits costs exactly 1 per unit (Lemma 2.2), so TV = miss mass.
- **Masses.** (O) in Section 8 is written in w^h_b, and Theorem 6.4(2) in p^h_b = w^h_b/[x_b]. These are equivalent for b != i, because [x_b] is unchanged. (S) is written in p^h in both places. Nonnegativity of w^h is Theorem 6.3(3).
- **Segment boundaries.** At e_L the span U is a hyperplane and the hedge is the point mass on U. The next new element lies in E_L (Lemma 6.1). Every hyperplane through it differs from U, so the boundary move costs exactly 1. The new state is k - e_L, where W_h = g + h_L.
- **Per-segment cost.** A segment from k - e_J ending in L costs 1 + g + h_J - h_L, and with J_{t+1} = L_t these telescope.
- **Hits.** A request in U is in every held hyperplane, so it costs 0 and the state does not change.
- **First segment.** Acquiring from cl(empty set) costs m, after which the first segment telescopes to g + h_J - h_L.

**Fixes (cosmetic):**
1. **Restate the telescoped total.** It should read: total <= (s - 1) + s*g + m + (max h - min h) + (g + 1). The boundary move is paid s - 1 times. The last term covers a final incomplete segment: W_h(k - e_J) - W_h(x) <= g + h_J - min h. The conclusion is unchanged.
2. **Separate the segment-ending transitions.** These are transitions x -> x - e_j with sum(x) = 2. Prop 8.6 and Theorem X do not apply to them: their formulas need W_h at sum = 0, which is undefined. They are trivially monotone, because the single surviving hyperplane U receives mass 1. Theorem X should be stated for sum(x) >= 3, with this case noted.
3. **Note the one-active-block case.** When block j is the only active block, (O) is vacuous and (S) is trivial: 1/[r-1] >= 1/[r]. Theorem 8.4(1) covers it anyway.
4. **Minor wording in Lemma 3.1.** "Each point of N_i/U_i corresponds to q^(k_i - x_i) elements" assumes N is simple. If N has parallel elements, the upper bound is unaffected, because miss counts depend only on points. For the lower bound, the adversary should pick a uniform point of the contraction and then any element on it. Loops are always free.

**Coverage.** Theorem X (sum(x) >= 3, a third block active), Theorem 8.4(2) (only j and b active) and Theorem 8.4(1) ((S)) cover every remaining (state, request) pair. Fix 2 covers the trivial ones.

**Concrete check** (`concrete_matroid_check.py`). I built the actual direct sums over GF(p): PG(2,2)+pt, PG(2,2)+2pt, PG(1,3)+PG(1,2)+pt, PG(2,3)+2pt, PG(1,5)+PG(2,2)+pt, PG(3,2)+3pt and PG(1,2)+PG(1,3)+PG(1,5)+pt. On each I ran 6000 random requests. Over all 42,000 requests:
- 10,224 new-element requests;
- 28,590 hits;
- 3,172 completed segments, with costs checked exactly.

Every new-element request satisfied TV = miss = W_h(x) - W_h(x - e_i). Every hit cost 0. Every boundary element lay in block L and cost 1. Every segment after the first cost exactly 1 + g + h_J - h_L. Zero failures.

## 2. Same quantity R(N)

**Holds.**
- **The lower bound.** Theorem 6.2 bounds the Section 2 quantity: randomized, oblivious adversary, E[A] <= c*OPT + b. It does so via Yao's principle in its additive form: s(1 + g) - O(1) <= c(s - 1 + m) + b, with s -> infinity. Through Theorem 4.1 it applies to every online algorithm holding arbitrary flats, not only span-respecting ones.
- **I re-checked Theorem 4.1.** Zero-cost moves only shrink the flat. H is chosen before e is drawn. The cycle-plus-element windows are disjoint, and costs are integers >= 1 when positive.
- **I re-checked the adversary's independence from the online.** The equalizing adversary's state path and its block chain are independent of the online.
- **The upper bound.** Theorem 6.4(2) gives a specific algorithm whose expected cost is bounded for every fixed sequence, with OPT >= s - 1 (Prop 2.3).
- **Prop 2.3's windows are well defined.** Every non-final greedy segment has rank m >= 2, so it has at least two requests.

So 1 + g is both a lower bound and attained, and R(N) = 1 + g. Scope: m >= 2; n = 1 is PAPER.md and n = 2 is Corollary 8.5.

## 3. Analytic steps

**Holds.** I re-derived each of the following, and none needed a change:
- Theorem 5.1;
- Theorem 5.2, including the Gronwall constant 1/(beta - 1) = [r]/[r-1] - 1;
- Lemma 8.3(1) to (3), including the identity beta_j - beta_{j-1} + beta_{j-2}/q = beta_{j-1}/q;
- Lemmas 6.3a to 6.3c, and the damped iteration staying in the invariant set;
- Theorem 8.4: the reduction to s_{r-1} + beta_r beta_{r-1} delta p_{r-1} >= (beta_{r-1}/q)(1 + beta_r delta) p_r, its monotonicity in delta, and the endpoint delta = -1/beta_r <= -u_i;
- Prop 8.2;
- Prop 8.6(1) and (3). For (3): with a third block active, the substitution G_b -> G_b + f_b/beta and f_b -> f_b + f_b'/beta, and one integration by parts with Q(0) = 0, give beta_b * Delta = A_jb + sum_c (h_b - h_c) T_jbc.

**Lemma T.** It needs only three facts. The pair identity at k - e_c, where z = k - e_b - e_c has sum(z) = m - 1 >= 1 (terminal when m = 2, which is consistent). The probability-vector property at k - e_j, k - e_b and k - e_c. And j != b. It is correct.

**Theorem X:**
- Step 1 uses T >= 0 and M >= 0.
- Step 2: the boundary terms vanish (Q(0) = 0, exponential decay), and f_b' >= -f_b holds because of the rate-1 stage.
- Step 3 multiplies by -M <= 0, which is valid.
- Step 4 (M >= delta) needs no sign condition on 1 - M. When M = 0, 1 + delta >= 0. When M > 0, the maximizing c is a third block, so Lemma T applies.
- Step 5 (M < delta): delta <= u_b <= 1 gives delta'' in (0, 1].
  - At residual 1, f - delta'' f' = (1 + delta'') e^(-t).
  - At residual r >= 2, f - delta'' f' = beta_r[(1 + delta'' beta_r) p_r - delta'' beta_{r-1} p_{r-1}]. Lemma 8.3(3) applies, using delta'' <= 1 in (1 + delta'' beta_r) >= delta''(1 + beta_r).
  - The weight f_b Q times e^t is non-decreasing.

**Exact verification of every step** (`integral_checks.py`). Within a block the stage rates are distinct, so every density, survival and distribution function is a finite sum of c*exp(-a t) with rational a and c, and every integral is an exact rational. On 22 configurations, including PG(7,64)+2pt and PG(8,997)+PG(1,2)+pt, I checked:
- Prop 8.2(1), V = E[max F] - 1, at every state;
- Prop 8.2(2), at 1,702 (state, block) pairs;
- the identity of Prop 8.6(3), at 2,880 cross transitions with a third block active;
- the inequality of each of Steps 1 to 5, at those same transitions.

All hold exactly. The tie term is nearly as large as A_jb in places: max(-tie/A) = 0.9077 for PG(5,13)+2pt, 0.9801 for PG(7,64)+2pt and 0.9922 for PG(8,997)+PG(1,2)+pt. So (X) is close to tight, but never violated.

**Remark on THREE_WAY_TIE Section 5.1 (read after my verdict).** Its "correction" is unnecessary, though harmless. With only j and b active and sum(x) >= 3, the identity beta_b * Delta = A_jb holds exactly; I verified this on all 92 such transitions in 5 configurations. When x_b >= 2, f_b(0) = 0, so there is no boundary term. When x_b = 1, the boundary term -H_b(0) f_b(0) is cancelled by the atom of M at 0 in w^h_j(x - e_b), which Section 5.1's substitution omits. The case Section 5.1 flags (x_j = x_b = 1, two active) has sum(x) = 2, which is the trivial segment-ending transition. So both the original route (A_jb >= 0) and the corrected one (Theorem 8.4(2)) are valid. Prop 8.6(3)'s exclusion clause should simply read "for sum(x) >= 3".

## 4. Computational attack (`cc_exact.py`, `search.py`)

**Method.** Exact fractions.Fraction throughout:
- V and P_b are computed by the race recursion;
- r_j = V(k - e_j) and P(j, b) = P_b(k - e_j);
- pi and h are found by exact Gaussian elimination, with the Poisson equation asserted;
- W_h is computed both by the recursion with terminal values h and as V + P.h, and the two are asserted equal;
- w^h_b = beta_b(x_b)(W_h(x) - W_h(x - e_b)), with sum w^h = 1 asserted.

**What is checked.**
- At every transition with sum(x - e_j) >= 2: (S) and (O).
- At every state: w^h >= 0.
- Pair identity and h in the invariant set: every ordered pair.
- Lemma T: every triple.

**Sanity.** It reproduces every entry of Table 7.2 exactly: 554/273, 14/9, 70977/29326, 59/30 and 47/21. It also gives H_m for all-points configurations (3 to 6 points) and 1 + V(k - e_1) for isomorphic blocks.

**Families** (`exact_search.csv`, one row per configuration):
- large q in {7, 8, 9, 11, 13};
- PG(k-1, q) with k = 5 to 9 next to 2 to 5 points;
- 2 to 5 isomorphic copies (points, lines, planes) plus one large block;
- two or three points plus PG(k-1, q), up to rank 9 and q up to 101;
- 700 random configurations of 3 to 6 blocks;
- all multisets of 3 or 4 blocks from a 10-block menu;
- stress values q in {6, 10, 12} for k >= 3 (not realizable) and q up to 101.

**Totals.**

| | Count |
|---|---|
| Configurations (2,510 realizable) | 2,555 |
| ... with 3 / 4 / 5 / 6 blocks | 847 / 1,350 / 232 / 126 |
| States | 565,379 |
| Transitions | 1,906,447 |
| (S) checks | 1,159,701 |
| (O) checks | 5,320,938 |
| Lemma T triples | 33,261 |
| Violations of any kind | 0 |
| Pair-identity errors | 0 |
| Configurations with h outside the invariant set | 0 |

In addition, six extreme configurations were checked exactly, with no violation: PG(8,997)+PG(1,2)+pt, PG(9,13)+PG(1,2)+pt, PG(10,2)+2pt, PG(7,64)+2pt, PG(8,13)+PG(1,2)+2pt and PG(5,1009)+PG(1,1009)+2pt.

**Worst slacks over the 2,555** (`worst_slack_summary.csv`; all are exact positive rationals, shown here as floats):

| Quantity | Worst value | Where |
|---|---|---|
| (O) relative, (w^h_b(x-e_j) - w^h_b(x))/w^h_b(x) | 0.00376 | PG(8,101)+3pt |
| (O) absolute | 7.4e-5 | PG(8,101)+3pt |
| (S) relative | 0.130 | PG(8,13)+PG(1,2)+pt |
| Lemma T slack, max(u_j, u_b) - (2h_c - h_j - h_b) | 0.0174 | PG(8,13)+PG(1,2)+pt |
| (2h_c - h_j - h_b)/max(u_j, u_b) | 0.9812 | PG(8,13)+PG(1,2)+pt |
| Smallest hedge entry | 0.00386 | PG(8,101)+3pt |

Two extreme configurations go further:
- PG(9,13)+PG(1,2)+pt: Lemma T ratio 0.9900, (O) relative slack 0.00248.
- PG(8,997)+PG(1,2)+pt: Lemma T ratio 0.9855.

Lemma T is therefore nearly tight as stated; there is little room to strengthen it. The (O) slack shrinks towards 0 as q grows with a high-rank block next to points, but it stays positive.

## Overall verdict

**The proof is correct.** Lemma T, Theorem X and the supporting Theorems 5.1, 5.2, 6.3 and 8.4 and Props 8.2 and 8.6 are correct. Theorem 6.2 and Theorem 6.4(2) concern the same R(N), and together give R(N) = 1 + g for every modular matroid of rank m + 1 with m >= 2, as far as one independent reader and exact computation can establish.

**Required changes are cosmetic:**
1. State Theorem X and Prop 8.6(3) for sum(x) >= 3, and treat segment-ending transitions as trivial.
2. Fix Prop 8.6(3)'s exclusion wording.
3. Restate the telescoped bound in Theorem 6.4(2) with the boundary count s - 1 and the partial last segment.
4. Optionally, add the remark on non-simple N in Lemma 3.1.

Section 5.1's two-block "correction" can be dropped or kept: both routes are valid.

**Not addressed:** Problems 8.10 to 8.12, and any novelty assessment.

## Files
- `cc_exact.py`: exact solver (water-filling recursion, block chain, Poisson equation, (S), (O), Lemma T, pair identity).
- `search.py`: configuration families and the search; writes `exact_search.csv`.
- `exact_search.csv`, `worst_slack_summary.csv`.
- `integral_checks.py`: exact exponential-polynomial verification of Prop 8.2, Prop 8.6(3) and Steps 1 to 5 of Theorem X.
- `concrete_matroid_check.py`: check on actual GF(p) direct sums that transport = misses and that segment cost = 1 + g + h_J - h_L.
