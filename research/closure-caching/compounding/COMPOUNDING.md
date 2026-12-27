# Bounded maintenance or genuine compounding? A recursive acquisition model

**Working note, 2026-12-25; published openly 2026-12-26.** Michele Joseph (contradish research).
- **Builds on:** `../hierarchy/STACK_THEOREM.md`, `../defect/DEFECT.md`, `../batching/BATCHING.md`, `../graded/GRADED_REDUNDANCY.md`, `../foundations/FOUNDATIONS.md`, `../foundations/LEARNING_GEOMETRY.md`, `../../missing-operation/ASSESSMENT.md`, and the archived note "Transforming the capacity for foundational transformation". None of them is changed.
- **Preserved unchanged:** the stack theorem and its referee report, the three-way tie proof and both referee reports (human review still required), the defect and batching results, and the four protected papers.
- **Code:** `compounding_checks.py` (numpy only, offline, no model calls, no paid calls). Table: `results/compounding_checks_B.csv`.
- **No illustrative experiment.** The only computation here is an exact check of two new claims (Corollary C2 and Lemmas G1 to G4).

## 0. Verdict

1. **Much of the question is already settled in this repository, and I do not reopen it.**
   - The guessing bound caps every level of self-improvement, and indefinite compounding needs falling entropy of the task distribution (archived note, N1).
   - The speedup from experience is the algorithmic mutual information between history and problem, and no level of meta-learning escapes that bound (`ASSESSMENT.md`, Q3 and Q4).
   - In closure caching, learned geometry makes answering cheaper but not discovery; recursion stops after ν discoveries; reordering cannot lower the total (`LEARNING_GEOMETRY.md` L5, `FOUNDATIONS.md` T1 and T7).
   - The one computational obstacle left, converting solutions into abstractions, is the open smallest-grammar and library-learning approximation problem (`ASSESSMENT.md` §2). It was recorded and not pursued, and it stays that way.
2. **What this note adds is narrower and exact:**
   - **(C1)** The hierarchy of closure caching can never be a source of compounding. Accumulated layers never lower the cost of the next layer, in any matroid, under any per-layer cost. The modular stack theorem is exactly the case where they do not raise it either. It coordinates fixed representations and cannot build recursively useful ones.
   - **(C2)** The incompatibility of per-layer batching schedules (Theorem B4) costs at most a constant factor, max_i k_i ρ(s_max,i) ≤ k_L², whatever the length of the request sequence. It cannot be the ceiling on cumulative advantage.
   - **(G3)** A state of b bits can speed up discovery by at most a factor (1 + ln M)·2^b over the best memoryless agent with the same prior. Bounded maintenance means bounded speedup.
   - **(T1, T2)** On a stationary task stream every agent's speedup is bounded by a constant, and the total decrease in marginal discovery work is summable. Speedup that grows without bound happens if and only if the information the past carries about the next task diverges, up to a log(1 + ln M) slack. That requires tasks whose size grows.
   - **(T5)** That information condition is necessary but not sufficient for computational compounding. Pseudorandom task streams carry full information but give a polynomial-time agent no speedup.
3. **Answer to the objective.**
   - Achievements can compound faster than their upkeep: speedup can be exponential in the stored bits while upkeep is linear in them (T3b). This happens only on non-stationary streams with growing tasks predictable from the past.
   - On stationary streams it never happens beyond a constant factor. If upkeep grows without bound there, accumulation eventually becomes a net loss (T3a), the utility problem in theorem form.
   - Whether an architecture can *deliberately* stay in the compounding regime turns on computing the conditional search order cheaply. That is impossible in general under standard cryptographic assumptions (T5). For library learning it is the open approximation problem already recorded.

## 1. The recursive acquisition model

**Tasks.** A stream of pairs (X_n, S_n), n = 1, 2, …, with joint law P.
- X_n is the instance, which the agent sees.
- S_n is the structure to be discovered, one of M_n candidates.
- A verifier answers "is s correct for X_n?" at cost v per call.

**Agent.** Before task n it holds a state Z_{n−1} taking at most 2^{b_{n−1}} values. The state is a function of the history H_{n−1} = ((X_j, S_j))_{j<n} and of the agent's own randomness.
- On task n it proposes candidates in an order π_n = π(Z_{n−1}, X_n) until the verifier accepts.
- G_n is the number of proposals.
- It then updates Z_n = U(Z_{n−1}, X_n, S_n).

