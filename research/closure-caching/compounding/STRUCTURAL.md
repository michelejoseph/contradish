# Structural locality: can a generating representation replace temporal locality?

**Working note, 2026-12-25; published openly 2026-12-26.** Michele Joseph (contradish research). This follows `ACQUISITION.md`, `FRONTIER.md` and `COMPOUNDING.md` in this folder.
- **Preserved:** none of those three notes is edited, and nor is any earlier protected result. Corrections to `ACQUISITION.md` are listed in §1.3.
- **Code:** `structural_checks.py` (pure Python, offline, no model calls, no paid calls). It checks exactly two precise claims: the checkpoint policy of §1.1 and the budgeted linear closure of §3.2.

## 0. Verdict

1. **Audit 1: `ACQUISITION.md` C1 is false for unknown locality.**
   - **The failure.** Retain only the newest capability for k steps, then receive the first request for item k − 1. The nearest surviving checkpoint is item 0, so the request costs s·(k − 1), which is unbounded in elapsed time.
   - **The lower bound.** No policy with bounded storage avoids this. For every such policy there is a fixed w and a w-local stream whose first-miss cost grows without bound (K1).
   - **The repair.** Dyadic checkpoints keep about log2 t + 1 items, maintain themselves without any rediscovery, and serve a first reference at distance d with at most 2d rediscovered links (K2). Θ(log t) storage is necessary and sufficient (prior art in spirit: logarithmic checkpointing and reversible pebbling).
2. **Audit 2: exponential separation needs two conditions.** With intermediate verifiers, reconstruction costs the sum of the individual searches. An exponential gap is justified only when:
   - there are no verifiable intermediate checkpoints; and
   - the information identifying them is a substantial part of the jk bits. b bits of it cost at most a factor 2^b (J1).
   
   Separately, `ACQUISITION.md` C2 needs a pairwise-chained world: in the nested chain it cites, the newest item contains every earlier one.
3. **The new model.** Capabilities are executable mechanisms, linked by derivation rules with explicit costs. A capability lies in the cost-sensitive closure cl_B(R) if it can be reconstructed from the retained set R within budget B. Its properties:
   - It is extensive and monotone, but not idempotent.
   - It composes only with a multiplicative loss of budget.
   - It has no exchange property in general.
4. **Analogues of rank, closure, bases and modularity** exist in exactly the regimes where a decoder exists, and break at tight budgets.
   - **Linear capabilities with unlimited budget:** a matroid (rank = dimension, exchange, equal-size bases), with decoding by elimination.
   - **Linear capabilities at a finite budget:** exchange still holds, but there is no rank. In GF(2)^4 with budget 2, the inclusion-minimal generating sets have sizes 5, 6 and 8. Membership is NP-complete and the generating test is Π₂-complete.
   - **Permutation capabilities:** no exchange, and minimal generating sets vary in size. A rank-like ceiling exists: at most ⌈3n/2⌉ − b(n) − 1 genuinely new generators in S_n, ever, where b(n) is the number of ones in the binary expansion of n. log-order is supermodular, not submodular. A polynomial decoder exists: sifting through a stabilizer chain.
5. **Central result: decoding is necessary, and sufficient in algebraic regimes.**
   - **Theorem D (necessity).** If the reconstruction can only test candidates for equality with the requested capability, and the request is independent of what is retained, then no retained representation of any size lowers the average access cost below (N + 1)/2 over N capabilities. In this black-box setting, locality can come only from correlation between requests and state, such as recency. It cannot come from a generating representation.
   - **Theorem SL (sufficiency).** If the reconstruction may observe the requested capability (evaluate it), a stabilizer chain of O(n²) stored permutations reconstructs any of up to n! capabilities in O(n²) time, verified, regardless of when it was acquired. Every method whose candidate order does not depend on the request needs (N + 1)/2 on average.
   - So structural locality is possible, and it replaces temporal locality, exactly where the requested capability can be observed and decoded into a derivation.
