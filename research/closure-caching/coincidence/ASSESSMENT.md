# What the CAI research program can defend (25 December 2026)

Purpose: the strongest defensible contribution across the program, stated plainly. This rests on the notes in this
folder (CONSOLIDATION, INVARIANT, PRIVATE_ACQUISITION, OPERATIONAL, RANDOMIZED, FOUNDATIONS, CERTIFICATES and the
earlier closure-caching notes) and on the program's recorded empirical results. Nothing earlier is edited.

## 1. The proposed universal law

**Verdict: it reduces to established mathematics, and its strong form is false.**

Where the CAI premises and the "constrained representation transformation" unification were made precise, each piece
landed in a known field:

| Piece | Where it lands |
|---|---|
| Recovery under compression, retention floors | convex-corner entropy (Csiszár, Körner, Lovász, Marton, Simonyi 1990), Körner's coding theorem, zero-error functional compression (Alon–Orlitsky; Orlitsky–Roche) |
| Confidentiality of protected distinctions | rate-distortion secrecy (Yamamoto; Schieler–Cuff), including their observer dichotomy (with or without disclosure) |
| "Single-query privacy does not compose" | a Shannon-type perfect-secrecy bound |
| Acquisition through queries with a watcher | private computation and additional information (Kushilevitz; Bar-Yehuda, Chor, Kushilevitz, Orlitsky), contextual privacy (Haupt–Hitzig), covert learning (Canetti–Karchmer), parity decision trees |
| Authority-preserving change | bisimulation, refinement, noninterference |
| "Cannot certify itself" | a weak form of Löb's obstacle |
| Nested caches and indirection | pointer chasing; the cell-probe theory of dynamic data structures |

The strong form, "one invariant of the static data explains these phenomena", was refuted twice:
- one instance and one budget have two acquisition frontiers depending only on whether the observer sees the coins
  (PRIVATE_ACQUISITION.md section 5);
- two interfaces on the same static data need different depths (OPERATIONAL.md section 3).

The parity-interface theorem (OPERATIONAL.md section 5) shows the static profile is not even the right invariant
under a fixed interface: there, flats govern the frontier.

Broadening the definitions until they cover all of this would rename existing fields, not add a law. The program
should stop presenting CAI as a unifying principle and present specific theorems.

## 2. What survives, ranked by how defensible it is

**Tier 1. Exact theorems in an established field, self-contained, verified, not found in the literature searched.**

Private acquisition of the circuit tile label under parity queries:
- deterministic frontier (6, 6, 4, 4, 3, 0)/7 at every depth (Theorem A, mine);
- randomized frontier (6, 5, 4, 3, 2, 0)/7 (lower bound, Theorem B, mine; constructions: k = 4 mine, k = 1 and 3
  ChatGPT's; all verified exactly by independent code);
- the strict deterministic-versus-randomized separation at k = 1, 3, 4;
- the family formula 1 - (k+1)/(N-1) for circuits of N = 2^d points (construction ChatGPT's; lower bound proved;
  checked at d = 4 on samples up to k = 12);
- Theorem G: cross-block parity acquisition gives nothing beyond block-separable protocols, and the optimum
  concentrates privacy (for the observer holding the other blocks);
- the coin-reuse penalty (2/7 to 10/21).

This is one coherent short paper: "Private acquisition through parity queries: exact leakage frontiers and the value
of hidden randomness". Its significance is modest, a precise worked case in private computation, and it should be
framed that way.

**Tier 2. Correct and checkable, narrower or partly classical.**
- The storage side:
  - the sharp inequality F_G <= 7 + 7R (ChatGPT's proof, audited);
  - the finite-block frontier 3/4 - h/4;
  - the exact operational frontier (25, 22, 18, 12, 0)/28 under parity acquisition, against the static
    (21, 14, 7, 0)/28, with the criterion "no gap iff static optima are flats".
- The non-reducibility certificate: two cospectral Cayley graphs on Z/24 with the same ω, α and ϑ but exactly
  different confusion capacities (ChatGPT's exact certificate, verified).
- The prior-aware characterization, valid for the disclosure observer and false for the marginal one.

These could be a second section of the same paper or a separate note.

**Tier 3. Combinatorics and computation without a foundational claim.**
- The closure-caching results (capacity–cost coincidence, R = F, the rectangle identities), with the retractions and
  rediscoveries already recorded.
- The nested Schubert-cell game: certified bounds in the 512-state cell; the 1,024-state cell is still open; no
  original direct-sum theorem.

FOUNDATIONS.md's verdict stands: R = F could be a self-contained combinatorics paper, and the nearest foundational
question is adaptivity under indirection in dynamic data structures, which the program has not yet attacked.

**Tier 4. Empirical CAI claims.** On real models the program has a clean negative: 292 real answers across four model
tiers with no constraint violations under prompt-level and persona-level pressure. The shared-capacity damage mechanism
appeared only in networks built to have it. The hidden-variable result still lacks a matched label-noise control. None
of this supports the founding thesis yet. The most useful asset is methodological: the blind discovery and causal
probing pipeline, and the incremental-validity analysis.

**Engineering.** Contradish's authority tooling stands on its own as a product. Its research rationale should cite
bisimulation, noninterference and the secrecy literature rather than CAI.

## 3. What would make a genuinely new contribution

Questions that are open, precise and would be new if answered:
1. The least hidden randomness that attains the randomized frontier (open beyond the families computed:
   log2 6, at most 2.422 and log2 3 bits at k = 1, 3, 4).
2. Cross-block acquisition for the marginal observer, where cross-block schemes may help (the storage analogue does).
3. Frontiers under other interfaces (coordinate queries, subspace membership). The last one is the natural bridge to
   the nested game and to Ko–Weinstein layered adaptivity.
4. The 1,024-state nested cell.

Before any priority claim: an expert check in private computation and covert learning, since both have precedents for
the architecture (public then private queries against an eavesdropper).
