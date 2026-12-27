# Census of automated discovery: frozen protocol

**Frozen:** 2026-12-27, before any unit was coded. The freeze commit is the first commit that contains this file. Any later change goes into `DEVIATIONS.md`, dated, with its reason, and never into this file.

## Question

Can automated systems discover general computational principles that then lower the cost of discovering further principles?

The census answers two narrower questions first, from published records only:

- **Q1.** Has any automated system originated a computationally advantageous representation, as opposed to finding solutions or algorithms inside a representation that people supplied?
- **Q2.** Has any system-originated representation or method been documented, with a measurement, as lowering the cost of later discoveries?

## Sampling frame (closed list)

The frame is the systems the author named, plus the discovery systems cited in `../OPEN_PROBLEMS.md`. Each source counts with its primary paper or papers. No source is added after the freeze. A source found to be out of scope is reported as excluded, with the reason.

**Historical**

| Code | Source |
|---|---|
| HR | Colton, Bundy and Walsh, Automatic Concept Formation in Pure Mathematics, IJCAI 1999; Colton, Automated Theory Formation in Pure Mathematics, 2002 (doi:10.1007/978-1-4471-0147-5) |
| CYPRESS | Smith, Top-down synthesis of divide-and-conquer algorithms, Artificial Intelligence 1985 (doi:10.1016/0004-3702(85)90083-9) |
| KIDS | Smith, KIDS: a semiautomatic program development system, IEEE TSE 1990 (doi:10.1109/32.58788); Smith and Lowry, Algorithm theories and design tactics, 1990 |
| SI | Liu and Stoller, Dynamic programming via static incrementalization, ESOP 1999; HOSC 2003 (doi:10.1023/A:1023068020483) |
| AUTOGEN | Chowdhury et al., AUTOGEN, PPoPP 2016; Autogen, ACM TOPC 2017 (doi:10.1145/3125632) |
| DC | Ellis et al., DreamCoder, PLDI 2021 (doi:10.1145/3453483.3454080); Phil. Trans. R. Soc. A 2023 (doi:10.1098/rsta.2022.0050) |

**Modern**

| Code | Source |
|---|---|
| AT | Fawzi et al., AlphaTensor, Nature 2022 (doi:10.1038/s41586-022-05172-4) |
| FS | Romera-Paredes et al., FunSearch, Nature 2023 (doi:10.1038/s41586-023-06924-6) |
| AE | Novikov et al., AlphaEvolve, 2025 (arXiv:2506.13131) |
| BB | Dos Santos et al., Busy Beaver frontier, 2026 (arXiv:2610.22603) |
| GK | Saha et al., Grothendieck constant bounds, 2026 (arXiv:2608.11158) |
| FAR | The Problem Is the Problem, 2026 (arXiv:2608.16977) |
| DGM | Zhang et al., Darwin Gödel Machine, 2025 (arXiv:2505.22954) |

**Known exclusions (out of frame).** AM and Eurisko (Lenat), AlphaDev, AlphaGeometry, the Ramanujan Machine and other discovery systems were not named and are not cited in `../OPEN_PROBLEMS.md`. Leaving them out is a limitation, reported as such.

## Unit of analysis

A **unit** is one discovery claim: a result that the source presents as produced by, or with, an automated system. Units are counted at the granularity of the problem families that the source names in its abstract or its results headings. This gives 23 units, fixed now:

| Source | Units |
|---|---|
| HR | (1) number-theory concepts and conjectures; (2) theories formed from the axioms of finite algebras |
| CYPRESS | (1) synthesized divide-and-conquer algorithms |
| KIDS | (1) algorithms derived from formal specifications |
| SI | (1) dynamic-programming programs derived from recursive specifications |
| AUTOGEN | (1) cache-oblivious parallel recursive divide-and-conquer algorithms for dynamic programs |
| DC | (1) learned libraries of concepts across domains; (2) rediscovered domain concepts such as recursion schemes or physical laws |
| AT | (1) matrix multiplication decompositions; (2) hardware-tailored multiplication algorithms |
| FS | (1) cap sets and admissible sets; (2) online bin-packing heuristics |
| AE | (1) matrix multiplication; (2) open mathematical problems; (3) data-centre scheduling; (4) Gemini kernel engineering; (5) hardware circuit design; (6) compiler-generated code |
| BB | (1) accelerations of Busy Beaver holdouts |
| GK | (1) upper bound by limiting Krivine schemes; (2) lower bound by the affine coefficient inequality |
| FAR | (1) resolutions of open conjectures mined from the literature |
| DGM | (1) self-discovered improvements to the agent |

