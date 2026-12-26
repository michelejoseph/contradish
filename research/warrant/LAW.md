# The capability-preservation law: what an intelligence must keep, and what it can afford to forget

contradish research note, 26 December 2026. Open.

- **Authors:** Michele Joseph (the principle), with Claude (formulation, proofs, verification), building on
  `WARRANT.md` (which includes results by ChatGPT).
- **Partially observed extension:** Michele Joseph's ambiguity theorem, audited and generalized in section 6.5.
- **Reference solvers and checks:**
  - `capability_law.py` (numpy and scipy; about 10 s);
  - `ambiguity_law.py` (about 80 s; 1,285 checks);
  - `evidence_law.py` (about 30 s; exact cover numbers for the evidence bounds).
- **Evidence–disclosure result (§6.6):** ChatGPT's, audited and extended.

> **Start with `SYNTHESIS.md`**, which integrates this note and `WARRANT.md` into one framework.

## 0. The principle, and what this note does with it

*An intelligence must preserve every consequential distinction that it cannot recover before that distinction becomes
necessary. What constrains it is less how much it knows than what it can afford to forget. The right object of study
is the preservation of future capability, not of information.*

This note:
- turns that principle into one exact theorem for a broad model class (section 2);
- defines the measure it implies (section 3);
- shows that Blackwell sufficiency, Myhill–Nerode, causal states, information states and every result in `WARRANT.md`
  are special cases (section 4);
- proves what knowing one's future needs is worth, and that change can destroy that value (section 5);
- proves a dichotomy between exact and tolerant requirements that separates this law from its predecessors (section 6);
- states where it stops (section 7).

**On universality.** The law is exact and general within finite systems that must be **sound in the worst case** and
whose memory is updated by **observed** events. It is not a law of all intelligence. Section 7 lists what it leaves
open.

## 1. Model

- **Worlds.** Ω is a finite set of ways the relevant world can be. Ω₀ ⊆ Ω is what is possible at the last
  *recovery* (a point where the system can consult the source).
- **Change.** M is a set of maps g : Ω → Ω. When one occurs, the system observes which. (Unobserved change is
  modelled by merging the possibilities it could have caused into the world; see section 5.3.)
- **Horizon.** Recovery happens every h+1 steps. Between recoveries are phases j = 0, …, h. With no recovery,
  h = ∞.
- **Requirements.** At phase j, for each query q ∈ Q_j, the response must lie in Ok_j(w, q) for the true world w.
  Abstention or a hedge is just one more response, acceptable wherever the requirement allows it.
- **Feasibility.** A set A ⊆ Ω is **feasible at phase j** if, for every query, some single response is acceptable in
  every world of A: ⋂_{w∈A} Ok_j(w, q) ≠ ∅. Feasibility is **downward closed**: a subset of a feasible set is
  feasible.
- **Memory.** A memory is a set of states, an encoding Ω₀ → states at recovery, and an update rule
  (state, g) ↦ state. It is **competent** if, in every run, at every phase, the response it gives from its state
  is acceptable in the true world.

## 2. The law

**Theorem 1 (capability preservation).** With the phase supplied, the minimum number of states of a competent memory is

  N = min max_j |𝒫_j|

over families 𝒫₀, …, 𝒫_h of feasible sets (𝒫_j ⊆ Feasible_j) such that:
- **(covering)** every w ∈ Ω₀ lies in some member of 𝒫₀;
- **(closure under observed change)** for every P ∈ 𝒫_j and g ∈ M, some Q ∈ 𝒫_{j+1} contains g(P).

With no recovery, there is a single family closed into itself. Without a supplied phase, put the phase into the world
(Ω × {0, …, h}), with feasibility checked at the world's phase.

*Proof.*
- **Achievability.** Take the members as states. Encode w as a member containing it, and on change g move from P to a
  member containing g(P). By induction, the true world always lies in the current member, and the member is feasible,
  so a common acceptable response exists and is given.
- **Necessity.** For a competent memory, let A(m) be the set of worlds that can be true when the memory is in state m
  at phase j.
  - A(m) is feasible, since the response at m must be acceptable for all of A(m).
  - The encodings cover Ω₀.
  - If m moves to m′ under g, then A(m′) ⊇ g(A(m)).
  - So {A(m)} is a valid family, with at most as many members per phase as there are states. ∎

**In the principle's own words, with a qualification.** If no feasible set reachable under the possible changes,
before the next recovery, contains both w and w′, then every competent memory must preserve the distinction between
them. These are the consequential distinctions that cannot be recovered in time.

The converse does not hold globally.
- **Correction, 26 Dec 2026 (ChatGPT; checked).** An earlier version said that if some reachable feasible set
  contains both worlds, some optimal memory forgets the distinction. **That is false even for one distinction.**
  - Take four worlds and one static query, with maximal acceptance sets {0,1}, {0,2} and {1,3}. The unique optimal
    two-state cover is {{0,2},{1,3}}. So worlds 0 and 1 share a feasible set, but no optimal memory merges them;
    merging them needs three states.
  - Checked by exhaustive enumeration.
- Local compatibility is only necessary for discardability. It is not sufficient, individually or jointly.
- **Counterexample (four worlds; computed):** one omitted item among 4 positions, L = 2. The optimum is 2 states.
  Some optimal memory forgets 0 versus 1, and some optimal memory forgets 0 versus 2, but forgetting both costs 3
  states.
- **What can be forgotten is a property of the whole forgetting plan, not of pairs of worlds.**

**Randomized memories do not help** under worst-case competence. The necessity argument applies to the set of states
reachable under any coin outcome.

**Lemma (generators).** With no recovery, closure under a generating set of the changes is equivalent to closure
under all their compositions. (Apply closure step by step: g₂(g₁(P)) ⊆ g₂(Q₁) ⊆ Q₂.) This fails for finite horizons:
see `WARRANT.md` section 6.6, where local swaps cost 8 states against 12 for arbitrary permutations one step after
recovery, and both cost 21 with no recovery.

## 3. The measure: what a system can afford to forget

For a requirement, a change model and a horizon:
- **retained** R = log₂ N bits;
- **discardable** D = log₂ |Ω₀| − log₂ N bits.
  - This is a state-capacity difference, not a Shannon measure of discarded information.
  - It can be negative: under observed change one initial world can branch into many operationally distinct
    worlds.

D is the most information about the state of the world at recovery that any competent memory can discard. It is the
quantitative form of "constrained by what it can afford to forget".

| Example: sound annotation of 2 omissions among 8, precision L = 6, arbitrary observed changes | N | R (bits) | D (bits) |
|---|---|---|---|
| recovery before any change (h = 0) | 3 | 1.58 | 3.22 |
| one change between recoveries (h = 1) | 7 | 2.81 | 2.00 |
| h = 2 | 12 | 3.58 | 1.22 |
| h = 3 | 20 | 4.32 | 0.49 |
| h = 4, and no recovery | 28 | 4.81 | 0.00 |

The values of N come from ChatGPT's Theorem 1 in `WARRANT.md`, verified there. As evidence recedes, what can be
forgotten shrinks to nothing.

## 4. Special cases: the known theories this contains

1. **Blackwell sufficiency (one decision; h = 0, no change).** A statistic preserves a decision's correctness iff each
   of its values has a feasible compatible set. The minimum is the smallest cover of Ω₀ by sets sharing an
   acceptable action.
2. **Myhill–Nerode (exact answers, observed inputs, no recovery).** Take the worlds to be the automaton's states, the
   changes to be input symbols, and feasibility to be agreement on acceptance. Then closure plus feasibility forces
   each member into one Nerode class, so N is the number of reachable classes. **Verified:** the solver equals the
   minimal-DFA size for 60 of 60 random automata (`capability_law.py`).
3. **Causal states** (Crutchfield and Young 1989; Shalizi and Crutchfield 2001). Take exact prediction as the
   requirement (the response is the conditional distribution of the future) and the observed past as the input.
   Feasible sets are then sets of pasts with the same predictive distribution, and closure makes them agree on all
   futures. The family is the partition into causal states. The ε-transducer (Barnett and Crutchfield 2015) is the
   input–output version.
4. **Information states** in stochastic control and partially observed reinforcement learning. A function of history
   sufficient to compute expected reward and predict observations, updated recursively, is the exact-requirement,
   no-recovery case (see Subramanian, Sinha, Seraj and Mahajan 2022).
5. **Everything in `WARRANT.md`.** Take the worlds to be the possible omitted k-sets, and feasibility to be "union of
   size at most L":
   - Theorem B (static annotation, a covering number) is h = 0;
   - Theorems C, C1 and C2 are h = ∞;
   - ChatGPT's periodic-recovery Theorem 1 is finite h.

   **Verified** by the general solver: 7 states static and 21 under S₇ generators at (7, 2, 3). It also matches the
   periodic formula at (5,1,3,1), (5,2,4,1), (6,2,4,1) and (5,1,4,2).

**What the earlier theories do not cover:**
- tolerant requirements, where abstention or a precision bound makes feasible sets overlap;
- finite horizons to recovery;
- worst-case state counts as the measure;
- the value of foresight (section 5).

## 5. What knowing your future needs is worth

Let 𝒩 be a set of possible needs, each with its own requirement and hence its own feasibility, and let N^ν be the law's
value for need ν alone.

**Theorem 2 (bounds; proved).**

  max_ν N^ν ≤ N_unknown ≤ ∏_ν N^ν

where N_unknown is the minimum when the memory must serve every need.

*Proof.*
- Serving all needs means feasibility under every need: an intersection of downward-closed families. A valid family
  for all needs is valid for each, which gives the left inequality.
- For the right, take valid families for each need and form all intersections P₁ ∩ … ∩ P_r. These are feasible for
  every need and cover Ω₀. Closure holds because g(P₁ ∩ P₂) ⊆ g(P₁) ∩ g(P₂) ⊆ Q₁ ∩ Q₂. ∎

**Checked:** 120 random instances with no violation.

**The value of foresight** is V = log₂ N_unknown − log₂ N^ν bits: the memory a system saves by knowing which need it
will face. Narrowing the possible needs never increases N, because feasibility only grows as needs are removed.
**Better identification of what must survive is never worse.** This is the formal version of "the more capable a
system is at identifying what must survive, the more efficiently it can transform information".

**Theorem 3 (foresight collapse under change; proved, computed).** Suppose need ν is fixed in the world's own
coordinates at phase 1, and change g can occur first. Then phase-0 members must be feasible for the pulled-back needs
g⁻¹ν, for every g that can occur. So

  N^ν(h ≥ 1) ≥ N_static(all needs g⁻¹ν).

If the changes move ν across the whole family 𝒩, **knowing your need in advance saves nothing.**

