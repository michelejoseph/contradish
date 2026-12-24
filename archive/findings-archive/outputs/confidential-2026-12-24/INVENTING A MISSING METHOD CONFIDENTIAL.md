# Inventing a missing method from its necessary properties: the 12 blocked pairs (CONFIDENTIAL)

Local only, unpushed, no paid calls. 24 December 2026. Code in `mathenv/`: `verify_general.py`, `aniso.py`, `twosided.py`, `twosided_r.py`, `unamb.py`, `pairlaw.py`, `pairlaw2.py`. Results in `mathenv/results/`.

## 0. Summary

| | Result |
|---|---|
| Three second-order proofs | Independently verified for all sizes by a second checker (`verify_general.py`), with controls; also brute force on five larger sizes. The other 10 new proofs and one new composition proof pass the same checker. |
| Blocked pair 8186 = 16190 | **Proved for all rectangles**, by a composition through an intermediate law the earlier search never paired: 8186 ~ 16286 (already proved), then 16286 ~ 16190 (new M0 code, independently verified). |
| All 12 blocked pairs, single-column problem (width 1, every height) | **Proved** by synthesized unambiguous letter-to-letter transducers (the kind Béal–Lombardy–Sakarovitch construct). Exact for every length, by series equality; also checked by brute force. |
| 7 of the 12, two-dimensional | A 2×2-window **correspondence** (a local relation, not a function) found by Z3. It is **exact for all rectangles with height or width ≤ 4** and a bijection on every size tested up to 4×4, 3×5 and 5×3. It is **not proved for all sizes**. |
| 5 of the 12 | Still open in 2D. Every candidate family tried is ruled out exactly (section 3). |

## 1. Béal–Lombardy–Sakarovitch: what it says and what it gives here

Read from the CSR 2006 paper (summary-level reading through a fetch tool; not the full text) and the ICALP 2005 abstract.

- **Statement.** If two regular languages have the same number of words of every length, some letter-to-letter rational function is a bijection between them.
- **Construction.**
  1. Forget the labels of unambiguous automata for the two languages, giving one-letter N-automata.
  2. Both are conjugate to a common third automaton.
  3. Decompose that conjugacy into coverings and co-coverings (Williams-style state splitting).
  4. A diamond lemma gives an automaton covering both.
  5. Label its transitions with letter pairs.

  The result is a transducer whose two projections are unambiguous. The summary does not say it is sequential, and gives no bound on states or complexity.
- **Fit with these problems.**
  - For a fixed height m, the m×n arrays of a law are the words of a regular language over the alphabet of valid columns (deterministic automaton: last column). Equal counts for all widths means equal generating functions. So the hypotheses hold **height by height**, and the theorem gives, for each m separately, a column-to-column letter-to-letter bijection.
  - It gives nothing uniform in m, so by itself it is not a proof for all sizes: heights ≤ 4 were already proved by Cayley–Hamilton.
  - Its exact case is m = 1 (single columns). That is where it was used (section 4).
- **What it contributes.** The architecture: "unambiguous, guess-and-verify, not sequential in either direction". The derived constraints in section 2 independently pointed to the same architecture.

## 2. Necessary properties derived from failures

Each property is either a theorem about every bijection of a stated kind, or an exhaustive search proof. Each one rules out a family and says what the replacement must do.

| # | Property (method family it rules out) | 12 blocked pairs | What the replacement must have |
|---|---|---|---|
| P1 | Corner letter at top-left/bottom-right is mapped by a fixed relabelling (any raster code, any context) | fails for all 12 | must not fix the corner |
| P1′ | Same at all four corners, the two never tried included | fails for 10; agrees at an unused corner for 2 (4095/16191, 16175/16302) | for the 2: try codes read from that corner (below) |
| P2 | Torus counts (m ≤ 3, n ≤ 5) | differ for 7, **agree for 5** | for the 7: must depend on the boundary |
| P3 | Rows mapped independently by any bijection whatsoever (needs isomorphic row-compatibility graphs) | non-isomorphic at widths 1–4 for all 12 | must couple neighbouring rows (and columns) |
| P4 | Any deterministic row-by-row sweep, in either direction, with whole rows as letters (needs matching boundary-row statistics) | fails at width 1 or 2 for all 12 | cannot be a deterministic sweep. At width 1 this is a single column: **no sequential code from either end exists** |
| P5 | Two-sided window codes y_i = g(x_{i−r..i+r}) on single columns, r ≤ 4 (into + derived first/last-letter counts, Z3 unsat) | ruled out for all 12, for every r ≤ 4 | must move information an unbounded distance, i.e. guess at one end and verify at the other |
| P6 | Unambiguous transducer with no guess register (M = 1), single columns | ruled out for 5 (2303/7130, 4095/16191, 7417/15793, 7933/16190, 16175/16302) | for those 5: at least a two-valued guess register |
| P7 | 2D local correspondence over pair letters with pairwise rules only | unsat for all 12, including 8186/16190 which is provable | must see at least 2×2 windows (pairwise rules cannot even express an M0 code) |
| P8 | 2D 2×2-window correspondence (Z3 on all arrays up to 4×2, 2×4, 3×3) | unsat for **exactly the 5 pairs of P6**; sat for the other 7 | for the 5: a hidden layer, the 2D analogue of the guess register |

**Candidate from P1′, negative (kept).** Raster codes into the vertically or horizontally flipped target, from the matching corners, with five context sets, for the two pairs whose unused corners agree: all 30 searches unsat (Z3). Agreement at a corner is necessary, not sufficient.

