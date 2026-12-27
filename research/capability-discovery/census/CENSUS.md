# Census of automated discovery: who supplied the cost representation

**Result.** By the rules frozen before coding (`PROTOCOL.md`, commit b3425cb), both gap claims are **rejected**, so the gate for proposing a mechanism stays **closed**:

- the claim that no system has originated a computationally advantageous representation;
- the claim that no system-originated principle has been shown to lower the cost of later discovery.

The rejection rests on a single source: [DreamCoder](https://doi.org/10.1098/rsta.2022.0050). Its learned libraries are system-built representations that made later problems cheaper by a measured amount. They were also rediscoveries of concepts people already knew, grown from a human-written base language under a human-written compression objective.

No unit in the frame shows a system-originated representation that is new to people. That pattern is descriptive only. The frozen rules do not test it, so it is **not** an established gap.

**Addendum 1** extends the frame to 27 units and asks Q3, about net recursive cost. Its verdict is **indeterminate (accounting)**:

- Only DreamCoder measures a reduction in discovery cost over more than one round.
- No source counts the costs of discovering, verifying, storing and executing the reused principles.
- No unit reports storage cost at all.

So no system in the frame has demonstrated a net recursive reduction in discovery cost. That is a gap in measurement, not a demonstrated incapacity. It calls for an accounting study, not a mechanism.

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

## Addendum 1: three precedents and net recursive cost

The addendum was frozen before coding (`PROTOCOL_ADDENDUM_1.md`, commit d0d9aaa). It adds AlgoEvo and the self-revising discovery systems of Wang and Buehler, and reads the arXiv version of DreamCoder for cost evidence. It also adds Q3: has any system shown principles it discovered lowering the cost of discovering further principles, over more than one round, once the costs of discovering, verifying, storing and executing those principles are counted? The new data are in `census_addendum1.json`, the script is `census_addendum1_analysis.py`, and its output is in `census_addendum1_results.txt`.

### Q1 and Q2 on 27 units

Both rejections hold and widen, and the dependence on the L3 coding remains.

- **AlgoEvo** consolidates patterns validated across tasks back into its design skill hub. Reusing edge-scoring rules learned on capacitated vehicle routing let it beat cold-start baselines on a harder routing variant with dynamic requests ([Qiu et al. 2026](https://doi.org/10.48550/arXiv.2609.15820)). This is coded L3 (borderline), with a system-originated representation and measured reuse. The authors report that transfer weakens between structurally divergent domains.
- **Q1:** 3 of 4 L3 units have a system-originated representation (Wilson 95% interval 0.30 to 0.95): DC-1, DC-2 and AGE-2.
- **Q2:** the same three units qualify.
- **Sensitivity:** if L3 codings are demoted to L2, both counts again fall to zero.

The two self-revising discovery systems are both coded L1, mostly unknown ([Wang and Buehler 2026](https://doi.org/10.48550/arXiv.2606.01444)). They are Builder/Breaker, which accepts revisions of a world model under a minimum-description-length gate, and CategoryScienceClaw, which revised a fatigue ranking into a two-axis map. In the part of the paper that could be read (the HTML was cut short), the text does not say who defined the gate or who proposed the revisions. Under the protocol these are coded U, not H.

### Q3: net recursive reduction

**Verdict: indeterminate (accounting).** A recursive reduction has been measured, but no source measures it net of its costs.

- **Only one unit (DC-1) measures a reduction over more than one round.** In DreamCoder, each sleep cycle's library bootstraps off the concepts learned in earlier cycles. Higher-level routines reduce the depth of search, and the recognition model reduces its breadth. Held-out tasks were solved faster as learning went on: text-editing search fell from 235 s to 40 s ([Ellis et al. 2020](https://doi.org/10.48550/arXiv.2006.08381)).
- **DreamCoder's own costs are reported only as totals.** Training to convergence typically took about a day on 20 to 100 CPUs, and rediscovering the fold-and-unfold basis took about a year of total CPU time. No comparison counts the cost of library learning against the search it saved.
- **Other recursion evidence is weaker:**
  - AlgoEvo (AGE-2) measures one transfer, not a sequence, and reports token growth only qualitatively.
  - HR measures one case: a lemma that cut a proof from 75 s to 8 s.
  - The Darwin Gödel Machine claims self-acceleration, and reports about $22,000 per run with no cost per round.
- **No unit reports all four costs, even partially:**

| Cost | Units reporting it, out of 27 |
|---|---|
| Storage | 0 |
| Verification | 6, all partial |
| Execution | 7 |
| Discovery | 12, all partial |

Counting partial reports as complete does not change the verdict.

### What this means

Across 27 units from 15 sources, historical and modern, no system has demonstrated a net recursive reduction in discovery cost. The two systems that come closest are DreamCoder and AlgoEvo, and neither accounts for the cost of discovering, verifying, storing and executing the principles it reuses.

This is a gap in what has been demonstrated and measured. It is not evidence that the capability is missing, and by the frozen rules it calls for an accounting study, not a mechanism. The cheapest such study is offline. It would apply the census's four cost categories to the released code and logs of DreamCoder and AlgoEvo, where they exist, to see whether a net figure can be computed without running new experiments.

## Limits and corrections

### Limitations

- **One coder, no reliability estimate.** The census was coded by one coder, Claude, so inter-coder reliability is not estimated. Every cell carries its evidence so that others can recode it. *(Update 2026-12-27: a blinded second coding now exists, also by Claude; see `RELIABILITY.md`.)*
- **Not blind on the modern sources.** The coder had argued in `../OPEN_PROBLEMS.md` that their representations were supplied by people.
- **Uneven reading depth.** It ranges from full text, read through fetched summaries, to a section heading only (AE-5).
- **Interpretations after the freeze.** Two coding interpretations and a descriptive novelty field were added after the freeze, before coding began (`DEVIATIONS.md`).
- **Closed frame.** It leaves out AM, Eurisko, AlphaDev, AlphaGeometry and the Ramanujan Machine, among others.
- **Partial reading in the addendum.** The self-revising discovery paper could be read only up to about 23% of its HTML, so its units are mostly U. AlgoEvo was read through Lacuna's summary of its full text.

### Correction to OPEN_PROBLEMS

`../OPEN_PROBLEMS.md` stated that no audited case showed a system supplying the representation. That holds for the modern systems it audited. It does not hold for the wider frame: DreamCoder's libraries are system-originated representations, though they are rediscoveries. Problem 1 there is revised to ask about representations new to people, and is marked as untested.

Coverage: the papers were read through Lacuna's summaries of their full text and its full-text excerpts, through accounts fetched from the authors' PDFs (HR, KIDS, static incrementalization, AUTOGEN with the text cut short), or through abstracts and secondary summaries (CYPRESS). Exact numbers should be checked against the papers before reuse. The census has one coder and no reliability estimate.

## Later discussion (not part of the census)

Five historical precedents were added on 2026-12-27 for discussion only, in `PRECEDENTS.md`: EURISKO, Korf's model of representation changes, Van Baalen's specialized representations, Stitch and dream decompiling. They are not coded and change no number above. That note separates four benefits that "representation" can mean: shorter descriptions, faster synthesis, faster execution, and cheaper further discovery. A second, blinded coding of all 27 units under the frozen rubric is reported in `RELIABILITY.md`. Agreement is poor on the provenance components (kappa 0.12 for representation, 0.23 for transformation, 0.21 for generalization). Q2 and Q3 reproduce under the second coder. **Q1 does not**: the second coder codes DreamCoder's libraries as joint (J), not system (S), so under its codes Q1 is **indeterminate (documentation)** by the frozen rule (first reported as "stands", corrected), and it is rejected only if joint attribution is counted as the system's.

The offline accounting study under `PROTOCOL_ADDENDUM_2.md` is reported in `../accounting/ACCOUNTING.md`. It corrects the DreamCoder cost figure quoted above (235 s to 40 s are solved-only averages; counting unsolved tasks at the timeout gives 586.5 s to 154.2 s) without changing any census code or verdict.
