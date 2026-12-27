# Progressively more economical acquisition: simulation, reconstruction and the locality condition

**Working note, 2026-12-25; published openly 2026-12-26.** Michele Joseph (contradish research). This note follows `FRONTIER.md` and `COMPOUNDING.md` in this folder.
- **Preserved:** neither of those notes is edited, and nor is any earlier protected result. Corrections to `FRONTIER.md` are listed in §3.2 and §4 below.
- **No computation was run.** Every claim here is proved, or cited as prior art. An instantiation of the architecture in §6 would only illustrate a proved bound, so per the standing instruction none was built.

## 0. Verdict

1. **You are right about E1.** It is a relative simulation bound. The universal search it compares against contains the developing agent, and it develops in the same way, so E1 is no impossibility of autonomous development.
   - Against independent reconstruction for each task, retained state gives an advantage that grows without bound, with every cost charged: storage, replay, verification and computation (S1). This is unconditional in a black-box model.
   - Whether to retain or to reconstruct is a rent-or-buy decision for each structure.
2. **Computable versus budget-accessible.** Restructuring leaves the set of computably accessible results unchanged. It can strictly enlarge the set accessible within a finite budget (B1).
   - `FRONTIER.md`'s sentence that a library "cannot enlarge" the frontier at fixed description length and compute was wrong. Its Proposition E2 bounds only the frontier's maximum size.
3. **What E3 excludes** is exactly two comparisons:
   - **(X1)** more than 2^b per task against a memoryless verifying agent that already holds every procedure the agent's b-bit state could select;
   - **(X2)** more than 2^{|A|+1} cumulatively against a universal search that contains the agent and is granted 2^{|A|+1} times the budget.
   
   It excludes nothing else, and says nothing about the significance of discovering a mechanism. `FRONTIER.md` stated it too broadly (§3.2).
4. **Proof complexity has four separate dimensions:** expressive power, proof reuse, representational compression and proof search.
   - Buss's polynomial Frege proofs of the pigeonhole principle show that Haken against Cook measures expressive power, not the introduction of definitions.
   - The value of definitions alone is isolated only by Frege against Extended Frege, which is open. `FRONTIER.md` §5 is corrected in §4.
5. **Natural families with constructive, bounded-cost discovery of a useful representation:** parity (Tseitin) formulas, cardinality (pigeonhole) formulas, and binary matroids in closure caching.
   - In each, the representation class is supplied. The instance's representation is found in polynomial time and yields a verified certificate.
   - Each beats clause learning (CDCL) exponentially, a practical baseline that is resolution in disguise, not an artificially weakened one. None beats Frege.
6. **The architecture.** A capability cache, search measured by length relative to the cache, verification of every output, and a retention policy that adapts to locality.
   - **Theorem C3:** in the chained black-box model, cost per request stays bounded for all time, with storage, search, verification and rediscovery charged, if references reach back a bounded distance.
   - **Against an adversary** that may reference any earlier capability, every deterministic policy pays at least 2√(sσ(k+1)) − s − σ per request after k capabilities. That grows without bound.
   - **Under locality,** the ratio of reconstruction cost to actual cost grows without bound while the absolute cost stays bounded. Absolute marginal cost cannot fall forever: verification is a floor. So "progressively more economical" can only mean a growing ratio.
7. **Comparison at equal primitives and verified outputs:**
   - fixed solvers and incremental computation (reusing results) pay exponentially for each new capability;
   - append-only library learning pays a cost that grows polynomially;
   - strong adaptive search with a recency-weighted prior matches the architecture's search cost and differs only in what it retains.
   
   **Negative result kept:** the architecture adds no search mechanism beyond universal search with frozen subprograms (OOPS) plus forgetting. What it adds is the retention analysis and the locality characterization.