**What "reduces the cost of discovering subsequent structures" means here.** A previously acquired structure changes π on tasks whose answers it does not determine. That is the difference from answering more queries.

**The ledger: every cost charged on task n.**

| Cost | Symbol | Lower bound available |
|---|---|---|
| Search and verification | v·E[G_n] | G1 below |
| Derivation: computing the order π_n from Z_{n−1} | D_n ≥ 0 | T5: can be super-polynomial |
| Rewriting: changing the stored state | W_n | `BATCHING.md` B6: ≥ n_q(s, d) per revision of rank distance s in a d-robust subspace store |
| Storage and redundancy | σ·L_n, where L_n is the stored length | `GRADED_REDUNDANCY.md`: 7, 12 or 17 by architecture |
| Coordination, in a hierarchy | K_n ≥ 0 | C1, C2 |

Total per-task cost: C_n = v·E[G_n] + D_n + W_n + σL_n + K_n.

**Baseline.** The best memoryless agent with the same prior proposes in decreasing order of P(s | X_n). Its expected count is g⁰_n. The speedup on task n is Γ_n = g⁰_n / E[G_n].

**Three kinds of accumulator.**
- **Result accumulator.** Its order on any task whose answer is not determined by (Z, X_n) is the memoryless order.
- **Mechanism accumulator.** Its order depends on Z through a fixed rule.
- **Mechanism-acquiring accumulator.** The rule itself is chosen from the history. Formally it is a fixed rule one level up (§3, T4).

**Entropy used throughout.** The conditional Rényi entropy of order 1/2, in Arikan's (Arimoto's) form:

  H(S | Y) = log2 Σ_y (Σ_s √P(s, y))², with H(S) when Y is constant.

It is never negative, because (Σ_s √p_s)² ≥ Σ_s p_s.

## 2. Analytical results on the hierarchy

**Lemma C1 (projection; hierarchies are never subadditive).** Consider the hierarchical closure-caching problem in any matroid:
- layers W_1 ⊆ … ⊆ W_L of ranks k_1 < … < k_L, with weights c_i ≥ 0;
- requests that must lie in W_1;
- each layer's cost a function of its own trajectory only. This covers acquisition, replacement, simplex rewriting in the local architecture, and every nonnegative combination of them.

Write N(1..L) for the nested optimum and OPT_i for the optimum of layer i alone. Then:
- **(a)** N(1..L) ≥ Σ_i c_i OPT_i;
- **(b)** N(1..L+1) − N(1..L) ≥ c_{L+1} OPT_{L+1}.

*Proof.*
- (a) Take any nested schedule. Each request lies in W_1, so it lies in every W_i. The trajectory of layer i alone is therefore a feasible single-layer schedule, and it costs at least OPT_i.
- (b) Restricting an optimal (L+1)-layer schedule to its first L layers leaves a feasible L-layer schedule, still nested. Its top layer is feasible alone. Apply (a) to both parts. ∎

**Consequences (item 3).**
- **Accumulated layers never make the next layer cheaper,** in any matroid.
- **The modular case is the zero point.** Theorem E (stack theorem) says that in a modular matroid equality holds in (a) for every depth, so equality holds in (b) at every step.
- **No interaction either way.** Modularity is the condition under which accumulated layers neither help nor hurt. In this model, the stack property coordinates fixed representations at no overhead. It cannot construct recursively useful abstractions, because any such usefulness would be a strict inequality the other way.
- **The only economy found anywhere in the programme is shared maintenance.** In the global architecture one top-layer code serves every layer: storage 7 against 12 local and 17 independent, and zero rewriting below the top (`GRADED_REDUNDANCY.md`; `BATCHING.md` B5). That is a fixed economy of scope. It does not grow with what is accumulated.

**Corollary C2 (the price of non-nesting batching is a constant).** Work in V = GF(q)^n with the local architecture: layer i stores all [k_i]_q points of W_i, and a move of rank distance s rewrites R_i(s) = q^{k_i−s}[s]_q. Let:
- R*_i be layer i's rewrite optimum alone;
- s_i = min(k_i, n − k_i);
- ρ_i = ρ(q, s_i) = s_i(1 − 1/q)/(1 − q^{−s_i}).