**Failure carried an architectural constraint across dimensions.** P6 (1D: these 5 need a guess register) predicted P8 (2D: exactly these 5 have no 2×2-window correspondence without a hidden layer). The prediction came from the 1D failure, before the 2D search.

## 3. Constructed methods that do not fix the corner letter

1. **Composition through an intermediate law** (variable route). The 1D experiment showed it first: 108 of the 342 invariant-blocked word pairs are proved by two sequential codes from opposite ends through a third law in the same class. A code anchored at one end preserves that end's statistic, and the composite preserves neither.

   In 2D I tried every member pair across components of the open classes, 105 pairs, of which 34 were pruned by the corner invariant before any search (2,241 attempts, 532 s). This found 16286 ~ 16190, which closes **8186 = 16190 for all rectangles**. The earlier search had paired only component representatives.
2. **Unambiguous letter-to-letter transducers** (stateful, guess-and-verify) for the single-column problems. States are (guess m, last input letter, last output letter); Z3 enforces exactly one run on every word up to length 5–6, and an exact check decides it for all lengths: run-count series minus characteristic series is zero, by Schützenberger reduction in exact rationals.
   - **All 12 solved**: M = 1 for 7, M = 2 for 5.
   - Brute force agreed on lengths ≤ 7.
   - Positive control (identity) passed.
3. **2D window correspondences** (a global matching built from local tiles). These are not functions computed cell by cell. Information travels across the whole array: no window of radius ≤ 3 determines an output cell on 3×5 or 5×3. That is the 2D form of P5.
   - **7 found** (2559/7611, 4095/16287, 5886/6125, 8186/16190, 16190/34303, 8184/16174, 15866/16238).
   - Each is exact for every width at heights 1–4 and every height at widths 1–4: verified by series equality, with a negative control: dropping any one allowed window is rejected, 7 of 7.
   - Each is a bijection on all tested sizes up to 4×4, 3×5, 5×3, 2×6.
   - Positive control 6057/6058 found (118 s).
   - **Not an all-size proof.** Unambiguity of a 2D local correspondence for every size is a tiling-type question with no general decision procedure. I have no all-size argument for these seven.

## 4. Comparison of synthesis methods (all costs charged, seconds on this machine)

| Task | Constraint-guided | CEGIS (Z3 + counterexamples) | Bounded Z3 synthesis | Unrestricted random programs | Unstructured transducer synthesis |
|---|---|---|---|---|---|
| Rule out radius-1 and radius-2 two-sided codes, 12 single-column problems | 12 + 12 proofs of impossibility, **1 iteration each**, 0.03–0.23 s (derivation 0.01–0.03 s) | same verdicts, 1–168 iterations, 0.03–20.9 s | same verdicts, 0.02–0.1 s | no answer in 20 s (0–34 of ~1–2M random tables were even into-valid) | — |
| Find codes where they exist (6 positive controls) | 1–59 iterations, 0.05–0.57 s | 30–336 iterations, 0.08–2.05 s | — | — | — |
| Unambiguous transducers, 12 problems | structured by P4–P6: **12 / 12 proved**, 0.05–60.8 s each (total ≈ 102 s) | (the structured run is a CEGIS loop over the bound) | — | — | 8 anonymous states, same exactly-one constraints plus zero runs outside the languages: **0 found**. Gave up on 4095/16287 after 189 s (the structured method took 0.05 s) and on 16190/34303 after 986 s (0.13 s); stopped after these two |
| 2D blocked pairs | P-chain plus window correspondences: 7 candidates exact up to min-size 4; composition: 1 all-size proof | — | Z3 on M0 and its extensions (earlier): 0 | — | — |

Derivation costs are small (invariants 0.01–0.1 s each; row-graph and boundary-row tests 0.1–0.5 s for all 12). Verification costs are 0.03–0.6 s per transducer, and 0.4–7 s per 2D correspondence for heights ≤ 3. Inheritance cost: the 1D lessons reused in 2D cost nothing extra to apply. Not charged: my own time designing the families.

## 5. Provenance

**The system did:**
- derived P1–P8, mostly as exhaustive impossibility proofs;
- ordered the escalation by them;
- synthesized and exactly verified the 12 transducers and the 7 correspondences;
- found the composition proof;
- predicted P8 from P6.

**I supplied:**
- the menu of families the system escalated through (your list: nonlocal, variable-length, stateful, block, algebraic, matching);
- the encodings;
- the exact verification method;
- the choice to read BLS.

The system did not invent the idea of a guess register. It derived that the replacement needed unbounded transport (P5), and then that a register is necessary where one is needed (P6, P8). Those are constraints on an architecture that I then wrote down.

## 6. Answer to the central question, as far as this goes

Yes, in a limited and measurable sense. Each failure produced a theorem of the form "every method of kind X fails here", and each theorem narrowed the replacement's architecture (P1–P8). The narrowed architecture was then constructed and verified: exactly for single columns, and partly in 2D. Without that structure, the unstructured baselines found nothing within the same limits.

What did not happen: the system did not generate the architecture's *form* itself. Every family came from a list I wrote. The missing step is still a generator that turns a derived constraint ("unbounded transport needed") into a new representation ("a guess register verified at the far end") without being handed the list.

## 7. Open

- An all-size certificate for the seven 2D correspondences.
- A hidden-layer correspondence for 2303/7130, 4095/16191, 7417/15793, 7933/16190 and 16175/16302.
- Whether the five torus-equal blocked pairs are conjugate. That would explain why corner methods fail while tori agree.
