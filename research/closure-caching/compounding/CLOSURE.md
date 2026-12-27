# Closing the compounding and acquisition direction (working note, 2026-12-25; published openly 2026-12-26)

Michele Joseph (contradish research).
- **Preserved:** every earlier note in this folder (`COMPOUNDING.md`, `FRONTIER.md`, `ACQUISITION.md`, `STRUCTURAL.md`, `OBSERVATION.md`) and every protected closure-caching result is unchanged.
- **What this note does:**
  1. it assesses the last hypothesis, certified construction, against existing systems;
  2. it closes the direction, as instructed when no plausible advantage over existing systems can be identified;
  3. it records what the folder established, net of its own errata.
- **No computation was run.**

## 1. The certified-construction hypothesis

**The hypothesis.** An intelligence that acquires mechanisms through certificate-preserving transformations pays less to develop and verify them than one that discovers mechanisms and then verifies them.

**Formalization (items 1 and 3).**
- **Discover then verify.** Each candidate artifact a must be checked against its specification. Under exact black-box verification that costs |D_a|, the size of the artifact's input domain (`OBSERVATION.md` Theorem C). Failed candidates are paid too.
- **Certified construction.** A transformation rule ρ is verified once, at cost |D_ρ| over the domain of its own variables. Applying it then costs only a syntactic check, proportional to the size of the rewrite.
- **The comparison.** Over A artifacts produced with R rules, certified construction wins when

  R·|D_ρ| + Σ(application and extraction) < Σ_a |D_a| + Σ(failed candidates).

- **Where the advantage comes from:** verification locality. Rules mention fewer variables than artifacts, so |D_ρ| ≪ |D_a|, and each rule is reused across many artifacts.
- **The opportunity loss:** artifacts not reachable from the source by the rules within the explored e-graph or derivation budget.

**What composes (item 2).**
- **Composes automatically:** semantic equivalence under sound rewrites (congruence); type and refinement judgments under typed composition; membership in classes closed under the agent's operations (`OBSERVATION.md`, provenance propagation).
- **Needs further proof obligations:**
  - termination and resource bounds, since costs do not compose under rewriting;
  - side conditions of conditional rules;
  - properties of the extraction step (cost optimality is not preserved).
- **Not preserved under composition in general:**
  - optimality, since composing optimal parts gives no optimal whole;
  - probabilistic guarantees, whose error probabilities accumulate;
  - properties of numerical computation outside the verified domain;
  - non-interference without a compositional discipline.

**Prior art covers every part of the hypothesis (item 6).**