Then

  Σ_i c_i R*_i ≤ N^rew(1..L) ≤ (max_i k_i ρ_i)·Σ_i c_i R*_i + Σ_i c_i k_i q^{k_i−1},

and max_i k_i ρ_i ≤ max_i k_i s_i ≤ k_L².

*Proof.*
1. The lower bound is Lemma C1(a).
2. Run recency-greedy (`DEFECT.md` Theorem 6). It is nested, and moves layer i only at a miss of layer i, and only by one dimension:
   - On a hit at layer i, the request replaces one of that layer's greedy elements and the flat is unchanged.
   - On a miss, the new prefix is x followed by the first k_i − 1 old greedy elements.
3. So its rewriting at layer i is q^{k_i−1} times its acquisition, which is at most k_i(A*_i + 1) by Theorem 6. Here A*_i is the layer's acquisition optimum.
4. By `BATCHING.md` B1(a), R_i(s)/s is non-increasing, so every move of size s ≤ s_i rewrites at least s·q^{k_i−1}/ρ_i. Every schedule acquires at least A*_i, so R*_i ≥ q^{k_i−1}A*_i/ρ_i.
5. Combine steps 3 and 4. ∎

**Consequences (item 4).**
- **A bounded penalty.** Theorem B4 showed that individually optimal batching schedules need not nest. C2 shows the penalty is at most a fixed multiplicative constant, the same for every sequence length. It caps the advantage of a hierarchy by a constant factor; it does not grow with accumulation.
- **What is known of the true factor.** The worst cases found are 29/28 (GF(2)^5) and 18/17 (GF(3)^4). Whether the true worst-case factor grows with k is open (O1).

*Checked* (`compounding_checks.py`, Part B): 840 random instances in GF(2)^4 with ranks (1,2) and (2,3), and in GF(2)^5 with ranks (2,3) and (1,3), with exact single-layer optima by dynamic programming.
- Every recency-greedy move was a unit move.
- Theorem 6 and B1(a) held, and the bound of C2 held in all 840.
- The largest observed ratio of recency-greedy rewriting to Σ R*_i was 2.25, against the bound factor 4.0. This is recency-greedy, an upper bound on the nested optimum, not the nested optimum itself.

## 3. Analytical results on recursive discovery

