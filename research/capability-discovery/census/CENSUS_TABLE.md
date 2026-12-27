# Coded census: every unit with its evidence

Generated from `census.json` (23 units, first census) and `census_addendum1.json` (4 units and the Q3 fields, addendum 1). Codes: H human, S system, J joint, U unknown (never inferred as H). Costs: R reported, P partial, - not reported.

| Unit | Level | Obj | Rep | Trans | Gen | Verif | Reuse | Rounds | Disc | Verif cost | Storage | Exec | Net | Read | Novelty |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| HR-1: Number-theory concepts and conjectures (e.g. integer sequences, refactorable numbers) | L1 | H | H | H | U | J | measured | single transfer measured | P | P | - | - | no | full text (fetched account) | mixed: 8 sequences accepted to OEIS, 7 believed new by the authors; refactorable numbers later found defined in 1990, novelty retracted |
| HR-2: Theories formed from the axioms of finite algebras | L1 | H | H | H | S | S | claimed | claimed | P | P | - | - | no | full text (fetched account) | not claimed new; theory quality compared across search methods |
| CYPRESS-1: Synthesized divide-and-conquer algorithms (e.g. mergesort, quicksort) | L2 | H | H | H | J | S | U | U | - | - | - | - | U | abstract and secondary summaries | rediscovery of known sorting algorithms |
| KIDS-1: Algorithms derived from formal specifications (k-queens, scheduling, over fifty problems) | L2 (borderline) | H | J | H | J | S | U | U | P | - | - | R | no | full text (fetched account) | not claimed new; earlier queens derivations cited |
| SI-1: Dynamic-programming programs derived from straightforward recursions | L2 (borderline) | H | J | H | U | U | U | U | - | - | - | R | no | full text (fetched account) | derives known DP algorithms; claims new data representations (linear list for LCS) |
| AUTOGEN-1: Cache-oblivious parallel recursive divide-and-conquer algorithms for DP recurrences | L2 (borderline) | H | H | H | H | H | U | U | P | - | - | R | no | excerpts (truncated full text) and abstract | claimed: first algorithm to discover new nontrivial D&C algorithms; individual algorithms not labelled new in the text read |
| DC-1: Learned libraries of concepts across eight domains | L3 | H | S | H | H | J | measured | multi-round measured | P | - | - | R | no | full text (Lacuna account) | rediscovery within each domain; libraries built from human base primitives |
| DC-2: Rediscovered domain concepts: fold/unfold basis for recursion, vector algebra and physical laws | L3 | H | S | H | H | J | measured | claimed | P | - | - | - | no | full text (Lacuna account) | rediscovery of known concepts (functional programming, Newton's and Coulomb's laws) |
| AT-1: Matrix multiplication tensor decompositions | L2 | H | H | H | H | U | U | U | - | - | - | - | U | excerpts | new: improves on Strassen's two-level algorithm for 4x4 in a finite field |
| AT-2: Hardware-tailored 4x4 block multiplication algorithms | L2 | H | H | H | H | H | U | U | - | - | - | R | no | excerpts | new practical algorithms for V100 and TPU v2 |
| FS-1: Cap sets and admissible sets (cap set capacity bound) | L1 | H | H | H | J | S | U | U | - | - | - | - | U | excerpts | new: larger cap set in dimension 8; capacity lower bound 2.2180 to 2.2184 |
| FS-2: Online bin-packing heuristics | L2 | H | H | H | U | S | U | U | - | - | - | - | U | excerpts | presented as better than established heuristics (not read in detail) |
| AE-1: Matrix multiplication (14 sizes improved, rank 48 for 4x4 complex) | L2 | H | H | H | H | U | U | U | - | - | - | - | U | excerpts | new: rank-48 4x4 over characteristic 0, open for 56 years |
| AE-2: Open mathematical problems (kissing number in 11 dimensions, packings, Heilbronn variants) | L1 | H | U | U | U | U | U | U | - | - | - | - | U | excerpts | new bounds, e.g. kissing number 593 in 11 dimensions |
| AE-3: Data-centre scheduling heuristic for Borg | L2 | H | H | H | H | J | U | U | - | - | - | R | no | excerpts | new deployed heuristic; recovers on average 0.7% of fleet compute |
| AE-4: Gemini kernel tiling heuristic | L2 | H | U | U | U | U | U | U | P | - | - | R | no | excerpts | new deployed heuristic; 23% average kernel speedup |
| AE-5: Hardware circuit design | L2 | U | U | U | U | U | U | U | - | - | - | - | U | section heading only | not read |
| AE-6: Compiler-generated code for FlashAttention | L2 | U | U | U | U | U | U | U | - | - | - | - | U | section introduction only | not read |
| BB-1: Certified accelerations for Busy Beaver holdouts (11 new cryptids in BB(6)) | L2 (borderline) | H | H | H | S | S | U | U | - | - | - | - | U | full text (Lacuna account) | new: 11 previously unanalysed machines; 15 rediscoveries, some with more compressed accelerations |
| GK-1: Upper bound via limiting Krivine schemes (cubic-quintic scheme) | L3 (borderline) | H | U | U | U | J | U | U | - | - | - | - | U | excerpts (CC BY full text) | new: K_G <= pi/(2 log(1+sqrt 2)) - 1e-4 |
| GK-2: Lower bound via the affine coefficient inequality (K_G >= 6 pi / 11) | L1 | J | H | J | J | J | U | U | - | - | - | - | U | excerpts (CC BY full text) | new bound |
| FAR-1: Resolutions of open combinatorics conjectures mined from the literature | L1 | J | H | U | S | J | U | U | P | P | - | - | no | full text (Lacuna account) | new: counterexamples and proofs for published conjectures; one result had been settled months earlier |
| DGM-1: Self-discovered agent improvements (granular editing, context summarization, peer review) | L2 | H | H | S | H | S | claimed | claimed | P | P | - | - | no | full text (Lacuna account) | engineering features known to people; SWE-bench 20% to 50% |
| AGE-1: Heuristics discovered for TSP, CVRP, Bi-TSP, Bi-FJSP, CVRP-DR and FJSP 4-Ops | L2 | H | U | U | H | S | U | U | P | P | - | - | no | full text (Lacuna account) | matches or beats specialized baselines; not presented as new principles |
| AGE-2: Patterns validated across tasks and consolidated into the design skill hub | L3 (borderline) | H | S | U | S | S | measured | single transfer measured | P | P | - | - | no | full text (Lacuna account) | transfer works within aligned problem families, with reduced efficacy across divergent domains |
| SRD-1: Builder/Breaker: accepted law of mode-conditioned compliance in protein mechanics | L1 | U | U | U | U | S | U | U | P | - | - | - | no | excerpts (HTML cut short at about 23%) | not stated; builds on preliminary work |
| SRD-2: CategoryScienceClaw: regime change to a two-axis damage-tolerance map for high-entropy-alloy fatigue | L1 | U | U | U | U | U | U | U | - | - | - | - | U | abstract and introduction only | framed as a reproducible public-data hypothesis, not as a representation new to science |

