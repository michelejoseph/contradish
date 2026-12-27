# Can acquired intelligence enlarge its own space of discoverable structure?

**Working note, 2026-12-25; published openly 2026-12-26.** Michele Joseph (contradish research). This note is a follow-up to `COMPOUNDING.md` in the same folder.
- **Preserved:** `COMPOUNDING.md` is not edited. Its errors are recorded in §1.4 of this note. Every earlier protected file is also unchanged: the four papers, the three-way tie proof and both referee reports (human review still required), and the stack, defect, batching, graded and foundations results.
- **Code:** `frontier_checks.py` (numpy and scipy, offline, no model calls, no paid calls). Table: `results/frontier_checks.csv`.
- **The only computations are exact checks of precise claims:** the four counterexample families of §1 and the interlaced-guessing bound of §2. No illustrative experiment was run.

## 0. Verdict

1. **Which measure.** `COMPOUNDING.md` T2 uses the Rényi-1/2 (Arikan–Arimoto) information I_R = H_½(S) − H_½(S | past), not Shannon mutual information.
   - Your two examples refute Shannon information in both directions. Rényi-1/2 information handles both of them correctly.
   - **Rényi-1/2 information is not an exact characterization either.** I constructed two further families:
     - F1: the Rényi information diverges while the speedup stays bounded, converging to about 3.59;
     - F2: the Rényi information stays bounded at about 2.38 bits while the speedup diverges, as about 0.82 ln M.
   - **What survives.** log2 Γ = I_R ± log2(1 + ln M), and this slack is attained in both directions. The only exact characterization is the guessing cost itself.
   - **Errors in COMPOUNDING.md.** Its summary sentences "unbounded compounding iff I_n diverges" (§5, item 1) and "if and only if the information ... diverges" (§0) are wrong as stated. T2(b) itself is correct.
2. **The memory ceiling is exactly 2^b, and it is prior art.**
   - Bracher, Hof and Lapidoth prove the sharp form E[G*(S | Z)] ≥ E[⌈G*(S)/|Z|⌉], with a condition for equality. Your interleaving argument is the proof idea.
   - **Tightness.** The ratio approaches 2^b on a block family.
   - **Where it extends to verifiable computational search.** It extends whenever the reference can run the same procedures and every output is verified (dovetailing), at a factor of 4 in bounded space.
   - **Where it fails.** It fails, without bound, when the informed agent outputs answers it has not verified. Advantage beyond 2^b is bought by trust, not by computation.
3. **Four different quantities** were sometimes run together in `COMPOUNDING.md`:
   - per-task multiplicative speedup;
   - marginal improvement;
   - cumulative computational saving;
   - net cumulative value after all upkeep.
   
   §3 separates them, with the implications that hold between them and counterexamples to those that do not.
4. **Endogenous discovery: an impossibility with exactly three escape routes.**
   - **The ceiling.** Take a closed world: a fixed verifier and no outside information. Whatever problems an agent formulates and solves within compute C, a universal verifying search (Levin search) also formulates and solves within 2^{|A|+1}·C.
     - The constant is fixed by the agent's initial description length |A|, and does not grow with C.
     - Everything the agent builds carries at most |A| + O(log C) bits beyond what it started with.
     - Counting: a library moves the frontier; at fixed description length and fixed compute it cannot enlarge it.
   - **The three escape routes.** An advantage beyond this ceiling, or beyond 2^b, exists only:
     - **(a)** by trusting unverified structure;
     - **(b)** against a reference that cannot execute the acquired mechanism, that is, one restricted in kind;
     - **(c)** through external information.
5. **Where enlargement is proved, and where it is open** (items 4 and 5). Under route (b), propositional proof complexity is an exact instance of your endogenous model.
   - Acquired structures are reused lemmas (results) and extension definitions (mechanisms). They change which tautologies have short, checkable proofs.
   - **Proved:**
     - reusing results gives an exponential advantage over no reuse (tree-like against general resolution);
     - introducing definitions gives an exponential advantage over reusing results (pigeonhole: Haken against Cook).
   - **Open:** whether definitions give any superpolynomial advantage over the strongest result-reusing systems (Frege against Extended Frege). Whether the ladder of ever stronger systems never ends is the open problem of optimal proof systems (Krajíček–Pudlák).
   - **Charging the cost of generation reverses the picture.** Finding the short proofs is NP-hard for resolution, and is infeasible for Extended Frege and Frege under standard cryptographic assumptions. The richer the reusable structure, the shorter the proofs that exist and the harder they are to find.