**Lemma G1 (two-sided guessing bound; [Arikan 1996](https://doi.org/10.1109/18.481781) (not read in full), building on [Massey 1994](https://doi.org/10.1109/ISIT.1994.394764) (not read in full)).** For any agent, E[G_n] ≥ 2^{H(S_n | X_n, Z_{n−1})}/(1 + ln M_n). Proposing in decreasing order of P(s | X_n, H_{n−1}) achieves E[G_n] ≤ 2^{H(S_n | X_n, H_{n−1})}.

*Proof* (self-contained, so nothing here rests on the unread papers).
- **Upper bound.** In decreasing order, every s′ proposed no later than s has P(s′) ≥ P(s). So G(s) ≤ Σ_{s′} √(P(s′)/P(s)), and E[G | context] ≤ (Σ_s √P(s | context))². Averaging over contexts gives 2^H.
- **Lower bound.** A randomized order is an average of deterministic ones, so take a deterministic order for each context. G is then a bijection onto {1, …, M}, so Σ_s 1/G(s) = H_M ≤ 1 + ln M, where H_M is the harmonic number. By Cauchy–Schwarz, (Σ_s √P(s))² ≤ (Σ_s P(s)G(s))(Σ_s 1/G(s)). Average over contexts. ∎

**Lemma G2 (conditioning reduces; the agent's own randomness does not help).**
- H(S | Y, Z) ≤ H(S | Y).
- If S and Z are independent given Y, equality holds.
- In particular H(S_n | X_n, Z_{n−1}) ≥ H(S_n | X_n, H_{n−1}).

*Proof.* For fixed y, Minkowski's inequality in z gives √(Σ_z (Σ_s √P(s,y,z))²) ≤ Σ_s √(Σ_z P(s,y,z)). Square and sum over y. For the second claim: if P(s | y, z) = P(s | y), each term factors as P(y,z)(Σ_s √P(s | y))². For the third: apply the first two to (H_{n−1}, Z_{n−1}). ∎

**Lemma G3 (the state ceiling).**
- H(S | X, Z) ≥ H(S | X) − log2 |Z|.
- Hence any agent with a b-bit state has Γ_n ≤ (1 + ln M_n)·2^b.

*Proof.* For fixed x, Cauchy–Schwarz gives Σ_z a_z² ≥ (Σ_z a_z)²/|Z|. Also Σ_z √P(s,x,z) ≥ √P(s,x). Then Γ_n = g⁰_n/E[G_n] ≤ 2^{H(S|X)}·(1 + ln M)/2^{H(S|X) − b}, using G1 at both ends. ∎

**What G3 means.**
- The memory an agent maintains must be at least log2 Γ − log2(1 + ln M) bits.
- Speedup can be exponential in maintained bits, never more.
- *Bounded maintenance implies bounded speedup.*

**Lemma G4 (exact log-work identity; elementary, probably known).** For any fixed order π with count function G_π, let Q_π(s) = (1/G_π(s))/H_M. Then

  E log2 G_π = H_Shannon(P) + D(P ‖ Q_π) − log2 H_M.

*Proof.* log2 G = log2(1/Q_π) − log2 H_M. Take expectations. ∎

Log-work is therefore exactly coding against the Zipf-shaped distribution that the order induces. The redundancy theory of universal coding transfers to it directly (T4).

*Checked* (Part A): 2,000 random joint distributions, M ≤ 8.
- G1 to G3 held with worst slack ≤ 0 (the upper bound was attained to within 2·10⁻⁷).
- G4 held to 2·10⁻¹⁵.

**Theorem T1 (stationary streams: compounding is transient and bounded).** Let the pairs (X_n, S_n) be stationary, and let h_n = H(S_n | X_n, H_{n−1}). Then:
- **(a)** h_n is non-increasing. The ideal per-task bound d_n = 2^{h_n} decreases to a limit d_∞ ≥ 1.
- **(b)** The total decrease Σ_n (d_n − d_{n+1}) = d_1 − d_∞ is finite.
- **(c)** For every agent and every n, Γ_n ≤ (1 + ln M)·2^{h_1 − h_∞}. Over N tasks the ratio of memoryless to accumulated total work is at most the same constant.

*Proof.*
- (a) h_{n+1} ≤ H(S_{n+1} | X_{n+1}, (X_j, S_j)_{2 ≤ j ≤ n}) = h_n. The inequality drops the oldest pair (G2); the equality is the shift (stationarity).
- (b) Telescoping.
- (c) G1 and G2: g⁰_n ≤ 2^{h_1} and E[G_n] ≥ 2^{h_n}/(1 + ln M) ≥ 2^{h_∞}/(1 + ln M). ∎

This is the guessing-moment analogue of the monotone conditional entropy of a stationary process (Cover and Thomas, Theorem 4.2.1) and of predictive information ([Bialek, Nemenman and Tishby 2001](https://doi.org/10.1162/089976601753195969) (not read in full)).

**Theorem T2 (non-stationary streams: necessary and sufficient conditions for unbounded compounding).** Let I_n = H(S_n | X_n) − h_n ≥ 0. Then:
- **(a)** An agent with unbounded memory has 2^{I_n}/(1 + ln M_n) ≤ Γ_n ≤ (1 + ln M_n)·2^{I_n}.
- **(b)** Γ_n → ∞ is achievable if I_n − log2(1 + ln M_n) → ∞, and only if I_n + log2(1 + ln M_n) → ∞.
- **(c)** It requires b_{n−1} ≥ log2 Γ_n − log2(1 + ln M_n) → ∞.
- **(d)** It requires M_n → ∞, since I_n ≤ log2 M_n.

*Proof.* (a) is G1 applied with and without the history. (b) follows from (a). (c) is G3. (d) holds because the Rényi entropy of M values is at most log2 M. ∎

**Item 1, as a necessary and sufficient condition.**
- **Ideal agent, uncharged.** Marginal discovery work falls from task n to n + 1 only if h_{n+1} < h_n + log2(1 + ln M_{n+1}). It does fall if h_{n+1} + log2(1 + ln M_{n+1}) < h_n. The exact version without slack is g*_{n+1} < g*_n, where g*_n is the expected rank of the true structure in the posterior order. That version is exact but uninformative.
- **Two different sources of a fall,** both appearing as I_n > 0:
  - exhaustion of a finite hypothesis space, which is saturation (§4);
  - genuine dependence of new structures on old ones.
  
  Only the second can be unbounded, and only on growing tasks (T2d).
- **With every cost charged** (ledger, §1), C_{n+1} < C_n if and only if

  v(E[G_n] − E[G_{n+1}]) > ΔD + ΔW + σΔL + ΔK.

**Theorem T3 (the maintenance dichotomy).**
- **(a) Stationary streams.**
  - If stored length L_n → ∞ at storage price σ > 0, then C_n ≥ σL_n → ∞. Per-task cost eventually exceeds the memoryless agent's v·d_1, so accumulation becomes a net loss. This is Minton's utility problem ([Minton 1990](https://doi.org/10.1016/0004-3702(90)90059-9) (not read in full)) as a theorem for stationary streams.
  - If L_n stays bounded, then b_n is bounded, and Γ_n is bounded by G3.
  - Either way there is no genuine compounding.
- **(b) A stream on which compounding outpaces upkeep exists, with append-only maintenance.**
  - Let S_n = (S_{n−1}, U_n), with U_n uniform on an alphabet of size a, independent, and X_n = n. Then M_n = a^n, g⁰_n ≥ a^n/(1 + n ln a) by G1, and an agent that stores S_{n−1} needs (a + 1)/2 guesses.
  - Its maintenance is σ·n·log2 a of storage plus log2 a bits written per task. With a d-robust store, at least d symbols are written per new dimension (B6/B7 with s = 1).
  - The saving is exponential in n; the upkeep is linear.
  - Here the past *is* a mechanism: it changes the order on a task that no stored result answers.

**Theorem T4 (results, mechanisms, and mechanisms for acquiring mechanisms; item 5).**
- **(a) Result accumulation avoids zero work on new problems.** This is by definition, and it is the precise form of item 7. A stored rank-k flat answers [k]_q derivable queries, yet on the first request outside its closure the work avoided is exactly zero. In closure caching the number of genuinely new structures is at most ν (`FOUNDATIONS.md` T1). Value that grows with the number of derivable queries (T6 there) is linear in the queries served. It is not work avoided on new problems.
- **(b) Mechanism accumulation** with a fixed rule can gain up to 2^{I_n} (T2), and no more than (1 + ln M)·2^b (G3).
- **(c) Mechanisms for acquiring mechanisms.**
  - A rule chosen from the history is a fixed rule over a model class one level up. Take a k-parameter i.i.d. class with Shannon entropy H per task. An agent that orders each task by the Bayes mixture Q_n has G(s) ≤ 1/Q_n(s), so its total log-work over N tasks is at most N·H + (k/2)·log2 N + O(1). This is the classical redundancy bound ([Rissanen 1986](https://doi.org/10.1214/aos/1176350051) (not read in full)).
  - By G4, an agent with a fixed order π pays exactly N·[H + D(P ‖ Q_π) − log2 H_M]. Any order at all pays at least N·[H − log2 H_M], since D ≥ 0.
  - **The separation between the two levels is therefore exactly misspecification at the lower level.** The learning agent beats the fixed order by at least N·[D(P ‖ Q_π) − log2 H_M] − (k/2)·log2 N − O(1). That is linear in N when the fixed order's divergence exceeds log2 H_M ≤ log2(1 + ln M). A further level helps by Θ(N) only if the truth lies outside the lower class. Otherwise it costs O(log N) more, the redundancy of the larger class.
  - Under stationarity, T1(c) bounds every agent, at every meta-level, by the same constant.
  - This sharpens `ASSESSMENT.md` Q4; it does not reverse it.

**Proposition T5 (information is not computation; item 7).** Assume a secure pseudorandom function family F_K : {0,1}^λ → {0,1}^λ. Let K be uniform, X_n = n and S_n = F_K(n). Then:
- **The information is all there.** Σ_{n ≤ N} H_Shannon(S_n | H_{n−1}) = H(S_1, …, S_N) ≤ λ. An unbounded agent ordering by its posterior has total log-work at most λ, so per-task log-work tends to 0.
- **A polynomial-time agent gains nothing.** With poly(λ) proposals it succeeds on a new n with probability at most poly(λ)·2^{−λ} + negl(λ). Otherwise it would distinguish F_K from a random function, whose value at a new point is uniform given the past.

This is a standard hybrid argument, in the spirit of [Kearns and Valiant 1994](https://doi.org/10.1145/174644.174647) (not read in full).

**So:**
- T2's information condition is necessary for computational compounding, not sufficient.
- Exponentially many derivable answers, or full information, need not mean any work avoided.
- What remains is the derivation cost D_n of computing the conditional order. In the library-learning case that cost is governed by the open approximation problem in `ASSESSMENT.md` §2.

## 4. The closure-caching instance

**Proposition T6.** Fix a basis B of size ρ. Give every other element e an independent uniform coordinate vector c_e ∈ GF(q)^ρ; this is the uniform-representation prior. Discovering e's structure means determining c_e, its fundamental circuit with coefficients. Then:
- **Conditional entropy is flat.** Given everything already discovered, the conditional entropy of c_e is ρ log2 q, in both the Shannon and the Rényi sense. So h_n is constant after the basis.
- **Cost per element is flat.** Any learner needs at least ρ log2 q / log2(ρ + 1) rank-oracle calls per element (`FOUNDATIONS.md` T7). Under the binary prior, ρ per element suffices (T2 there).
- **The regime.** Discovery is a one-time mechanism purchase, the basis, followed by flat marginal cost. This is bounded maintenance, not compounding.
- **The opposite case.** For the full projective geometry PG(ρ − 1, q), columns are distinct points, so c_e has (q^ρ − 1)/(q − 1) − (number seen) possibilities. Marginal cost then falls to zero, but by exhaustion of a finite space whose total entropy is log2 of the number of orderings. That is saturation, also bounded.

The measured flat calls per discovery in `LEARNING_GEOMETRY.md` L5 are consistent with this. That learner was not Bayes-optimal, so T6 does not predict its exact numbers.

## 5. The eight items

| Item | Answer | Status |
|---|---|---|
| 1. Necessary and sufficient conditions for decreasing marginal acquisition cost | The conditional Rényi-1/2 entropy of the next structure given everything acquired must fall (up to log(1 + ln M)). Unbounded compounding iff I_n diverges, which needs growing tasks. With all costs, the ledger inequality of §3. | Analytical (G1 to G3, T1, T2); refines established N1 and Q3 |
| 2. Charge every cost | Ledger of §1. Maintenance must be at least log2 Γ bits (G3). Unbounded maintenance on a stationary stream ruins accumulation (T3a). | Analytical |
| 3. The stack property and recursive abstraction | No. Accumulated layers never lower the next layer's cost in any matroid (C1). Modularity is the no-interaction case. The only economy is shared maintenance, fixed in size. | Analytical (C1) |
| 4. Batching incompatibility as a ceiling | Only a constant factor, ≤ max k_i ρ_i ≤ k_L², independent of sequence length (C2). Known worst cases 29/28 and 18/17. | Analytical (C2), checked; tightness open (O1) |
| 5. Results versus mechanisms for acquiring mechanisms | Results avoid zero work on new problems. Mechanisms gain ≤ 2^{I_n}, and ≤ (1 + ln M)2^b. Each meta-level separates from the one below exactly by the lower level's misspecification; otherwise it costs O(log N). | Analytical (T4), largely prior art |
| 6. Strongest existing approaches | §6 | Prior art |
| 7. Work avoided, not derivable queries | T4(a) and T5: derivable answers and full information can coexist with zero work avoided. | Analytical |
| 8. No illustrative experiment | None run. Only exact checks of C2 and G1 to G4. | |

## 6. Comparison with the strongest existing approaches (item 6)

| Area | Closest work | Relation to this note |
|---|---|---|
| Amortized computation | Self-improving algorithms ([Ailon, Chazelle, Clarkson, Liu, Mulzer and Seshadhri 2011](https://doi.org/10.1137/090766437), from a fetch tool's account of the arXiv full text) | The closest prior art. After a training phase, a sorter for product distributions runs in O(n + H(π(I))), the entropy floor. Their Theorem 1.2 is a storage–time trade-off: reaching ε⁻¹(n + H) needs n^{1+Ω(ε)} bits, and reaching O(n + H) for general distributions needs 2^{Ω(n log n)} bits. That is T1 and G3 in a concrete algorithmic setting: compounding saturates at an entropy floor, and approaching the floor costs storage. |
| Amortized inference | The amortization gap ([Cremer, Li and Duvenaud 2018](https://arxiv.org/abs/1801.03558) (not read in full)) | Recognition models are the derivation step D_n. Where they do not generalize they leave a gap, which is T5's warning in statistical form. |
| Algorithm synthesis and universal search | OOPS ([Schmidhuber 2004](https://doi.org/10.1023/B:MACH.0000015880.99707.b2), from a fetch tool's account, earlier session); [Hutter 2002](https://doi.org/10.1142/S0129054102001199) (not read in full) | Bias-optimal reuse of earlier solutions. Their speedup is algorithmic mutual information. T2 is its guessing-moment counterpart with explicit two-sided constants. G3 adds the memory side, which OOPS does not price. |
| Online library learning | DreamCoder ([Ellis et al. 2021](https://doi.org/10.1145/3453483.3454080), fetch-tool account, earlier session); Stitch ([Bowers et al. 2023](https://doi.org/10.1145/3571234) (not read in full)) | These implement mechanism accumulation, with an MDL objective that prices library size. Their computational core is the open approximation problem ([Charikar et al. 2005](https://doi.org/10.1109/TIT.2005.850116) (not read in full)), recorded and not pursued. |
| Learning to learn | [Baxter 2000](https://doi.org/10.1613/jair.731) (not read in full) | Sample bounds for learning the bias. T4(c) is the guessing-work version, in which each level's value is the misspecification of the level below. |
| Universal guessing | [Sundaresan 2007](https://doi.org/10.1109/TIT.2006.887466) (not read in full) | Minimax redundancy of guessing under an unknown source. It is the expected-work analogue of T4(c), which I stated only in log-work. |
| Incremental computation | Self-adjusting computation ([Acar, Blelloch and Harper 2006](https://doi.org/10.1145/1186632.1186634) (not read in full)) | It reuses traces for changed inputs: result reuse on near-repeat problems. It does not change the cost of new problems, which is the T4(a) case. |
| The utility problem | [Minton 1990](https://doi.org/10.1016/0004-3702(90)90059-9) (not read in full) | Empirical, for explanation-based learning. T3a proves it for stationary streams. |
| Hardness of learning | [Kearns and Valiant 1994](https://doi.org/10.1145/174644.174647) (not read in full) | The source of T5's construction pattern. |

**What may be new.**
- C1 and C2 in the closure-caching hierarchy.
- The explicit state ceiling G3, read as "bounded maintenance implies bounded speedup".
- The stationary-versus-growing dichotomy T1 to T3 stated for guessing work.

C1 is an elementary projection. G1, G2 and G4 are known or elementary. T3b and T5 are standard constructions. No composition law here is claimed as new.

## 7. Open problems and conjectures

- **O1.** In modular geometries, is sup N^rew/Σ c_i R*_i bounded independently of k? The known lower bound is 29/28. The upper bound is k_L².
- **O2.** Can a d-robust store of growing rank have amortized O(d) rewriting per appended dimension at near-minimal length n_q(k, d)? B6 gives the lower bound d. Convertible codes ([Maturana and Rashmi 2022](https://doi.org/10.1109/tit.2022.3155972) (not read in full)) may already answer it. This decides whether T3b's linear upkeep survives robustness.
- **Carried over unchanged:** Conjecture D and Conjecture T (`DEFECT.md`), the case M(K4)+p, a polynomial-time frontier for Proposition B3, which concave profiles keep the stack property, and the per-program version of the library-compression exponent (`ASSESSMENT.md` §2).

## 8. Separation of claims

| Kind | Items |
|---|---|
| **Analytical, proved here** | C1, C2, G2, G3, T1, T2, T3, T6; G1 and G4 reproved |
| **Analytical, standard constructions** | T3b, T4(c), T5 |
| **Empirical** | Only exact checks: Part A (2,000 distributions) and Part B (840 instances). Earlier measurements cited, not rerun: L5 and the archived 12-seed simulation (synthetic). |
| **Established prior art** | Arikan, Massey, Sundaresan, Ailon et al., OOPS, Hutter, DreamCoder, Stitch, Baxter, Rissanen, Minton, Kearns–Valiant; and this repository's N1, Q3, Q4, L5, T1, T7 |
| **Conjectures and open problems** | O1, O2; carried-over conjectures listed in §7 |

## 9. Files

- `COMPOUNDING.md`: this note.
- `compounding_checks.py`: Parts A and B. Run with `python3 compounding_checks.py results/compounding_checks_B.csv`. The source's SHA-256 is daefa28d…f81077.
- `results/compounding_checks_B.csv`: one row per Part B instance.