| Item | Existing system | What it already does |
|---|---|---|
| Certified transformation instead of verification after the fact | Proof-carrying code ([Necula 1997](https://doi.org/10.1145/263699.263712)); certified compilation, CompCert ([Leroy 2009](https://doi.org/10.1145/1538788.1538814)); synthesis from refinement types, Synquid ([Polikarpova, Kuraj and Solar-Lezama 2016](https://doi.org/10.1145/2908080.2908093)) | Correct by construction, with checking separated from search (all not read in full) |
| Search within the space of certified rewrites | Equality saturation ([Tate et al. 2009](https://doi.org/10.1145/1480881.1480915)); egg ([Willsey et al. 2021](https://doi.org/10.1145/3434304)) (both not read in full) | Every term in the e-graph is equal to the source by construction |
| Discover then verify (the competitor) | Stochastic superoptimization, STOKE ([Schkufza, Sharma and Aiken 2013](https://doi.org/10.1145/2451116.2451150)) (not read in full) | Search over programs, then validation |
| **Discoveries that enlarge the certified repertoire with no outside intervention (item 5)** | Ruler ([Nandi et al. 2021](https://doi.org/10.1145/3485496)); Enumo ([Pal et al. 2023](https://doi.org/10.1145/3622834)) | They enumerate terms, validate candidate rewrite rules, and keep a small set of general rules, which then serve as certified transformations. Ruler reports smaller rule sets, found faster, than a rule-inference tool built on CVC4. Read through abstracts and an arXiv summary; not read in full. |
| Abstraction learning | DreamCoder, Stitch (`COMPOUNDING.md` §6) | Library growth without certificates beyond testing |

**The domain test (items 7 to 9).**
- **The natural domain** is bit-vector expression optimization with exact verification on finite widths: exactly Ruler's evaluation domain.
- **An implementation** would compare three things:
  - enumeration with verification per candidate;
  - equality saturation with a fixed rule set;
  - Ruler-style rule inference, verified once, then saturation.
- **That would reproduce a published comparison.** It would not test any unresolved claim. Its outcome is determined by the verification-locality ratio above and by the reachability of the rule set, both already analysed in that work.
- **Under the standing instruction** against illustrative experiments, it was not built.

**Verdict.** I could not identify a plausible advantage over Ruler and Enumo combined with egg.
- The hypothesis is their founding premise: certified rules, inferred automatically, amortize verification across artifacts.
- The one quantitative condition, verification locality, is the standard rationale of compositional verification.

**The direction is closed.**

## 2. What the compounding folder established, net of its errata

**Results that stand:**

| Result | Where | Status |
|---|---|---|
| Two-sided guessing bounds; Rényi-½ information determines log-speedup up to ± log2(1 + ln M), and this slack is attained in both directions (families F1, F2) | `FRONTIER.md` §1 | Proved and checked. F1 and F2 are new; the bounds are Arikan's. |
| The exact memory ceiling 2^b | `FRONTIER.md` M1 | Prior art (Bracher, Hof and Lapidoth) |
| The cumulative bound 2^{\|A\|+1} against universal search | `FRONTIER.md` E1 | Prior art (Levin); a relative simulation bound only |
| Separation of simulation from reconstruction, and the rent-or-buy decision of what to retain | `ACQUISITION.md` S1 | Proved, in the pairwise-chained world |
| The locality characterization of bounded-cost acquisition, with the √k lower bound for non-local streams | `ACQUISITION.md` C1 to C3, as corrected by `STRUCTURAL.md` §1 | Proved. Unknown locality needs Θ(log t) checkpoints, and bounded storage cannot do it (K1, K2). |
| Proof-complexity dimensions, with the Buss correction | `ACQUISITION.md` §4 | Prior art, arranged |
| Cost-sensitive closure: no rank at finite budgets (minimal generating sets of sizes 5, 6 and 8 in GF(2)^4), exchange for symmetric linear derivations, hardness of membership | `STRUCTURAL.md` §§2 and 3 | Checked; the hardness results are prior art |
| Observation regimes: stabilizer cosets; adaptivity useless for uniform targets and useful for nonuniform ones; the transcript bound | `OBSERVATION.md` §2 | Checked |
| Exact certification needs the whole domain | `OBSERVATION.md` Theorem C | Standard adversary argument |

**Withdrawn or corrected,** with where each correction is recorded:
- "Unbounded compounding iff I_n diverges": `FRONTIER.md` §1.4.
- "A library cannot enlarge the frontier at fixed budget", and the overbroad reading of the escape-route theorem: `ACQUISITION.md` §3.2.
- C1's claim of a bounded overhead under unknown locality, and C2's chained world: `STRUCTURAL.md` §1.3.
- Theorem SL's exponential separation, which was an observation-access artifact, and the supermodularity reading: `OBSERVATION.md` §6.
- Theorem N is withdrawn as a research claim. It is a tautological optimality statement, not an impossibility theorem.

**Negative findings preserved.**
- The folder produced no new computational mechanism.
- Every positive mechanism examined is prior art: OOPS-style reuse with forgetting, query learning, stabilizer chains, linearity testing, equality saturation, rule inference.

## 3. Where effort goes next

Per the instruction, effort returns to closure caching. `../CONTRIBUTIONS.md` consolidates the strongest original mathematics there and orders it for human expert review.
