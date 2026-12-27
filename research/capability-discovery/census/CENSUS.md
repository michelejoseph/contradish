# Census of automated discovery: who supplied the cost representation

**Result.** By the rules frozen before coding (`PROTOCOL.md`, commit b3425cb), both gap claims are **rejected**, so the gate for proposing a mechanism stays **closed**:

- the claim that no system has originated a computationally advantageous representation;
- the claim that no system-originated principle has been shown to lower the cost of later discovery.

The rejection rests on a single source: [DreamCoder](https://doi.org/10.1098/rsta.2022.0050). Its learned libraries are system-built representations that made later problems cheaper by a measured amount. They were also rediscoveries of concepts people already knew, grown from a human-written base language under a human-written compression objective.

No unit in the frame shows a system-originated representation that is new to people. That pattern is descriptive only. The frozen rules do not test it, so it is **not** an established gap.

## Method and rules

### What was counted

- **Units:** 23 discovery claims, from 13 sources, fixed at the freeze.
- **Historical precedents:** HR, CYPRESS, KIDS, static incrementalization, AUTOGEN, DreamCoder.
- **Modern systems:** AlphaTensor, FunSearch, AlphaEvolve, the Busy Beaver pipeline, the Grothendieck-constant collaboration, FAR and the Darwin Gödel Machine.

Each unit has a level:

| Level | Name |
|---|---|
| L1 | Solution |
| L2 | Algorithm |
| L3 | Advantageous representation |
| L4 | Method for finding representations |

Each unit also carries a provenance code for five components: objective, representation, transformation principle, generalization argument and verification. The codes are human (H), system (S), joint (J) or unknown (U). Missing documentation is coded U, never H.

The full coded table, with a locator and paraphrased evidence for every cell, is in `CENSUS_TABLE.md`. The data are in `census.json`, and `census_analysis.py` applies the frozen rules. Its output is in `census_results.txt`.

| Measure | Count |
|---|---|
| Levels | 6 L1, 14 L2, 3 L3, no L4 |
| Borderline L2/L3 | KIDS-1, SI-1, AUTOGEN-1, BB-1, GK-1 |
| Representation | 14 H, 2 S, 2 J, 5 U |
| Transformation principle | 15 H, 1 S, 1 J, 6 U |
| Objective | 19 H, 2 J, 2 U; never S |
| Reuse evidence | 3 measured, 2 claimed, 18 not addressed |
| Unknown cells | 24.3% of all provenance cells |

### Decision rules applied

**Q1: system-originated advantageous representation.**

- Three units are L3: DC-1, DC-2 and GK-1. Two of them, DC-1 and DC-2, have a system-originated representation.
- So n1 = 2, and the claim of no such representation is rejected.
- Under the assumption most favourable to systems (U and J counted as S), the share is 3 of 3 (Wilson 95% interval 0.438 to 1.0).

**Q2: measured reuse lowering later discovery cost.**

- DC-1 and DC-2 qualify. DreamCoder reports that after library learning, text-editing tasks solved rose from 3.7% to 79.6%. It also reports that a sorting program needing 32 calls in the base primitives needs 5 in the learned library.
- So n2 = 2, and the claim of no such reuse is rejected.

**Mechanism gate.** It is closed: neither question yields a meaningful gap.

### Sensitivity

The verdicts hold under every attribution scenario, but **not** under the level scenario. If L3 codings are demoted to L2, no unit is L3 and both counts fall to zero. Both rejections therefore rest entirely on accepting DreamCoder's learned libraries as advantageous representations in the protocol's sense.

| Scenario | Q1 (L3–L4 units with representation S) | Share (Wilson 95%) | Q2 |
|---|---|---|---|
| As coded, any attribution scenario | 2/3 (3/3 with U→S) | 0.667 (0.208, 0.939); 1.0 (0.438, 1.0) | 2 |
| L3 demoted to L2 | 0/0 | none | 0 |
| Borderline promoted, primary | 2/7 | 0.286 (0.082, 0.641) | 2 |
| Borderline promoted, U→S | 3/7 | 0.429 (0.158, 0.75) | 2 |
| Borderline promoted, J→S | 4/7 (adds KIDS-1, SI-1) | 0.571 (0.25, 0.842) | 2 |

The intervals are wide because there are so few L3 units. The census can establish that cases exist, but it cannot estimate how often they occur.

## Findings

### Historical precedents

Representation-changing automation is old. In the historical systems, the advantageous representation was the authors' own contribution, encoded as a schema the system applies.

**Program-transformation systems.** These derive large cost reductions by applying human principles mechanically.

- **CYPRESS** synthesized divide-and-conquer algorithms such as mergesort and quicksort from formal specifications. Much of its knowledge took the form of design strategies for classes of algorithms ([Smith 1985](https://doi.org/10.1016/0004-3702%2885%2990083-9), read through its abstract and secondary summaries).
- **KIDS** is semiautomatic. All of its operations are automatic except the algorithm design tactics, which need some interaction, and in its worked example an unoptimized 8-queens solver taking just under an hour became one taking under a second ([Smith 1990](https://doi.org/10.1109/32.58788)).
- **Static incrementalization** systematically transforms straightforward recursions into dynamic programs, turning exponential running times into polynomial ones on 11 problems ([Liu and Stoller 2003](https://doi.org/10.1023/A:1023068020483)). Its authors do not claim new algorithms, but they do claim new data representations, such as a linear list for longest common subsequence. Choosing the input increment is left to the user, and a formal justification awaits more rigorous study.
- **AUTOGEN** goes further toward discovery. It runs an iterative dynamic program on a small table, records the accesses and infers a provably correct recursive divide-and-conquer algorithm ([Chowdhury et al. 2017](https://doi.org/10.1145/3125632)). It requires a fixed problem class, Fractal-DP, with a recursive split of the table into orthants built in. Its correctness theorem is the authors' own.

**Automated theory formation.** HR invented definitions and conjectures in finite algebras and number theory. Its concepts were stored as data tables built by eight production rules the authors designed, and its conjectures were checked by OTTER and MACE ([Colton, Bundy and Walsh 1999](https://www.ijcai.org/proceedings/1999/112); [Colton 2002](https://doi.org/10.1007/978-1-4471-0147-5), not read in full). The authors judged eight sequences accepted into the OEIS, seven of them believed new. They later found that refactorable numbers, which they had first believed to be new, had been defined in 1990. HR reuses concepts to build further concepts, but reports no systematic measure of search cost.

**Library learning.** DreamCoder is the one precedent that crosses the line. Its sleep phase refactors successful programs into new library primitives, and later concepts are built from earlier ones. It rediscovered the fold-and-unfold basis for recursive programs and the vector algebra behind Newton's and Coulomb's laws, at a cost of about one year of CPU time for the fold-and-unfold basis ([Ellis et al. 2023](https://doi.org/10.1098/rsta.2022.0050); [Ellis et al. 2021](https://doi.org/10.1145/3453483.3454080)).

### Modern systems

The modern systems found new results, but almost always inside a representation people supplied.

- **AlphaTensor** searched a tensor-decomposition space with a predefined set of factor entries. Its authors name that set as a limitation, and propose letting the system search for it ([Fawzi et al. 2022](https://doi.org/10.1038/s41586-022-05172-4)).
- **FunSearch** evolved only a priority function inside a greedy skeleton written by the authors. People read the evolved program, noticed its symmetry, and searched symmetric sets directly ([Romera-Paredes et al. 2023](https://doi.org/10.1038/s41586-023-06924-6)).
- **AlphaEvolve's** scheduling heuristic works inside the people-framed vector bin-packing formulation of Borg's existing ranking ([Novikov et al. 2025](https://doi.org/10.48550/arXiv.2506.13131)). Three of AlphaEvolve's six units are mostly unknown in the excerpts read.
- **The Busy Beaver pipeline** proves its accelerations in Lean, but searches only Collatz-like rules ([Dos Santos et al. 2026](https://doi.org/10.48550/arXiv.2610.22603)).
- **The Grothendieck-constant lower bound** is the clearest joint case. The operators redirected the system from searching schemes to proving a universal obstruction. The system then developed the central argument, with some high-level guidance, and the authors verified it independently ([Saha et al. 2026](https://doi.org/10.48550/arXiv.2608.11158)). Who introduced the limiting Krivine schemes behind the upper bound is not stated in the excerpts read, so GK-1 is coded U, not H.
- **FAR** resolved conjectures mined from the literature, and people reviewed 15 of its artifacts ([The Problem Is the Problem, 2026](https://doi.org/10.48550/arXiv.2608.16977)).
- **The Darwin Gödel Machine** originated its own engineering features, such as granular editing, but within a fixed meta-process and a benchmark objective ([Zhang et al. 2025](https://doi.org/10.48550/arXiv.2505.22954)).

### Negative findings

The deeper question was whether intelligence can discover general computational principles that then lower the cost of discovering further principles. The census does not settle it.

**What it shows.**

- At the scale of small program domains, DreamCoder demonstrated the loop in 2021: system-built abstractions that cut the cost of later discoveries.
- Program-transformation systems since 1985 have mechanized representation changes worth exponential factors, but only by applying principles that people wrote.
- Across all 23 units, the objective was never system-originated.
- No unit is L4, a system-originated method for finding representations.
- No unit shows a system-originated representation that is new to people.

**What it does not show.** That last pattern could be a real limitation of current methods, an artefact of a frame of 13 sources, or a product of how papers document their work. 24.3% of provenance cells are unknown. Testing it would need a new, separately frozen census, with novelty to people as a coded variable and a larger, rule-based sample. It is not proposed here as a gap, and no mechanism follows from it.

## Limits and corrections

### Limitations

- **One coder, no reliability estimate.** The census was coded by one coder, Claude, so inter-coder reliability is not estimated. Every cell carries its evidence so that others can recode it.
- **Not blind on the modern sources.** The coder had argued in `../OPEN_PROBLEMS.md` that their representations were supplied by people.
- **Uneven reading depth.** It ranges from full text, read through fetched summaries, to a section heading only (AE-5).
- **Interpretations after the freeze.** Two coding interpretations and a descriptive novelty field were added after the freeze, before coding began (`DEVIATIONS.md`).
- **Closed frame.** It leaves out AM, Eurisko, AlphaDev, AlphaGeometry and the Ramanujan Machine, among others.

### Correction to OPEN_PROBLEMS

`../OPEN_PROBLEMS.md` stated that no audited case showed a system supplying the representation. That holds for the modern systems it audited. It does not hold for the wider frame: DreamCoder's libraries are system-originated representations, though they are rediscoveries. Problem 1 there is revised to ask about representations new to people, and is marked as untested.

Coverage: the papers were read through Lacuna's summaries of their full text and its full-text excerpts, through accounts fetched from the authors' PDFs (HR, KIDS, static incrementalization, AUTOGEN with the text cut short), or through abstracts and secondary summaries (CYPRESS). Exact numbers should be checked against the papers before reuse. The census has one coder and no reliability estimate.
