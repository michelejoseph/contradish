# Targets: open problems where a new representation could give a provable gain

Status: research note, public. Written 2026-12-27. No experiments, no API spend, no mechanism proposed.

## Purpose

The census (`census/CENSUS.md`) closed the question it was built for. It also left a narrower descriptive gap: no system in its frame reports the full accounting needed to show that one discovered principle lowers the cost of the next. This note does not try to close that gap with another census or another universal mechanism. It asks a concrete question instead. Where is there an unresolved mathematical or computational problem for which

1. the strongest existing result is precisely stated;
2. the known route to progress is a change of representation (a new encoding, family, symmetry or decomposition) rather than more search in the same space;
3. any improvement is a finite object or a certificate that anyone can check independently, with no trust in the method that found it?

A result on such a problem would be an actual discovery, judged by the problem and not by an account of how discovery works.

## How the ranking works

Each candidate is scored 1 (low) to 3 (high) on four criteria. The scores are my judgment from the sources cited, not a computed quantity, and a reader with other priorities should reweight them.

- **Importance:** how much the field would care about one step of improvement.
- **Tractability:** whether a representation change is a demonstrated, live route, and how far the next step is.
- **Prior art:** 3 = little recent activity, 1 = several groups and AI systems improved it in 2025–2026. Crowding lowers the chance that a step is new by the time it is checked.
- **Verification:** 3 = a finite object checked in seconds, or a proof-assistant certificate; 1 = needs trusting a large unreplicated computation.

Every bound below was checked against a 2025–2026 source on 2026-12-27. Several moved during 2026, so they are stated with dates.

## Ranked targets

| Rank | Problem | Best result now | Imp. | Tract. | Prior art | Verif. |
|---|---|---|---|---|---|---|
| 1 | Hadamard matrices at the smallest open orders (2396 = 4·599, then 2572, 2876, …) | Every order divisible by 4 below 2000 is now known; 95 orders up to 10,000 are open | 2 | 3 | 2 | 3 |
| 2 | Shannon capacity of C7 (and other odd cycles) | 3.25883262 ≤ Θ(C7) ≤ ϑ(C7) ≈ 3.31767 | 3 | 2 | 1 | 3 |
| 3 | Optimal sorting networks: size of 13 channels, depth of 18 | 43 ≤ s(13) ≤ 45; d(18) ∈ {10, 11} | 2 | 2 | 3 | 3 |
| 4 | Cap set constant beyond the admissible-set ceiling | lower 2.2203 (2025); upper 2.756 | 3 | 1 | 1 | 3 |
| 5 | Rank of 3×3 matrix multiplication in characteristic 0 | 19 ≤ R ≤ 23 over ℂ; over 𝔽2 it is exactly 23 (Oct 2026) | 3 | 1 | 1 | 3 |
| 6 | Costas arrays of order 32 and 33 | existence unknown; complete counts to order 29 | 2 | 1 | 3 | 3 |
| 7 | Kissing number, dimension 11 and nearby | 604 ≤ K(11) ≤ 868 (2026) | 2 | 2 | 1 | 3 |
| 8 | Diagonal Ramsey R(5,5) | 43 ≤ R(5,5) ≤ 46 | 3 | 1 | 2 | 3 (lower) / 1 (upper) |

### 1. Hadamard matrices at the smallest open orders

