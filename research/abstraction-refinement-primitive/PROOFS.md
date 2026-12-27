# Abstraction and revision as one operation: impossibility boundary and what survives (working note, 2026-12-24; published openly 2026-12-26)

## Setting and notation

- The record is X. An abstraction is a map F, with Z = F(X) kept and X not kept.
- A question g arrives later and was not known when F was chosen. g is answerable from F if g = h∘F for some h, which means g is constant on every fiber F⁻¹(z).
- A refinement is extra information R(X) such that g factors through (F, R).
- A refiner is any party other than the compressor. It may hold side information Y.

## Part I. Impossibility boundary

### Theorem 1 (information)

Suppose a refiner holding (Z, Y) must answer every coordinate question X_i, for i = 1..n, correctly with probability at least 1 − δ. Then

H(Z) ≥ I(Z; X | Y) ≥ H(X|Y) − n·h(δ),

where h is the binary entropy.

**Proof.** H(X | Z, Y) ≤ Σ_i H(X_i | Z, Y) ≤ n·h(δ) by Fano's inequality applied to each coordinate. Then I(Z; X | Y) = H(X|Y) − H(X|Z,Y).

**Consequence.** An operation that supports independently exercisable refinement for unforeseen questions must do one of three things:
- **(a)** keep state of essentially H(X|Y) bits (that is, retain the record);
- **(b)** rely on refiners who already hold side information Y, so that only H(X|Y) is missing (this is the Slepian–Wolf and Wyner–Ziv regime, where the optimal state is a bin index, not a quantization);
- **(c)** rely on a custodian who holds X.

The requirement "avoids retaining the record" therefore holds only relative to Y or a custodian. This boundary is exact, and it is classical.

### Theorem 2 (computation, discrete abstractions)

Take an abstraction given as a Boolean circuit and a question given as a circuit. Deciding whether the question is answerable is coNP-complete.

- **Membership in coNP.** A witness that the question is not answerable is two inputs with the same F and different g.
- **Hardness, by reduction from tautology.** Take X = (b, y), F(b, y) = b ∧ φ(y) and g(b, y) = b. The fiber F = 1 forces b = 1. The fiber F = 0 contains (0, y), where g = 0, and (1, y) with φ(y) = 0, where g = 1. So g is answerable if and only if φ is a tautology.

So even when the information is present, certifying "this abstraction can answer this new question" is intractable for general learned abstractions.

### Theorem 3 (authority cannot be inferred)

Let auth be any assignment of who may exercise which refinement. Take two assignments that differ only on one request, applied to the same record. They produce identical data. So no operation computed from X alone outputs auth correctly for both.

Authority is therefore an independent input. Any single operation that combines it with inference is a product (inference) × (authority input) with gating, not a fusion. The requirement to "separate inferred information from externally assigned authority" is met only by keeping them as separate arguments.

### Verifiability

Verifying a refinement against Z alone, with no custodian, is a commitment opening. Binding requires the opener to hold the record or an equivalent. With a custodian, linearly homomorphic vector commitments verify linear refinements, and succinct arguments verify arbitrary ones. These are existing primitives. Nothing here improves on them.

## Part II. Where the boundary moves: infinitesimal sufficiency

The hardness in Theorem 2 comes from fibers that are discrete and unstructured. Smooth abstractions change this.

### Theorem 4 (continuous part: local answerability is a rank condition)

Let F: Rⁿ → R^m and g: Rⁿ → R be analytic. Then g factors locally through F near a generic point if and only if

rank [J_F(x); ∇g(x)] = rank J_F(x)

on an open dense set. This is the classical theorem on functional dependence.

For analytic maps the generic rank is attained at almost every point. So testing at r random points decides local answerability with probability 1, in exact arithmetic. Over a finite field, with polynomial questions of degree d sampled from a set S, the error probability is at most d/|S| per point (Schwartz–Zippel).

- **Minimal continuous refinement.** The fewest additional smooth measurements needed is
  Δ_c = generic rank [J_F; ∇g] − generic rank J_F.
- **For linear F = A:** Δ_c = dim(span{∇g(x_j)} modulo rowspace A). The missing directions are an explicit basis of that quotient.
- **Cost:** r gradient evaluations at s operations each (reverse-mode), plus O(n³) linear algebra. No access to X is needed, and the compressor does not have to cooperate. Anyone holding g and F can compute exactly which distinctions are missing. That is the independently exercisable part.

