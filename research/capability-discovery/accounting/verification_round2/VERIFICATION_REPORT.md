# Independent verification: THEORY.md, IDENTIFICATION.md, census consistency and reliability

Date: 2026-12-27. Verifier: an independent checker that did not write the material. Files read: only those listed in the task. No source file was edited. No paid API calls were made.

My own checks (they do not import `theory_checks.py`):
- `/home/claude/verify_theory/v_theory.py`, output in `v_theory_output.txt`
- `/home/claude/verify_theory/v_census.py`, output in `v_census_output.txt`

Both run with `python3 -I`.

## Summary of verdicts

| Item | Verdict |
|---|---|
| T1 | CONFIRMED WITH CORRECTIONS (two precision gaps in the model; the "Reading" overclaims; "within 2 bits of tight" overclaims) |
| T2 | CONFIRMED WITH CORRECTIONS (inequality and proof correct; the "Reading" and §8 "exactly" do not follow) |
| T3 | CONFIRMED WITH CORRECTIONS (true only for fixed-length or bounded-support state; a counterexample exists for expected length of a variable-length state) |
| T4 identity | CONFIRMED |
| T4 bullets | Finite-E bullet CONFIRMED WITH CORRECTIONS. **Divergent-E bullet REJECTED** |
| CE1, CE2, CE4, CE5 | CONFIRMED (CE4: the §6 fix is not proved) |
| CE3 and the P vs NP claims (§4, §5) | CONFIRMED WITH CORRECTIONS |
| Labels and related work | CONFIRMED WITH CORRECTIONS (a closely related literature on guessing with a helper is missing) |
| IDENTIFICATION lemma and consequences 1 to 3 | CONFIRMED WITH CORRECTIONS |
| IDENTIFICATION threshold numbers | CONFIRMED numerically. The labels "identified" need conditions |
| consistency_checks.py | CONFIRMED WITH CORRECTIONS (what it asserts is implied by the rules, but implied relations are missing and the checks are partly self-referential) |
| Q1_Q2_AUDIT.md explanation of coder 2 | CONFIRMED. **Its implementation-audit paragraph is incorrect** |
| reliability_extended.py formulas and numbers | CONFIRMED WITH CORRECTIONS (AC1 uses the observed number of categories, not the protocol's scale) |

---

## 1. THEORY.md

### T1: log2 E[C_k] + I_k ≥ H(R_k | L_k) − 2. CONFIRMED WITH CORRECTIONS

**What checks out:**
- **Massey's inequality** is stated correctly: E[G] ≥ 2^{H−2} + 1 for H ≥ 2 bits. The extension to E[G] ≥ 2^{H−2} for every H is valid.
- **Conditional use.** Applying it conditionally on (L, A) = (l, a) is valid if the round's guess order is a function of (l, a) alone, plus randomness that is independent of R_k given (l, a).
- **Jensen step.** Valid: 2^x is convex, so E_{l,a}[2^{H(R|l,a)−2}] ≥ 2^{H(R|L,A)−2}.
- **H(R|L,A) ≥ H(R|L) − H(A|L).** Valid.
- **H(A|L) ≤ E|A|.** Valid when, for each value l, the advice takes values in a prefix-free set: Kraft's inequality applies conditionally. This holds even when the advice length depends on R and L, and even when the set depends on l.
- **Query model.** It is consistent. With yes/no answers that end the round at "yes", a strategy is a fixed order of candidates given (l, a, coins), so adaptivity adds nothing.

**My checks** (v_theory.py [1], [2]):
- Massey holds on 20,000 random distributions.
- T1 holds on 458,928 exhaustive assignments of (R, L) to variable-length prefix-free advice (codes {0,1}, {0,10,11}, {00,…,11}, {0,10,110,111}, {ε}). The smallest slack was 1.106 bits.
- T1 also holds on 20,000 cases of randomized advice that depends on R, L and the advisor's own coins.
- I found no counterexample inside the model as the proof uses it.

**Corrections needed:**
1. **Randomness must be part of L_k, or fresh.** §1 says L_k "may depend on" Z. It does not say that the searcher's information is exactly L_k.
   - Counterexample ([3]). Let R_2 = R_1, uniform on n bits. The system stores L_2 = R_1 ⊕ Z but keeps Z and guesses L_2 ⊕ Z. Then E[C_2] = 1, I = 0 and H(R_2 | L_2) = n. T1 fails for n ≥ 3.
   - Fix: define L_k as **everything** the system holds before round k, Z included. Equivalently, require that the round-k query order be a function of (L_k, A_k, fresh coins). This fix is consistent with T2, since L_k remains a function of (R_<k, A_<k, Z). It does make S_k in T3 count the stored random bits.
2. **Advice timing must be counted.** §1 does not say when advice arrives.
   - Counterexample ([4]). A fixed 1-bit message sent at time R (the system waits before querying) gives E[C] = 1 with I = 1. T1 needs 1 ≥ log2 N − 2.
   - Fix: A_k must be a single string delivered before the round's first query, or the counted advice must be the full transcript including timing.
3. **The "Reading" is false as an operational statement.** It says "each bit of advice can at most halve the expected search". T1 bounds cost against H(R|L). It does not bound cost against the cost without advice, which by Arikan scales with the Rényi-1/2 entropy and can be far larger.
   - Counterexample ([5]). Let R = 0 with probability 1−ε, and otherwise uniform over M = 2^40, with ε = 0.01. Advice from the prefix-free set {0} ∪ {1w : |w| = 40} has E|A| = 1.40 bits. It cuts E[C] from 5.5 × 10^9 to 1, a factor of 5.5 × 10^9, against 2^{1.4} = 2.6.
   - Fix: state only that each advice bit lowers the **lower bound** by at most one bit.
4. **"The bound is within 2 bits of tight" overclaims.** It holds for the block-advice uniform family, where the slack is exactly 1 + log2(1 + 2^{−(n−b)}), which lies in (1, 2] ([10], confirmed). For skewed distributions the slack is unbounded: in [1], log2 E[G] − H = 32.4. Fix: write "attained within 2 bits on uniform targets".
5. **Minor.** In §1, "I_k ≥ H(A_k)" needs a fixed (state-independent) prefix-free set. With a state-dependent codebook, only I_k ≥ H(A_k | L_k) holds, which is all T1 uses.

### T2: H(R_k|L_k) ≥ H(R_k|R_<k) − Σ_{j<k} I_j. CONFIRMED WITH CORRECTIONS

**What checks out:**
- **L_k is a function of (R_<k, A_<k, Z).** Correct in the stated model. Verifier answers in round j are deterministic functions of the query sequence and R_j. The queries are functions of (L_j, A_j, Z). Induction closes the argument. This needs a deterministic verifier and no other inputs, such as clocks or environment noise; state that.
- **The inequality is correct**, and dependence among the A_j and on Z is harmless:
  - H(R_k | R_<k, A_<k, Z) ≥ H(R_k | R_<k, Z) − H(A_<k | R_<k, Z) (standard);
  - H(R_k | R_<k, Z) = H(R_k | R_<k) because Z is independent of the stream. This uses only marginal independence, which holds;
  - H(A_<k | R_<k, Z) ≤ Σ_j H(A_j | L_j) ≤ Σ_j E|A_j|, by the chain rule, because L_j is a function of the conditioning variables. This route also covers state-dependent codebooks. The written proof's "each A_j is prefix-free" is fine for a fixed set; the chain-rule route is the general one.
- My exact two-round check ([7]) found no violation on 3,000 random cases, with A_1 depending on R_2 and Z and a lossy L_2.

**Corrections needed:**
1. **The Reading does not follow from T2.**
   - Per-round dependence versus cumulative advice. The Reading says "a system that stops receiving advice (B → 0)…" and "to lower both (A) and (B) to arbitrarily small levels, H(R_k | R_<k) must tend to 0". But T2 charges *cumulative* advice in every round. A finite total of advice C ≥ h − 2 satisfies T2 at every k at once, with marginal advice zero after round 1.
   - The constant −2. With E[C_k] = 1 and no advice, T2 only implies H(R_k | R_<k) ≤ 2, not → 0.
   - The conclusion is true, but it needs two different arguments. (i) A Fano argument: E[C] → 1 forces P(first guess wrong) → 0, so H(R_k | L_k, A_k) → 0 on finite alphabets. (ii) A summed (amortized) bound: Σ_{k≤K} (log2 E[C_k] + 2) ≥ H(R_≤K) − Σ_{k≤K} E|A_k|. This follows from the chain rule on H(R_≤K, A_≤K | Z), and it shows that finite total advice cannot offset a positive entropy rate. Add both or drop the claim.
2. **§8 "possible exactly to the extent that the task stream is predictable from its own past (T2)" overclaims.** T2 is only a lower bound, and achievability is not shown. In general it fails by the Rényi gap that §3 itself cites (Arikan). It also fails without knowledge of μ and unlimited computation (CE3). Replace "exactly" with "at most".

### T3: log2 E[C_k] + I_k + S_k ≥ H(R_k) − 2. CONFIRMED WITH CORRECTIONS

- H(R|L) ≥ H(R) − H(L) is valid.
- H(L) ≤ S_k holds if S_k is a fixed length or a bound on log2 |support| (theory_checks.py tests exactly this case).
- It **fails if S_k is the (expected) length of a variable-length, non-prefix-free state**:
  - [6]: state = one-to-one binary code of R (shortest strings to the likeliest values), with R drawn from a heavy-tailed distribution on 65,536 values. Cost 1, no advice, H(R) − 2 − E|L| = +1.53 bits, so T3 is violated.
  - [6b]: a second family gives +0.30.
- **Fix:** define S_k = max length + 1, or log2 of the support size, or require a prefix-free encoding of the state with S_k = E|L_k|.
- Also note that with correction T1.1, S_k includes the stored random bits.

### T4. Identity CONFIRMED; Divergent-E bullet REJECTED

**What checks out:**
- **The identity.** For a stationary finite-alphabet process, Σ_{k≥1} (h_k − h) = E, with h_1 = H(R_1). This matches Crutchfield and Feldman's E = Σ_L (h_μ(L) − h_μ), and theory_checks' binary Markov check is right.
- **The Bialek et al. growth regimes** are described fairly: finite, logarithmic for parametric families, power-law for some nonparametric ones. The parametric case is a non-ergodic mixture, which is worth a word.

**Corrections and rejection:**
- **Finite-E bullet (correction).** "Its successive improvements sum to at most E" is true but loose. The improvements h_k − h_{k+1} telescope to exactly **H(R_1) − h**, which can be strictly less than E. In [8], a second-order Markov chain has h_1 − h = 0.5256 and E = 0.5403. E measures the **cumulative excess** of the bound over its floor, not its total improvement.
- **Divergent-E bullet: REJECTED.**
  - For any finite alphabet, h_k is nonincreasing and bounded below, so the bound's total improvement is at most H(R_1) − h ≤ log2 |𝒳|, and the increments tend to 0, **whether or not E diverges**. Divergent E means slow convergence (h_k − h ~ 1/k for logarithmic growth), not the absence of diminishing returns.
  - In [8b], a Bernoulli source with a uniform prior on its parameter (Laplace mixture) has divergent E: the partial sum reaches 4.88 at k = 2,000 and grows logarithmically. Yet the total improvement is 0.279 bits and the increments fall like 1/k².
  - The correct reading: E governs the **cumulative regret** (total excess log-cost paid above the floor), finite or growing like (d/2) log K as in universal coding. It does not decide whether returns diminish.
- **"Diminishing returns are forced" is a claim about the lower bound only.** Actual costs can sit far above the bound (Rényi gap, computation) and keep falling after the bound has converged. The Caution paragraph half-says this. The bullet should say it.

### Counterexamples
- **CE1.** CONFIRMED.
- **CE2.** CONFIRMED. A caveat: "no state helps" is true except for state that contains earlier advice about R_k, which the informed party may send; this is consistent with T2.
- **CE3.** CONFIRMED WITH CORRECTIONS.
  - H(R_k | R_<k) = 0 needs f to be a **permutation**, so the assumption is that **one-way permutations** exist. That is stronger than "one-way functions exist", the condition the table states.
  - The P vs NP claim is correct in direction. If P = NP, inverting any polynomial-time-computable f is easy by search-to-decision reduction, so an unconditional superpolynomial lower bound for this efficiently checkable search would imply P ≠ NP.
  - But §4 and §5 overgeneralize ("only conditional results are possible"; "no superpolynomial computational tradeoff … can currently be proved"). Unconditional lower bounds are standard in **restricted or relativized models**: black-box inversion of a random permutation needs about 2^n queries, and there are bounded-memory and circuit-class bounds. They are also standard in the verifier-query model itself (T1). Restrict the claim to unrestricted polynomial-time algorithms in the plain model.
- **CE4.** CONFIRMED: a reactive stream breaks Z-independence, and T2 can fail (e.g. R_k := the system's first guess). However, §6's "Then T1 and T2 apply with I_k including those bits" is **asserted, not proved**. The charged quantity ("bits needed to describe the choice of task given what a non-reactive stream would have chosen") is not defined precisely enough to prove anything. Label it conjecture or conditional.
- **CE5.** CONFIRMED qualitatively. Guessing subject to distortion (Arikan and Merhav 1998) is the matching known reference.

### Labels and related work
- "Composition" for T1 to T3 and "known identity, applied" for T4 are honest. "Not read in full" is disclosed for every citation.
- The citations I can assess from memory are real and characterized fairly: Massey 1994; Arikan 1996, which gives both upper and lower Rényi bounds, the lower one with a (1 + ln M) factor; Levin 1984; Crutchfield and Feldman 2003; Bialek, Nemenman and Tishby 2001; Böckenhauer et al. 2009; Emek et al. 2011; Boyar et al. 2017; Goldman and Kearns 1995; Baxter 2000.
- **Missing closely related work (correction to §7's prior-search statement).**
  - Guessing with side information is already in Arikan 1996.
  - **Guessing with help from an informed helper of limited rate** is a direct antecedent of T1's "advice" channel: [Weinberger and Shayevitz, "Guessing with a bit of help", Entropy, Dec 2019, arXiv:1805.09051](https://ar5iv.labs.arxiv.org/html/1805.09051) ([DOAJ record](https://doaj.org/article/3d7791a410cc45f0a8f9c150c69e7ad3)), and the follow-up "Guessing with a Boolean helper" ([record](https://cris.iucc.ac.il/en/publications/guessing-with-a-boolean-helper-2/)).
  - The claim "found no source that states them in this setting" should cite these and narrow itself to the library and cumulative-advice combination.
  - The (d/2) log K regret of universal coding and MDL (Rissanen) is the standard counterpart of the T4 divergent case.

---

## 2. IDENTIFICATION.md

### Lemma and consequences. CONFIRMED WITH CORRECTIONS
- **The interval bound is correct**, but it is not sharp: it uses separate intervals for c_F and c_A. With paired per-task bounds on c_F − c_A it can be tighter. "Identified positive if the left end > 0" is a valid sufficient condition.
- **Consequence 1** is correct, with an omitted symmetric case. Positive identification also fails if the **adaptive** arm fails, without a cap, a task that the frozen arm solves, since hi(c_A) = ∞.
- **Consequence 2** is correct relative to the evidence. "A failed task's cost to solve has no upper bound" should read "has no upper bound *in the evidence*". A structural bound, such as exhaustive enumeration of a finite language up to a known program length, or a longer frozen run, would supply one. The text's "or with an explicit cap" covers this partly.
- **Consequence 3** is correct under the stated setting: left end = H·s − hi(A) when each task's paired lower saving is s. So "exactly when" refers to identification, not to the true sign.

### Threshold table. Numbers CONFIRMED; conditions missing

**Recomputed from reanalysis_results.json** (v_census.py), all exact to the stated rounding:
- Saving per task: 686.226 − 85.227 = 600.999 s at T = 720, and 573.918 − 74.458 = 499.460 s at T = 600.
- The rows sum to the logged wake lower bound: Σ = 21,988.97 s.
- Thresholds (H × saving − 21,989):

| Horizon | T = 720 | T = 600 |
|---|---|---|
| 78 tasks | 24,889 s | 16,969 s |
| 200 tasks | 98,211 s | 77,903 s |
| 1,000 tasks | 579,010 s | 477,471 s |

- Break-even horizons with no missing time: 36.59 tasks (T = 720) and 44.03 tasks (T = 600), matching `break_even_lower_compute_spent`.
- **Text editing:** 1,000 × 432.255 s × c / 86,400 = 5.003, 50.03 and 500.3 CPU-days for c = 1, 10, 100. The doc's "less than 5.0" is conservative rounding of 5.003.

**Corrections (labelling, not arithmetic):**
1. **"NS > 0 is identified" is too strong.** The per-task saving is a single-seed point estimate (iteration 1 against iteration 20, 78 tasks) under the compute-spent reading, at unmatched correctness. It is not an interval lower bound lo(c_F) − hi(c_A) as the lemma requires, and extrapolating it to 200 or 1,000 tasks assumes the same task distribution. The JSON's own `matching` field says it is valid only if testing in iteration 1 preceded search. State: "under the compute-spent reading, treating the measured saving as exact and iteration 1 as a frozen arm".
2. **A fourth missing measurement is omitted.** The threshold treats the logged 21,989 s as exact single-CPU compute. The JSON says the wake search has no upper bound, partly because "CPU use per task [is] unknown". **CPUs per search for the list domain** belongs in the missing list.
3. **The text-editing threshold is stated unconditionally**, but reanalysis_results.json marks the before/after comparison **"unmatched: same tasks, timeout and hardware … not confirmed"**, and §4 lists the frozen-ablation arm's per-task distribution as missing. Add: "conditional on the before/after comparison being a valid matched frozen arm".
4. **§2 table (questionable, source not read).** By §1's definition (acquisition switched off), AlgoEvo's "cold start" still acquires during its run: it is a transfer comparison, not a frozen arm. DreamCoder's no-abstraction ablation may still train its recognition model, so it is a partial freeze. "Matched frozen arms exist in three sources" should say "partial".
5. **Other numbers.** AlgoEvo 48 against 40 evaluations matches the JSON (cold 48, warm 40, three seeds). I did not verify the DGM USD 22,000 figure, which is not in the files I was allowed to read.

---

## 3. consistency_checks.py and Q1_Q2_AUDIT.md

### The audit's explanation of coder 2. CONFIRMED
Checked against the rule text (PROTOCOL.md decision rules) and the data:

**The rules:**
- Q1's n1 counts L3/L4 units with representation = S.
- Q2's n2 counts L3/L4 units with (representation ∈ {S, J} or transformation ∈ {S, J}) and reuse = measured.
- So Q2 is **not** Q1 plus reuse. The only implied inclusion is Q1 ∩ {reuse = measured} ⊆ Q2.

**Coder 2's units:**
- L3/L4 units: AGE-2, DC-1, DC-2, DGM-1. None has representation S; coder 2 codes S for representation nowhere. So n1 = 0.
- Q2 = {DC-1 (rep J, trans H, measured), AGE-2 (rep H, trans J, measured), DGM-1 (rep H, trans S, measured)}. DC-2 is excluded because its reuse is "claimed".

**Coder 1's units:** Q1 = Q2 = {AGE-2, DC-1, DC-2}, all with representation S and reuse measured.

**Sensitivity scenarios (coder 2):** J→S gives Q1 = {DC-1, DC-2}, and J→H gives Q2 = {DGM-1}. Both match.

consistency_checks.py runs and passes for both coders.

### Implementation-audit paragraph. INCORRECT (correction required)
The audit says `reliability.py` imports the rule functions "and do[es] not reimplement them". That is true for q1 and q2. It is **false for the verdicts**. `reliability.py` computes coder 2's Q1 verdict as `"rejected" if s else "stands"`, which drops the frozen n1 = 0 branch.

By the frozen rule, coder 2's Q1 verdict is **"indeterminate (documentation)"**, not "stands". Under U, J → S, the favourable share is 2/4 = 0.50, which is above 0.25 (v_census.py). Q2's verdict line likewise drops the "claimed/U counted as measured" branch; this is harmless for coder 2, since n2 = 3.

`reliability.py` (and `consistency_checks.py`) also each reimplement Q3. Any document that reports coder 2's Q1 as "stands" should be corrected. I could not check other documents within my file limits.

### consistency_checks.py. CONFIRMED WITH CORRECTIONS
- **Every asserted relation is implied by the rules or the recoding definitions.** R1, R2, R4, R5 and R6 (promotion) are implied by the rules. R6 "demotion leaves no L3" is a property of `recode`, not a decision-rule relation, but it is harmless. R3 is correctly reported rather than asserted.
- **R7 and the R8 values for Q3 fields** cite PROTOCOL_ADDENDUM_1.md, which I was not allowed to read; they are unverified against the rule text.
- **Implied relations that are not checked:**
  1. the **combined** U, J → S scenario that actually decides the Q1 verdict: n1 ⊆ the favourable set, and the share is at least the primary share;
  2. demotion only removes Q1 and Q2 units (L4 units stay);
  3. the equalities implied by construction: U→H leaves Q1 and Q2 unchanged, J→H leaves Q1 unchanged, J→S leaves Q2 unchanged. "Only adds" and "only removes" are weaker than what holds;
  4. **verdict-level consistency**: each verdict follows from its counts and branches, including the Q1 n1 = 0 favourable-share branch and the Q2 loose-reuse branch. This check would have caught the reliability.py verdict error above;
  5. Q2 under U→S contains Q2 under U→H (implied).
- **Partly self-referential.** R1, R2 and R4 call the same `q1` and `q2` they test, so they cannot detect a misreading of the rule text that is internally consistent. An independent re-implementation from the protocol text (as in v_census.py) is the stronger check.

---

## 4. reliability_extended.py

### Formulas
- **Cohen's kappa:** correct.
- **Gwet's AC1** for multiple categories, p_e = (1/(q−1)) Σ_k π_k(1 − π_k) with π_k the mean of the two coders' marginals: correct in form.
- **Correction on q.** The code sets q to the number of categories **observed** in the sample, not the number on the protocol's scale.
  - On the full data this changes **level**: L4 is never used, so AC1 is 0.582 with q = 3 against **0.632 with q = 4**. It also changes **reuse**: "none" is never used, so 0.622 against 0.654.
  - In bootstrap resamples q varies from draw to draw, which adds spurious variation to the AC1 intervals.
  - Fix: use the protocol's category count (4 for level, provenance and reuse; 5 for rounds; 2 for borderline; 3 for net_reported), or report q.
- **Cluster bootstrap.** It resamples the 15 sources with replacement (clusters derived from the unit id prefix, which is correct: 15 sources, 27 units, AE = 6). Units of a resampled source stay together, and resample sizes vary from 16 to 53 units, which is inherent to the method.
- **Undefined kappa.** Draws with undefined kappa (p_e = 1) are dropped, and the remaining count is reported. That is transparent, but it conditions on defined draws. For level, representation and transformation, no draws were undefined; objective dropped 91 and net_reported 1. The percentile index uses a floor rule, which is acceptable.

### Independent recomputation (join on unit id; coder 1's Q3 fields from census_addendum1.json["q3"])

| Field | Agreement | κ | AC1 (observed q) | Matches results file |
|---|---|---|---|---|
| level | 0.704 | 0.491 | 0.582 (q = 4: 0.632) | yes |
| representation | 0.481 | 0.119 | 0.365 | yes |
| transformation | 0.370 | 0.229 | 0.176 | yes |
| reuse | 0.704 | 0.323 | 0.622 (q = 4: 0.654) | yes |

- **Confusion matrices, prevalence and unknowns all match.**
  - Representation: coder 1 codes U 8 times and coder 2 once; they agree on U once (positive agreement 0.222); agreement on known-versus-U is 0.741.
  - Transformation: U 10 against 1, positive agreement 0.182, known-versus-U 0.667.
  - The dominant transformation disagreement is coder 1 H against coder 2 S (7 units), together with coder 1 U against coder 2 S or J (9 units).
- **My own cluster bootstrap** (seed 99, B = 20,000) gives 95% intervals for κ:

| Field | My interval | File's interval |
|---|---|---|
| level | [0.126, 0.783] | [0.118, 0.792] |
| representation | [−0.077, 0.361] | [−0.078, 0.362] |
| transformation | [0.094, 0.407] | [0.097, 0.405] |

  These agree within Monte Carlo error.

### Are 15-cluster intervals reasonable?
They are acceptable as **approximate** descriptive intervals, and the file's note says so. Points to add:
- With 15 clusters of very unequal size, 9 of them single units and AE alone 22% of the units, percentile cluster-bootstrap intervals tend to undercover.
- Leave-one-source-out κ ranges from 0.03 to 0.18 for representation, 0.20 to 0.27 for transformation, and 0.40 to 0.59 for level. Report this jackknife beside the bootstrap.
- The intervals are conditional on these two coders. They capture between-source sampling, not variation between coders, and they say nothing about the dependence between two Claude sessions. The direction of that dependence is unknown, as the user noted.

### Overclaims
- The results file makes no overclaim.
- In Q1_Q2_AUDIT.md, the only incorrect statement is the implementation-audit sentence above. "There is no logical inconsistency" is correct for the rules as frozen.
- The audit's speculation that the coincidence for coder 1 "made it easy to read Q2 as Q1 plus reuse" is harmless.

---

## Numeric discrepancies found

**In the files themselves:**
1. **None in arithmetic.** Every threshold, saving, κ, AC1, confusion matrix and U statistic I recomputed matches the files to the stated precision.
2. **AC1 for level** is 0.582 with q = 3 observed categories; it is 0.632 on the protocol's 4-level scale. **Reuse:** 0.622 against 0.654. This is a choice of definition, not an arithmetic error.
3. **Text-editing threshold:** the exact value is 5.003 CPU-days, given as "less than 5.0" (conservative rounding).

**Against the frozen rules and the theory:**
4. **Coder 2's Q1 verdict** as coded in `reliability.py` is "stands"; under the frozen rule it is "indeterminate (documentation)" (favourable share 2/4 = 0.50).
5. **THEORY T4:** the total improvement of the bound is H(R_1) − h, not E. Example: 0.5256 against 0.5403.
6. **THEORY T3:** violated by +1.53 bits if S_k means the expected length of a variable-length state.
7. **THEORY T1 Reading:** a 5.5 × 10^9-fold cost reduction from 1.40 bits of advice contradicts "each bit at most halves".