6. **The precise unresolved obstacle.** Can an agent that starts without a mechanism acquire it at polynomial cost from problems it formulates itself?
   - The general case is ruled out under standard assumptions.
   - For natural families there is no theorem either way.
   - With a fixed external value, every gain is bounded by item 4.
   
   I found no mechanism that escapes, and I do not claim one exists.

## 1. Item 1: the information measure

### 1.1 What COMPOUNDING.md uses

Its entropy is H_½(S | Y) = log2 Σ_y (Σ_s √P(s, y))². Its T2 sets I_n = H_½(S_n | X_n) − H_½(S_n | X_n, past) and proves

  2^{I_n}/(1 + ln M_n) ≤ Γ_n ≤ (1 + ln M_n)·2^{I_n}.

These two-sided bounds are correct. They were checked again here. The Shannon quantities appear in that note only in T4(c) and T5, which are about log-work, where Shannon entropy is the right measure (Lemma G4 there).

### 1.2 Four families, computed exactly (`frontier_checks.py`, Part 1)

| Family | Construction | Shannon I | Rényi-½ I | Speedup Γ |
|---|---|---|---|---|
| A (yours) | P(0) = 1 − ε, else uniform on N others, ε = 1/(log2 N)². Past reveals S. | 0.24 → 0.011 bits (N = 2^8 → 2^100), to 0 | 3.2 → 86.7 bits, to ∞ | 3.0 → 6.3·10²⁵, to ∞ (≈ N/(2 log2² N)) |
| B (yours) | S uniform on N. Past reveals S with probability ½, otherwise nothing. | (log2 N)/2, to ∞ | log2(2N/(N+1)), to 1 bit | (N+1)/2 ÷ ((N+3)/4), to 2 |
| F1 (new) | S Zipf-squared (P(i) ∝ 1/i²) on K = 2^m − 1 items. Past reveals the dyadic block of S. | about 1.68 bits, bounded | 2.6 → 10.0 bits (m = 6 → 1000), to ∞ (≈ log2 m) | 1.93 → 3.57, to ln 2/(ln 2 − ½) ≈ 3.59 |
| F2 (new) | K = 2^m items, L = ⌈ln² K⌉. Given the past, S is Zipf-squared by rank, and the past cyclically shifts the ranks of the first L items. Averaged, those L items are uniform. | 2.1 → 3.9 bits (m = 6 → 12), growing | 0.95 → 2.35 bits, to log2(1 + √(π²/6))² ≈ 2.38 | 3.4 → 571 (m = 1000), to ∞ (≈ 0.82 ln K) |

- **Validation.** The closed forms (digamma and trigamma sums) were checked against brute force at m = 6, 8, 10 and 12, to an absolute error of 2·10⁻¹⁴.
- **The limits.**
  - F1: g⁰ = H_K/Z and g ≈ m(ln 2 − ½)/Z, so the ratio tends to ln 2/(ln 2 − ½).
  - F2: g = H_K/Z and g⁰ ≈ (L/2)·Z_L/Z + ln K/Z, with √L = ln K.

### 1.3 The correct characterization

**Proposition I1.**
- **(a)** For every joint law, log2 Γ ∈ [I_R − log2(1 + ln M), I_R + log2(1 + ln M)].
- **(b)** Both ends are attained up to constants:
  - F1 has I_R − log2 Γ → ∞ at the rate log2 log2 M;
  - F2 has log2 Γ − I_R → ∞ at the rate log2 ln M.