6. **Item 9: a new generator does cheapen the discovery of further generators.**
   - With the chain, certifying that a candidate is new costs O(n²), and integrating it costs polynomial time.
   - Any request-independent method needs at least |H| candidates to certify novelty against the current group H.
   - Over a lifetime in S_n the restructuring happens at most ⌈3n/2⌉ times.
   - **Negative result kept.** The mechanism is classical computational group theory. What is new is its statement as a separation for capability retention.
7. **What stays open.** Recognizing that an unfamiliar capability domain has a decodable algebraic structure, and building the decoder, when the domain is not presented algebraically. That is the same obstacle as before, discovering the representation class, in a sharper form.

## 1. The two audits

### 1.1 Audit 1: unknown locality (`ACQUISITION.md` C1)

**The model.** This is the pairwise-chained world of §1.2. Producing item j from a cache S costs s times the gap from j down to the nearest cached item at or below j (item 0 is free).

**The failure of C1.**
- The window policy with initial window 1 keeps only the newest item.
- After k acquisitions with no reference, the first reference to item k − 1 costs s·(k − 1).
- The stream is 2-local, so C1's bound s·w·(⌈log2 w⌉ + 1) is violated as soon as k exceeds a constant.
- *Checked:* 9, 999 and 999,999 links for k = 10, 1,000 and 10⁶.
- The error is in C1's proof, which treated the rediscovery gap as at most w.

**Theorem K1 (bounded storage cannot serve unknown locality).** Take any policy that holds at most m items at every step. On a stream of new acquisitions only, there is a fixed w, and a w-local reference, whose cost is unbounded as the elapsed time grows.

*Proof.*
1. At time k, the held items cut [0, k] into at most m + 1 gaps, whose lengths sum to k. So some gap is unbounded along the sequence of times.
2. Let j₀ be the lowest-indexed gap that is unbounded. The gaps below it are bounded, so its lower end stays at a bounded age a, and w = a + 2 is fixed.
3. A reference to the item just above that lower end lies within distance w. It costs s·(length of the gap − 1), which is unbounded. ∎

**Theorem K2 (dyadic checkpoints).**
- **The policy.** At each time t and each level j, keep the largest and second-largest multiples of 2^j that are at most t.
- **(a) Storage.** At most about 2 log2 t + 2 items. *Checked:* never more than 16 items up to t = 50,000.
- **(b) Free maintenance.** The policy maintains itself without rediscovery: every item it holds at t + 1 was held at t, or is t + 1.
- **(c) Cost.** A first reference at distance d is served with at most 2d rediscovered links. *Checked:* the worst ratio was 1.90·d.
- **(d) Necessity.** Θ(log t) items are necessary to serve every distance d at cost O(d). Each scale [c^i, c^{i+1}] needs a held age within it.

*Proof.*
- (b) A multiple of 2^j stays a multiple of 2^j. When t + 1 becomes the largest multiple, the old largest becomes the second.
- (c) Sketch only: for d between 2^j and 2^{j+1}, the level-(j+1) checkpoints give a held age between d and 2^{j+2}, and the finer levels refine it to at most about 2d. The constant 2 rests on the check, not on a complete proof.
- (d) The held ages must meet every geometric scale up to t, and there are log_c t of them. ∎

