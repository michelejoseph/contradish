# Can abstraction and independently exercisable revision be one primitive? (working note, 2026-12-24; published openly 2026-12-26)

This work is offline, uses numpy only, and made no model calls or paid calls.
- Code: `prim_experiments.py`.
- Proofs: `PROOFS.md`.
- Tables: `results/`.

## Verdict

**I did not find a primitive comparable to attention.** The full specification is impossible as stated. The exact boundary is known theory:

1. **Information (Theorem 1).** Supporting refinement for unforeseen questions without keeping the record requires refiners who already hold side information. The state then needs about H(X | side information) bits, and the optimal state is a bin index (Slepian–Wolf, Wyner–Ziv). A coarse quantization is not optimal there. With no side information and no custodian, it means keeping the record.
2. **Computation (Theorem 2).** For general discrete learned abstractions, deciding whether an unforeseen question can be answered at all is coNP-complete.
3. **Authority (Theorem 3).** Authority cannot be a function of the data. It can only be a separate input carried alongside. "Unifying" it with inference is a product, not a fusion.
4. **Verification.** Verifying a refinement without a custodian is a commitment opening. Existing commitments and succinct arguments already cover this, and I found nothing better.

## What survives when one assumption is relaxed

The relaxation is from arbitrary partitions to smooth (in particular linear) abstractions. It exposes a decomposition I have not found stated this way. The individual pieces are classical.

**Every unforeseen question needs two kinds of missing information:**
- **A continuous part, in dimensions.** It is computable exactly from a few gradients of the question, by anyone, without the record and without the compressor's cooperation (Theorems 4 and 5). It gives the exact minimal refinement (verified exact in 300 of 300 random cases) and composes along chains by the chain rule.
- **A discrete part, in bits.** This is which connected component of a fiber the record lies in. It is bounded by log₂ of the number of fiber components: at most log₂(D(2D − 1)^{n−1}) for polynomial maps (Milnor–Thom). It carries all of the hardness of the general case.

So the hard core of "a distinction I eliminated but now need" is the discrete, topological residue, not dimensionality.

**On top of the continuous part, online refinement against an unknown, adversarial question stream** has competitive ratio exactly m, the abstraction budget, for deterministic algorithms (Theorem 6). The upper bound is proved. Exact optimum computations over GF(2)⁵ confirm it in 120 of 120 instances, and a lower-bound instance reaches 2.73 at m = 3.

**Against caching that ignores linear closure,** the saving is a factor of up to n in fetched distinctions. In the GF(2)⁵ runs, mean acquisitions at m = 3 were 22 for basis-LRU against 35 for coordinate caching.

## Against the eight requirements

| Requirement | Status |
|---|---|
| Learns which distinctions can be compressed | Partly: online and competitive (Theorem 6), within linear or smooth abstractions only |
| Independently exercisable refinement | Which distinctions are missing: yes, computable by anyone. Their values: only with side information or a custodian (Theorem 1) |
| Previously unspecified questions | Any differentiable or arithmetic question for the continuous part. The discrete part stays hard |
| Composes across transformations | Exactly for linear chains. Discrete residues compound for nonlinear ones |
| Separates inference from authority | Only as separate inputs (Theorem 3) |
| Independently verifiable guarantees | The sufficiency test is checkable by anyone. Value openings use existing commitments |
| Avoids retaining the record | Only relative to side information or a custodian |
| Beats strong existing methods | Up to a factor of n over coordinate or feature caching. Not shown against learned methods |

## Failures

- **No new mechanism at the level of attention.**
- **Basis-LRU beat my proved algorithm on average,** and I could not prove a bound for it.
- **The randomized competitive ratio is open.**
- **The gradient test is only local and fails in characteristic p.** Counterexamples are in PROOFS.
- **No gain in learning capability was shown.** I did not run a learning experiment, because it would only have restated the theorems' assumptions.

## Closest prior art: rediscovery, not discovery

**Information theory:**
- Slepian–Wolf and Wyner–Ziv coding: compressing for a decoder that holds side information.
- Successive refinement (Equitz and Cover 1991).
- Heegard–Berger: side information that may or may not be present.

**Statistics and dimension reduction:**
- Sufficient statistics.
- Sufficient dimension reduction from gradients (outer product of gradients) and active subspaces. These are statistical and approximate; Theorem 4 is the exact, randomized version.

**Abstract interpretation, verification and programming languages:**
- Complete shells: minimal refinement of an abstraction so it is complete for an operator (Giacobazzi, Ranzato and Scozzari 2000).
- Counterexample-guided abstraction refinement (CEGAR).
- Bidirectional lenses with constant complement (Bancilhon and Spyratos 1981). The complement is exactly the eliminated distinctions.

**Mathematics:**
- The functional-dependence (Jacobian rank) theorem.
- The Milnor–Thom bound on the number of connected components.
- Schwartz–Zippel polynomial identity testing.

**Machine learning:**
- Lie-derivative symmetry discovery.

**Caching:**
- Matroid caching (cache contents must be an independent set; no free hits in the span).
- Multistage matroid optimization.

I read only search snippets this session. Every item above is cited from memory or from a snippet and is marked not read in full. Whether Theorem 6 (closure paging) and the two-part refinement decomposition are already published is not verified.