*Example (computed).* The worlds are the 2-subsets of 6 items; need i asks which omitted items lie in block i, with
blocks {0,1}, {2,3}, {4,5}.

| Setting | One need, known | All needs |
|---|---|---|
| No change | 4 states | 15 states (V = 1.91 bits) |
| One observed rotation possible before the need applies | 15 states | 15 states (V = **0**) |

**Reading:** foresight about *what* will matter is worth something only to the extent that the system can also
foresee *where* change will have moved it. This is a sharp consequence of the principle, and a limit on it.

**5.3 Unobserved change** is the case where the system does not see g. Competence then requires feasibility for the
union of possibilities over every g that could have occurred, accumulated until the next recovery. For a transitive
group acting all at once, that is everything. For local changes it grows gradually (`WARRANT.md` section 6,
corollary 3).

## 6. Exact versus tolerant requirements: a dichotomy

**Theorem 4 (proved).**
- **Exact requirements.** Suppose feasibility is an equivalence: the feasible sets are the subsets of the classes of
  a partition, with exactly one acceptable response per class and query. Then every member of a valid family lies
  within one class of the coarsest refinement that separates worlds which some sequence of changes, within the
  horizon, sends to different classes. So the minimal competent memory is **essentially unique**: one state per
  reachable class of that refinement. It can be computed by partition refinement in polynomial time. Myhill–Nerode,
  causal states and information states are cases of this.
- **Tolerant requirements.** If feasibility is an arbitrary downward-closed family (abstention, hedges, precision
  bounds, false-alarm allowances), the minimum is a covering, not a quotient. Even with h = 0 and no change, computing
  it is NP-hard: any set-cover instance is the static case with the given sets as the maximal feasible sets. Minimal
  memories are generally not unique, and different ones can disagree about what each state "means". `WARRANT.md`
  section 6 gives an example: at 2k + t = n, an exact and a non-exact optimal memory coexist.

**Reading.** Requiring exact answers gives intelligence a unique, efficiently computable minimal memory, and that is
the classical theory. Allowing a system to be sound but imprecise (to abstain, hedge or over-flag) makes it cheaper
but harder. Deciding optimally what to forget becomes a combinatorial optimization problem with no canonical answer.
That is a precise sense in which "identifying what must survive" is itself a capability, and a computationally hard
one.

## 6.5 Partially observed change: the ambiguity budget

This extension of the law to partially observed change is Michele Joseph's. The audit, the corrections and the
generalizations below were first reconstructed independently, because the author's package had not arrived. All
claims below are verified by `ambiguity_law.py` (1,285 checks, 0 failures).

**Amendment, 26 December 2026: the package has now been read** (`cai_partial_observation/NOTE.md`,
`cai_aligned_evidence/NOTE.md`, with their checkers).
- **The author's own formula was already aligned.** Its exact state count, a min–max over block counts a_j of
  C(m_j, a_j, min(b_{j−1}·a_{j−1}, m_j)) and C(n, L, b_h·a_h), is the aligned formula below, with w_j = b_j·a_j.
  (The final term C(n, L, w_h) equals my min over u_h of C(n, u_h, w_h).) The "naive chain" corrected below came
  from the relayed summary, not from the author. My independent derivation and the author's agree.
- **The values agree.** The author's checker reproduces its recorded results: 78 exhaustive cases, 72 MILP cases and
  48 varying schedules. Its sequences match my exact solver's values quoted below:
  - 3 states where the naive chain gives 6;
  - 5 states where it gives 15;
  - 4 states where it gives 6.
- **The four-world counterexample** to "a distinction is discardable when some feasible group holds both worlds"
  is the author's (accepted answers {1,3}, {2,4}, {1,2}). It is the same as the one below.
- **Exact evidence repayment (author's `cai_aligned_evidence`; audited: correct).** With targeted final evidence,
  the exact number of messages is the least number of boxes E₁ × … × E_k covering [r]^k with Σ|E_i| ≤ L, where
  r = ∏ b_j.
  - *Lower bound.* Visible repositioning can keep every possible position of every item in distinct blocks. The
    reachable tuples then form a full product, so evidence cells are boxes.
  - *Upper bound.* Each item's individual possible set has at most r positions; inject each into [r] and send a
    covering box.

  This sharpens item 5 below, where I had assumed box cells, into a theorem. Its checker reproduces all 29 recorded
  lines.

**Setting.**
- n positions, k omitted items, sound annotations of size at most L < n.
- At update j the true permutation is σ_j ∘ h_j. The part σ_j is arbitrary and observed. The part h_j is hidden in
  a known group H_j and acts first.
- For uniform blocks, H_j shuffles within blocks of size b_j.

**Theorem 5 (ambiguity budget; audited: correct).** Guaranteed competence is possible, with unlimited memory and full
knowledge of the start, iff k·∏_{i≤j} b_i ≤ L at every update j. In logs: Σ log₂ b_i ≤ log₂(L/k).
- *Proof.* The possible positions of the omitted items form the union of the H-orbits of the current union. Since
  σ is arbitrary, the adversary can place that union so that every point lies in a different block, so it grows by
  exactly the factor b_j while k·∏b ≤ n. If the budget is exceeded, the union exceeds L, or reaches all n > L.
  Otherwise memory can store the exact possible set. ∎
- **Checked:** 834 cases with two updates, and an independent brute force over every start and every observed
  permutation (10 cases).

**Correction: finite memory needs aligned forgetting (proved; computed).** The naive chain, in which each hidden
step multiplies the memory's set sizes by b_j, is **not** exact. Before each hidden step, a memory can choose its sets
to be unions of that step's blocks. The hidden shuffle then leaves them unchanged. **Forgetting distinctions that the
next unobserved change will erase anyway costs nothing.**

Exact minimum, with clock:

  N = min over w₁, …, w_h (with b_j dividing w_j, w_j ≤ L) and u_h ∈ [w_h, L] of
      max( max_j C(n/b_j, w_j/b_j, min(w_{j−1}, n/b_j)), C(n, u_h, w_h) ),  where w₀ = k.

The exact solver and this formula agree in **34 of 34** cases. The naive chain overcounts: (6, 2, 1, 4, 1) needs 3
states against the naive 6, (6, 2, 1, 5, 2) needs 5 against 15, and (6, 3, 1, 5, 1) needs 4 against 6. The asymptotic
one-update constant (`WARRANT.md` §6.5) carries over with w in place of u₀ while b = o(log n). Larger blocks force
w ≥ bk and break it. The author's §4 proves the carry-over; I checked the proof. The constant is now known exactly
for every k: N₁ ~ (ln(1/α)/k)^k·(n/ln n)^k (`WARRANT.md` §6.5, amendment).

### Generalizations: what survives

1. **Arbitrary hidden subgroups (proved; 367 checks).** The union grows by g_j(m) = the sum of the m largest point-orbit
   sizes of H_j. Competence holds iff g_h ∘ … ∘ g₁(k) ≤ L at every step. The multiplicative law is the special case
   of uniform orbits with enough of them. In general k·∏ω_max is only an upper bound.
2. **Hidden semigroups (non-invertible change).** The same recursion holds with g_j(m) = the size of the **union**
   of the possible images of an m-set under the hidden maps. (Correction: an earlier version said the largest single
   image.) It can be **smaller than m**: hidden merging contracts ambiguity. In the computed
   example, a block shuffle gives a union of 3, and a hidden block merge then leaves 1. The budget is therefore a sum
   of signed log expansion factors, and contraction gives budget back.
3. **The observed part must keep re-exposing uncertainty.** The size-only recursion needs σ to range over everything,
   so that each hidden step meets the union freshly spread. If the observed part cannot move uncertainty into new
   blocks (for example, the same hidden swap of a fixed pair, repeated with no relabelling), ambiguity saturates.
   **Σ log b_j then overcounts. The multiplicative law is the worst case, not a universal rate.**
4. **Ambiguity is not an entropy budget (computed counterexample).** Take k = 2 and L = 4. Two observation structures
   each leave 2 bits of ambiguity: one item among 4 positions, or each item among 2. They give unions of 5 and 4, so
   only the second is competent. **Equal bits of ambiguity, different competence.** What matters is the *support* of
   the union, not log |consistent worlds|. The bit count gives only the necessary condition
   log₂(consistent worlds) ≤ log₂ C(L, k).
5. **Limited-bandwidth evidence (proved; 40 exact checks).** Suppose β bits of evidence arrive about k items, each
   possibly in B positions. Evidence cells may be taken to be boxes, so the smallest achievable union is exactly the
   least U for which 2^β boxes with side sum at most U cover the B^k grid. By AM–GM,

   **U ≥ k·B·2^(−β/k).**

   Combined with Theorem 5, competence requires the following at every phase j. This assumes product-structured
   ambiguity and no saturation, and it does not cover arbitrarily interleaved evidence.

   **Σ_{i≤j} log₂ b_i − β_{≤j}/k ≤ log₂(L/k).**

   This is the inequality connecting precision retained (L), transformation (b), evidence (β) and competence. **Each
   bit of evidence repays only 1/k bit of per-item ambiguity**, because ambiguity acts on each item separately while
   evidence is shared among them. Memory cannot buy competence beyond the budget at all: only evidence can.
   - The bound is tight up to rounding. For k = 2 and B = 4 the exact unions are 8, 6, 4, 3, 2 for β = 0…4, against
     bounds 8, 5.66, 4, 2.83, 2.
   - The equal-box construction is **not** always optimal. For k = 3, B = 3, β = 3, mixed box shapes reach 5 where
     equal boxes reach 6.
6. **Nonuniform hidden uncertainty (entropy version).** If competence need hold only with probability 1 − ε, and hidden
   moves within blocks follow a distribution p, the worst-case factor b is replaced by 2^{H(p)} per step: the
   (1 − ε)-support grows like 2^{hH(p) + o(h)}. **Computed:** with b = 4 and H(p) = 1.357 bits, log₂(support)/h is
   1.63, 1.51, 1.42 and 1.38 at h = 10, 100, 1,000 and 5,000. It approaches H(p), not log₂ b = 2, slowly, as the
   asymptotic equipartition property predicts. So the probabilistic budget is
   Σ H_j − (evidence) ≲ log₂(L/k) for long horizons. With evidence, this is a **conjecture**, not proved here.

### The quantitative law, as far as it goes

For partially observed change of this kind (σ observed and arbitrary, hidden part from known groups or semigroups)
there are two separate ledgers.

- **Feasibility.** Guaranteed competence is possible iff, at every phase, the support of possible configurations
  fits the retained precision. For product-structured ambiguity this is

  **Σ (log-expansion of hidden change) − (evidence bits)/k ≤ log₂(L/k)**

  with hidden expansion measured by orbit sizes (worst case) or entropy (with high probability). This ledger is set by
  change and evidence alone. **No amount of memory moves it.**
- **Cost.** Given feasibility, the number of memory states is the aligned covering formula. It is cheaper whenever
  the memory forgets along the grain of the coming unobserved change.

**Where this is not universal:** shape-dependent observation structures (item 3), non-product ambiguity (item 4), and
evidence under probabilistic competence (item 6) are open.

**Priority.** The nearest literature is identity management in multi-object tracking, which maintains distributions
over permutations after unobserved identity mixing (Huang, Guestrin and Guibas 2009, and related work). It represents
beliefs, while this note bounds what any sound memory must contain. No statement of the worst-case ambiguity budget
for sound annotations, of aligned forgetting, or of the evidence inequality was found. The search was a sample, not
exhaustive.

## 6.6 Evidence, disclosure and memory (ChatGPT's result; audited)

**Status.**
- ChatGPT's notes arrived on 26 December 2026 as `cai_reciprocity_audit_handoff.zip` (`cai_multi_reciprocity/NOTE.md`
  and `check.py`). I read the proofs line by line, and audit each below.
