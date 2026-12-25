# Referee report: THREE_WAY_TIE.md (Lemma T, Theorem X)

Referee: independent re-derivation, 2026-12-24. Sections 1 to 4 of the note were read and checked before Section 5; the comparison with Section 5 is at the end. No file other than this report was modified.

## 0. Conventions used in the re-derivation

Block d at residual x_d >= 1 has finishing time F_d = sum of independent Exp(beta_d(i)), i = 1..x_d, with beta_d(1) = 1; density f_d, CDF G_d. An inactive block (x_d = 0) has F_d = 0, so G_d = 1 and f_d = 0 on [0, inf). Blocks are independent, so every formula below depends only on marginal laws, and stage order inside a block is free.

## 1. Proposition 8.6(3) re-derived (Task 1)

Prop 8.2(2), re-derived from Lemma 6.3a: with M = max_{d != b} F_d, pi_bc = P(F'_b < M < F'_b + tau, C = c) = E[p_top(M); C = c], and beta_b p_top = f_b, so beta_b pi_bc = kappa_bc = int f_b f_c prod_{d != b,c} G_d. Hence w^h_b = P_b + sum_c kappa_bc (h_b - h_c). Correct.

Write H = prod_{d != j,b} G_d, K_c = f_c prod_{d != j,b,c} G_d (so H' = sum_c K_c), delta = h_j - h_b, beta = beta_b(x_b). Then

  w^h_j(x) = int f_j [G_b H + delta f_b H + sum_c (h_j - h_c) G_b K_c].

Removing b's top stage: F_b(x) = F_b(x - e_b) + tau, tau ~ Exp(beta), so f_b' = beta (f_b^- - f_b), i.e. f_b^- = f_b + f_b'/beta and G_b^- = G_b + f_b/beta (constants fixed at t = 0). At x_b = 1 these give G_b^- = 1 exactly, and f_b^- is a unit atom at 0 whose contribution is delta f_j(0) H(0). Subtracting,

  beta Delta = int f_j f_b H + delta int f_j f_b' H + sum_c (h_j - h_c) int f_j f_b K_c,   Delta = w^h_j(x - e_b) - w^h_j(x).

Integration by parts: int f_j f_b' H = -f_j(0) f_b(0) H(0) - int f_j' f_b H - int f_j f_b H'. Using (h_j - h_c) - delta = h_b - h_c:

  beta Delta = A_jb + sum_c (h_b - h_c) T_jbc - delta f_j(0) f_b(0) H(0) (+ the atom term at x_b = 1, which also carries the factor f_j(0) H(0)).

**When the boundary terms vanish.** At infinity always (exponential decay, bounded H). At 0 the term is delta f_j(0) f_b(0) H(0), and f_d(0) != 0 iff x_d = 1. So:
- some third block c with x_c >= 1 is active: H(0) = 0, the identity holds for all x_j, x_b >= 1;
- only j and b active (H = 1, tie sum empty): the identity beta Delta = A_jb holds unless x_j = x_b = 1, i.e. x = e_j + e_b, where Sigma x = 2 and w^h_j(x - e_b) is undefined anyway.

So Prop 8.6(3) holds at every state where it is meaningful: x_j >= 1, x_b >= 1, Sigma x >= 3. **Verdict: correct.** The manuscript's exclusion clause is badly worded ("the request" is the move x -> x - e_b, not a request in j), but read as "x - e_b has j as its only active block" it does exclude the only failing case x = e_j + e_b (and some harmless cases besides).

Numerical check (my own code): at Sigma x >= 3 in 5 configurations, the identity matches exact-rational Delta to 2.6e-13 on 234 third-active pairs and to 2.0e-13 on 66 two-active pairs; Prop 8.2(2) matches the exact hedge to 1.9e-13.

Prop 8.6(1) re-derived: both sides equal beta_b(x_b) times the same second difference W(x - e_j) - W(x - e_j - e_b) - W(x) + W(x - e_b); needs x_j, x_b >= 1 and Sigma x >= 3. **Correct** (also checked with equality in exact rationals at every transition below).

## 2. Lemma T (Task 2)

Pair identity re-derived: at the Poisson fixed point h_c - h_b = W_h(k - e_c) - W_h(k - e_b); with z = k - e_b - e_c (Sigma z = m - 1 >= 1, terminal values h when Sigma z = 1), W_h(k - e_c) - W_h(z) = w^h_b(k - e_c)/beta_b(k_b) = u_b w^h_b(k - e_c). Correct.

Lemma T: the two dropped terms -u_c w^h_c(k - e_j), -u_c w^h_c(k - e_b) are <= 0 because w^h >= 0 at the states k - e_j, k - e_b (Sigma = m >= 2, Theorem 6.3(3)); the remaining sum is <= max(u_j, u_b)(w^h_j + w^h_b)(k - e_c) <= max(u_j, u_b), because w^h(k - e_c) is a probability vector and j != b. u <= 1 since beta >= 1. Hypotheses: n >= 3 for a distinct triple; m >= 2 is automatic (m + 1 = sum k_b >= n >= 3); Theorem 6.3 needs n >= 2, m >= 2. Lemma T needs no activity condition on j, b, c. **Verdict: correct.**

I also re-checked the parts of Theorem 6.3 it rests on (Lemma 6.3a, 6.3b, 6.3c, invariance of the closed convex set under the damped iteration, convergence by aperiodicity): correct.

## 3. Theorem X step by step (Task 3)

Fix x, j, b with x_j, x_b >= 1, Sigma x >= 3. delta in [-u_j, u_b] subset [-1, 1] by Theorem 6.3(2). Correct.

- **Two-active case.** w^h_b = 1 - w^h_j at x and at x - e_j (or w^h_b(x - e_j) = 1 if x_j = 1), so (O) is Theorem 8.4(2). **Correct.** Remark: by Section 1 above, beta Delta = A_jb exactly in this case at every needed state, so the earlier appeal to A_jb >= 0 was also valid; the "correction" in the note is unnecessary but harmless.
- **x_b = 0.** w^h_b = 0 before and after; (O) trivial. Theorem X does not say this; add one line. **Correct with a fix (wording).**
- **Step 1 (tie bound).** T_jbc >= 0; for active c, h_b - h_c >= -M; inactive c contribute 0; sum_c T_jbc = int f_j f_b H'. **Correct.**
- **Step 2 (integration by parts).** Boundary term f_j f_b H at 0 vanishes since H(0) = 0 (third block active); at infinity by decay. f_b' >= -f_b: f_b = Exp(1) * mu, so f_b e^t = int_[0,t] e^s dmu(s) is non-decreasing (also at residual 1, where f_b e^t = 1). Then -int f_j f_b' H <= int f_j f_b H since f_j, H >= 0. **Correct.**
- **Step 3.** Multiplying the step-2 upper bound by -M needs M >= 0, which holds by definition. Algebra gives int f_b H [(1 - M) f_j + (M - delta) f_j']. **Correct.**
- **Step 4 (M >= delta).** Pointwise (M - delta) f_j' >= -(M - delta) f_j, no sign condition on 1 - M needed. Coefficient 1 + delta - 2M: if M = 0, 1 + delta >= 1 - u_j >= 0; if M > 0, M = h_c* - h_b for an active c* outside {j, b} and 1 + delta - 2M = 1 + h_j + h_b - 2h_c* >= 1 - max(u_j, u_b) >= 0 by Lemma T. **Correct.**
- **Step 5 (M < delta).** delta > M >= 0 and delta <= u_b <= 1 give M < 1 and delta'' = (delta - M)/(1 - M) in (0, 1]. Weight f_b H >= 0 with (f_b H) e^t non-decreasing (product of non-negative non-decreasing functions). Stage form f - delta'' f' = beta_r[(1 + delta'' beta_r) p_r - delta'' beta_{r-1} p_{r-1}] re-derived from p_r' = beta_{r-1} p_{r-1} - beta_r p_r. Lemma 8.3(3) re-proved (convolution plus w(t) >= w(s) e^{-(t-s)}); it needs no condition on q. The bracket integrates to >= (1 - delta'') int p_r w >= 0, using 0 <= delta'' <= 1. At residual 1 the integrand is (1 + delta'') e^{-t} w >= 0. **Correct.**
- **Quantifiers against Theorem 6.4(2).** The hypothesis is needed at transitions x -> x - e_i with Sigma(x - e_i) >= 2, i.e. Sigma x >= 3: the last request of a segment leaves a single surviving hyperplane, whose mass becomes 1, so it has zero excess automatically. All x <= k are covered (including the first segment, which starts at k rather than k - e_j): every bound used (delta >= -1/beta_j(x_j), Lemma 8.3, Theorem 6.3) holds for x <= k. Case split: x_b = 0 (trivial), only j, b active (Theorem 8.4(2)), third block active (Theorem X), plus (S) from Theorem 8.4(1). This is exhaustive. **Correct**, but neither the note nor the manuscript states the restriction Sigma x >= 3 explicitly; add it.

I also re-derived Theorem 8.4(1) and (2) and Lemma 8.3(1), (2) that the conclusion depends on: correct. (S) only arises for x_j >= 2, hence q_j >= 2 as Lemma 8.3(1) requires.

## 4. Conclusion and scope (Task 4)

The conclusion follows: Theorem 8.4(1) gives (S), the three-way case split gives (O), Theorem 6.4(2) gives R <= 1 + g by an explicit span-respecting algorithm, and Theorem 6.2 gives R >= 1 + g against all algorithms. So R(N) = 1 + g for every modular N of rank m + 1, all randomized online algorithms, oblivious adversary.

Scope remarks:
1. State m >= 2 (the manuscript's standing assumption; m = 1 is trivial but not covered by these theorems as written). Single-block case via PAPER.md / Corollary 6.5.
2. Problem 8.10 does remain open as a structural question, and the note correctly says its stated motivation (an "iff") becomes vacuous. Problems 8.11, 8.12 are indeed untouched. No overstatement there.
3. Minor overstatements: (a) Theorem X's statement "for every transition, (X) holds" should read "at every state with a third active block"; (X) is not the relevant quantity otherwise. (b) "What the proof uses" omits Prop 8.6(1), Theorem 8.4(1) and Theorem 8.4(2). (c) The manuscript abstract, status lines and Section 8 headers ("one remaining conjecture", "computer-assisted for three or more blocks") will all be wrong once this is merged and must be updated together.
4. Section 1 (theta* = 1/2) is computational and not part of the proof. I checked only the analytic face it cites: with j, b points, delta = 0 and one third party, (X) reads 1 + delta >= 2M, and my quadrature gives A + tie = +0.0033, 0, -0.0033 at M = 0.49, 0.50, 0.51 (three points) and the same sign pattern with PG(3,7) as third party. So the Lemma T bound is tight on this face and pair bounds alone with theta > 1/2 cannot suffice. The sweep over q <= 32 was not re-checked.

## 5. My numerical checks (Task 5)

Own implementation (exact rationals for V, P_b, the Poisson equation and w^h; RK4 stage ODE plus Simpson quadrature, dt = 0.001 on [0, 60], for the integral formulas). Run in the cloud container (the linked computer refused cells). Results file: `results/referee_exact_checks.csv` in the container work folder.
- **Exact, 60 configurations** (3 to 5 blocks, non-isomorphic, orders 2 to 7, block ranks up to 4, total rank <= 10; 7,584 transitions with Sigma x >= 3): hedge a probability vector everywhere; pair identity exact; Prop 8.6(1) exact; no (S) or (O) violation; min Lemma T slack 0.2069; max 2h_c - h_j - h_b = 0.686396 (two points + PG(4,7), agreeing with the note's 0.686); min of 1 + delta - 2M over third-active transitions with M >= delta = 0.3136.
- **Float:** step-3 lower bound min 0.0082 >= 0; (A + tie) minus that bound >= -2.1e-13.
- **Stress test with synthetic h** (random h in [-1, 1]^n, not Poisson solutions): 51 draws satisfying the proof's hypotheses (|delta| <= 1 and either 1 + delta - 2M >= 0 or M < delta) gave 0 violations of (X); 40 draws violating them gave 13 violations (worst -0.115). So the proof's logic is sound independently of the realized h, and its hypotheses are not vacuous.

## 6. Comparison with the author's Section 5 (read after the above)

Agrees on every verdict. Differences:
- 5.1 says the boundary term makes Prop 8.6(3) fail in the two-active case "when x_j = x_b = 1"; correct, but that state has Sigma x = 2 and is never needed, so the two-active case is also covered by beta Delta = A_jb >= 0. The earlier version was not wrong in substance.
- 5.1 says the manuscript's exclusion clause "does not describe this case". Read as a statement about x - e_b, it does exclude x = e_j + e_b; it is ambiguous rather than wrong.
- 5.2 step 8 omits the Sigma x >= 3 restriction and the zero-excess argument for the segment's last step.

## Overall verdict

**Lemma T: correct. Theorem X: correct, with wording fixes only** (state x_b = 0 and Sigma x >= 3 explicitly; restrict the statement of (X) to third-active states; list Prop 8.6(1) and Theorem 8.4 among the dependencies). Given the manuscript's Theorems 5.1, 6.2, 6.3, 6.4(2), 8.4, Prop 8.2 and Lemma 8.3, which I re-derived and found correct, Conjecture 8.1 follows and R(N) = 1 + g for every modular N of rank m + 1 (m >= 2). Stated scope is right.

## For a human expert

1. Theorem 6.4(2)'s upper-bound argument, in particular that per-hyperplane monotonicity gives transport equal to misses for a real (not free re-placement) algorithm, and the additive constants across segments. I checked it but it carries the whole upper bound.
2. Theorem 6.2's lower bound via Theorem 4.1 and Yao (insertion cycles, "the adversary does not steer"), which this note takes as given.
3. The structural input: modular rank-(m+1) matroids as direct sums of projective geometries and points (Oxley, Ch. 6, marked "not read in full" in the manuscript), and Lemma 3.1's incidence counts for non-Desarguesian planes.
4. Novelty against the randomized paging / MSS literature (manuscript Section 9 items 2 and 5), now that the result is unconditional.