8. **Can the conditions be discovered and maintained?**
   - **Locality and program length:** yes, by doubling, at a bounded overhead.
   - **Retention:** yes, by the break-even rule, which is 2-competitive for each item.
   - **The representation class:** no general method. That is the open obstacle, and it is hard in the worst case.
   - **The task stream's locality:** guaranteed if the agent formulates its own next targets, but then value must be fixed from outside. Value and locality may conflict.

## 1. Universal simulation against independent reconstruction (item 1)

**Three references** for an agent A that runs for N tasks:

| Reference | Retains state across tasks? | Cost |
|---|---|---|
| A itself | Yes: b_n bits after task n | C_A = Σ_n (search + verification + derivation) + σ·Σ_n b_n |
| R_sim: universal search over programs, simulating each with its state kept | Yes, for every simulated program, A included | ≤ 2^{|A|+1}·C_A (E1). In bounded space it restarts with doubled limits, which replays A's trajectory at a factor 4 in time. |
| R_rec: independent reconstruction for each task, with no state kept between tasks | No | Σ_n Rec_n, where Rec_n is the least cost of producing a verified solution to task n from scratch |

**The chained black-box world** (unconditional, because it is a query model).
- Let s_0 be empty and s_j = (s_{j−1}, u_j), with each u_j uniform on {0,1}^k and independent.
- Task j is to output s_j.
- Verifier V_j accepts exactly s_j, at cost 1 per call.

**Theorem S1.**
- **(a) The agent.** An agent retaining s_{j−1} pays expected (2^k + 1)/2 calls for task j. It stores jk bits.
- **(b) Reconstruction with replay** (past verifiers stay available) pays exactly j(2^k + 1)/2 expected calls for task j.
  - Over N tasks the ratio to the agent's search cost is (N + 1)/2.
- **(c) Reconstruction without replay** (only V_j exists at task j) pays (2^{jk} + 1)/2.
- **(d) R_sim** pays at most 2^{|A|+1} times the agent's cost. It is itself a state-retaining developer.

*Proof.*
- (a) G1 for a uniform needle.
- (b) A call to V_i on a candidate with a wrong prefix returns 0 whatever u_i is, so it carries no information about u_i. Information about u_i therefore comes only from V_i calls that carry the correct s_{i−1}. The j needles are found one after another, and each is a uniform search of expected cost (2^k + 1)/2.
- (c) s_j is uniform on 2^{jk} values.
- (d) E1. ∎

