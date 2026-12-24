# Can architectural requirements be derived and composed automatically? (CONFIDENTIAL)

Local only, unpushed, no paid calls. 24 December 2026. Code in `mathenv/`: `compose.py` (compositional synthesizer), `transfer.py`, `partitions.py`, plus the earlier modules. Results in `mathenv/results/`.

## 1. Literature, and what is new

**Béal–Lombardy–Sakarovitch (CSR 2006).** I read the whole paper. The CSR paper is itself an extended abstract, and I read it through a fetch tool's detailed account of the text, not the PDF directly.

*What is in it:*
- **Theorems 1–2:** two K-automata (K = B, N, Z or a field) are equivalent iff a third is conjugate to both; the same holds for functional transducers.
- **Theorem 4:** for N or B, trim automata are equivalent iff one automaton is a co-covering of one and a covering of the other.
- **Theorem 6:** equal generating functions give a letter-to-letter rational bijection.
- **N-joint reduction** terminates, but its result is not canonical.
- **Theorem 6's construction:** forget labels → common conjugate → coverings → diamond lemma, cited from the ICALP 2005 paper → transitions labelled with letter pairs.

*Not in it:* any bound on the transducer's size, any discussion of sequentiality or bimachines, or anything on dimension two. Trimness is needed through Theorem 4 but is not stated in the application.

**Classical results that cover what I had been building:**
- **Elgot–Mezei (1965):** every rational function is a left-subsequential function composed with a right-subsequential one.
- **Schützenberger's bimachines:** sequential transducers with regular look-ahead from a co-deterministic automaton.
- **Guessing the last symbol by non-determinism** is the textbook reason some rational functions are not sequential.

So the "guess-and-verify transducer", the "unbounded transport" requirement and the [R, L] pipeline found in section 5 are all **known**.

**Two dimensions.**
- Conjugacy and factorization of multidimensional SFTs are hard (Jeandel–Vanier, arXiv 1204.4988).
- For symmetric SFTs, locally admissible cube patterns extend (arXiv 2605.18164). That symmetry is reflection in every direction, which these laws do not have.
- Combinatorics has equinumerous-filling results with intricate bijections (the DMTCS paper on pattern-avoiding binary fillings of grid shapes).

I found no theorem that equal rectangle counts give a local 2D correspondence. Given the hardness results, none is expected.

**What is genuinely new here, stated narrowly:**
- the specific identities;
- the observation that the P6 ⇒ P8 restriction holds as a one-line theorem (section 3);
- the cost measurements.

No mechanism claimed here is new as mathematics. The question is only whether the system rediscovers it from failure.

## 2. Audit of P1–P8

| | Statement | Status |
|---|---|---|
| P1 | No raster code anchored at top-left/bottom-right, any context set, any size | **Unrestricted theorem** (the corner maps by a fixed permutation, so corner-refined counts must agree; a mismatch at one size is a disproof). |
| P1′ | Same at all four corners | Unrestricted for the corner condition. The follow-up (codes into the flipped target) is **bounded**: five context sets. |
| P2 | Torus counts | "Differ" for 7 is a **finite witness, unrestricted**. "Agree" for 5 is **bounded** (m ≤ 3, n ≤ 5) and not a conjugacy proof. |
| P3 | "No bijection mapping rows independently" | **Overclaimed earlier.** Non-isomorphic row graphs exclude only maps that apply **the same** row bijection to every row. Different bijections per row index need only P·M_F·Q = M_G with two permutations, which graph non-isomorphism does not exclude. Corrected. |
| P4 | No deterministic sweep with whole rows as letters | Unrestricted **for that family** (the first output row depends on the first input row only). At width 1: no left- or right-sequential letter-to-letter code, for any number of states. |
| P5 | Two-sided window codes on single columns | **Bounded, as you said.** Radius ≤ 4 from Z3. Strengthened to radius ≤ 40 by an exact per-radius integer programme on the boundary condition, but only for 9 of 12. For 4095/16287, 5886/6125 and 16175/16302 the boundary condition is satisfiable at every radius from 1 to 10 (the radius-4 refutation came from combining it with the into-constraints). I tried a radius-independent linear criterion: it **does not refute any** of the 12. **So unbounded information transport is not established.** It is plausible for the degenerate laws by direct inspection (for 4095 the information sits in the last letter only), but not proved for the 12 as a class. |
| P6 | No guess-free (M = 1) unambiguous transducer for 5 pairs | Unrestricted **within that family** (Z3 unsat on constraints every member must satisfy). |
| P7 | No pairwise pair-letter correspondence | Unrestricted within the family. |
| P8 | No 2×2-window correspondence for 5 pairs | Unrestricted within the family, and it **follows from P6 by a theorem** (section 3). |