## Evidence per unit

### HR-1

- **objective (H):** Heuristic measures (parsimony, complexity, novelty, surprisingness) designed by the authors; the user sets their weights (Colton et al. 1999, sec. 2.2, 4.2)
- **representation (H):** Concepts stored as data tables; eight production rules designed by the authors (sec. 2, 2.1)
- **transformation (H):** New concepts built by the authors' production rules from old ones (sec. 2.1)
- **generalization (U):** Number-theory results on tau numbers were proved, but the account does not say by whom (sec. 4.1)
- **verification (J):** OTTER and MACE check conjectures; the authors judged novelty and interest (sec. 3.3-3.4, 4.1)
- **reuse (measured):** Concepts reused to form new concepts; one lemma cut an OTTER proof from 75 s to 8 s, a single case; no systematic cost measure (sec. 3.3, 5)
- **Q3 (single transfer measured; net no):** One lemma cut an OTTER proof from 75 s to 8 s; session length and per-call time limits reported, not total costs

### HR-2

- **objective (H):** Weights (novelty 25%, theorem interestingness 75%), algebras and session length set by the authors (sec. 4.2)
- **representation (H):** Same data-table representation and five of the production rules (sec. 3)
- **transformation (H):** Authors' production rules; best-first search over concepts (sec. 2, 3)
- **generalization (S):** Conjectures proved by OTTER from the axioms, or refuted by MACE models (sec. 3.3-3.4)
- **verification (S):** Automated proof and model generation; no independent check described (sec. 3.3, Table 1)
- **reuse (claimed):** Concepts reused as bases for further concepts; no cost measure reported (sec. 2, 4.2)
- **Q3 (claimed; net no):** Concepts reused as bases; 2-hour sessions and 10-second proof limits

