# Historical precedents added after the census (discussion only)

Added 2026-12-27. **The census is unchanged.** These five works were not in the frozen sampling frame (`PROTOCOL.md`, `PROTOCOL_ADDENDUM_1.md`). They are not coded, they enter no decision rule, and Q1, Q2 and Q3 stand exactly as reported in `CENSUS.md`. They are discussed here because they bear on how its findings should be read.

## Four kinds of benefit, kept apart

The census treats "a representation that reduces cost" as one thing. The precedents show that it is at least four, and that a system can deliver one without the others:

- **Shorter descriptions (D):** programs or theories get shorter under the new representation (compression, MDL).
- **Faster synthesis (S):** search for new solutions takes fewer steps, samples or seconds.
- **Faster execution (E):** the programs produced run faster.
- **Cheaper further discovery (R):** finding the *next* principle or representation becomes cheaper because of the earlier one. This is the recursive claim the census asked about.

Evidence for each is marked **measured**, **claimed** or **absent**, as in the census reuse codes.

## The five precedents

| Work | What it changes | D | S | E | R |
|---|---|---|---|---|---|
| EURISKO (Lenat 1983) | heuristics, including heuristics about heuristics, and new slot types | absent | claimed | absent | claimed |
| Toward a model of representation changes (Korf 1980) | problem representations, by isomorphisms and homomorphisms | absent | claimed | absent | absent |
| Automated design of specialized representations (Van Baalen 1992) | a representation designed per problem, then compiled to a program | absent | absent | claimed | absent |
| Stitch (Bowers et al. 2023) | a library of abstractions for a DSL | measured | absent | absent | measured, for the library learner only |
| Dream decompiling (Palmarini et al. 2024) | which library candidates to adopt, guided by a neural policy | absent | measured | absent | absent |

**EURISKO.** [Lenat 1983](https://doi.org/10.1016/s0004-3702(83)80005-8) (not read in full) describes a program applied to eight domains, one of which was the discovery of heuristics that help it discover heuristics. That makes it the earliest precedent in this line for an explicit R claim. The evidence is narrative: no costs are reported, and the program's operator removed and added heuristics between runs, so the attribution of its results is mixed. Under the census rubric it would most likely be L4 with joint (J) provenance and reuse "claimed". It would not change Q2, which requires measured reuse.

**Korf 1980.** [Korf 1980](https://doi.org/10.1016/0004-3702(80)90033-8) (not read in full) treats finding a representation that yields an efficient solution strategy as heuristic search in a space of representations. Changes of representation are classified as isomorphisms (information structure) and homomorphisms (information quantity), and the paper gives a language in which transformations can be inverted and composed. That is a method for generating representations, so the closest rubric level is L4. The benefit claimed is faster problem solving on worked examples (Tower of Hanoi, mutilated checkerboard). Later work on when a change of representation helps or hurts (Holte and colleagues) shows that an abstraction can also slow search, so S can be negative.

**Van Baalen 1992.** [Van Baalen 1992](https://doi.org/10.1016/0004-3702(92)90089-g) (not read in full; described from the abstract of his 1989 MIT thesis) builds a representation specialised to each analytical-reasoning problem and generates an efficient LISP program from it. The benefit is execution speed against general theorem provers (E). It is per problem, so no reuse across problems is claimed: in census terms an L3 representation produced by an L4 procedure written by people.

**Stitch.** [Bowers et al. 2023](https://doi.org/10.1145/3571234) (not read in full; read as an abstract and a summary) learns abstractions top-down with branch-and-bound pruning. It reports compression comparable to or better than DreamCoder's deductive library learner (D, measured), and runs 3 to 4 orders of magnitude faster with 2 orders of magnitude less memory. That speed-up is of the *library learner*, not of downstream synthesis, and it comes from a better algorithm written by people, not from libraries the system discovered earlier. So it is a measured reduction in the cost of discovering abstractions, but not a recursive one. This is the distinction Q3 needs: a cheaper discoverer is not evidence that discovered principles make discovery cheaper.

**Dream decompiling.** [Palmarini, Lucas and Siddharth 2024](https://doi.org/10.48550/arXiv.2306.07856) (not read in full; read as a summary) uses DreamCoder's neural recognition model to choose which candidates enter the library. It reports faster learning across wake–sleep cycles and better held-out generalisation than DreamCoder on six domains (S, measured as accuracy per cycle). The candidates still come from an existing generator, and costs of the extra step are not reported in what I read. It is the nearest of the five to a loop in which knowledge already learned guides the next abstraction, but the gain is reported as accuracy, not as total discovery cost.

## What this does to the reading of the census

1. **The R claim is old.** EURISKO claimed in 1983 that discovered heuristics make further discovery cheaper. The census's Q3 gap (no unit reports the full cost accounting) is a gap of forty years, not a new one.
2. **Measured reductions so far are D or S, or speed-ups of the discoverer itself.** None of the five measures R with discovery, verification, storage and execution costs counted, which matches Q3's indeterminate verdict.
3. **"Representation" must name its benefit.** A claim that a system "discovers representations" should say which of D, S, E or R it delivers and how it was measured. Stitch shows D with no S claim; Van Baalen shows E with no D claim.
4. **Nothing here licenses a mechanism.** The gap that remains is descriptive and narrow. Following the user's instruction, the next step is a concrete problem (see `../TARGETS.md`), not another census or a universal mechanism.

## Coverage

None of the five was read in full; each is marked at its citation. The EURISKO, Korf and Van Baalen descriptions rest on abstracts, the AIJ record and secondary sources; the Stitch and Dream decompiling descriptions rest on abstracts and full-text summaries. The rubric levels suggested above are illustrative and were not coded under the frozen protocol.