**The storage charge, and when retention pays.**
- Retention costs σk per period for each needle kept. Replaying a needle costs (2^k + 1)/2 at every later use.
- If item i is used every period, retaining it pays if and only if σk < (2^k + 1)/2.
- In general, keeping or dropping a structure whose future uses are unknown is the rent-or-buy problem of [Karlin, Manasse, Rudolph and Sleator 1988](https://doi.org/10.1007/BF01762111) (not read in full). The break-even rule is 2-competitive: keep an unused structure until its accumulated storage cost equals its rediscovery cost, then drop it.

**The computational analogue.** For explicit strings (not verifiable search), logical depth gives an unconditional time lower bound for stateless reconstruction ([Bennett 1990](https://doi.org/10.1093/oso/9780198537748.003.0008) (not read in full)). Every program shorter than K(x) + c that prints x runs for at least depth_c(x) steps. So a retained deep object saves at least its depth on every use, unless the reconstructor is long enough to contain it.

For verified search in the ordinary computational model, a lower bound for R_rec needs an assumption such as one-way functions. In the black-box model above it needs none.

## 2. Computably accessible against budget-accessible (item 2)

**Definitions.**
- Comp is the set of verified pairs that some program outputs.
- Acc_B(X) is the set of verified pairs that system X outputs within budget B, every cost charged.

**Proposition B1.**
- **(a)** Comp is the same for every agent and every restructuring.
- **(b)** Acc_B can strictly grow by restructuring. In the chained world, an agent holding s_j has s_{j+1} ∈ Acc_B with probability at least B/2^k for B ≤ 2^k. Without state and without replay it needs a budget of order 2^{(j+1)k}.
- **(c)** E1 gives Acc_B(A) ⊆ Acc_{2^{|A|+1}B}(LS), and nothing at equal budgets. For any agent with |A| ≥ 300 bits the budget on the right exceeds 10⁹⁰ times B, so the inclusion has no practical content.

*Proof.* (a) holds by definition. (b) is S1. (c) is E1 restated. ∎

So endogenous restructuring can expand the practically accessible frontier while leaving the computable frontier unchanged. That is the regime that matters.

## 3. What the escape-route theorem excludes (item 3)

### 3.1 The exact content of E3

`FRONTIER.md` E3 is the conjunction of two comparisons:
- **(X1) per task.** It rules out a speedup above 2^b against a memoryless agent that verifies every output and knows the map from the agent's 2^b possible states to the procedures they select (M1, M2). That reference is itself a 2^b-way parallel search over the agent's possible mechanisms.
- **(X2) cumulative.** It rules out an advantage above 2^{|A|+1} against universal search that enumerates A and is given 2^{|A|+1} times the budget (E1).

**What E3 does not exclude:**
- advantage over fixed solvers;
- advantage over incremental computation, or any reference that reuses results only;
- advantage over independent reconstruction for each task (S1);
- advantage over universal search at equal or practical budgets (B1(c));
- advantage over any reference that does not contain the acquired mechanism.

**What E3 does not address.** The significance of the agent having discovered the mechanism. E3 is a statement about cost ratios, given that the reference already enumerates the mechanism. Which systems actually reach a mechanism within realistic budgets is the question this note studies.

### 3.2 Errata for FRONTIER.md (the file is not changed)

1. **§0, item 4, and the remark after E2.** "A library ... cannot enlarge" the frontier at fixed (ℓ, C): wrong. E2 bounds the maximum possible size only (2^{ℓ+1} formulable problems, C verified outputs). Within those bounds a library can enlarge the frontier (B1(b)).
2. **§0, item 4, and the remark after E3.** "Enlargement is never self-sufficient against an equally capable, verifying reference" is too broad. "Equally capable" must mean reference X1 or X2 above. Route (b), "a reference restricted in kind", covers every practical reference, including universal search at a practical budget.
3. **§0, item 5, and the §5 table.** "Introducing definitions gives an exponential advantage over reusing results (Haken against Cook)" conflates expressive power with definitions. See §4.
4. **The broad reading** that intelligence cannot expand its discoverable frontier without outside help does not follow from E1. E1 is a relative simulation bound.

## 4. Proof complexity, four dimensions (item 4)

| Dimension | Comparison that isolates it | What is known |
|---|---|---|
| Expressive power of a proof line | Resolution (clauses), bounded-depth Frege (constant-depth formulas) and Frege (all formulas), on the pigeonhole principle (PHP) | Resolution needs size 2^{Ω(n)} ([Haken 1985](https://doi.org/10.1016/0304-3975(85)90144-6) (not read in full)). Bounded-depth Frege needs superpolynomial size ([Ajtai 1988](https://doi.org/10.1109/sfcs.1988.21951) (not read in full)), in fact exponential ([Krajíček, Pudlák and Woods 1995](https://doi.org/10.1002/rsa.3240070103); [Pitassi, Beame and Impagliazzo 1993](https://doi.org/10.1007/BF01200117) (both not read in full)). Frege has polynomial-size proofs, with no extension rule ([Buss 1987](https://doi.org/10.2307/2273826) (not read in full)). So PHP's short proofs come from formulas that can count. |
| Proof reuse (citing earlier lines) | Tree-like against dag-like resolution | Exponential separation ([Ben-Sasson, Impagliazzo and Wigderson 2004](https://doi.org/10.1007/s00493-004-0036-5) (not read in full)) |
| Representational compression (naming subformulas, so that lines become circuits) | Frege against Extended Frege | Open. No superpolynomial Frege lower bound is known (`FRONTIER.md` §5). |
| Proof search | Automatability | Tree-like resolution: quasi-polynomial. Resolution: NP-hard to automate. Extended Frege and Frege: infeasible under cryptographic assumptions (`FRONTIER.md` §5). |

**Correction.** Extended resolution adds expressive power and compression at the same time: an extension variable lets a clause speak about a formula. So Haken against Cook measures both together. Buss shows the PHP gap needs only the expressive part. **The value of introducing definitions, isolated, is exactly Frege against Extended Frege**, which stays open and is not attempted here.

## 5. Natural families with constructive, bounded-cost discovery (item 5)

| Family | Representation discovered | Discovery cost | Verified output | Against resolution / CDCL | Against Frege |
|---|---|---|---|---|---|
| Parity: Tseitin formulas, XOR-encoded linear systems | Linear equations over GF(2). Each parity on k variables is encoded by its 2^{k−1} clauses, and detecting them costs O(m·2^k) for m clauses ([Soos, Nohl and Castelluccia 2009](https://doi.org/10.1007/978-3-642-02777-2_24) (not read in full) uses this in a solver). | Detection, then Gaussian elimination in O(n³) bit operations | A certificate: each equation's clauses are present, and a listed combination of equations gives 0 = 1. It is checkable in polynomial time. | Tseitin formulas on expanders need exponential resolution ([Urquhart 1987](https://doi.org/10.1145/7531.8928) (not read in full)). CDCL is p-equivalent to resolution ([Pipatsrisawat and Darwiche 2011](https://doi.org/10.1016/j.artint.2010.10.002) (not read in full)). | Not a separation. Frege can carry out the parity reasoning; I did not check a specific source for this family. |
| Cardinality: pigeonhole and at-most-one encodings | Cardinality constraints, recovered from cliques of binary clauses. Detection is exact for direct encodings ([Biere, Le Berre, Lonca and Manthey 2014](https://doi.org/10.1007/978-3-319-09284-3_22) (not read in full)). | Polynomial for direct encodings | A cutting-planes proof of polynomial size ([Cook, Coullard and Turán 1987](https://doi.org/10.1016/0166-218X(87)90039-4) (not read in full)), checkable line by line | Exponential (Haken) | Not a separation (Buss) |
| Binary matroids (closure caching) | A GF(2) representation, learned from oracle answers | n + ρν queries in total, so ρ per element with a working set of one basis (`FOUNDATIONS.md` T2) | Exact checking (`LEARNING_GEOMETRY.md` L1) | Not applicable | Not applicable |

**What is and is not discovered.** In each family the class of representation (linear, cardinality) is supplied. What is discovered, constructively and at bounded cost, is the instance's representation within that class. Discovering the class itself is the open part (§8).

## 6. An architecture, and the locality theorem (item 6)

**Model (a capability chain).**
- Capabilities 1, 2, 3, … arrive in order. Capability j can be produced (found and verified) at cost s once capability j − 1 is in the cache.
- A missing link must be rediscovered. In the chained black-box world rediscovery is forced link by link (S1(b)), so the cost of producing j from a cache S is s·(j − max{i ≤ j : i ∈ S ∪ {0}}).
- **Requests.** At each step there is either a new capability or a reference to an existing one, which must be produced again, verified.
- **Costs.** The cache holds m capabilities. Storage costs σ per capability per step. Searching with m cached items carries an extra dilution cost d(m), non-decreasing.

**Mechanisms, not outputs.**
- In the chained world the cached items are data.
- When capabilities are procedures and search enumerates programs over the primitives P plus the cache, the same cost structure appears:
  - s(m) ≤ v·Σ_{i≤ℓ}(p + m)^i, where ℓ is the length of the new capability relative to the cache, p = |P|, and v is the cost of one verification;
  - without the cache, the cost is v·Σ_{i<L_j} p^i (when distinct programs give distinct functions), where the base length L_j grows along the chain.
  - Capability j − 1 contributes as a procedure that capability j's program calls. That is the sense in which A helps find B and A and B help find C.
- In program domains, the chained rediscovery cost is an assumption: no shortcut around a missing predecessor. It is true in the black-box world, and it is the worst case otherwise.

**Theorem C1 (sufficiency: locality).** Call references w-local if every reference is to one of the w most recently acquired capabilities.
- **Known w.** The window policy keeps the w most recent capabilities. Its cost per request is at most max(s, v) + σw + d(w) for all time.
- **Unknown w.** Start with a window of 1 and double it at each miss, rediscovering the missed item. Misses stop once the window reaches w, after at most ⌈log2 w⌉ + 1 of them. The one-time extra cost is at most s·w·(⌈log2 w⌉ + 1), and storage per step is at most 2σw.

*Proof.* While the window is at least w, every referenced item and the newest item are cached. A miss doubles the window, and the rediscovery gap is at most w. ∎

**Theorem C2 (necessity, unconditional in the chained world, for deterministic policies).** Let any deterministic policy cache at most m capabilities among 1, …, k. An adversary that references the last item of the longest uncached run forces a cost of at least s·⌈(k − m)/(m + 1)⌉ on that request. With storage, the total per request is at least 2√(sσ(k + 1)) − s − σ, for every choice of m.

*Proof.*
1. The k − m uncached items form at most m + 1 runs, so some run is at least (k − m)/(m + 1) long. Producing its last item requires rediscovering every link of the run (S1(b)).
2. The total is s(k + 1)/(m + 1) − s + σ(m + 1) − σ, which is at least 2√(sσ(k + 1)) − s − σ by the AM–GM inequality. ∎

Randomized policies are not covered. For paging, randomization is known to lower competitive ratios; the deterministic picture is in [Sleator and Tarjan 1985](https://doi.org/10.1145/2786.2793) and, for items of different sizes and costs, [Young 2002](https://doi.org/10.1007/s00453-001-0124-5) (neither read in full). I did not prove a randomized bound.

**Corollary C3 (characterization in the chained world, with σ, s > 0).**
- If references are w-local for some w, bounded cost per request is achievable, and C1 achieves it without knowing w.
- If references may reach back arbitrarily far, no deterministic policy keeps the cost per request bounded: it grows at least like √k.
- For stochastic reference streams the expected cost depends on the distribution of reuse distances, as with stack distances in paging. I did not characterize this.

**Proposition C4 (absolute economy has a floor).**
- Every new verified capability costs at least one verifier call, v > 0. A non-increasing cost sequence bounded below converges, and its total decrease is finite (as in `COMPOUNDING.md` T1).
- So "progressively more economical" cannot mean absolute marginal cost falling forever.
- It can mean Γ_j = (reconstruction cost)/(actual cost) → ∞ with the actual cost bounded. Under C1:
  - Γ_j ≥ j(2^k + 1)/2 ÷ (max(s, v) + σw + d(w)) in the replay world;
  - Γ_j is exponential in j without replay.

## 7. Comparison at equal primitives, equal verification and equal budgets (item 7)

Every method below verifies every output with the same verifier. None is weakened: each is given the same primitives, and the library methods the same right to add capabilities. Costs are per new capability j in the program-domain version of §6.

| Method | Per-capability cost | Bounded under w-local streams? | Under non-local streams |
|---|---|---|---|
| Fixed solver: enumeration over P with observational-equivalence pruning, restarted per task | Distinct functions of base length < L_j, exponential in L_j | No | No |
| Incremental computation: the pruning table persists across tasks (results reused, search metric unchanged) | Each distinct function of base length < L_j is enumerated once overall, so the cost is still exponential per new level | No | No |
| Append-only library learning: solutions become primitives, never dropped (DreamCoder- and Stitch-style abstraction without pruning; OOPS frozen code with uniform call probabilities) | v·Σ_{i≤ℓ}(p + j)^i + σj | No: grows polynomially in j (dilution plus storage) | No: grows polynomially |
| Strong adaptive search: Levin/OOPS with a learned recency prior over cached capabilities, P(rank r) ∝ r^{−(1+ε)}, never forgetting | Naming a capability at recency rank r costs about (1 + ε)log2 r bits, so search is bounded for references within rank w, but storage is σj | No: storage grows | No (C2) |
| This architecture: cache with the locality-adaptive window (C1), search relative to the cache, verification | max(s, v) + σ·2w + d(2w) per request, plus a one-time s·w·(log2 w + 1) | **Yes** | No (C2 binds every deterministic policy) |

**Negative result kept.** The strong adaptive baseline with forgetting added *is* this architecture. The only contributions beyond OOPS-style reuse with a recency prior are:
- the retention analysis (C1 to C3);
- the observation that bounded upkeep forces forgetting, and that forgetting is safe exactly under locality.

Library learning (DreamCoder, Stitch) adds the abstraction step: compressing solutions into reusable fragments. That step is NP-hard and APX-hard in its string special case (`ASSESSMENT.md` §2), so C1's bounds hold only where the useful fragments are the solutions themselves or are otherwise found cheaply.

## 8. Can the enabling conditions be discovered and maintained?

| Condition | Discoverable? | Maintainable? |
|---|---|---|
| Bounded relative length ℓ of new capabilities | Yes. Enumerating by increasing length finds it online; the shorter lengths add at most a factor (p + m)/(p + m − 1) over knowing ℓ. | Not by the agent: it is a property of the stream, or of the targets the agent chooses |
| Locality w of references | Yes. A miss is observed and verified, and doubling (C1) adapts. | Yes, by window or LRU retention |
| Retention break-even | Yes, by measuring storage and rediscovery costs | Yes, by the break-even rule, 2-competitive per item |
| The representation class (linear, cardinality, …) | **No general method.** Worst-case hard (non-automatability; smallest grammar). For natural families there is no theorem either way. | Once found, as any cached capability |
| Locality of valuable targets | If the agent formulates its own next targets as short extensions of recent capabilities (PowerPlay-style), locality holds by construction. | Value must then be fixed from outside, and valuable targets need not be local. This conflict is open. |

## 9. Kinds of negative result

| Kind | Results |
|---|---|
| **Mathematical impossibility (unconditional)** | Guessing bounds (G1) and the 2^b ceiling for reference X1 (M1); E1 for reference X2; C2's √k growth for non-local streams with storage cost (chained world, deterministic policies); C4's floor on absolute marginal cost; the Rényi characterization's two-sided slack (`FRONTIER.md` I1) |
| **Worst-case hardness (conditional on P ≠ NP or on cryptographic assumptions)** | Non-automatability of resolution, Frege and Extended Frege; hardness of smallest-grammar and abstraction learning; T5 (pseudorandom streams) |
| **Practical infeasibility (no theorem, only resource size)** | Universal search's 2^{|A|} constants; exhaustive enumeration at base lengths L_j; replaying long developmental trajectories |
| **Open** | Frege against Extended Frege; optimal proof systems; discovering representation classes for natural families; randomized versions of C2; stochastic reference streams |

## 10. Prior art and what is new

**Prior art:**
- rent-or-buy retention (Karlin et al.);
- paging lower bounds and LRU (Sleator–Tarjan; Young);
- logical depth (Bennett);
- every proof-complexity result in §4 and §5;
- XOR and cardinality detection in SAT solvers;
- OOPS and library learning (`COMPOUNDING.md` §6).

**New here, all elementary:**
- S1's separation of simulation from reconstruction, in the chained black-box world;
- B1 and the correction of `FRONTIER.md` E2;
- the exact scope of E3 (X1, X2);
- the four-dimension separation as applied to the pigeonhole evidence;
- C1 to C4: the locality characterization of bounded-cost acquisition, with the √k lower bound;
- the equivalence of the architecture with OOPS-style search plus forgetting.

I did not find C2 stated for capability libraries, but it is a direct adaptation of caching lower bounds.

## 11. Files

- `ACQUISITION.md`: this note. No code. Every result is a proof or a citation.