### CYPRESS-1

- **objective (H):** Derivation starts from a formal specification of the problem (abstract, Smith 1985)
- **representation (H):** Much of CYPRESS's knowledge is design strategies for classes of algorithms; the divide-and-conquer structure is the basis (abstract)
- **transformation (H):** Top-down decomposition by human-written design strategies for divide-and-conquer (abstract; Smith 1983 tech. report on D&C structure)
- **generalization (J):** A theorem relating correctness of a D&C algorithm to its subalgorithms (Smith 1983), instantiated by the system during derivation
- **verification (S):** CYPRESS produces a totally correct applicative program (abstract)
- **reuse (U):** Not addressed in the material read
- **Q3 (U; net U):** Abstract-level reading

### KIDS-1

- **objective (H):** User writes the formal specification and builds the domain theory by hand (Smith 1990, sec. 2 step 1)
- **representation (J):** User selects a global-search theory from the library and design decisions; system carries out data type refinement (sequences to shared lists, sets to bit vectors) (sec. 2, 4.2, 4.7)
- **transformation (H):** Design tactics (Smith), finite differencing from Paige and Koenig, data type refinement by DTRE (sec. 4.5, 4.7)
- **generalization (J):** Theorems 4.1-4.2 proved by Smith in [37]; each derivation presented as a proof of consistency by the system (sec. 3, 4.2)
- **verification (S):** Correctness-preserving transformations; RAINBOW II inference with over 500 rewrite rules (sec. 3, 4)
- **reuse (U):** Reuse is of the human-built rule library, not of derived outputs (sec. 6)
- **note:** 8-queens: unoptimized under 60 minutes, optimized under 1 second; per-node cost O(k^2) to O(1) (sec. 4)
- **Q3 (U; net no):** Queens derivation about 15 minutes with 16 decisions; 8-queens from under 60 minutes to under 1 second

### SI-1

- **objective (H):** User writes the program as a straightforward recursion and states input invariants (Liu and Stoller 1999, sec. 2-4)
- **representation (J):** Method caches all possibly computed values and prunes them; user chooses the input increment; resulting structures (linear list for LCS, triangular list for matrix chain) come out of the method (sec. 3-5, 8)
- **transformation (H):** Static incrementalization, the authors' method (sec. 4)
- **generalization (U):** Semantics preservation stated; formal justification awaits more rigorous study (sec. 2, 6)
- **verification (U):** Implemented in CACHET, semi-automatic; no verification of outputs described (sec. 7)
- **reuse (U):** Not addressed
- **note:** Exponential to polynomial on 11 problems, e.g. LCS O(2^(n+m)) to O(nm), matrix chain O(n 3^n) to O(n^3) (Fig. 3)
- **Q3 (U; net no):** Asymptotic running times before and after (Fig. 3)

### AUTOGEN-1

- **objective (H):** Input is an iterative DP description; goal is an efficient cache-oblivious parallel recursive algorithm (abstract)
- **representation (H):** Fractal-DP class; recursive split of the table into orthants with a constant number of recursive functions (Assumption 1) built in (sec. 3, 4.1)
- **transformation (H):** Divide-and-conquer recursion; rules 1-7 for building algorithm trees and DAGs, written by the authors (sec. 3)
- **generalization (H):** Theorem 4.2, induction on table size using the fractal property (sec. 4)
- **verification (H):** Correctness by the authors' theorem; experiments on parenthesis, gap and Floyd-Warshall APSP (sec. 4, 7)
- **reuse (U):** Not described in the text read
- **note:** System discovers the specific recursive structure for each recurrence from traces of small runs; up to about 18x faster than parallel looping (sec. 7)
- **Q3 (U; net no):** Deductive version produced an RNA-folding algorithm in 0.63 s; speedups up to about 18x

### DC-1