**Status.** In August 2026 Alpöge, Voinov and Reynolds-Haertle announced matrices for the twelve orders below 2000 that were still open, including 668. An independent analysis checked them, found every one to be a Goethals–Seidel array over an abelian group, and listed 95 orders up to 10,000 that remain open; the smallest is 2396 = 4·599 ([Recent progress in the construction of Hadamard matrices, arXiv 2026](https://doi.org/10.48550/arXiv.2610.27175)). How the announced matrices were found was not described.

**Why representation is the lever.** The latest wave came from one array family over abelian groups. The open orders are exactly those that the known families (Paley, Williamson-type, Goethals–Seidel, propus and their products) have not reached so far. A different ambient structure, such as non-abelian difference families, other array plug-ins or new block decompositions, is a change of the search space, not of the search effort.

**Verification.** H Hᵀ = nI, checked in milliseconds for n ≈ 2400. Nothing about the method needs to be trusted.

**Risk.** The orders below 2000 may have been the easy remainder of the known families, so 2396 could need a genuinely new idea. That is the point of choosing it.

### 2. Shannon capacity of C7

**Status.** The lower bound moved four times in 2026, all through new product and recursive constructions: from 367^{1/5} > 3.2578 ([Polak and Schrijver 2019](https://doi.org/10.1016/j.ipl.2018.11.006) (not read in full)) to 3.25802 ([Itty et al., arXiv 2026](https://doi.org/10.48550/arXiv.2607.21517) (not read in full)), then through Gao's recursion and Buys, Polak and Zuiddam's multi-gadget recursion, to 3.25883262 from heterogeneous refinements in the 500th strong power ([Strengthening recursive constructions, arXiv 2026](https://doi.org/10.48550/arXiv.2608.30273)). The upper bound is still Lovász's ϑ ≈ 3.31767. Lean-checked lower bounds exist ([Lean-verified lower bounds, arXiv 2026](https://doi.org/10.48550/arXiv.2607.29681) (not read in full)).

**Why representation is the lever.** Each 2026 step changed the representation of the code (circular-graph embedding, product trees, gadgets, heterogeneous codebooks), not the search budget. The latest paper itself names open representation questions: joint optimisation of combining rules and terminal codes, and a two-sided version of its refinement theorem.

**Verification.** An independent set, or a recursive certificate checked in Lean.

**Risk.** Heavy crowding and very small steps (fifth decimal place). The prize step would be a new upper-bound method below ϑ, which no current representation suggests.

### 3. Optimal sorting networks

**Status.** Size is optimal up to 12 channels; for 13 the gap is 43 to 45 comparators. Depth is optimal up to 17 channels (10 layers); for 18 it is 10 or 11 ([Ehlers and Müller 2015](https://doi.org/10.48550/arXiv.1501.06946) (not read in full); size optimality to 12 is Isabelle-checked, [Harder 2020](https://doi.org/10.48550/arXiv.2012.04400) (not read in full)). A depth-13 network for 28 channels appeared in late 2025 using reflection symmetry and prefix extension ([Wang 2025](https://doi.org/10.48550/arXiv.2511.04107) (not read in full)).

**Why representation is the lever.** Lower bounds come from SAT search over prefixes up to symmetry. Progress has always come from a better encoding (two-layer prefixes, output-set subsumption, symmetric networks), so a new invariant or quotient of the prefix space is exactly a representation change.

**Verification.** An upper bound is a network checked on all 2ⁿ Boolean inputs. A lower bound needs a proof certificate (DRAT/LRAT) or a proof-assistant check, as for n ≤ 12.

**Risk.** Medium importance; a lower-bound result needs a very large certified search.

### 4. Cap set constant

**Status.** Lower bound 2.218 ([Tyrrell 2023](https://doi.org/10.48550/arXiv.2209.10045) (not read in full)), 2.2202 by FunSearch, and 2.2203 by X-evolve ([arXiv 2025](https://doi.org/10.48550/arXiv.2508.07932) (not read in full)). All three use Edel's admissible-set construction. Tyrrell shows a ceiling to that construction even if every admissible set existed, and some admissible sets provably do not exist ([Pebody 2024](https://doi.org/10.48550/arXiv.2403.00478) (not read in full)).

**Why representation is the lever.** Further gains within admissible sets are capped, so a real step needs a construction outside that representation, the "twisted product" that the journal's editorial introduction asks for.

**Verification.** A finite cap set in some 𝔽₃ⁿ plus the product lemma.

**Risk.** Crowded with AI search systems, and the useful step is a new construction, not more search.

### 5. Rank of 3×3 matrix multiplication in characteristic 0

**Status.** Over 𝔽₂ the rank was proved to be exactly 23 in October 2026, with Lean 4 certificates ([Tomar, arXiv 2026](https://doi.org/10.48550/arXiv.2610.11823) (not read in full)), after automated lower bounds earlier in the year ([Wang 2026](https://doi.org/10.48550/arXiv.2603.07280) (not read in full)). Over ℂ the best lower bound is still Bläser's 19 (2003).

**Why representation is the lever.** The 𝔽₂ proof works by enumerating restriction classes under symmetry, a finite-field representation that does not transfer to ℂ. A characteristic-0 lower bound above 19 would need a new invariant (flattenings, Koszul-type maps) that sees rank and not just border rank.

**Verification.** A proof-assistant certificate.

**Risk.** Very hard; decades of work on lower bounds in characteristic 0.

### 6. Costas arrays of order 32 and 33

**Status.** No Costas array of order 32 or 33 is known; complete enumeration reaches order 29 ([Prediction of parallel speed-ups, arXiv 2012](https://doi.org/10.48550/arXiv.1212.4287) (not read in full); the 2026 note by Dumitru and Budala projects about 8 single-GPU years for order 30).

**Why representation is the lever.** Every known Costas array at large order comes from the Welch and Lempel–Golomb algebraic families and their variants, and orders 32 and 33 fall outside them. A new algebraic family would settle them; exhaustive search at order 32 is out of reach.

**Verification.** Distinct displacement vectors, checked instantly.

**Risk.** Arrays of these orders may not exist, and non-existence would need an infeasible search.

### 7. Kissing numbers

**Status.** K(11) went from 592 to 593 (AlphaEvolve, 2025) and then to 604 on the EinsteinArena agent platform ([Bianchi et al., arXiv 2026](https://doi.org/10.48550/arXiv.2606.10402) (not read in full)); the upper bound is 868. Other dimensions moved in 2025–2026 too ([PackingStar, arXiv 2025](https://doi.org/10.48550/arXiv.2511.13391) (not read in full)).

**Ranked low** because several AI systems are already searching this space, and each step is a single configuration, not a new principle.

### 8. Diagonal Ramsey R(5,5)

**Status.** 43 ≤ R(5,5) ≤ 46 ([Exoo 1989](https://doi.org/10.1002/jgt.3190130113) (not read in full); [Angeltveit and McKay 2024](https://doi.org/10.48550/arXiv.2409.15709) (not read in full)); small Ramsey numbers are being formalised in Lean ([arXiv 2026](https://doi.org/10.48550/arXiv.2612.04412) (not read in full)).

**Ranked last** because the community believes R(5,5) = 43, so a lower-bound improvement probably does not exist, and the upper side needs a huge certified computation.

## What this changes for the next step

The two strongest targets differ in kind. Hadamard order 2396 is a single, binary, instantly checkable question where the most recent wave used one family. The Shannon capacity of C7 has a demonstrated representational ladder and Lean checking, but it is crowded and moves by tiny amounts. Neither requires a new theory of discovery. Either one, if attempted, should be preregistered with the target, the representation tried, the compute budget and a kill criterion, and a result should go out as the object plus an independent checker before any claim about how it was found.

Nothing here has been attempted. No mechanism is proposed, and these are not universal claims.

## Not assessed

I did not check current status for the chromatic number of the plane, the union-closed sets constant, Turán's (3,4) hypergraph density, the Moore graph of degree 57 or the matrix multiplication exponent ω. They are left off the ranking rather than scored from memory.

## Coverage

Bounds come from searches and paper pages read on 2026-12-27, mostly abstracts and fetch-tool accounts of the full text; papers not read in full are marked. All DOIs resolve. Preprints from the last few weeks may be missing.