**Verified (P1):** in 300 random cases (n from 5 to 39, questions depending on k = 1 to 5 hidden directions, degree 1 to 3, random partial abstractions), the needed subspace and the minimal refinement were recovered exactly in all 300.

### Theorem 5 (discrete residue)

When fibers are disconnected, local answerability does not imply global answerability. Globally, g must also agree across the connected components of each fiber.

The extra information needed is at most log₂ N_F bits per fiber, where N_F is the maximum number of connected components of a fiber. For polynomial F of degree D in n variables, the Milnor–Thom bound gives N_F ≤ D(2D − 1)^{n−1}.

So the refinement for an unforeseen question splits into two parts:
- a continuous part, computable in randomized polynomial time and measured in dimensions (Theorem 4);
- a discrete part, bounded but in general as hard as Theorem 2 to locate.

**Counterexample (the test is only local).** Take F(x) = x² and g(x) = x. The rank condition holds at every x ≠ 0, yet g is not a function of F: the sign is lost. The missing distinction is one discrete bit.

**Counterexample (characteristic p).** Over GF(2), g(x) = x₁² has formal derivative 0 but depends on x₁. The derivative test requires characteristic 0 or degree below the characteristic.

### Composition

- **Continuous parts compose by the chain rule:** J_{F₂∘F₁} = J_{F₂}·J_{F₁}. The minimal continuous refinement for a chain is computed from the product. A refinement needed at stage j lifts to the input space by pulling back through the Jacobians.
- **Discrete parts compound:** the number of fiber components of a composite is at most the product of the stage counts. Composition therefore concentrates cost in the discrete residue.
- **For linear chains** the discrete part is zero, and composition is exact.

## Part III. Online refinement under an unknown question stream (closure paging)

**The problem.** The system keeps a subspace F with dim F ≤ m (its abstraction). Question t needs a subspace R_t, computed by Theorem 4. The question is free if R_t ⊆ F. Otherwise the system must acquire directions, at a cost of one per dimension, and may drop others.

This differs from matroid caching, where the cache must be an independent set and there are no free hits inside its span. Here every request in the span of the cache is free.

### Theorem 6

1. **Lower bound.** Every deterministic online algorithm has competitive ratio at least m. Take m + 1 independent vectors. Any rank-m flat contains at most m of them, so the problem contains paging with m + 1 pages and cache size m.
2. **Upper bound.** The phase-span algorithm has online cost ≤ m·(OPT + 1).
   - **The algorithm.** A phase is a maximal run of requests whose span has rank ≤ m. Within a phase, keep F equal to the span of the phase's requests so far. When a request would push that span above rank m, start a new phase with F = span(R_t).
   - **Online cost.** Within a phase, total acquisition is at most m, because the rank of the span is at most m.
   - **OPT's cost.** Consider each window from the second request of a phase to the first request of the next. OPT's flat at the start of the window contains the phase's first request. Avoiding any cost in the window would need the whole phase plus the next request, which spans rank m + 1, inside one rank-m flat. So OPT pays at least 1 per window.

**Exact checks over GF(2)⁵ (P2).** The offline optimum was computed by dynamic programming over all subspaces of dimension at most m (32, 187 and 342 of them for m = 1, 2, 3).
- The bound held in 120 of 120 random instances, for phase-span and for basis-LRU.
- The lower-bound construction reached ratios of 1.000, 1.935 and 2.727 for m = 1, 2, 3.
- Mean acquisition cost:

| m | OPT | Phase-span | Basis-LRU | Coordinate-LRU |
|---|---|---|---|---|
| 2 | 15.9 | 27.3 | 23.9 | 41.0 |
| 3 | 12.1 | 27.6 | 22.4 | 35.4 |

Coordinate-LRU ignores linear structure and must fetch each request's whole support.

**Failure.** Basis-LRU beat the phase-span algorithm on average. I have no proof that basis-LRU is m-competitive. The randomized ratio (at least H_m, by the paging reduction) is open.

**Separation from coordinate caching.** If every question needs one generic direction in Rⁿ, closure paging acquires 1 dimension per new direction. Coordinate caching must acquire n coordinates. That is a factor-n gap in fetched distinctions against any method that does not use the linear closure.