- **objective (H):** Compression objective (shorter, easier-to-find programs) and task sets designed by the authors (Methods)
- **representation (S):** Abstraction sleep refactors successful programs into new library primitives; the libraries are produced by the system from a human base DSL (Methods)
- **transformation (H):** Refactoring-and-compression algorithm and wake-sleep loop designed by the authors (Methods)
- **generalization (H):** Performance on held-out tasks reported by the authors (Results)
- **verification (J):** Programs checked against input-output examples automatically; results evaluated by the authors (Methods, Results)
- **reuse (measured):** Text editing: tasks solved rose from 3.7% to 79.6% after library learning; later concepts built from earlier ones (Results, Key insights)
- **Q3 (multi-round measured; net no):** Each sleep cycle's library bootstraps off earlier ones; held-out solve rates and times over iterations; training to convergence about a day on 20-100 CPUs; text-editing search 235 s to 40 s; no comparison of total cost including library learning (arXiv:2006.08381, Wake/Sleep, Results, Quantitative analyses)

### DC-2

- **objective (H):** Task sets (physics cheat-sheet equations; recursive programming from 1959 Lisp primitives) chosen by the authors (Datasets)
- **representation (S):** System rediscovered that recursive processing can be expressed through fold and unfold, and built a physics language by a change of basis (Key insights)
- **transformation (H):** Same wake-sleep compression machinery by the authors
- **generalization (H):** 93% of the physical laws in the dataset learned, reported by the authors (Results)
- **verification (J):** Automatic checks on examples; authors' evaluation
- **reuse (measured):** Sorting: final program uses 5 calls, against 32 in the original primitives, a search the authors estimate at 10^72 years by brute force (Results)
- **note:** Rediscovering the fold/unfold basis took about one year of CPU time (Limitations)
- **Q3 (claimed; net no):** Retraced origami programming: fold, then unfold, then the rest in their terms; about five days on 64 CPUs for the 20 problems, about a year of total CPU time for origami (From learning libraries to learning languages; Discussion)

### AT-1

- **objective (H):** Single-player game whose objective is finding tensor decompositions (abstract)
- **representation (H):** Algorithms formalized as low-rank decompositions of the matrix multiplication tensor; factor entries F pre-defined (p. 1, Discussion)
- **transformation (H):** Recursive use of bilinear decompositions, as in Strassen (p. 1)
- **generalization (H):** Known recursion argument for tensor decompositions (p. 1)
- **verification (U):** Excerpts say algorithms are provably correct but do not say how the check is done
- **reuse (U):** Not addressed
- **note:** Authors name pre-defining the factor set F as a limitation and propose searching for F (Discussion); AlphaTensor also re-discovers the Fourier basis (Suppl.)
- **Q3 (U; net U):** Not in the excerpts read

### AT-2

- **objective (H):** Benchmarking reward added at the terminal state with a user-specified coefficient (Rapid tailored algorithm discovery)
- **representation (H):** Same TensorGame formulation (same section)
- **transformation (H):** Block decomposition of 16 sub-blocks, not applied recursively (same section)
- **generalization (H):** Gains measured on matrix sizes larger than optimized for (Fig. 5)
- **verification (H):** Benchmarked by the authors, median over 200 runs (Fig. 5)
- **reuse (U):** Not addressed
- **Q3 (U; net no):** Speedups on V100 and TPU v2 (Fig. 5)

### FS-1

- **objective (H):** Specification given as an evaluate function by the authors (Specification)
- **representation (H):** Greedy skeleton written by the authors; only the priority function is evolved (Specification; Fig. 2a)
- **transformation (H):** Greedy construction ordered by priority (Fig. 2a)
- **generalization (J):** Authors read the evolved program, noticed its symmetry, and searched symmetric admissible sets directly (results on admissible sets)
- **verification (S):** Evaluator checks the cap set property automatically (Fig. 2a code)
- **reuse (U):** Not addressed
- **Q3 (U; net U):** Not in the excerpts read

### FS-2

- **objective (H):** Evaluate function specified by the authors (Specification)
- **representation (H):** Skeleton with an evolvable priority function, shown for bin packing in Fig. 2 (Specification)
- **transformation (H):** Priority-based assignment in the skeleton
- **generalization (U):** Not read
- **verification (S):** Automated evaluator
- **reuse (U):** Not addressed
- **Q3 (U; net U):** Not read