A method that people wrote and that the system only executes, such as design tactics or incrementalization rules, is not a separate unit. It enters as the provenance of the units it produced.

## Coding: level

Each unit gets the **highest** level that its source supports:

| Level | Name | Meaning |
|---|---|---|
| L1 | Solution | A specific object: a construction, a witness to a bound, a counterexample, a proof of one statement |
| L2 | Algorithm | A procedure that solves a class of inputs, heuristics included |
| L3 | Advantageous representation | A reformulation, decomposition or primitive whose adoption changes the cost (asymptotic, or search) of solving a class of problems. Examples: a dynamic-programming formulation, a recursive decomposition pattern, a library primitive that shortens solutions across a class |
| L4 | Method for finding representations | A procedure that, applied to new problems, produces L3 representations |

## Coding: provenance

Five components are coded separately for each unit:

| Component | What it covers |
|---|---|
| objective | What is optimized or specified |
| representation | The space or framing that the output is expressed in, and that turns the output into its cost benefit |
| transformation | The principle that makes the result efficient, such as recursion on a tensor decomposition, divide and conquer, or incrementalization |
| generalization | The argument that the result holds beyond the tested instances |
| verification | Who or what checked the result |

Each component takes one of four codes:

| Code | Meaning |
|---|---|
| H | The source states that people supplied it |
| S | The source states that the system produced it, with no human contribution to that component |
| J | The source states that both contributed, or describes interactive use in which both did |
| U | The source is silent or ambiguous |

**Missing documentation is coded U, never H.** A component is coded H only on an explicit statement or an unambiguous description, such as "we provide a skeleton".

**Reuse evidence** is coded once per unit: whether the source reports the unit's output being reused so that later discovery costs less.

| Code | Meaning |
|---|---|
| measured | A reported quantity |
| claimed | Stated, with no quantity |
| none | The source says it was not reused |
| U | Not addressed |

Every coded cell carries a locator (section, page, table or figure) and a paraphrase of the evidence, and records how deeply the source was read: full text, excerpts, or abstract only.

## Decision rules (fixed numbers)

**Q1.** Let n1 be the number of units at L3 or L4 whose representation is coded S under the primary coding (U and J are not counted as S).

- If n1 ≥ 1, the claim "no system has originated an advantageous representation" is **rejected**.
- If n1 = 0, the gap counts as **meaningful** only if, under the assumption most favourable to systems (U → S and J → S), the share of L3–L4 units with a system-originated representation is **at most 0.25**. If n1 = 0 but that share exceeds 0.25, the result is **indeterminate**, and missing documentation is the stated cause.

**Q2.** Let n2 be the number of units at L3 or L4 whose representation or transformation is coded S or J, with reuse evidence coded measured.

- If n2 ≥ 1, the claim "no system-originated principle has been shown to lower the cost of later discovery" is **rejected**.
- If n2 = 0, it **stands as a gap** only if it also holds when reuse evidence coded claimed or U is counted as measured. Otherwise it is **indeterminate**.

**Mechanism gate.** No mechanism is proposed unless Q1 or Q2 yields a meaningful gap by these rules.

## Uncertainty and sensitivity

- Counts are reported with Wilson 95% intervals for shares.
- Five attribution scenarios are reported:
  1. primary;
  2. U → S;
  3. U → H;
  4. J → S;
  5. J → H.
- Levels are also reported with every L3 coding demoted to L2, and with every borderline L2 promoted to L3. Borderline units are flagged at coding time.

## Coders and blinding

- **Coder.** One primary coder (Claude), working from the sources. No second coder was available at the freeze, so inter-coder reliability is not estimated. The coded table is published with its evidence so that anyone can recode it, and a second, independent coding is invited.
- **Blinding.** The coder had already read the modern sources AE, FS, BB and GK for `../OPEN_PROBLEMS.md`, which argued that their representations were supplied by people. The coder is not blind for those units. Their codes rest on cited evidence, and the U → S scenario guards against this bias.