- **(c)** Consequences:
  - divergence of I_R is neither necessary nor sufficient for unbounded speedup;
  - divergence of Shannon information is neither necessary (A) nor sufficient (B);
  - no function of the two Rényi-½ entropies alone decides whether Γ stays bounded.

*Proof.* (a) is G1 of `COMPOUNDING.md`, applied with and without the past. (b) is the table, with the limits computed in §1.2. (c) follows from (b) and A, B. ∎

**What remains exact:**
- **The guessing cost itself.** Γ = g⁰/g, with g = E[Σ_i i·p_(i)(· | past)].
- **Rényi information at exponential scale.** When I_R grows faster than log2 log M, it determines log2 Γ to first order. That is the case that matters for exponential compounding.

So the statement in `COMPOUNDING.md` T2(b) stands, but only with the slack, which is not negligible.

### 1.4 Errata for COMPOUNDING.md (the file itself is not changed)

1. **§0, item 2, and §5, item 1.** "Unbounded compounding iff I_n diverges" is false. The correct statement is Proposition I1.
2. **G3 and T2(c).** The factor (1 + ln M) is unnecessary. The ceiling is Γ ≤ 2^b exactly (§2), and T2(c) becomes b ≥ log2 Γ.
3. **§3, the remark after T1.** The comparison with predictive information (Bialek et al.) is an analogy only. Their quantity is Shannon information, which fails here.
4. **§0, item 3.** "Achievements can compound faster than their upkeep" refers to net cumulative value V_N (§3 below), in the T3b example. It does not refer to the speedup Γ.

## 2. Item 2: the memory ceiling