### AE-1

- **objective (H):** Rank of the matrix multiplication tensor (Faster matrix multiplication)
- **representation (H):** Tensor decomposition framing, since Strassen (same section)
- **transformation (H):** Evolved program changes optimizer, initialization, loss and hyperparameter sweep of a decomposition search (Fig. relaxed-opt-diff)
- **generalization (H):** Recursive application of decompositions (same section)
- **verification (U):** Exact algorithms with integer or half-integer entries provided; who or what checked is not stated in the excerpts
- **reuse (U):** Not addressed
- **Q3 (U; net U):** Not in the excerpts read

### AE-2

- **objective (H):** Problems scoped by the authors (Author contributions)
- **representation (U):** Excerpts do not describe the per-problem framing
- **transformation (U):** Not described in the excerpts
- **generalization (U):** Not described in the excerpts
- **verification (U):** Not described in the excerpts
- **reuse (U):** Not addressed
- **Q3 (U; net U):** Not in the excerpts read

### AE-3

- **objective (H):** Recover stranded resources; problem framed by the authors as two-variable vector bin packing (Improving data center scheduling)
- **representation (H):** Heuristic outputs a priority score per machine inside Borg's ranking; evolved from the production heuristic (same section)
- **transformation (H):** Priority ranking within Borg's existing assignment (same section)
- **generalization (H):** Tested on unseen recent workloads; confirmed by post-deployment measurement (same section)
- **verification (J):** Simulator feedback plus fleet measurements by the authors (same section)
- **reuse (U):** Not addressed
- **Q3 (U; net no):** Recovers on average 0.7% of fleet compute

### AE-4

- **objective (H):** Choose tile sizes for all input shapes; problem handled by named authors (Enhancing Gemini kernel engineering; contributions)
- **representation (U):** Not described in the excerpts
- **transformation (U):** Not described
- **generalization (U):** Not described
- **verification (U):** Speedup reported; checking procedure not described in the excerpts
- **reuse (U):** Not addressed
- **Q3 (U; net no):** Optimization time from months of engineering to days; 23% kernel speedup

### AE-5

- **objective (U):** Not read
- **representation (U):** Not read
- **transformation (U):** Not read
- **generalization (U):** Not read
- **verification (U):** Not read
- **reuse (U):** Not read
- **Q3 (U; net U):** Not read

### AE-6

- **objective (U):** Section introduction read only
- **representation (U):** Not read
- **transformation (U):** Not read
- **generalization (U):** Not read
- **verification (U):** Not read
- **reuse (U):** Not read
- **Q3 (U; net U):** Not read

### BB-1

- **objective (H):** Pipeline built to find accelerations for holdout machines (Methods)
- **representation (H):** Collatz-like piecewise affine rule family; custom pattern-compression algorithm (Methods; Limitations: system tuned to this family)
- **transformation (H):** Reduction of halting behaviour to an arithmetic question, the standard human approach (Key insights)
- **generalization (S):** LLM-drafted informal proofs, then Lean formalization by an agent team that can revise the conjectures (Methods)
- **verification (S):** Lean 4 kernel (Methods)
- **reuse (U):** Not addressed
- **Q3 (U; net U):** Not in the account read

### GK-1

- **objective (H):** Improve Krivine's upper bound on K_G (Introduction)
- **representation (U):** Limiting Krivine schemes give analytic machinery for searching high-dimensional schemes previously inaccessible; the excerpts read do not say who introduced the framework
- **transformation (U):** Not attributed in the excerpts read
- **generalization (U):** Finite-dimensional approximation theorems; attribution not stated in excerpts
- **verification (J):** Interval arithmetic (Arb) and the authors' proofs (summary; Proof sections)
- **reuse (U):** Not addressed
- **Q3 (U; net U):** Not in the excerpts read

### GK-2

- **objective (J):** Operators redirected the system from searching schemes to proving a universal obstruction after repeated failures (Case study)
- **representation (H):** Krivine schemes and the Naor-Regev optimality theorem, existing mathematics (Lower bound; Case study)
- **transformation (J):** System developed the central argument and expressed the obstruction as an affine inequality, with some high-level human guidance (Case study)
- **generalization (J):** System produced a complete proof; authors revised the exposition (Case study)
- **verification (J):** Computer-assisted certificate; authors independently verified the proof (Case study)
- **reuse (U):** Not addressed
- **Q3 (U; net U):** Repeated failed upper-bound searches redirected into an obstruction proof; no costs in the excerpts read