- Its `check.py` runs cleanly, standard library only, in 3 s. It makes:
  - 18,675 exact rational checks of the weighted-permanent moment bound;
  - 5,632 exact checks of the rectangle and support-count inequalities;
  - 350 random interactive protocol trees with private coins, 270,702 leaves (floating point, not exhaustive).
- My own checks are in `evidence_law.py` and listed below.

**Setting.**
- An evidence source knows a permutation π of n positions.
- The tracker knows which item x matters, and must output a set of at most L positions that surely contains π(x).
- The source sends b bits. The tracker may send a bits of feedback, disclosing λ ≤ a bits about x.
- c(n, L) = log₂(n!)/n − log₂(L!)/L.

**Theorem 6 (one-way evidence; audited: correct; classical technique).** b ≥ n·c(n, L).
- *Proof.* Inside one message cell, every item has at most L possible images. So the cell lies within the
  permutations of a 0–1 matrix with row sums L, and Brégman–Minc bounds it by (L!)^{n/L}. Counting cells gives the
  bound. ∎
- **Tightness.** The bound is tight when L divides n: send each item's block of positions. **Checked:** exact minimum
  cells equal the bound for (n, L) = (3,1), (4,1), (4,2), (5,1), and exceed it otherwise (7 cases).

**Theorem 7 (disclosure trade-off, fully interactive; ChatGPT's statement; proof re-derived independently here).**
The query S is a k-set of items, from any distribution, and the permutation is uniform and independent of S.
Protocols may run any number of rounds, in any order, with public and private randomness. Then for zero error,

  E[source bits] ≥ c(n, L)·Φ⁻¹(H(S) − λ),  with λ = I(S; T)

where Φ is defined in the geometric law below. For S a uniform k-set this gives **b·2^{λ/k} ≥ n·c(n, L)**, for
expected and hence for worst-case cost.

*Proof (independent).*
1. Fix the public coins, and fix the tracker's input a (S and its private coins). The protocol is then a tree whose
   source moves are prefix-free, so E[source bits | a] ≥ H(T | a).
2. For each transcript t, let S_t be the items the tracker might be asked about given t, and r_t the size of their
   union. The output depends only on the tracker's view. So every permutation consistent with t, for any source
   coins, sends each item of S_t into its listed set, and Brégman–Minc gives P(t | a) ≤ 2^{−r_t·c(n,L)}.
3. Hence H(T | a) ≥ c·E[r_T | a]. Averaging over a: E[source bits] ≥ c·E[r_T].
4. The queries consistent with t number at least 2^{H(S|T=t)} (support at least 2^entropy), and they lie inside r_t
   items, so log₂ M_Q(r_t) ≥ H(S | T = t). Therefore r_t ≥ Φ⁻¹(H(S | T = t)).
5. Φ⁻¹ is convex, so by Jensen E[r_T] ≥ Φ⁻¹(H(S | T)) ≥ Φ⁻¹(H(S) − λ). ∎

**Checked:**
- 10 exact small cases of the one-shot version;
- r_k(λ) ≥ n·2^{−λ/k} at 324 grid points, which gives the uniform-k-set form.

**ChatGPT's proof (read; correct).** It follows the same route, with one point made more carefully:
- At every transcript prefix the compatible inputs form a rectangle, so backward bits carry no information about π.
  That is why only forward bits pay.
- It conditions on π and uses H(S | π, T, R) where I used H(S | T). The two give the same bound.
- Its "stronger finite bound", the concave interpolation f of log₂ C(m, k), is Φ_Q for the full k-set family.
- **Arbitrary maps:** the analogous bound is b ≥ log₂(n/L)·E[r]. This is a lower bound in bits, not an exact
  fixed-length cost. For n = 3, L = 2, k = 1 it needs one whole bit against log₂(3/2).

**Asymptotics (corrected).**
- c(n, αn) → log₂(1/α).
- **My earlier simplification was wrong in general.** Sending each item's block of size L achieves the constant only
  when 1/α is a whole number. At α = 0.4 it costs log₂ 3 = 1.585 bits per item against log₂(1/α) = 1.322; at α = 0.3,
  2 bits against 1.737. ChatGPT was right that general α needs covering designs, and that several items share one
  list.
- The joint statement b_opt ~ log₂(1/α)·n·J^{−1/k}, with J = min(N, 2^a, 2^ℓ):
  - **converse:** follows from Theorem 7, since λ is limited by feedback, disclosure and what memory can
    distinguish;
    By data processing, λ ≤ log₂ N as well as λ ≤ a and λ ≤ ℓ;
  - **achievability (read; correct):**
    1. Cover all k-sets of items by m-blocks, m = ⌈(1 + δ)·n·J^{−1/k}⌉. C(n, m, k) ~ (n/m)^k, by grouping items and
       applying Rödl's fixed-block theorem to the groups; the ratio is at most B^k/(B)_k for every fixed B.
    2. The tracker keeps and sends only the block index: at most N labels and ⌈log₂ K⌉ ≤ a bits, leaking at most ℓ.
    3. The source returns one list covering the whole block's image.
    4. **Uniform covering lemma:** log₂ C(n, L, m) ~ m·log₂(1/α) for m → ∞ with m = o(n). It is proved by lifting a
       random covering of q = min(m², ⌊√(nm)⌋) position groups. I checked the overhead terms: O(m²/v) = o(m) in both
       branches of q, and log of the union-bound count is O(log m).

    The probabilistic method only proves that a deterministic codebook exists; no randomness is used at run time.
    The result is b_opt ~ log₂(1/α)·n·J^{−1/k} for fixed k, J → ∞ and n·J^{−1/k} → ∞. **It is not a claim for fixed J
    or bounded n·J^{−1/k}.** Equivalently: min(log₂ N, a, ℓ)/k + log₂ b_opt = log₂ n + log₂ log₂(1/α) + o(1).
  - **Where my block protocol fails,** both points made by ChatGPT:
    - it costs more than log₂(1/α) unless 1/α is a whole number (α = 0.7: one bit per row against 0.51457);
    - independent row labels for several items need not combine into one list of size L.

    The growing-block covering fixes both.

**Prior art: not new as technique.**
- The shape b·2^λ ≥ Ω(n) is the privacy trade-off for INDEX. Earlier work established a privacy tradeoff of the form
  k_a·2^{O(k_b)} = Ω(n), optimal by a protocol in which Bob sends b bits of his index and Alice replies with n/2^b
  bits (Jain, Radhakrishnan and Sen 2002; Jain, Klauck and Nayak 2008).
- Information-cost trade-offs for Augmented Index (Chakrabarti, Cormode, Kondapally and McGregor 2010; Jain and
  Nayak) and asymmetric communication complexity (Miltersen, Nisan, Safra and Wigderson 1995/98) are the same
  family.
- The λ = 0 case is a private-information-retrieval statement: information-theoretic single-server PIR needs linear
  communication (Chor, Goldreich, Kushilevitz and Sudan).
- **What is specific here:** the exact constant c(n, L) for set-valued tracking under permutations, by Brégman–Minc;
  the exact factor 2^λ rather than 2^{O(λ)} in the zero-error case; and the deterministic achievability.

### Targeted versus broadcast evidence (ChatGPT, `cai_evidence_bandwidth/NOTE.md`; audited)

Track a k-set A under one arbitrary permutation, with zero error and fixed-length messages.
- **Targeted** (the source sees A): the exact message count is C(n, L, k), which is bounded for fixed k and α.
- **Broadcast** (the source does not see A): an admissible message cell is a bipartite graph in which every k rows
  have at most L neighbours in total. With M the largest permanent of such a graph,
  n!/M ≤ B ≤ (n!/M)(1 + ln n!). For k = 1 with L dividing n, B = n!/(L!)^{n/L} exactly.
- **The k-item broadcast rate:** lim (1/n)·log₂ B = −G_k(α)/ln 2. Here G_k is the least concave majorant of
  g_k(x) = ln(1 − (1 − x)^{1/k}). It has a closed form: the curve up to x_k = 1 − (1 − t_k)^k, then the tangent line
  through (1, 0), where 1 − t_k = −k·t_k·ln t_k.

**Audit.**
- *Converse.* Brégman–Minc by columns gives ln per ≤ Σ_j ln(d_j!)/d_j. Averaging the neighbourhood cap over a random
  k-set gives Σ_j f_k(d_j/n) ≤ L. Jensen is applied to the concave majorant. I checked these steps.
- *Attainment.* Columns choose random subsets of the stated degrees. Conditioning on a fixed permutation being a
  matching cannot raise the probability that a column meets A. Hoeffding and a union bound then give an admissible
  graph with permanent ≥ (1 − o(1))·n!·∏(d_j/n). I checked this argument.
- *Closed form.* My own numerical concave hull agrees with the closed form to 1.3·10⁻⁹ for k = 1…8 and
  α = 0.05…0.95.
- *Checker.* ChatGPT's checker reproduces all 16 recorded lines.

**What this corrects in this section.**
- Theorem 7's zero-error converse at λ = 0 gives only b ≥ n·c(n, L) → n·log₂(1/α), whatever k is. **For k ≥ 2 the
  true broadcast rate is larger:** at α = 1/2 it is 1.771, 2.228 and 2.531 bits per item for k = 2, 3 and 4. The
  reason is that the k images must share one list of size L, which Theorem 7's row-by-row bound does not see.
- **The constant depends on the regime.** The joint law b_opt ~ log₂(1/α)·n·J^{−1/k} holds as J → ∞, because the
  disclosed blocks then have o(n) items, and the source covers their image with lists of fraction α. At J = 1 (no
  disclosure) the block is everything, and the constant becomes −G_k(α)/ln 2.
- **How the cost passes between the two ends, at fixed finite J, is open.**

### Retained memory, several obligations and permutation groups (ChatGPT, 26 Dec; audited)

Source: `CAI_multi_memory_proof.txt` and the message text, which also carries the correlated-transformation
theorem. The query S is a k-set and the tracker keeps N labels of it. The transformation is independent of S.
Success means one list of at most L positions holds the whole image.

1. **Competence ceiling (checked).**

     p_max = max over B₁, …, B_N with |B_m| ≤ L of |∪_m C(B_m, k)| / C(n, k).

   - *Proof.* Σ_m P(M = m | S) ≤ 1, so the success sum is at most the number of queries covered by some inverse-image
     list. Broadcasting all G(B_m) attains it, even without feedback.
   - For N = 2 the ceiling is [2·C(L, k) − C(max(0, 2L − n), k)]/C(n, k), with limit 2α^k − max(0, 2α − 1)^k.
     **Checked by brute force: 63 cases (n ≤ 8, k ≤ 3), no mismatch.**
2. **Zero error is a covering problem; its asymptotic threshold is a quorum load (checked; classical).**
   - Zero error is possible iff N sets of size L cover all k-sets.
   - Items' membership patterns must then be k-wise intersecting. The threshold α*(N, k) is the least possible
     maximum membership probability over laws on such families.
   - For k = 2 this is the optimal load of a quorum system (Naor and Wool 1998). **Not new.**
   - **My enumeration** (Bron–Kerbosch over intersecting families, then one LP per family) reproduces α* = 1, 1, 2/3,
     3/5, 5/9, 1/2 for N = 1…6. It finds 1, 2, 4, 12, 81 and 2,646 maximal intersecting families, which is OEIS
     A007363.
   - **Rounding bound (checked):** t_k = 1 and t_j = ⌈t_{j+1}/α⌉ force N ≥ t₀. With the Fano plane this gives
     α*(7, 2) = 3/7.
3. **Critical memory (checked).**
   - With N ≤ k labels, zero error is impossible.
   - With N = k + 1 labels it is possible iff N(n − L) ≤ n; at equality the lists are complements of an equal
     partition.
   - **Brute force: 35 cases (n ≤ 7, k ≤ 2), no mismatch.**
4. **Critical boundary costs (checked).** Take N = k + 1, n = N·d and L = (N − 1)·d. A correct answer for label m
   must be exactly G(B_m), so it reveals the image of the missing group C_m.
   - *No feedback:* the source must convey the whole ordered image partition, log₂(n!/(d!)^N) ≈ n·log₂ N.
   - *Source told M:* log₂ C(n, d) ≈ n·h₂(1/N).
   - *Least disclosure that reaches the second cost* (N ≥ 3): λ* = log₂ N − E log₂|E(S)|, where E(S) is the set of
     groups that S misses. It is proved by symmetrization and convexity of mutual information.
   - **This is not the per-row log₂(1/α) rate.** A memory that has forgotten which item mattered must recover the
     image of its whole retained block.
5. **Exact zero-error law for any permutation group (checked).** Let g be uniform on a finite group G, and let S have
   any prior. For an encoder with fibres B_m and a set A of labels, let M_G(A; B) be the size of the largest F ⊆ G
   with |∪_{g∈F} g·B_m| ≤ L for every m in A.
   - *Law.* The optimal forward information is V = min E log₂(|G|/M_G(A; B)) over encoders and channels M → A with
     M ∈ A and I(S; A) ≤ λ. Expected bits satisfy V ≤ b < V + 1 + log₂ e.
   - *Converse.* Rectangle independence gives |F_t| ≤ M_G(A_t; B) at each leaf. S – M – A_t holds, and M ∈ A_t.
   - *Achievability.* Choose h uniformly with g ∈ h·F_A; this costs exactly log₂(|G|/|F_A|). For bits, the source
     sends the index of the first shared random shift that works, which is geometric.
6. **Correlated transformations with error (checked).** With unlimited memory, average success p and disclosure λ,
   the optimal forward information is

     W = min E D(ν ‖ Uniform(G)), subject to E π = P, E D(π ‖ P) ≤ λ, E Σ_s π(s)·σ_s(ν) ≥ p.

   Here σ_s(ν) is the best probability that one L-list holds g·s when g ~ ν.
   - *Converse.* The query and transformation posteriors are independent at each leaf.
   - *Achievability.* The tracker sends j with probability w_j·π_j(s)/P(s). The source sends h with probability
     ν_j(h⁻¹g), which is uniform, leaving the posterior h·ν_j.
   - Bits within log₂(W + 1) + 5, by the strong functional representation lemma (Li and El Gamal, arXiv:1701.02827;
     prior art).
7. **Pairwise statistics do not set the cost (checked).** For a single item with zero disclosure:
   - uniform cyclic shifts need Θ(1) bits;
   - uniform affine maps of a prime field need Θ(log n);
   - uniform arbitrary permutations need Θ(n).

   Affine maps and arbitrary permutations have the same one- and two-point marginals.
   - *The affine bound,* t ≤ L(n − 1)/(n − L), follows from Cauchy–Schwarz, and from the fact that distinct affine
     maps agree in at most one point.
   - **Brute force** over all affine families for p = 5 and 7 stays within the bound. The largest families are 2,
     4, 2 and 3, against bounds 2.67, 6, 2.4 and 4.5.

   **Operational acquisition cost is a property of the whole transformation family, not of its low-order
   statistics.**
8. **Further exact cases from the full note** (`CAI_correlated_transformations_proof.txt`; checked).
   - *Cyclic shifts, one item:* V = log₂(n/L) at every disclosure level.
   - *Independent shifts on m blocks of r:* V = log₂(r/L)·f⁻¹(max(0, log₂ m − λ)), with f the concave interpolation
     of log₂ u. At m = 16, r = 64, L = 32, V = 16, 8, 4, 2, 1 bits for λ = 0…4. Disclosure halves the evidence per
     bit.
   - *A multi-item query on a cyclic group of prime order:* M = L − k + 1, by Cauchy–Davenport (classical).
   - *Nonuniform transformations independent of S:* b ≥ V − D(μ ‖ Uniform(G)). The translation protocol still
     costs less than V + 1 + log₂ e.
   - *Elementary coding:* decompose ν into uniform laws on its top-j sets, with overhead log₂ H_{|G|} instead of the
     functional representation lemma.

   **Open:** transformations that are neither uniform on a group nor independent of the query, worst-case
   fixed-length messages, and charged feedback or memory in the general group model.
9. **Outside groups, the order of disclosure matters without bound (ChatGPT, `CAI_nonuniform_interaction_proof.txt`;
   audited: correct).**
   - *Model.* There are d blocks of m items and the query picks one item per block. The transformation shuffles one
     uniformly chosen block B by a uniform Π, marked so that G reveals B. Its support is not a group. Lists have size
     ℓ + d − 1, a fixed fraction 1/(2d) at ℓ = m/2.
   - *Source first (three messages):* the source says B, the tracker says i_B, and the source sends the ℓ-block
     holding Π(i_B). This costs ⌈log₂ d⌉ + ⌈log₂⌈m/ℓ⌉⌉ forward bits, with disclosure log₂ m.
   - *Query first (two messages), at the same disclosure λ:* b ≥ c(m, ℓ)·m·2^{−λ/d}.
     - *Proof.* Given the first message U and B = j, every projected index's image lies in ℓ positions, so
       Brégman–Minc gives cost ≥ c·u_j. Then d·log₂ m − λ ≤ E Σ log₂ u_j, followed by AM–GM and Jensen.
     - A matching query-first protocol sends class labels.
   - *I checked each step.* In particular, the d − 1 unchanged items use d − 1 list slots, leaving ℓ for the active
     block.
   - *Computed at λ = log₂ m, ℓ = m/2:*

     | (d, m) | Query-first lower bound | Query-first protocol | Source first |
     |---|---|---|---|
     | (2, 2¹²) | 63.9 bits | 65 | 2 |
     | (3, 2¹⁸) | 4,095.9 bits | 4,098 | 3 |

   - **So the group theorem's conclusion (one relevance message, then one reply, is optimal) does not extend beyond
     groups.** The gap is Θ(1) against m^{1−1/d}. Letting the source reveal *which* transformation happened before
     the tracker reveals *what* matters can be worth unboundedly many bits. Weights on B bounded below keep the gap.
     The group theorem itself stands.
10. **Memory, bounded feedback, several items and error together, for any group (ChatGPT, `cai_group_resources`;
    audited: correct).** The tracker keeps N labels via an encoder E(m | s), sends at most a feedback bits, and the
    transformation is uniform on a finite group G.
    - *Design.* An encoder E, a feedback channel B(j | m) with J = 2^a messages, and posteriors ν_j. It has:
      - disclosure e = I(S; J);
      - success Σ p_m·B(j | m)·f_m(ν_j), with f_m the best list against the label's query law P(S | m);
      - cost c = Σ_j q_j·D(ν_j ‖ Uniform).
    - *Theorem.* The exact optimal forward information is the least c over the convex hull of designs with e ≤ λ and
      success ≥ p. It is a finite-system theorem, and it includes the choice of encoder.
    - *Converse (checked).* At each leaf, S – M – T keeps P(S | M) unchanged, and rectangle independence keeps ν_t
      independent of (S, M). Fixing the source's input y leaves at most J leaves. P(S, M | t_j, y) = P(S, M | t_j),
      so the empirical design reproduces disclosure, cost and the success bound. Averaging over y is a mixture.
    - *Achievability.* One a-bit message, then a translate drawn with probability ν_j(h⁻¹g).
    - *At zero error,* c = Σ_j q_j·log₂(|G|/M_G(A_j; B)), and bits fall below W + 1 + log₂ e.
    - **So, for uniform groups, arbitrary interaction gains nothing over one bounded feedback message and one reply,
      even with charged memory and a feedback budget.** This closes qualification 1 of the group statement (bounded
      alphabet) for information cost. Memory is bounded at retention only, not during the protocol.
11. **Worst-case bits at zero disclosure (ChatGPT; audited: correct).** The query is retained in full, and the priors
    are arbitrary and independent; the support need not be a group. Let C be the least number of compatible
    transformation families covering the support. Then **b_worst = ⌈log₂ C⌉**, even with interaction.
    - *Proof.* Zero disclosure keeps the whole query support at every leaf. Fixing the tracker's input leaves at most
      2^b leaves, whose transformation supports must cover everything. The index of a covering family attains it.
    - *For groups,* |G|/M ≤ C ≤ ⌈(1 + ln|G|)·|G|/M⌉, by translate covering.
    - *Scope.* It also holds with a fixed deterministic memory encoder, but is not claimed for stochastic encoders.
12. **Expected and worst-case evidence differ without bound (ChatGPT; audited: correct).** Take cyclic Z_n, a
    half-set B, the known query S = −(Z_n ∖ B) and L = n − 1.
    - The compatible families are exactly the subsets of translates of B, so the information cost is exactly 1 bit,
      and expected communication is at most 2 bits (unary geometric index).
    - The worst case is ⌈log₂ τ(B)⌉, where τ is the translate-covering number.
    - *Checked:*
      - at n = 6, B = {1,3,4}, my exhaustive check confirms the compatibility characterization and τ = 3, so 2
        worst-case bits;
      - ChatGPT's balanced subset of Z₁₂₈ has exact τ = 5 by my search, so 3 bits;
      - its checker reproduces all 7 recorded lines.
    - *Asymptotically,* random balanced half-sets have τ ~ log₂ n. The greedy cover gives the upper bound; disjoint
      difference patterns and a union bound give the lower. So b_worst = log₂ log₂ n + O(1) against 1 bit of
      information.
    - The covering fact is Bollobás, Janson and Riordan (arXiv:0910.3815). The operational reading is the
      contribution.
    - *Scope:* the query grows and L/n → 1, so this is not a fixed-precision theorem.
    - **Expected and worst-case requirements are separate resources; deadlines cost more than averages.**
13. **General characterizations (checked; classical methods).**
    - *Query-first cost for any independent priors:* min E h_Q(A), with h_Q the hypergraph-entropy functional of the
      compatible transformation sets. At zero disclosure no interaction beats h_Q(supp P).
    - *Any joint prior, including query-dependent transformations:* the optimal c + η·e + ρ·Pr(error) over r-message
      protocols is given by alternating marginal-preserving convexifications of ψ = ρ(1 − f) − H(G | S) − η·H(S | G).
    - This is the marginal-perturbation method of Ma and Ishwar (arXiv:0908.3512, arXiv:0801.0756). **Not new;** only
      its application here is.

14. **Hard deadlines can make interaction necessary even inside a uniform group (ChatGPT,
    `CAI_hard_deadline_proof.txt`; audited: correct).**
    - *Model.* Two 9-position orbits share one uniform Z₉ shift. One of two queries is equally likely:
      S_j = −(Z₉ ∖ B_j), with B₀ = {1,3,6,8} and B₁ = {0,3,4,8}. Lists have size L = 8, error is zero, and at most
      2 forward bits are allowed on every path.
    - *Compatible families.* A shift family is compatible with query j iff it lies in a translate of B_j, so it has
      at most 4 shifts. Jointly compatible families have at most 2.
    - *Results:*
      - **query first:** least disclosure 1 bit, since a reply cannot cover 9 shifts with 4 cells of size 2;
      - **any interaction:** least disclosure **5/9 bit**;
      - with full disclosure, 1 forward bit is impossible.
    - *The interactive protocol.* The source first splits the shifts into {0,1,3,4} and {2,5,6,7,8}. On the first
      part a jointly compatible cell finishes with no disclosure; on the second the tracker reveals its query.
    - *Lower bound.* A branch with more than 4 shifts forces disclosure before the last bit, and branches with at most
      4 shifts have probability at most 4/9. This holds under any randomization.
    - *Checked independently:*
      - largest compatible families 4, 4 and 2;
      - cover numbers 3, 3 and 5;
      - the protocol valid on all 18 inputs;
      - the best deterministic first-bit partition leaves at most 4/9 undisclosed.
    - **So group symmetry gives query-first sufficiency for information cost (item 10), but not under a hard bit
      budget.** The information optimum log₂(9/2) − λ is unaffected.
15. **Hard-budget characterizations (checked; classical method).** For independent finite priors with the query
    retained:
    - *Query first:* least disclosure = min I(S; A), subject to S ∈ A and C(A; supp Q) ≤ 2^b. Here C(A; F) is the
      least number of transformation sets, each serving every query in A, that cover F.
    - *Any interaction:* least disclosure = H(P) − K_b(P, Q). K_b alternates tracker splits of P with binary source
      splits of Q, with terminal value H(P) if supp Q serves every query, else −∞.
    - These are posterior-splitting recursions (Ma and Ishwar; information complexity). Not new as method.

### Extensions

1. **Other transformation families (proved).**
   - In general b ≥ log₂|𝒯| − log₂ max |cell|, where a cell is the set of transformations compatible with one
     tolerated response per relevant item.
   - **Arbitrary maps (not necessarily invertible):** cells are products, and b = r·log₂(n/L) exactly when L divides
     n.
   - **Permutations** cost slightly less, c(n, L) < log₂(n/L). Injectivity is information the source does not have
     to send.
   - **Hidden-block change (§6.5):** the per-item deficit is Σ log₂ b_j − log₂(L/k).
   - Each family needs its own permanent-type bound on cells.
2. **Several protected distinctions.** For a uniform k-set, b·2^{λ/k} ≥ n·c(n, L) (Theorem 7). **The exponent 1/k is
   not universal.** See the anchor counterexample below.
3. **Probabilistic correctness (corrected).**
   - **Block error,** where every item's list must be right with probability at least 1 − ε over π: the good
     permutations in a cell still obey Brégman–Minc, so b ≥ r·c(n, L) + log₂(1 − ε). Error buys only an additive
     constant. **This holds only under block error.**
   - **Actual-item error,** where only the queried item must be right with probability p: the cost is a rate, not a
     constant.
     - **Counterexamples to my earlier statement:**
       - p = α is achieved with zero bits.
       - ChatGPT's finite example: n = 100, L = 50. Label a public random 80 items with their half of a public random
         partition. That is 80 bits for success 0.9 on every (i, π), where the block-error bound would demand
         96.196714 bits.
     - **ChatGPT's theorem (read; correct):** with k = 1 and no feedback, b_opt/n → D₂(p ‖ α) for p > α, and 0
       otherwise. This holds for worst-case cost, and for expected cost under uniform inputs.
       - *Converse.* Let Z be the number of rows whose list holds π(i). Brégman–Minc bounds every m rows succeeding
         together by q_n^m, with q_n = 2^{−c(n,L)}. So E z^Z ≤ (1 + (z − 1)·q_n)^n for z ≥ 1. The Donsker–Varadhan
         inequality, with I(π; T | R, U) ≤ b, then gives the finite bound **b ≥ n·D₂(p ‖ q_n)**.
       - *Achievability.* A random codebook of list matrices, union-bounded over all n! permutations, costs
         n·D₂(p ‖ α) + O(log n) bits. Public random relabelling of items and positions turns "p of the rows" into
         "probability p for every (i, π)".
     - **Checked here:**
       - 125,424 (matrix, z) cases of the moment bound by my own enumeration (n = 4, 5), with no violation;
       - the finite converse never exceeds the cost of the subset-label protocol at n = 100, for any number of
         labelled items. At 80 items it gives 50.19 bits, against 80 used.
       - D₂(0.9 ‖ 0.5) = 0.5310044, matching.
     - This is the large-deviations form of rate–distortion for list reconstruction. Its ingredients (Bernoulli
       relative entropy, Brégman–Minc, random covering) are classical. The specific operational theorem was not found
       in a targeted search; priority is not settled.
   - **Disclosure and item-level error together (ChatGPT, 26 Dec; proof received as `CAI_joint_error_proof.txt`;
     audited: correct).** For one uniform item, a uniform permutation, L/n → α, success probability p for every
     input pair, disclosure λ fixed before n → ∞, and unbounded feedback, the optimal rate is
     **lim b_opt/n = V_α(p, λ)**. This holds for worst-case fixed-length and for expected forward cost, where

       **V_α(p, λ) = inf E[D₂(Z ‖ α)]  over  W ≥ 0, α ≤ Z ≤ 1, E W = 1, E[W log₂ W] ≤ λ, E[W Z] ≥ p.**

     Here W is the normalized posterior weight of an item given the transcript, and Z is its conditional success
     probability.

     *Converse (re-derived independently; correct for any interaction).*
     1. Given the transcript, inputs form a rectangle, so π is independent of (S, tracker coins). For item i let
        w_i = n·P(S = i | t) and z_i = P(success | t, S = i).
     2. Draw the tracker's coins independently for each i. Brégman–Minc then gives, for every list matrix,
        E ∏_i y_i^{1[row i succeeds]} ≤ ∏_i (1 + (y_i − 1)·q_n) for all y_i ≥ 1. Jensen moves the coin average inside.
     3. Donsker–Varadhan, optimized over each y_i, gives D(P_{π|t} ‖ uniform) ≥ Σ_i D₂(max(z_i, q_n) ‖ q_n).
     4. Averaging over t: forward bits ≥ I(π; T | R) ≥ n·E D₂(Z ‖ q_n), with E W log₂ W = I(S; T | R) ≤ λ and
        E[WZ] = success ≥ p.

     So b ≥ n·V_{q_n}(p, λ), and q_n → α.

     ChatGPT's converse is the same in substance. Instead of averaging over coins, it bounds the true decoder by the
     best list for each row. Passing from q_n to α is done by uniform integrability: E[W·1(W > M)] ≤
     (λ + 1/(e ln 2))/log₂ M. Weak limits keep E W = 1 and E WZ ≥ p, and lower semicontinuity keeps E W log₂ W ≤ λ.
     I checked these steps.
     - *Formulation.* V is a linear program over the joint law of (W, Z), so it is convex in (p, λ), and a solution
       with at most four atoms exists.
     - *Endpoints, checked:* V(p, 0) = D₂(p ‖ α); V(1, λ) = 2^{−λ}·log₂(1/α).
     - *Achievability (ChatGPT's; read and checked step by step).*
       1. **Posterior channel.** Take a finite law (θ_j, w_j, z_j). Split rows into groups of sizes n_j ≈ θ_j·n, with
          row weights w′ summing to n. The tracker sends a cyclic shift t with P(t | I = i) = w′_{i−t}/n.
          - Rows sum to 1 and t is uniform.
          - The posterior on i is w′_{i−t}/n.
          - So the leakage is exactly (1/n)·Σ w′ log₂ w′ → E W log₂ W.

          This costs ⌈log₂ n⌉ feedback bits.
       2. **Weighted list covering.** Use a random matrix of independent uniform L-lists, and ask for at least
          ⌈n_j z_j⌉ hits in each group.
          - For each fixed π the probability is 2^{−n·Σ θ_j D₂(z_j ‖ α) − o(n)}.
          - A union bound over the n! permutations gives a deterministic codebook whose index costs
            n·E D₂(Z ‖ α) + o(n) bits.
          - One base codebook serves every shift by relabelling rows.

          Posterior-weighted success is at least Σ_j n_j w′_j z_j/n → E WZ. The reply is a function of (π, t), so it
          adds no leakage.
       3. **Per-input guarantee.** Public uniform relabelling of rows and positions makes (σ(i), τπσ⁻¹) uniform and
          independent for every fixed (i, π). So the average guarantee holds for each input, and leakage is unchanged.
       4. **General laws.** Mix in a little of (W, Z) = (1, 1) to create slack, truncate the integrable tails, and
          quantize. The endpoints λ = 0, p = 1 and p ≤ α are handled separately.

       **The joint theorem is therefore verified in both directions.** It is a theorem for unbounded feedback and
       fixed λ. It is not a theorem for limited feedback or memory, or for λ growing with n.
     - *Eliminating W.* For a law ν of Z, the least disclosure that reaches mean success p is the entropy projection
       sup_{s≥0} (s·p − log₂ E_ν 2^{sZ}). This is classical.

     **The exponent depends on the tolerated error (proved here in both directions for V).** Let f = (p − α)/(1 − α).
     Then lim_{λ→∞} −log₂ V_α(p, λ)/λ = 1/f.
     - *Upper bound on V.* Put posterior mass f on a set of prior mass q with D₂(f ‖ q) = λ, and Z = 1 there. Then
       V ≤ q·log₂(1/α) = 2^{−λ/f + o(λ)}.
     - *Lower bound on V, ChatGPT's shorter proof (checked).* Let A = {Z ≥ α + η}, q = P(A) and θ = E[W·1_A].
       Then θ ≥ (p − α − η)/(1 − α − η). Data processing of D(W dP ‖ dP) onto 1_A gives
       λ ≥ D₂(θ ‖ q) ≥ θ·log₂(1/q) − 1. So V ≥ q·D₂(α + η ‖ α) ≥ 2^{−(λ+1)/θ}·D₂(α + η ‖ α).
     - *Lower bound on V, my version.* Write ν for the posterior measure. Items with Z − α ≥ δ(1 − α) must carry posterior mass
       at least f − δ. Their prior mass is ∫ W⁻¹ dν. Jensen on the convex 2^{−u}, with ∫ log₂ W dν ≤ λ + log₂e/e,
       gives prior mass ≥ (f − δ)·2^{−(λ + log₂e/e)/(f − δ)}. Each such item costs at least D₂(α + δ(1 − α) ‖ α). Let
       δ → 0.
     - *A protocol attaining the exponent (mine, simple).* Split the items into blocks of prior mass q.
       - With probability f the tracker names its own block. Otherwise it names a uniformly random block.
       - The source returns a covering list for that block's image, at cost (1 + o(1))·q·n·log₂(1/α) by the uniform
         covering lemma.
       - The tracker succeeds surely inside its block, and with probability α otherwise, so success ≥ p.
       - Disclosure is at most D₂(f ‖ q) + o(1).

       So the communication exponent 1/f is attained in the iterated limit (n first, then λ) by this simple protocol
       too, independently of the general construction.
     - *Numerical check, α = 0.5, p = 0.75 (f = 1/2, predicted exponent 2).* Best 4-atom feasible point (upper bound)
       against the Lagrange dual (lower bound):

       | λ | V, upper bound | V, lower bound (dual) | two-point construction |
       |---|---|---|---|
       | 1 | 0.052819 | 0.052434 | 0.066987 |
       | 2 | 0.014337 | 0.013683 | 0.015877 |
       | 4 | 9.617·10⁻⁴ | 9.025·10⁻⁴ | 9.775·10⁻⁴ |

       - The local slope of −log₂ V (upper bound) rises 1.88, 1.95, 1.99, 2.00 between λ = 1 and λ = 14.
       - From λ ≈ 8 the best point found coincides with the two-point construction.
       - The dual loses floating-point precision beyond λ ≈ 4, so its values there are not reported; the analytic
         converse above covers that range.
       - At λ = 1 these bracket ChatGPT's 0.052823. Its explicit 0.07 and the product 0.0944 are both beaten.
     - **Two-class theorem (ChatGPT, `CAI_two_class_proof.txt`; audited: correct).** For α < p < 1 and 0 < λ < ∞,
       every minimizing law has exactly two atoms (w₋, z₋) and (w₊, z₊), with 0 < w₋ < 1 < w₊ and
       α < z₋ < p < z₊ < 1, and both constraints tight. So

         V = min (1 − q)·D₂(z₋ ‖ α) + q·D₂(z₊ ‖ α)  subject to  D₂(r ‖ q) = λ,  (1 − r)·z₋ + r·z₊ = p.

       Here q is the prior mass of the upper class and r its posterior mass. **Operationally, optimal relevance
       disclosure uses one "likely" class and one "unlikely" class, and nothing finer.**

       *Steps I checked:*
       1. v is convex in its right-hand sides, so a supporting hyperplane gives multipliers (A, t, s) and a pointwise
          inequality d(z) + t·w ln w − A·w − s·w·z ≥ const, with equality on the support.
       2. t > 0 and s > 0, by evaluating at (w, z) = (0, α) and (1, α).
       3. Eliminating w gives w = exp((A + sz)/t − 1) and g(z) = d(z) − t·exp((A + sz)/t − 1).
       4. g″ has the sign of R(z) = −ln z − ln(1 − z) − linear terms. Since R″ = 1/z² + 1/(1 − z)² > 0, g″ runs + − +,
          so g has at most two interior minima.
       5. Neither endpoint is a minimum: g′(α) < 0 and g′ → +∞ at 1.
       6. One atom would force W = 1, contradicting tight positive leakage.

       *Numerical agreement (my grid LP against the two-class reduction):*

       | (α, p, λ) | two-class | grid LP (upper bound) |
       |---|---|---|
       | (0.5, 0.75, 1) | 0.0528192 | 0.0528323 |
       | (0.5, 0.75, 2) | 0.0143368 | 0.0143449 |
       | (0.5, 0.75, 4) | 0.0009617 | 0.0009631 |
       | (0.3, 0.6, 1.5) | 0.0281625 | 0.0281746 |
       | (0.2, 0.9, 3) | 0.1405625 | 0.1406138 |

       In each case the two-class value is the smaller. My earlier LP's optimal atoms clustered at
       (w, z) ≈ (0.58, 0.565) and (9.7, 0.987). ChatGPT's two points are (0.590, 0.566) and (9.67, 0.987).
     - **Sharp large-disclosure constant (ChatGPT; audited: correct).**

         **V_α(p, λ) ~ log₂(1/α) · 2^{−h₂(f)/f} · 2^{−λ/f}  as λ → ∞**  (n → ∞ first).

       - *Upper bound:* take z₊ = 1, z₋ = α, r = f. Then λ = f·log₂(1/q) − h₂(f) + (1 − f)·log₂(1/(1 − q)).
       - *Lower bound:* this follows the two-class optimum.
         1. q ≤ V/D₂(p ‖ α) → 0.
         2. Pinsker gives z₋ − α = O(√V).
         3. So r ≥ f − O(√V).
         4. q ≥ 2^{−(λ + h₂(r))/r} then forces r → f and z₊ → 1, and λ·(r − f) ≥ −o(1).

         I checked each step.
       - *Numerical check (α = 0.5, p = 0.75):* V/(2^{−2λ}/4) = 0.99980, 0.999998 and 1.00017 at λ = 8, 12, 14. The
         last is optimizer round-off.
     - **Zero error gives exponent 1; error p < 1 gives 1/f > 1.** Even for one freely varying item, tolerating error
       makes disclosure exponentially more valuable. **The naive product 2^{−λ}·D₂(p ‖ α) is not optimal.**
     - **The optimum is unique (ChatGPT; checked).** Every optimum attains equality in the pointwise inequality for
       one fixed supporting hyperplane. So every optimum lives on the same at most two minimizers of g, and E W = 1
       fixes their weights.
   - **Bounded feedback with item-level error (ChatGPT, 26 Dec; audited: correct).** The tracker keeps its item and
     sends at most a bits of feedback on every path; let J = 2^a. Forward cost is charged in expectation, and
     interaction is arbitrary.
     - *Design.* A design is a law μ over (u, z), where u is a row's message distribution on J symbols and z ∈ [α, 1]^J
       its success targets. Write q = E u. A design has
       - disclosure e = H(q) − E H(u);
       - success s = E Σ_j u_j z_j;
       - cost c = Σ_j q_j·E D₂(z_j ‖ α).
     - *Theorem.* The exact asymptotic expected forward rate is V_{α,J}(p, λ) = min{c : (e, s, c) in the convex hull of
       designs, e ≤ λ, s ≥ p}.

     *Converse (checked).*
     1. Fix the source's input and coins y and the public coins. The source's moves are then functions of the
        transcript, and the tracker's prefix-free bit strings have length at most a, so at most J leaves are
        possible.
     2. Put u_ij = P(T = t_j | I = i, y). Rectangle independence makes the source's posterior at leaf t_j equal to
        u_ij/(n·q_j), whatever y is.
     3. So disclosure, success and the heterogeneous-permanent cost bound become exactly e, s and c of the empirical
        row design.
     4. Averaging over y is a time-sharing mixture of designs.

     *Achievability (checked).*
     - Give rows types; the tracker sends j with its type's u.
     - For each message j, the random-codebook argument of the joint theorem demands success z_j within each type,
       at cost n·E D₂(z_j ‖ α) + o(n).
     - Message j occurs with probability q_j, so the expected cost is c.
     - Public relabelling makes the guarantee hold per input.

     **So arbitrary interaction gains nothing asymptotically over one feedback message and one reply.**
   - **Feedback capacity is not disclosure (ChatGPT; audited: correct).**
     - *Weak inequality.* Each design induces a feasible (W, Z) for the unrestricted problem: W = u_j/q_j, with the
       column drawn with probability q_j and the row uniform. The moments match exactly, so V_{α,J} ≥ V_α.
     - *Strict at λ = a = log₂ J.* Equality would make the induced law the unique two-class optimum, with disclosure
       exactly a. But every design has e ≤ log₂ J, so every active design would need uniform q and deterministic
       rows. Then W takes only the values 0 and J, while the two-class optimum has w₋ > 0. So
       **V_{α,2^a}(p, a) > V_α(p, a)**: being able to send a bits is strictly worse than being allowed to disclose a
       bits.
     - *Alphabet condition (necessary, checked).* In an exactly optimal design each row's high-weight columns carry
       total probability q*, and each active column has both high and low rows. So every q_j ≤ min(q*, 1 − q*), and
       J ≥ ⌈1/min(q*, 1 − q*)⌉. At α = 0.5, p = 0.75, λ = 1 we have q* = 0.0451463, so J ≥ 23: at least 5 feedback
       bits to reach the unrestricted optimum while disclosing 1 bit.
     - *Certified bracket for one feedback bit (mine):* **0.09415 ≤ V_{0.5,2}(0.75, 1) ≤ 0.094361**.
       - *Lower bound.* The Lagrange dual, with every grid cell bounded rigorously up to floating-point rounding: the
         inner minimum over z is closed-form, concave in u and monotone in q.
       - *Upper bound.* The best two-message design found, which equals the naive split 2^{−1}·D₂(0.75 ‖ 0.5) =
         0.0943609 to six digits.
       - The optimal disclosure multiplier is 0: with one feedback bit the 1-bit disclosure limit does not bind.
       - So **one feedback bit costs about 79% more than the unrestricted optimum 0.0528192 at the same disclosure**.
         Within this bracket, the obvious protocol (say which half the item is in) is optimal.
   - **Finite memory and bounded feedback (ChatGPT, 26 Dec; audited: correct).** Now the tracker keeps only N labels
     of its item, chosen by any stochastic encoder, and never sees the item again.
     - **Hard ceiling (checked):** p_max = min(1, N·L/n). Given G, success is (1/n)·Σ_{i,m} P(M = m | I = i)·
       P(G(i) ∈ A_m) ≤ (1/n)·Σ_m |A_m|. It is attained by N groups of at most L items. **No amount of evidence about
       G repays lost memory of I.**
     - **Exact rate with N labels and J = 2^a feedback messages, α < p < min(1, Nα) (checked).**
       - *Design.* An N × J feedback matrix B, and row types (e, P₁, …, P_J), where e is the encoder law and P_j is a
         law of membership patterns in {0,1}^N. Every list fraction must satisfy v_j(A_m = 1) ≤ α.
       - *Rate:* min Σ_j q_j·[H(v_j) − E H(P_j)] subject to disclosure H(q) − E H(u) ≤ λ and success ≥ p, over
         time-sharing.
       - *Converse.* Rectangle independence. Each position's membership pattern under a uniform G is uniform on a
         type class, so the cost is at least log multinomial − Σ H(P_i), within 2^N·log(n + 1). The source's
         input is then fixed to obtain at most J leaves, and the average over rows of P_i equals the positions'
         pattern law v.
       - *Achievability.* Random arrangements with prescribed joint type, by the method of types, plus a union
         bound.

       I checked each of these steps.
     - **No feedback (checked):** the rate is min I(M; A) over joint laws of a label M and a pattern A, with
       P(A_m = 1) ≤ α and P(A_M = 1) ≥ p. This is a rate–distortion problem; Markov M – X – A gives I(X; A) ≥ I(M; A),
       and deterministic encoders attain it.
     - **Two labels, exact (checked):** with s = 2·min(α, 1 − α),
       **R₂(p, α) = s·[1 − h₂(1/2 + (p − α)/s)]**.
       - *Proof steps checked:* raise both marginals to α; singletons have mass t ≤ s; apply Fano on the singleton
         event; the perspective is monotone in t; the stated law attains equality.
       - At α = 0.4, p = 0.6 it gives 0.150978, against the unlimited-memory 0.116993.
     - **When finite memory costs nothing (checked):** D₂(p ‖ α) is attainable with N labels iff α is the value of a
       binary zero-sum game with at most N rows.
       - *Proof steps checked:* data-processing equality forces likelihood ratios that depend only on the label's own
         membership; summing gives B·v = α·1 and wᵀB = α·1ᵀ.
       - The admissible α form a finite set of rationals for each N.
       - *My enumeration* (an LP over every set of supported patterns) reproduces ChatGPT's sets:
         - N = 2: {1/2};
         - N = 3: {1/3, 1/2, 2/3};
         - N = 4: {1/4, 1/3, 2/5, 1/2, 3/5, 2/3, 3/4}.
       - *Two-label formula against direct minimization* of I(M; A) (200 random starts), at
         (α, p) = (0.4, 0.6), (0.3, 0.5), (0.5, 0.8), (0.7, 0.9): agreement to 8 digits. At α = 1/2 the two-label rate
         equals D₂(p ‖ α), as the game criterion predicts.
4. **Adaptive multistage acquisition.** For zero error, extra rounds cannot lower the bound: Theorem 7's proof covers
   any interaction.
5. **Independent authority and corrective capability (corollary).** Suppose an independent party must later be able
   to check or correct any one item, and which item must not be disclosed (λ = 0). Then the evidence that must be
   obtained and kept available is at least **n·c(n, L)**: as much as serving every item. **Protecting someone else's
   right to correct, without learning what they will correct, costs as much as preserving everything.** This is the
   PIR phenomenon, restated for authority.

### The geometric law (replaces the proposed universal exponent)

**The exponent 1/k is refuted (ChatGPT's counterexample; checked).** Track k items, of which k − d are fixed and
publicly known anchors, so only d vary. The number of tracked items, the transformations and the per-item deficit are
unchanged, but the queries now have only d degrees of freedom: b_opt ~ log₂(1/α)·n·J^{−1/d}.
- The finite converse is b ≥ c(n, L)·[(k − d) + (n − k + d)·2^{−λ/d}].
- Achievability: cover the variable d-sets and add the anchors.
- For k = 2, two free items give exponent 1/2, while one anchor and one free item give exponent 1. Even the inequality
  b ≥ n·c·2^{−λ/k} is false for the anchored family in this regime.

**The disclosure exponent is a property of the geometry of the possible queries, not of how many items each query
names.**

**The geometric converse (ChatGPT's statement; proved independently above as Theorem 7).** For a query family Q, let
M_Q(s) be the largest number of queries contained in some s items, and let Φ_Q be the concave envelope of log₂ M_Q.
Then

  **b ≥ c(n, L)·Φ_Q⁻¹(H(S) − λ).**

| Query family | Bound |
|---|---|
| all k-sets | Φ ≈ k·log₂ s, giving n·2^{−λ/k} |
| k − d anchors | Φ ≈ d·log₂ s, giving n·2^{−λ/d} |

- **It holds for any distribution of the query** (it uses only H(S)), so it extends to nonuniform needs. The special
  form b·2^{λ/k} ≥ n·c(n, L) does not: it needs S uniform over all k-sets. A fixed, publicly known query is a
  counterexample (ChatGPT's qualification; correct).

**The exact geometric functional (ChatGPT, 26 Dec; audited).** Define

  **F_Q(λ) = min E|U|  subject to  S ⊆ U almost surely and I(S; U) ≤ λ.**

Then **b ≥ c(n, L)·F_Q(λ)**, for any interaction.

*Proof (independent).*
- Take U = U_T, the union of the queries consistent with the transcript (and the public coins).
- Theorem 7's proof already gives E[source bits] ≥ c·E|U_T|.
- U_T is a function of (T, R), and S is independent of (π, R). So I(S; U_T) ≤ I(S; T | R) ≤ I(S; T | π, R) = λ. ∎

Φ_Q⁻¹ came from relaxing H(S | U = u) to log₂ M_Q(|u|); F_Q keeps the joint constraint, so F_Q ≥ Φ_Q⁻¹(H(S) − λ).
For uniform S and a fixed group size, the relaxation is tight exactly when uniform laws over largest-load groups mix
to the uniform query law. That is a fractional balancing condition, not an integral covering number.

**When the bound is attained (ChatGPT; checked against the covering lemma).** The bound is attained, with unbounded
feedback and in expected forward bits, when near-optimal channels use groups whose sizes all diverge and are all
o(n):
- the tracker sends U;
- the source returns a covering list for π(U), at (1 + o(1))·|U|·log₂(1/α) bits.

The covering lemma's error terms depend only on |U| and |U|/n, so they are uniform. This is not a matching claim for
bounded groups, bounded feedback or worst-case cost.

**F_Q is a rate–distortion function (my observation).** For a fixed query law, I(S; U) is convex in the channel
P_{U|S} and E|U| is linear in it. So F_Q is the distortion–rate function for the distortion d(s, u) = |u| when s ⊆ u
and ∞ otherwise; it is convex and nonincreasing in λ. **For k = 1 this is exactly the single-server weakly-private
information retrieval problem under mutual-information leakage** (Lin, Kumar, Rosnes, Graell i Amat and Yaakobi,
arXiv:2001.08727). There, the distortion is the answer length, ∞ when the requested file is missing, and the optimal
download is the piecewise-linear interpolation of the points (w, log₂(M/w)). **So the k = 1 form of Theorem 7, and of
F_Q, is known**, with "file" replaced by "row of the permutation" and file size replaced by c(n, L). What is
specific here: set-valued queries and their geometry, the Brégman–Minc row cost, and an interactive converse with
private coins.

**Unbounded gap between Φ_Q and F_Q (ChatGPT's counterexample; proof re-derived).**
- *Setting.* All edges of an r-clique, plus t = C(r, 2) disjoint edges on new vertices, so n = r². The query is
  uniform over the 2t edges, k = 2, λ = 1.
- *Geometric profile.* H(S) − λ = log₂ t = log₂ M_Q(r), so Φ_Q⁻¹ ≤ r.
- *Converse.* Write ρ_u for the probability that S is a matching edge given U = u; E ρ_U = 1/2. Then
  H(S | U = u) ≤ 1 + ρ_u·log₂(|u|/2) + (1 − ρ_u)·log₂ t. Requiring H(S | U) ≥ log₂ t and applying Jensen to the
  ρ-weighted logarithm gives E[ρ_U·|U|] ≥ t/4. So **F_Q(1) ≥ t/4 = r(r − 1)/8**.
- *General λ (ChatGPT's chain-rule proof; checked).* Let Z mark a matching edge. Since I(S; U) ≥ ½·I(S; U | Z = 1),
  we have I(S; U | Z = 1) ≤ 2λ, and so **F_Q(λ) ≥ t·2^{−2λ}**. At fixed λ the evidence needed is Θ(n), while the
  profile proves only Θ(√n).
- *Construction.* Use the clique for clique edges, and a single block holding all t matching edges for the rest. This
  gives F_Q(1) ≤ t + r/2, so F_Q(1) = Θ(r²) while Φ_Q⁻¹ ≤ r.
- **The geometric relaxation can underestimate the required evidence by an unbounded factor.** The reason is that
  inefficient queries (matching edges) cannot borrow the clique's density. That is the failure the covering
  inefficiency κ_Q was meant to flag; F_Q measures it exactly.
- **Correlated transformations break step 2 of the proof**, because P(t | a) is no longer bounded by a uniform count.
  A min-entropy version (counting with 2^{−H_∞(π | S)}) is the natural replacement. **Open in general.** For a
  transformation uniform on any finite permutation group, independent of the query, it is now solved exactly. See
  "Retained memory, several obligations and permutation groups" above.

**When is it tight? Covering inefficiency is a second invariant.**
- Achieving the converse needs the queries to be coverable by s-item groups with about |Q|/M_Q(s) groups. The gap is

  **κ_Q(s) = log₂ C_Q(s) − log₂(|Q|/M_Q(s)) ≥ 0**

  where C_Q(s) is the covering number. The converse can be matched only where κ is negligible next to the disclosure
  budget, and where log₂ M_Q is close to its concave envelope.
- **Computed example:** all pairs of 7 items. At s = 3, κ = 0 (the Fano plane covers perfectly). At s = 4 and s = 5,
  κ = 0.515 bits.
- For fixed k, Rödl's theorem makes κ = o(1) asymptotically, which is why the k-set law is sharp.
- **Families where κ stays large are where the geometric law is not sharp.** Characterizing them is the open
  question.

**Where the pieces stand.** Retained precision (L), transformation (c, or Σ log b), relevance geometry (Φ_Q),
disclosure, memory and feedback (λ, J), and covering efficiency (κ) now appear in one converse with a stated condition
for tightness. It is proved for permutation tracking with zero error. In the block-error sense it extends to error by
an additive constant. For actual-item error with k = 1 and no feedback, the per-item cost becomes the relative-entropy
rate D₂(p ‖ α) (audited above).

ChatGPT reaches the same view of tightness independently: query-family covering efficiency can matter beyond the
largest local count M_Q.

Not yet joined to it:
- §6.5's hidden-block family, where precision is shared across items;
- shape-dependent and contracting change;
- correlated transformations that are not uniform on a group, or that depend on the query;
- nonzero disclosure combined with item-level error for several items, or with finite feedback and memory. **The
  earlier conjecture, c replaced by D₂(p ‖ α) with Φ⁻¹(H − λ) unchanged, is false already for k = 1.** It predicts
  exponent 1, but the true exponent is 1/f.

**Prior art for the joint problems.**
- Single-server weakly-private information retrieval solves the k = 1 zero-error disclosure trade-off under
  mutual-information leakage (arXiv:2001.08727).
- Yakimenka, Lin, Rosnes and Kliewer (arXiv:2111.05160) derive the optimal rate–distortion–leakage trade-off for
  single-server retrieval, with leakage measured as the server's success probability in guessing the file.
- So joint communication–distortion–leakage analysis is established. Not found in a targeted search, and so of
  unsettled priority:
  - the permutation model with list tolerance;
  - the relevance-weighted variational formula V with mutual-information disclosure;
  - the interactive private-coin converse;
  - the geometric counterexample;
  - the 1/f exponent.

**Prior art.**
- The converse's ingredients are classical: rectangles and information cost from information complexity, Jensen
  over transcripts, Brégman–Minc, and covering numbers.
- Its probabilistic form is rate–distortion with list reconstruction.
- What is new is the combination of these, and the identification of Φ_Q and κ_Q as the quantities that decide the
  answer.

## 6.7 Task-sufficient compression can be privacy-insufficient (ChatGPT; audited)

Sources: `cai_nonlinear_preservation/NOTE.md` and `cai_stochastic_preservation/NOTE.md`, 26 Dec 2026. Both
checkers reproduce their recorded results (9 of 9 and 12 of 12 lines).

**Setting.**
- A finite state X and a required future output Y = f(X).
- Observers see Z_i = g_i(X). Perfect confidentiality means I(X; M | Z_i) = 0 for every observer i.
- Memory is a public part M and a private part K, with H(Y | M, K) = 0. Public storage is free; the cost is
  h = min H(K | M).
- C labels the connected components of the graph that joins states sharing any observer's value.

**Results checked.**
1. **Exact cost without compression:** h(X) = H(Y | C), attained by M = C, K = Y.
   - Privacy for every observer forces P(M | x) to be constant on components, so Y – C – M.
2. **After a deterministic compression R (with Y a function of R):** h(R) = H(Y | D_R).
   - D_R labels the components of the bipartite support graph between C and R, the Gács–Körner common part.
   - The penalty is h(R) − h(X) = E D(P(Y | C) ‖ P(Y | D_R)). It only grows under further deterministic processing.
3. **When compression is free.** Let T = P(Y | C), the posterior type. Then h(R) = h(X) iff T is determined by R.
   - The least extra retention above the task-sufficient state is H(R | Y) = H(T | Y), attained by R = (Y, T).
   - **This holds for stochastic R too**: an optimal private M must reveal T exactly, because the gap is
     E KL(t(C) ‖ P(Y | M)).
4. **Unbounded gap (selector).** A and B are uniform d-bit labels, S is a fair bit, Y = A if S = 0 and B otherwise,
   and the observer sees (A, B).
   - Full-state cost: 1 − 2^{−d}.
   - Cost after compressing to Y alone: d.
   - Preserving the option to reach the full-state cost needs exactly H(T | Y) = d extra bits.
   - The key step is a basis-averaging chain-rule inequality, which I checked.
5. **The deterministic formula fails for stochastic compression (counterexample; verified by hand).**
   - *Setting.* C is a fair bit, P(Y = 1 | C) = 1/4 or 3/4, and R = (Y, B) with P(B = 1 | C, Y) = 1/4, 1/2, 1/2, 3/4.
   - *Admissible public columns:* (a, b, (5a − b)/4, (a + 3b)/4), with rays (4,0,5,1) and (1,5,0,4) and unique
     weights 1/5.
   - *Result:* h(R) = h₂(9/20) = 0.99277, strictly between h(X) = h₂(1/4) = 0.81128 and the support-graph prediction
     of 1.
   - *Additivity over independent copies* (checked) makes the absolute gap unbounded.
6. **Stochastic retention can beat deterministic retention at the same entropy budget.** An erasure channel achieves
   h ≤ 0.99705 at budget 0.12879 bits, where every deterministic representation below 0.81128 bits has h = 1.
7. **Selector lower bound for any stochastic R:** b ≥ (d − h) + (2/ln 2)·((2^{d−h} − 1)/2^d)². I checked it:
   - the identity I(C; M | Y) = I(Y; M) + I(A; B | M) after symmetrizing;
   - Pinsker on the diagonal event;
   - log-Rényi for I(Y; M).

**What it adds to the law.**
- Compression that preserves every task answer (R ⊇ Y) can still destroy the ability to protect others'
  distinctions efficiently. The quantity that must also be kept is the **posterior type** T: how the task output
  depends on what the observers already know.
- This joins §6.6, extension 5 (independent authority) and `WARRANT.md`'s "others' distinctions": what must be
  preserved depends on who else must remain ignorant or able to correct, not only on what the system must answer.

**Prior art.** Not new as technique:
- perfect-privacy channel optimization by linear programming (Rassouli and Gündüz, arXiv:1712.08500);
- the privacy funnel and the information bottleneck;
- Gács–Körner common information and minimal sufficient statistics.

Specific to these notes: the conditional-observer model, the exact precompression penalty, the endpoint theorem
for stochastic compression, and the two counterexamples.

**Scope.** These are finite, exact information-theoretic statements, with no acquisition cost and no enforcement.
For stochastic compression only the endpoint (item 3) is exact; the partial-privacy frontier there is open.

## 7. Where the law stops

- **Worst case and zero error.** With probabilities and allowed error rates, state counts should give way to rates.
  The one-sided rate function in `WARRANT.md` section 5 is the first case. A general rate version is open.
- **Observed change.** Partially observed change is now solved for observed arbitrary relabelling with hidden group or
  semigroup parts (section 6.5). General observation partitions, where the shape of uncertainty matters, remain
  open.
- **Limited recovery.** The feasibility side is solved for product ambiguity (section 6.5, item 5). The memory-cost
  side under bounded recovery is open.
- **Adaptive adversaries and adaptive recovery schedules** are open.
- **Finite and discrete.** Continuous worlds would need covering numbers in metric spaces. That is plausible but not
  done.
- **Novelty.** The searches were targeted, not exhaustive. Sections 2–4 generalize known theories, and are claimed
  only as a unification. Theorems 2–4 in this form, the measure D with its examples, and the foresight-collapse
  phenomenon were not found in the literature checked. **Expert review is required before any claim of priority.**

## 8. Verification (`capability_law.py`)

| Check | Result |
|---|---|
| Annotation special case: static (7,2,3) | 7 (expected 7) |
| No recovery under S₇ generators (7,2,3) | 21 (expected 21) |
| Periodic cases against ChatGPT's formula: (5,1,3,1), (5,2,4,1), (6,2,4,1), (5,1,4,2) | 4, 4, 6, 4 (all match) |
| Myhill–Nerode | 60 of 60 random DFAs match minimal size |
| Foresight example | static 4 against 15 (1.91 bits); after one rotation 15 against 15 (0 bits) |
| Theorem 2 bounds | 120 random checks, 0 violations |

## References

- Barnett, N., and Crutchfield, J. P. (2015). Computational mechanics of input–output processes: structured
  transformations and the ε-transducer. Journal of Statistical Physics 161.
- Blackwell, D. (1953). Equivalent comparisons of experiments. Annals of Mathematical Statistics 24.
- Crutchfield, J. P., and Young, K. (1989). Inferring statistical complexity. Physical Review Letters 63.
- Myhill, J. (1957); Nerode, A. (1958). Finite automata and their decision problems; linear automaton transformations.
- Shalizi, C. R., and Crutchfield, J. P. (2001). Computational mechanics: pattern and prediction, structure and
  simplicity. Journal of Statistical Physics 104.
- Brégman, L. M. (1973). Some properties of nonnegative matrices and their permanents. Soviet Math. Dokl. 14.
- Chor, B., Goldreich, O., Kushilevitz, E., and Sudan, M. (1995/1998). Private information retrieval. JACM 45.
- Jain, R., Radhakrishnan, J., and Sen, P. (2002). Privacy and interaction in quantum communication complexity and a
  theorem about the relative entropy of quantum states. FOCS.
- Jain, R., Klauck, H., and Nayak, A. (2008). Direct product theorems for classical communication complexity via
  subdistribution bounds / optimal direct sum and privacy trade-off results. arXiv 0807.1267.
- Miltersen, P. B., Nisan, N., Safra, S., and Wigderson, A. (1998). On data structures and asymmetric communication
  complexity. JCSS 57.
- Huang, J., Guestrin, C., and Guibas, L. (2009). Fourier theoretic probabilistic inference over permutations. JMLR 10.
- Subramanian, J., Sinha, A., Seraj, R., and Mahajan, A. (2022). Approximate information state for approximate
  planning and reinforcement learning in partially observed systems. JMLR 23.
- `WARRANT.md` and its references, in this folder.