**Theorem M1 (prior art: [Bracher, Hof and Lapidoth 2019](https://doi.org/10.1109/TIT.2019.2933000), Lemma 5 of the arXiv version; statement and proof read through a fetch tool's account).** For any side information Z with values in a set of size |Z|, and the optimal guessing functions G*:
- E[G*(S | Y, Z)^ρ] ≥ E[⌈G*(S | Y)/|Z|⌉^ρ];
- equality holds for the encoder that maps rank j to (j − 1) mod |Z|.

In particular, a b-bit state gives Γ ≤ 2^b exactly.

**Your interleaving argument** is a direct proof of the ratio form:
- The memoryless agent knows the rule z ↦ π_z. It proposes the first entry of every π_z, then the second entry of each, and so on, skipping duplicates.
- So it reaches S by guess |Z|·G_{z*}(S) at the latest, whatever the true state z* is.
- Taking expectations gives g⁰ ≤ |Z|·E[G]. This is the ρ = 1 case without the ceiling.
- The proof also covered [Graczyk, Lapidoth, Merhav and Pfister 2021](https://arxiv.org/abs/2106.13341) (not read in full), which quotes the lemma as the "Interlaced-Guessing" lemma.

**Tightness (checked, Part 2).** Let S be uniform on m·2^b items and let Z reveal its block of m. Then Γ = (m·2^b + 1)/(m + 1), which tends to 2^b. For b = 4 and m = 1,000 it is 15.98. On 3,000 random laws the inequality held with slack at most 9·10⁻¹⁶.

[Weinberger and Shayevitz 2019](https://doi.org/10.3390/e22010039) (from a fetch tool's account) give the value 2^{−sk} of their guessing ratio for k noiseless bits of a uniform vector. That is the same tightness, in an asymptotic setting.

**Theorem M2 (verifiable computational search; elementary, Levin-style dovetailing).** Suppose that:
- an agent with state z ∈ Z runs a procedure A_z(x) and halts with an output it has verified, at total time T_z(x), verification included;
- the map z ↦ A_z is part of a fixed program. This includes stored code: A_z = U(z, x).

Then a memoryless agent that knows the map can:
- run all A_z round-robin and stop at the first verified output, in time at most |Z|·min_z T_z(x) plus switching overhead, using the space of all |Z| runs;
- or, in the space of one run, restart all of them with time limits doubled each round, in time at most 4|Z|·T_{z*}(x).

Hence the per-task speedup is at most 2^b, or 4·2^b in bounded space.

**When M2 fails.** The failures are the escape routes of §4.
- **Unverified outputs.** Suppose the informed agent outputs an answer it trusts without checking. Verification of a candidate costs V(x), and the informed agent's own cost is T(x).
  - The bound becomes 2^b·(T + V)/T, which is unbounded when V/T is.
  - Extreme case: a state holding the answer bit of a hard decision problem answers in O(1). A memoryless agent must decide the problem.
  - All of that advantage is trust. In this repository, `LEARNING_GEOMETRY.md` L1 shows that checking makes a self-taught reasoner act exactly like one given the truth. L7 shows the price of not checking: 68% wrong answers under a false prior.
- **A restricted reference.** The reference cannot run A_z. This is §4, route (b).
- **External information in z.** Information the reference could not have computed. This is route (c).

## 3. Item 3: four quantities that must not be confused

For a task stream, with memoryless optimal cost g⁰_n, the agent's search cost g_n, and its other per-task costs m_n = D_n + W_n + σL_n + K_n (derivation, rewriting, storage, coordination), define:

| Quantity | Definition |
|---|---|
| Q1: per-task speedup | Γ_n = g⁰_n/g_n |
| Q2: marginal improvement | Δ_n = g_n − g_{n+1}, and its total Σ_n Δ_n |
| Q3: cumulative computational saving | S_N = v·Σ_{n≤N} (g⁰_n − g_n) |
| Q4: net cumulative value | V_N = S_N − Σ_{n≤N} m_n − (one-time acquisition cost) |

"Genuine compounding" should mean that the cumulative cost ratio C⁰_N/C_N tends to ∞, with C_N including every cost.

**What follows from what** (elementary; g_n ≥ 1 throughout):

1. **Bounded speedup caps the cumulative ratio.** If Γ_n ≤ G for all n, then C⁰_N/C_N ≤ G. So genuine compounding needs unbounded Γ on the tasks that carry the cost, hence an unbounded state (M1) and growing tasks (`COMPOUNDING.md` T2d).
2. **Unbounded speedup forces unbounded saving.** g⁰_n − g_n = g_n(Γ_n − 1) ≥ Γ_n − 1. The converse fails: on a stationary stream with constant Γ > 1, S_N grows linearly.
3. **A finite total of marginal improvements does not bound the saving.** On a stationary stream, Σ Δ_n = d_1 − d_∞ (T1(b) there), and S_N is still linear.
4. **Superlinear saving (S_N/N → ∞) needs growing tasks,** because S_N ≤ v·Σ g⁰_n.
5. **Net value is independent of speedup in both directions:**
   - V_N → −∞ while Γ_n → ∞: the unbounded posterior agent of T5, whose derivation cost per task is about 2^λ.
   - V_N growing exponentially: the append-only stream of T3b.
   - V_N → −∞ while Γ stays bounded above 1: T3a, storage growing without bound.

**`COMPOUNDING.md` results restated by quantity:**
- T1(c) bounds Q1.
- T1(b) bounds Q2.
- T3a is a statement about Q4.
- T3b is a statement about Q4, through Q1.
- None of them bounds Q3 on a stationary stream, where it is linear.

## 4. Item 4: an endogenous discovery model

**The model.**
- A fixed polynomial-time verifier V accepts or rejects pairs (p, s): a problem and a solution.
- An agent is a program A, |A| bits long, for a universal machine U. It calls V, and in a closed world it receives nothing else.
- Its run formulates problems, acquires internal structure L_t (results, definitions, solvers, generators), and outputs verified pairs.
- **Frontier.** F_A(C) is the set of verified pairs it outputs within total compute C. Generation, evaluation, verification and maintenance are all charged inside C.
- **Value.** ν ≥ 0 on problems, either fixed externally or computed by the agent.

**The two notions you asked to separate.**
- **Improving on an existing distribution D_0:** the cost of D_0 falls.
- **Expanding the frontier:** ν(F_A(C)) rises at fixed C, for problems that D_0 does not reach or the agent could not formulate before.

**Theorem E1 (closed-world containment; prior art, [Levin 1984](https://doi.org/10.1016/S0019-9958(84)80060-1) (not read in full), [Hutter 2002](https://doi.org/10.1142/S0129054102001199) (not read in full)).** For every closed-world agent A and every C:
- **(a) Compute.** F_A(C) ⊆ F_LS(2^{|A|+1}·C), where LS is universal search over a prefix-free program code, giving program q the share 2^{−|q|} with doubling. So ν(F_A(C)) ≤ ν(F_LS(2^{|A|+1}C)) for every value ν.
- **(b) Information.** Every structure the agent holds at time t has K(L_t) ≤ |A| + K(t) + O(1). For any external object y, its algorithmic information I(L_t : y) ≤ I(A : y) + O(log t). This is Levin's conservation of information.

*Proof.*
- (a) LS runs A among all programs and sees the same verifier answers.
- (b) L_t is computed from A and t. Levin's independence-conservation inequality gives the rest. ∎

**Consequences.**
- **No time-growing advantage.** The advantage of any self-improving agent over a universal verifying search is a constant, 2^{|A|+1}, fixed when the agent is written. Self-acquired structure never makes it grow with time.
- **Nothing new in absolute terms.** "Opportunities that did not exist in the earlier distribution" existed as computations of A. They are new only relative to a cheaper reference. This matches the observer-relativity in the definition of open-endedness of [Hughes et al. 2024](https://doi.org/10.48550/arxiv.2406.04268) (from a fetch tool's account), whose "superintelligent alien" observer sees no novelty.

**Proposition E2 (counting; elementary).** Whatever the library, at most 2^{ℓ+1} problems are formulable within ℓ bits in any prefix-free formulation language, by Kraft's inequality. At most C verified pairs are output within compute C.

So a library changes where the frontier lies. At fixed (ℓ, C) it cannot make the frontier larger. With a fixed external value ν, "expanding the frontier" is therefore exactly "doing better on the distribution ν". The distinction you asked for is real only between D_0 and ν, and it becomes a transfer question.

**Theorem E3 (the ceiling and its three escape routes; my synthesis of M1, M2 and E1).** Suppose:
1. the reference can execute every procedure the agent can;
2. every output counted is verified by the agent's own process;
3. no external information enters.

Then the agent's advantage is at most 2^b per task (M1, M2) and at most 2^{|A|+1} cumulatively (E1). So any larger measurable advantage requires one of:
- **(a)** trust: outputs that are not verified (M2);
- **(b)** a reference restricted in kind: it cannot run the acquired mechanism;
- **(c)** information from outside.

*Proof.* The contrapositive of M1, M2 and E1. ∎

E3 is the impossibility result. It does not say enlargement is uninteresting: route (b) is where all proved separations live (§5), and route (c) is ordinary science. It says enlargement is never self-sufficient against an equally capable, verifying reference.

## 5. Item 5: where acquired mechanisms provably create new accessible structure

**Proof complexity as the endogenous model.**
- Problems are tautologies, solutions are proofs, verification is linear in proof length, and the frontier is the set of tautologies with polynomial-size proofs.
- **Reusing results** = dag-like proofs that cite earlier derived lines.
- **Acquiring mechanisms** = extension rules that introduce new definitions. These make new short proofs exist, and they make new formulas about the defined objects expressible.
- A weaker system is a reference restricted in kind, so this is route (b) of E3.

| Comparison | Separation | Status |
|---|---|---|
| Reusing results against no reuse | Tree-like against general resolution: exponential, near optimal ([Ben-Sasson, Impagliazzo and Wigderson 2004](https://doi.org/10.1007/s00493-004-0036-5) (not read in full)) | Proved |
| Mechanisms (definitions) against reusing results | The pigeonhole tautologies need resolution proofs of size 2^{Ω(n)} ([Haken 1985](https://doi.org/10.1016/0304-3975(85)90144-6) (not read in full)) but have polynomial extended-resolution proofs ([Cook 1976](https://doi.org/10.1145/1008335.1008338) (not read in full)) | Proved, exponential |
| Definitions against strong result reuse | Frege against Extended Frege: no superpolynomial lower bound for Frege is known, and [Bonet, Buss and Pitassi](https://mathweb.ucsd.edu/~sbuss/ResearchWeb/hardFrege/index.html) (not read in full) found no convincing candidate separations | **Open** |
| An endless ladder of stronger systems | No optimal proof system exists ⇔ every system is beaten superpolynomially by another on some tautologies ([Krajíček and Pudlák 1989](https://doi.org/10.2307/2274765) (not read in full); [Cook and Reckhow 1979](https://doi.org/10.2307/2273702) (not read in full)) | **Open** |

**The cost of generation reverses the ordering.**
- **No reuse.** Tree-like resolution can be automated in quasi-polynomial time (Beame and Pitassi, as reported by Atserias and Müller).
- **Result reuse.** Resolution cannot be automated in polynomial time unless P = NP, nor in quasi-polynomial time unless NP ⊆ QP ([Atserias and Müller 2020](https://doi.org/10.1145/3409472), from a fetch tool's account of the arXiv text).
- **Definitions.** Extended Frege cannot be automated if RSA is secure against polynomial-size circuits ([Krajíček and Pudlák 1998](https://doi.org/10.1006/inco.1997.2674) (not read in full)). Frege cannot, under a Diffie–Hellman assumption ([Bonet, Pitassi and Raz 2000](https://doi.org/10.1137/S0097539798353230) (not read in full)).
- **So:** the richer the reusable structure, the shorter the checkable solutions that exist, and the harder, in the worst case, it is to generate them.

**The full ledger for an endogenous opportunity** (a self-formulated problem, worth having only if valuable):

| Cost | What bounds it |
|---|---|
| Generating the mechanism (finding the definitions) | No efficient general procedure, under the assumptions above |
| Generating problems that use it | Inside C (E1) |
| Evaluating them (calls to ν or a learned estimate of it) | Inside C. A learned ν carries at most |A| + O(log t) bits (E1b), so it cannot certify value beyond what was built in. |
| Verifying the proofs | Linear in length: cheap |
| Maintaining the library (storing definitions; reproving dependents when a definition changes) | `BATCHING.md` B6-type rewriting bounds, if the library is protected against loss |

**Answer to item 5.**
- **Yes, relative to restricted references, with all costs charged, when the mechanism is given.** Any program that carries Cook's construction beats every resolution-bound agent exponentially on pigeonhole tautologies, generation included.
- **The mechanism was not acquired by the agent.** It was in |A|.
- **Acquiring it from the agent's own experience at polynomial cost** has no theorem either way for natural families, and is ruled out in general under standard assumptions.
- **Endogenous value** (PowerPlay acceptance, compression progress, interestingness models) makes the frontier grow by definition. It yields no measurable advantage until an external ν is fixed, and then E1 applies.

## 6. Item 6: comparison with existing work

| Area | Closest work | Relation |
|---|---|---|
| Open-ended self-invented tasks | PowerPlay ([Schmidhuber 2013](https://doi.org/10.3389/fpsyg.2013.00313), from a fetch tool's account) | The closest formal precedent. It searches pairs of a new task and a solver modification, accepting a pair when the new solver provably solves the new task and all earlier ones while the old solver failed. Search is ordered OOPS-style, biased toward compact, quickly validated pairs. There is no external value in the core framework. So its frontier grows by construction, and E1 bounds any external advantage. It states its own limits: greed, and running out of easy unsolved tasks. |
| Definitions of open-endedness | [Hughes et al. 2024](https://doi.org/10.48550/arxiv.2406.04268), from a fetch tool's account | Novelty plus learnability relative to a fixed observer. This is E3's route (b): open-endedness is real only relative to an observer that cannot already model the system. |
| Open-ended evolution and novelty search | POET ([Wang et al. 2019](https://doi.org/10.48550/arxiv.1901.01753) (not read in full)); [Lehman and Stanley 2011](https://doi.org/10.1162/EVCO_a_00025) (not read in full) | Empirical. They generate environments or behaviours with no fixed objective, so there is no measured advantage without an external evaluator. |
| Automatic curriculum generation | [Portelas et al. 2020](https://doi.org/10.24963/ijcai.2020/671) (not read in full); [Graves et al. 2017](https://doi.org/10.48550/arxiv.1704.03003) (not read in full) | They reorder or select tasks within a space given in advance. That is improvement on a distribution, the first notion in §4. |
| Algorithm invention | FunSearch ([Romera-Paredes et al. 2024](https://doi.org/10.1038/s41586-023-06924-6) (not read in full)); AlphaDev ([Mankowitz et al. 2023](https://doi.org/10.1038/s41586-023-06004-9) (not read in full)) | Genuine new structures, scored by an evaluator fixed from outside. These are cases of E3 route (c) (the evaluator) plus large constant factors under route (b). They make no claim of self-sustained frontier growth. |
| Constructive mathematics and proof systems | §5's references; Gödel's speed-up theorem, and [Pudlák 1986](https://doi.org/10.1016/s0049-237x(08)70462-2) (not read in full) on proofs of finitistic consistency | Adding a consistency statement or a reflection principle shortens proofs, but the stronger system cannot be certified sound by the weaker. That is E3 route (a) at the level of theories: expansion through a principle the current verifier cannot check. |
| Computational creativity | Boden's exploratory against transformational creativity, formalized by [Wiggins 2006](https://doi.org/10.1016/j.knosys.2006.04.009) (not read in full); [Ritchie 2007](https://doi.org/10.1007/s11023-007-9066-2) (not read in full) | Your distinction between improving within a space and changing the space is Boden's distinction. Wiggins formalizes it as changing the rules that define the conceptual space. E2 adds that at fixed budgets such a change relocates the space; it cannot enlarge it. |
| Universal and self-improving search | OOPS, Hutter, Levin, as cited in `COMPOUNDING.md` | The source of E1. |

## 7. The precise unresolved obstacles

1. **Acquisition from below.** Is there an efficient procedure that, on natural problem families, discovers extension definitions it was not given, and beats every procedure restricted to result reuse once its search cost is charged?
   - In the worst case this is ruled out by non-automatability under standard assumptions (§5).
   - For natural families, I know of no theorem in either direction.
   - This is the computational core of "acquired intelligence enlarging its own space".
   - Its string special case is the smallest-grammar problem already recorded in `ASSESSMENT.md` §2.
2. **Existence at the strong end.** Do definitions give a superpolynomial advantage over Frege? This is open and believed hard: it would need a superpolynomial Frege lower bound.
3. **An endless ladder.** Do optimal proof systems exist? Open. If one exists, every mechanism any intelligence could invent and use with checkable proofs is simulated, with polynomially longer proofs, by one fixed system.
4. **Value.** Every result here needs a value ν fixed in advance for "measurable advantage" to mean anything. Endogenous value does not escape E1. I see no formulation that avoids this, and I do not claim one is possible.

## 8. Separation of claims

| Kind | Items |
|---|---|
| **New here (elementary mathematics, checked)** | Families F1 and F2, and Proposition I1(b, c); M2's dovetailing statement with its failure condition; the four-quantity implications of §3; E3 as a synthesis of M1, M2 and E1 |
| **Prior art, applied** | M1 (Bracher–Hof–Lapidoth); E1 (Levin, Hutter); E2 (Kraft); every proof-complexity separation and automatability result in §5; PowerPlay; observer-relative open-endedness; Boden and Wiggins |
| **Empirical** | Only exact checks: Part 1 (four families, closed forms validated by brute force) and Part 2 (3,000 random laws, plus the tightness family) |
| **Open problems** | §7, items 1 to 3 |
| **Negative findings kept** | The errors in `COMPOUNDING.md` (§1.4). No self-sufficient escape from E3 was found. |

## 9. Files

- `FRONTIER.md`: this note.
- `frontier_checks.py`: Parts 1 and 2. Run with `python3 frontier_checks.py results/frontier_checks.csv`. The source's SHA-256 is 6c8782f3…b529c1.
- `results/frontier_checks.csv`: one row per family and size.