## 3. P6 ⇒ P8 is a theorem; the converse is not

**Theorem.** Let F and G be laws applied identically to horizontal and vertical pairs. If a 2×2-window correspondence on border-padded arrays is a bijection on all F/G arrays of height 1, its restriction to height 1 is an unambiguous letter-to-letter transducer with no guess register:
- **states:** pair letters (last input, last output);
- **transitions:** a pair letter p may follow p′ exactly when both windows (#,#,p′,p) and (p′,p,#,#) are allowed;
- **initial and final sets:** read off the corner windows.

So if no such transducer exists for the single-row problem, which is the single-column problem because the laws are transposition-symmetric, no 2×2-window correspondence exists.

*Proof:* every window that touches a height-1 array is one of those listed.

*Computational corroboration:* each of the 7 found correspondences restricts to a transducer that the exact series check accepts (7/7).

**The converse is not a theorem.** P6 sat ⇒ P8 sat held for all 7 here, but nothing forces it: a 1D solution need not extend to 2D. The prediction in the last note therefore used one valid direction and one empirical coincidence.

## 4. All-size proofs for the seven correspondences

**Not obtained. Negative, kept.**
- Six of the seven pairs are degenerate. Counts are eventually constant (4, 5 or 6) for four pairs, and 2·C(m+n, m) for 2559/7611. 5886/6125 grows exponentially.
- Exact checks hold for every rectangle with height or width ≤ 4.
- No window of radius ≤ 3 determines an output cell, so a local-inverse certificate is impossible. The "pumping" certificate I considered needs lemmas that are themselves 2D statements.
- Given the hardness results above, I expect only per-instance structural proofs, which would be accumulating theorems, not mechanism. I did not pursue them.

## 5. Compositional synthesis without an architecture list

**Elementary operations only:**
- L(S, k): a deterministic left-to-right machine with S states writing letters of a k-letter alphabet;
- R(S, k): the same machine reading right to left;
- composition.

Programs are enumerated by size.

**Necessary properties are computed, not supplied.**
- Each program's dependency signature is computed: which input letters the output at each end can depend on.
- Where that is a bounded window, the exact boundary integer programme for that window is solved, and failing programs are pruned.
- Verification is exact for every length: the program is compiled to an unambiguous transducer by guessing the right-to-left states, then the series are compared.

**Controls:** two pairs with known sequential codes were solved as [L(2)] in 0.4 s and 2.6 s.

**Result on the 12 single-column problems:** **12 of 12 proved, exact for every length.**

| Programs found | Pairs |
|---|---|
| R(2)∘L(2), i.e. R first, then L | 6 |
| R(3)∘L(2) | 2 (2303/7130, 7933/16190) |
| L(2,8)∘R(2), where the L stage writes an 8-letter intermediate alphabet | 1 (7417/15793) |
| L(2)∘R(2) | 2 (8184/16174, 15866/16238) |
| a single R(3) | 1 (5886/6125, whose width-1 bottom statistic matches, so P4 allows it) |

The pruning removed 8 single-direction programs for most pairs, and 3 for 5886/6125.

**What this shows.** Given only L, R, composition and the derived pruning, the synthesizer **found the R-then-L pipeline**: the Elgot–Mezei/bimachine form that BLS-type bijections can be put in. It was not told that this form is needed. Its pruning removed the single-direction programs that P1/P4 rule out, before any search.

It is still rediscovery, of a 1965 theorem. The elementary operations (sequential machines and composition) were my choice, and they make that theorem reachable.

## 6. Comparison, all costs charged

Problem set: the same 12 single-column problems. Cost is wall-clock seconds, summed over derivation, synthesis and verification.

| Method | Architecture supplied? | Proved | Total cost |
|---|---|---|---|
| Compositional, with derived pruning | no (only L, R, composition) | **12 / 12** | **395 s** (derivation 1 s, verification 1.3 s) |
| Compositional, no pruning (plain CEGIS over the same programs) | no | 10 / 12 (2303/7130 and 7933/16190 ran out of a 300 s budget) | 821 s |
| Strong constraint-guided synthesis (the earlier guess-register transducers) | **yes** | 12 / 12 | ≈ 104 s, including the failed M = 1 attempts |
| CEGIS over two-sided windows, radius ≤ 2 | yes (wrong family) | 0 / 12 (impossibility proved for r ≤ 2) | ≈ 30 s |
| Unstructured transducer synthesis, 8 states | no | 0 of the 2 run | 189 s and 986 s |
| Random programs | no | 0 | 20 s per problem, nothing |

**Reading.**
- **Without being given the architecture,** composition of elementary machines reached every target at about **3.8× the cost** of the method that was given it.
- **Derived pruning:**
  - halved the total cost;
  - turned the two budget failures into proofs;
  - cost about 0.1 s per problem;
  - was slightly slower on the easiest pairs (pruning overhead with no benefit).
- **Discovery cost dominates where the answer needs three states:** 189 s and 133 s against 24 s and 61 s for the supplied architecture. The mechanism finds the structure, but it pays for not having it.

## 7. Transfer

1. **Weighted versus length-graded objects.** Compositions of n with parts in P are counted by their sum; binary or ternary words avoiding pairs are counted by length.
   - **Operations:** substitution of words for parts, deleting the last letters, plus the earlier machines.
   - **Derivation:** the signature step solved the length equations exactly. It derived |σ(p)| = p and drop = offset, which are not supplied.
   - **Result:** only **2 problems** exist in the range searched (parts ⊆ {1..4}, up to 6 forbidden pairs, offsets 0–2). Both are Fibonacci identities, both solved by both methods. Derivation cut candidates from 49 to 9 but cost more time (0.3 s against 0.01 s).
   - **Verdict:** too small a test. The step transferred, but nothing is learned about its value.
2. **Integer partitions** (not words).
   - **Operations:** merge k equal parts, split a part divisible by k, apply to a fixed point.
   - **Derived pruning:** programs that preserve the number of parts are ruled out when the two classes' part-count distributions differ.
   - **Result:** it found Glaisher's bijection (split d to a fixed point) for d = 2, 3, 4, verified only up to n = 24. No exact certificate exists in this domain.
   - **Verdict:** trivial, because my operation set contains the answer.

**Genuinely unrelated domains were not tested successfully.** Both transfers are either tiny or contain the answer in the primitives. A real test needs a domain whose elementary operations do not already encode the known bijections, and an exact verifier there. I do not have one.

## 8. Answer

**What can be derived automatically:**
- necessary properties of every member of a program class, from the class's dependency signature;
- an architectural requirement for the replacement (the output at the boundary must depend on unboundedly many input letters), stated as the failure of every bounded-window class at once.

That last derivation is so far exact only up to radius 40, and only for 9 of 12.

**What can be composed automatically:** from left and right sequential machines alone, the bimachine form that the requirement asks for, at a cost charged in section 6.

**What was not shown:**
- that the composition primitives were not themselves the decisive design choice. They were, and they make a known theorem reachable;
- an all-size 2D proof;
- transfer to a genuinely unrelated domain.