**Prior art.** This is the reversal-checkpointing trade-off: [Bennett 1989](https://doi.org/10.1137/0218053) and [Levine and Sherman 1990](https://doi.org/10.1137/0219046) for reversible computation, and [Griewank 1992](https://doi.org/10.1080/10556789208805505) for reverse-mode differentiation (none read in full). K1's "smallest unbounded gap" argument is elementary. I did not find it stated for capability retention.

**Corrected C1.**
- **Known w:** C1 stands.
- **Unknown w:** use dyadic checkpoints together with the window. Cost per request is O(s·w) plus σ·O(log t) storage, so per-step upkeep grows like log t. Bounded storage is impossible (K1).

### 1.2 Audit 2: joint search against sequential reconstruction

**Proposition J1.** Let T = (u₁, …, u_j), with independent uniform k-bit components.
- **(a)** With prefix verifiers V₁, …, V_j, the optimal expected cost is j(2^k + 1)/2, the sum of the individual searches.
- **(b)** With only the joint verifier V_j, it is (2^{jk} + 1)/2.
- **(c)** Suppose the verifiable intermediates exist but the reference knows only that they are one of 2^b possible decompositions. Then interleaving costs at most 2^b·j(2^k + 1)/2 (by `FRONTIER.md` M1 and M2).

**When an exponential separation is justified:** exactly when the reference has no verifiable intermediate checkpoints, or when the information identifying them is a substantial part of the jk bits (b = Ω(jk)). A fixed solver that can rebuild intermediate capabilities through their verifiers pays the sum, a gap only linear in j.

*Proof.* (a) is `ACQUISITION.md` S1(b). (b) is G1 for a uniform target. (c) is interlaced guessing over the decompositions. ∎

**Where the nested-chain assumption breaks C2.** In `ACQUISITION.md` S1, item j is s_j = (s_{j−1}, u_j), so holding the newest item gives every earlier one for free. C2's lower bound therefore holds in the **pairwise-chained world** instead:
- item j is u_j alone, of k bits;
- V_j(y, x) accepts if and only if y = u_{j−1} and x = u_j;
- rediscovering item j needs item j − 1, and so on down the chain.

C2's proof is unchanged in that world.

### 1.3 Errata for ACQUISITION.md (the file is not changed)

1. **C1, unknown w.** The bound s·w·(⌈log2 w⌉ + 1), independent of elapsed time, is false. See K1 and K2.
2. **C2 and C3.** "Unconditional in the chained black-box world" holds for the pairwise-chained world of §1.2, not for the nested chain of S1.
3. **S1(c), B1(b), and the remark on Γ_j in C4.** These exponential statements need the condition of J1: no intermediate verifiers, or the decomposition unknown to the reference.
4. **§0, item 6 and item 8.** "Unknown w costs only a bounded one-time overhead" is wrong. The correction is O(log t) checkpoint storage.

## 2. A generative dependency model (items 3 and 6)

**Capabilities.** Executable mechanisms e ∈ E: programs, maps, permutations. A capability counts as reconstructed only when it can be executed and its behavior verified.

**Derivations.** A rule P → e produces e from parents P at cost c(P → e), covering search, execution and verification. Derivations are trees of rules, where a capability used twice is paid twice. DAG semantics, which share intermediates, change the constants but not the results below.

**Cost-sensitive closure.**
- cl_B(R) is the set of capabilities with a derivation from R of total cost at most B. This is the existential closure.
- cl_B^M(R) is the set that a reconstruction method M finds, executes and verifies from R within B, its search included. This is the operational closure.
- cl_B^M(R) ⊆ cl_B(R), always.

**Proposition P1 (closure axioms).**
- **Extensive:** R ⊆ cl_B(R), for any B at least the retrieval cost.
- **Monotone:** in R and in B.
- **Not idempotent.** In GF(2)^3 with R the unit vectors and cost the number of summands, cl₂(R) has 7 elements (checked) and cl₂(cl₂(R)) has 8 (by inspection: the weight-3 vector is a weight-2 vector plus a unit vector).
- **Composition loses budget multiplicatively:** cl_{B₁}(cl_{B₂}(R)) ⊆ cl_{B₁ + L·B₂}(R), where L ≤ B₁ is the number of leaves used.

*Proof.* Replace each leaf of the outer derivation by a derivation of cost at most B₂. ∎

**Proposition P2 (no exchange in general).**
- **Exchange fails for one-way derivations.** With a single rule f → e: e ∈ cl(R ∪ {f}) \ cl(R), but f ∉ cl(R ∪ {e}).
- **It also fails in groups.** In Z₄ with generator g, take R = ∅, f = g and e = g². Then e lies in the closure of {f}, but f does not lie in the closure of {e}, since ⟨g²⟩ = {1, g²}.
- **It holds for symmetric linear derivations at every budget.** In GF(2)^n with cost = number of summands: if e ∈ cl_B(R ∪ {f}) \ cl_B(R), then e = f + Σ_T r with |T| ≤ B − 1, so f = e + Σ_T r lies in cl_B(R ∪ {e}).
- *Checked:* for GF(2)^3 at B = 2 and GF(2)^4 at B = 2 and 3, with 20,000 random instances each and no failure.

## 3. Analogues of rank, bases and modularity (items 5 and 7)

### 3.1 Linear capabilities with unlimited budget

Take capabilities to be GF(2)-linear maps or vectors (parity checks, XOR circuits), with derivation by summation.
- cl_∞ is the span: a matroid, indeed a modular one.
- Rank is dimension, bases have equal size, and exchange holds.
- Decoding against a retained echelon basis is elimination, O(n²) per target.
- At most n genuinely new generators can ever arrive.
- This is the closure-caching setting of `FOUNDATIONS.md` and the stack theorem. Nothing here reopens it.

### 3.2 Linear capabilities at a finite budget: no rank

**Proposition P3.** Fix B finite and below the covering radius of the relevant code. Then:
- **(a) No rank.** Inclusion-minimal B-generating sets need not have equal size. *Checked:* in GF(2)^4 with B = 2 there are 583 inclusion-minimal generating sets, of sizes 5, 6 and 8. With B = 3 all 2,688 have size 5. In GF(2)^3 with B = 2 all 35 have size 4.
- **(b) Membership is NP-complete.** Deciding e ∈ cl_B(R) is syndrome decoding: is there x with Hx = e and weight at most B, where the columns of H are R? ([Berlekamp, McEliece and van Tilborg 1978](https://doi.org/10.1109/TIT.1978.1055873) (not read in full)).
- **(c) The generating test is Π₂-complete.** Deciding whether cl_B(R) is everything is deciding whether the covering radius of the code with parity-check matrix R is at most B ([McLoughlin 1984](https://doi.org/10.1109/tit.1984.1056978) (not read in full)).

**So** the same linear capabilities are economical under a loose budget, where the span is decodable by elimination, and intractable under a tight one. Budget slack over the optimal derivation is a structural condition in its own right.

### 3.3 Permutation capabilities

Take capabilities to be permutations of [n], executable maps, with derivation by composition.

- **No exchange** (P2, Z₄).
- **Minimal generating sets vary in size.** S_n is generated by 2 elements, yet has irredundant generating sets of size n − 1 ([Whiston 2000](https://doi.org/10.1006/jabr.2000.8399) (not read in full)).
- **A rank-like ceiling.** Each genuinely new generator at least doubles the group, so the number of strict enlargements is at most the length of the longest subgroup chain in S_n, which is ⌈3n/2⌉ − b(n) − 1 ([Cameron, Solomon and Turull 1989](https://doi.org/10.1016/0021-8693(89)90256-1) (not read in full)). This is the analogue of the nullity ceiling of `FOUNDATIONS.md` T1.
- **"Rank" is supermodular, not submodular.** By the product formula, |H||K|/|H ∩ K| ≤ |⟨H, K⟩|, so log|·| satisfies f(H ∨ K) + f(H ∧ K) ≥ f(H) + f(K), with equality exactly when HK is a subgroup. Matroid rank satisfies the opposite inequality.
  - So two permutation capabilities can generate far more than the sum of what each generates. That is genuine synergy, which a matroid structure forbids.
  - This is a classical identity, read as a statement about capabilities.
- **A composable hierarchy and a decoder.**
  - A stabilizer chain G ≥ G_{b₁} ≥ G_{b₁b₂} ≥ … ≥ 1 stores one coset representative for each element of each basic orbit: at most n(n + 1)/2 permutations.
  - Sifting writes any g ∈ G as a product of at most n − 1 stored permutations, or proves g ∉ G, in O(n²) time.
  - Building and updating the chain takes polynomial time ([Furst, Hopcroft and Luks 1980](https://doi.org/10.1109/SFCS.1980.34) (not read in full); compact variants in [Jerrum 1986](https://doi.org/10.1016/0196-6774(86)90038-6) (not read in full)).
- **The tight budget is again hard.** Shortest words are NP-hard to find ([Even and Goldreich 1981](https://doi.org/10.1016/0196-6774(81)90029-8) (not read in full)).

## 4. The central result: decoding is necessary, and sufficient in algebraic regimes (items 4 and 8)

**Theorem D (black-box access: no representation can substitute for locality in the requests).**
- **Setting.** A method can interact with the requested capability only by testing candidates for equality with it, at unit cost per test.
- **Claim.** Let the retained state Z be independent of the request, which is uniform over N capabilities. Then every reconstruction method, with any retained representation of any size, has expected cost at least (N + 1)/2.
- **More generally,** the expected cost is at least 2^{H_½(request | Z)}/(1 + ln N), and at least N/(2·2^b) when Z carries b bits about the request.

*Proof.*
- Given Z, the candidate sequence is fixed until the first acceptance. The map from each target to the step at which it is accepted is therefore injective, so the average is at least (N + 1)/2.
- The general form is G1 of `COMPOUNDING.md` together with M1 of `FRONTIER.md`. ∎

**What this means.**
- In black-box domains, a generating representation retained independently of the requests cannot shorten access. The only remedy is correlation between state and requests: temporal recency (`ACQUISITION.md`), or a request distribution concentrated on the retained items.
- "Structural locality" in the sense of a small representation that covers many capabilities is not available there, whatever its size.

**Theorem SL (observable access: structural locality in permutation domains).** Let capabilities be the elements of a group G ≤ S_n, N = |G| ≤ n!, acquired in any order and at any times. Retain a stabilizer chain for G.
- **(a) Access.** Any capability can be reconstructed as an executable product of at most n − 1 stored permutations, and verified, in O(n²) time. This is independent of when it was acquired and of N. Retained storage is at most n(n + 1)/2 permutations.
- **(b) Request-independent methods** (OOPS-style bias-optimal search, enumerative library learning, any fixed order over words in retained capabilities) need at least (N + 1)/2 candidates on average, whatever the library. For G = S_n that is (n! + 1)/2, against O(n²).
- **(c) Verification is identical** in both: evaluate the candidate on [n].

*Proof.* (a) is sifting, which reads the request's images of the base points. That is the observation Theorem D does not allow. (b) is Theorem D's counting argument applied to an order that does not depend on the request. ∎

**Item 8 answered.** Economical access to distant capabilities without temporal locality is achievable exactly when:
1. the requested capability can be observed, not only checked for equality (Theorem D);
2. the domain has a generating structure with an efficient decoder (Theorem SL; elimination for linear capabilities);
3. the budget allows slack over the shortest derivation (P3; Even–Goldreich).

## 5. Do new generators cheapen the discovery of further generators? (item 9)

**Proposition G9.** Let the agent hold a stabilizer chain for H = ⟨R⟩ ≤ S_n, and let candidate capabilities arrive from any source.
- **(a) With the chain.** Deciding whether a candidate c is a genuinely new generator (c ∉ H) costs O(n²), by sifting. Integrating it costs polynomial time, by an incremental Schreier–Sims update.
- **(b) Without a decoder.** A request-independent method must test at least |H| candidates to certify c ∉ H, since every element of H must be ruled out.
- **(c) The lifetime is bounded.** At most ⌈3n/2⌉ − b(n) − 1 integrations ever change H. Every other candidate is either rejected or derived in O(n²).

**Full charge, per candidate:** search (the source, the same for every method); verification, O(n) per evaluation; execution, the O(n²) sift; storage, at most n(n + 1)/2 permutations, about n³/2 integers; restructuring, polynomial per new generator and at most about 3n/2 times. So each acquired generator, through the chain it extends, makes certifying and integrating later generators exponentially cheaper than any request-independent method. **This is the sense in which mechanisms, not outputs, contribute:** the chain is a decoding procedure assembled from earlier generators.

**Negative results kept.**
- The mechanism is classical. Only its statement as a separation for capability retention is new.
- G9 does not say that new generators make *finding* useful candidates cheaper. It concerns certifying and integrating them. Finding candidates with a desired property is a separate search, which the chain helps only by supplying uniform random elements of H cheaply.
- Recognizing that an unfamiliar domain is a permutation domain or a linear domain is not addressed. The decoder is supplied.

## 6. Comparison with existing approaches (item 10)

| Approach | Relation |
|---|---|
| OOPS ([Schmidhuber 2004](https://doi.org/10.1023/B:MACH.0000015880.99707.b2)) | Its per-target search order does not depend on the target, so Theorem D(b) bounds it. It could find a decoder program once, at a one-time cost of 2^{K(decoder)}. |
| DreamCoder ([Ellis et al. 2021](https://doi.org/10.1145/3453483.3454080)) | Its recognition model conditions on the task, so Theorem D does not apply. Its library is corpus-driven, with no access guarantee. |
| Stitch ([Bowers et al. 2023](https://doi.org/10.1145/3571234) (not read in full)) | Compresses descriptions. It has no reconstruction-cost guarantee for executable access. |
| Grammar compression with random access ([Bille et al. 2015](https://doi.org/10.1137/130936889) (not read in full)) | Description-level random access in logarithmic time. The executable analogue is a per-capability recipe, costing about N·log N bits of storage. Theorem SL needs no recipes. |
| Checkpointing and reversible pebbling (Bennett; Levine–Sherman; Griewank) | The source of K2's logarithmic storage. |
| Pebble games and DAG scheduling ([Hong and Kung 1981](https://doi.org/10.1145/800076.802486); [Lengauer and Tarjan 1982](https://doi.org/10.1145/322344.322354) (both not read in full)) | Reconstruction within a memory budget is a pebbling cost, and their time–space trade-offs are cl_B with a memory limit. |
| Computational group theory (Sims; Furst–Hopcroft–Luks; Jerrum) | The source of SL's decoder. |
| Coding theory (Berlekamp–McEliece–van Tilborg; McLoughlin) | The source of P3's hardness. |

## 7. What is new, and what is open

**New here (elementary):**
- K1: bounded storage fails for unknown locality;
- the necessity half of K2;
- J1 and the corrected scope of the exponential statements;
- the pairwise-chained repair of C2;
- P1 to P3 as properties of cost-sensitive closure: non-idempotence, multiplicative composition, symmetric-linear exchange, and the computed failure of rank;
- **Theorem D:** in black-box domains no request-independent representation helps;
- **Theorem SL and Proposition G9:** an exponential separation, at equal verification, between decoding and request-independent search for executable capabilities.

**Prior art:** dyadic checkpointing; stabilizer chains and sifting; subgroup-chain lengths; irredundant generating sets; the product formula; NP-completeness of syndrome decoding and minimum-length words; Π₂-completeness of the covering radius; the guessing bounds.

**Open:**
- recognizing decodable algebraic structure in domains not presented algebraically;
- decoders for nonlinear and non-group capability classes, such as general programs from behavior;
- randomized versions of K1.

## 8. Files

- `STRUCTURAL.md`: this note.
- `structural_checks.py`: Parts 1 and 2. Run with `python3 structural_checks.py`; it prints all checked values. The source's SHA-256 is 27c3ce9e…aba87e8.