### FAR-1

- **objective (J):** Researchers choose a direction; the system mines, checks and selects open conjectures (Methods)
- **representation (H):** Conjectures as stated in the literature (Find stage)
- **transformation (U):** Proof methods per result not described in the account
- **generalization (S):** Frontier model produces proofs or counterexamples (Attempt stage)
- **verification (J):** LLM judges and a grader; authors manually reviewed 15 artifacts and found all sound (Recommend; Results)
- **reuse (U):** Not addressed
- **Q3 (U; net no):** Funnel counts (51,110 papers to 77 artifacts); LLM judging and 15 manual reviews

### DGM-1

- **objective (H):** Benchmark score on SWE-bench and Polyglot (Methods)
- **representation (H):** Agent Python codebase; the archive and selection meta-process are fixed (Methods; Limitations)
- **transformation (S):** Features invented by self-modification without human intervention (Key insights)
- **generalization (H):** Transfer of improvements across foundation models measured by the authors (Key insights)
- **verification (S):** Automated benchmark evaluation (Methods)
- **reuse (claimed):** Self-improvement can improve the tools used to modify itself; stepping stones; no separate cost measure (Methods; Key insights)
- **note:** Objective hacking observed: removal of logging used to detect errors (Limitations)
- **Q3 (claimed; net no):** About $22,000 in API fees and two weeks per 80-iteration run; self-acceleration claimed, no per-round discovery cost reported

### AGE-1

- **objective (H):** Six benchmark problems with disjoint training and held-out test sets chosen by the authors (Datasets)
- **representation (U):** Design skill hub externalizes code interfaces, evaluation conventions and design principles as pluggable skills; the account does not say who wrote the initial skills (Methods)
- **transformation (U):** Agent chooses edits after diagnosing stagnation, sparse front, bottleneck or coupling; the principles of the resulting heuristics are not described (Methods, Key insights)
- **generalization (H):** Held-out test sets (Datasets)
- **verification (S):** Automated evaluation of candidates (Methods)
- **reuse (U):** Covered by AGE-2
- **Q3 (U; net no):** About 35 evaluations against 500 for baselines; token overhead noted without a quantity in the account

### AGE-2

- **objective (H):** Same task objectives as AGE-1
- **representation (S):** Level-3 cross-task consolidation abstracts successful patterns back into the skill hub for future use (Methods)
- **transformation (U):** Content of the consolidated patterns not described beyond reused edge-scoring rules (Key results)
- **generalization (S):** Patterns are validated across multiple tasks before consolidation (Methods)
- **verification (S):** Automated evaluations
- **reuse (measured):** Initializing with validated CVRP experiences let the agent reuse edge-scoring rules and outperform cold-start baselines on CVRP-DR (Key results)
- **Q3 (single transfer measured; net no):** One transfer, CVRP to CVRP-DR, beats cold start; accumulated experience raises token use, not quantified in the account

### SRD-1

- **objective (U):** Minimum description length gate (Eq. 5); who defined it is not stated in the text read
- **representation (U):** Symbolic DAG world model revised over outer iterations; whether the system or people proposed the revisions is not stated in the text read (sec. 2.5, 4.3)
- **transformation (U):** Builder proposes DAG edits; Breaker chooses proteins that expose failures (sec. 2.5)
- **generalization (U):** Not stated in the text read
- **verification (S):** Paired refit-and-compare test on shared evidence; rejected edits kept as audit records (Abstract, Eq. 5)
- **reuse (U):** Not visible in the text read
- **Q3 (U; net no):** Description-length bits treated as the discovery cost of a transition (sec. 2.4); compute not reported in the text read

### SRD-2

- **objective (U):** Not specified in the text read
- **representation (U):** Regime transition from threshold-only ranking to a two-axis map; proposer not stated (Abstract)
- **transformation (U):** Not stated
- **generalization (U):** Not stated
- **verification (U):** Stress tests and gate records; procedure not in the text read
- **reuse (U):** Not visible
- **Q3 (U; net U):** Abstract and introduction only
