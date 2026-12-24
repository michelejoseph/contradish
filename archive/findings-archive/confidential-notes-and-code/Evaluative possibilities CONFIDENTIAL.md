# Preserving evaluative possibilities: criteria, authority and independence

**CONFIDENTIAL. Local only, pending counsel.** 22 December 2026. The eleventh note in the series. It corrects the
ninth.

Labels:
- **[math]**: elementary argument given
- **[known]**: in the cited literature
- **[measured]**: run here, offline, on a toy model
- **[proposed]**: a hypothesis
- **[rejected]** or **[withdrawn]**: claims this note gives up

## Verdict first

1. **Endogenous conceptual restriction is not claimed as a new phenomenon [rejected, confirmed].** The extra prior-art
   search made this firmer. A 2026 study of code models runs the criterion-provenance comparison on real systems.
   Model-independent review gates slowed collapse, while the model's own review gate entered a "rubber-stamp" regime
   ([2606.28438](https://arxiv.org/abs/2606.28438)). Another 2026 paper separates reported progress from a protected
   objective, and shows that feedback loops which are safe alone can deteriorate together
   ([2612.31822](https://arxiv.org/abs/2612.31822) (not read in full)).
2. **The ninth note's results reproduce exactly, but three of its claims are corrected [withdrawn]:**
   - **The "residual variance" arm was rigged.** The code always filled the slot with a nuisance direction, so the
     negative result held by construction.
   - **The plural-lineage result was confounded.** The lineages ran one after the other, and compute was not matched.
     Corrected (section 2), sharing evaluation between differently started lineages did not help at low search and
     nearly abolished concept formation at high search.
   - **"5% external evaluation reverses the sign" is withdrawn as a general claim.** The sign change depends on
     authority, on the evaluator's overlap with the lineage, and on how full the framework is (section 4).
3. **The preserved quantity is the authority and the means to revise the criteria, not information.** In the model:
   - Without authority to revise criteria, external evaluation at any dose (up to f = 0.5) produced no new criteria.
     It only shifted what the lineage represented while the evaluation lasted.
   - With authority, even f = 0.01 left lasting criteria.
4. **External origin is not independence [measured].**
   - An external evaluator that shares 90% of the lineage's framework formed at most 0.32 of the possible new criteria,
     even at f = 0.5.
   - An internal generator that proposes criteria blindly formed 0.62 at search 512, with no outside help. Its price was
     adopting criteria that measure nothing.
   - What mattered was overlap, informational independence and authority. Where the evaluation came from did not.
5. **The threshold is not a constant [math, measured].** The external share needed to form a new criterion was about
   0.15 for a young framework. It rose to about 0.33 once the framework's criteria filled the representational
   capacity, so the more established a definition of advancement becomes, the more outside pressure it takes to
   revise.
6. **No result yields a prediction existing theories cannot explain [rejected].** Each finding has a precedent
   (section 6).

## 1. Six things a lineage inherits

| Inherited | Example | Preserved by keeping the information? |
|---|---|---|
| **Data** | the world's raw observations | yes, by definition |
| **Representations** | which concepts the system encodes | partly: they can be rebuilt from data, at search cost |
| **Evaluation criteria** | the benchmark of what counts as good | no: a criterion that is never formed leaves no trace in the data |
| **Objectives** | what the criteria are used to optimize | no |
| **Authority over revision** | who may add, drop or reweight criteria | no: it is a rule, not a record |
| **Criterion-generating mechanisms** | how new candidate criteria arise and are tested | no: a process, which must keep running |

**Consequence [math].** All of a lineage's data can be preserved while its capacity to revise what counts as
advancement is lost. The ninth note showed this informally: restriction happened with the raw world fully available.
Information preservation, the memory-augmented and compression-aware functions, does not address the bottom four
rows.

**Five properties of an evaluator, which the experiments vary one at a time:**

| Property | Meaning | Model parameter |
|---|---|---|
| Origin | inside or outside the lineage | internal generator against external evaluator |
| Conceptual diversity (overlap) | how far its concepts lie outside the lineage's framework | ρ = share of its draws taken from the lineage's own criteria |
| Informational independence | whether it knows something about the world the lineage does not | proposals over real concepts only ("world-informed") against over all directions, including nuisance ("blind") |
| Objective independence | whether it wants something different | not separately tested; section 7 |
| Authority to revise | whether its judgments can change the lineage's standing criteria | `authority` switch; adoption rule |

## 2. Reproduction and correction of the ninth note

**Recovered code.** The ninth note's run record kept its code (sha256 `7ab807f7…`). I reran it unchanged except for
the output path, with the same seed and environment.

**Result:**
- All 20 transcribed rows match to three decimals (21 values with the search-8 plural figure). The previous figures are therefore reliable as outputs of that
  code.
- The search-8 two-lineage figure, printed but missing from note 9's table, also matches (0.373 against 0.432).
- The search-512 arm of the old two-lineage design, which never finished in note 9, has now completed: two lineages
  with shared evaluation 0.005, one lineage 0.397.
  - So even the flawed design shows the collapse at high search. Note 9 reported only the search-8 figure and read it as
    a small benefit.
  - The corrected experiment below agrees (0.003).

**Defects found on reading the code:**

| Claim in note 9 | Defect | Status |
|---|---|---|
| "Residual-variance heuristic performs worse than nothing" | the code assigned a nuisance direction directly; nothing was estimated | **withdrawn**; no heuristic was tested |
| "Two independent lineages helped a little (0.43 against 0.37)" | lineages ran sequentially, A against B's starting benchmark; two lineages had twice the search | **withdrawn**; corrected below |
| "One world task per generation reverses the sign" | true in that code; no threshold, overlap or authority varied | **narrowed**; section 4 |

**Corrected plural experiment [measured].**
- Setup: concurrent, generation-locked lineages; compute matched; 300 runs per cell.
- Measure: share of runs forming concepts 6 and 7 (standard errors ≤ 0.02).

| Arm | search 8 | search 64 | search 512 |
|---|---|---|---|
| one lineage, search S | 0.38 | 0.45 | 0.40 |
| one lineage, search 2S (matched compute) | 0.43 | 0.44 | 0.33 |
| two lineages, different starts, no sharing | 0.64 | 0.69 | 0.56 |
| two lineages, different starts, **shared evaluation** | 0.45 | 0.13 | **0.003** |
| two lineages, same start, shared evaluation | 0.64 | 0.57 | 0.46 |

**Reading:**
- **Diversity helped, but only while kept independent.** Unshared, differently started lineages beat matched compute
  by about 0.2 to 0.25.
- **Sharing evaluation between them was destructive at high search.** Each lineage's benchmark became the union of
  six concepts, which filled its six slots. No capacity was left for anything new (section 4). Lazer and Friedman,
  and Zollman, predict this: connecting diverse searchers too efficiently ends exploration early
  ([Lazer 2007](https://doi.org/10.2189/asqu.52.4.667) (not read in full);
  [Zollman 2009](https://doi.org/10.1007/s10670-009-9194-6) (not read in full)).
- **Same start with sharing loses nothing,** because the shared criteria are the lineage's own.

## 3. Does optimization against inherited criteria restrict the formation of new criteria?

**Model [measured; toy].** This is note 9's world: 8 concepts, 2 nuisance directions, 6 representation slots, 10
generations, 300 runs per cell. Concept formation and criterion formation are now separate. A concept can be
represented without becoming a criterion. Three internal adoption rules:
- **open:** anything represented becomes a criterion (note 9's rule);
- **adjacent:** a represented concept is adopted only if it lies next to an existing criterion;
- **closed:** the lineage adopts nothing it does not already measure.

**New criteria formed by generation 10, against search budget** (warm start, no outside evaluation):

| Adoption | Internal generator | S = 2 | S = 8 | S = 64 | S = 512 |
|---|---|---|---|---|---|
| open | none | 0.29 | 0.41 | 0.44 | 0.35 |
| adjacent | none | 0.09 | 0.15 | 0.13 | 0.11 |
| closed | none | 0 | 0 | 0 | 0 |
| adjacent | blind proposals, 30% per generation | 0.18 | 0.31 | 0.37 | 0.36 |
| closed | blind proposals, 30% per generation | 0.09 | 0.17 | 0.25 | 0.26 |

**Answer:**
- **The adoption rule decides criterion formation far more than search does.** Search had a weak, non-monotonic
  effect: the peak at S = 64 or less fell by 0.04 to 0.09 at S = 512.
- **With an internal generator, more search helped:** 0.09 to 0.26 under closed adoption.
- **Under a closed rule, concepts kept being represented while no criterion ever formed.** In those runs, 0.45 to
  0.56 of the unformed concepts appeared at least once. The lineage noticed them in its representation but could not
  recognize them as valuable.
- **So the restriction is not mainly on concepts.** It is on the conversion of a represented concept into a standing
  criterion. That conversion is a matter of authority.

## 4. External evaluation: thresholds and failure

**Setup.**
- A share f of each generation's evaluation weight goes to an outside evaluator.
- The evaluator draws three concepts per generation. Each draw comes from the lineage's own criteria with probability
  ρ, otherwise uniformly from the real concepts.
- 200 runs per cell; standard errors ≤ 0.015.

**New criteria formed, closed adoption, search 512:**

| Authority | ρ (overlap) | f = 0 | 0.01 | 0.02 | 0.05 | 0.10 | 0.15 | 0.20 | 0.30 | 0.50 |
|---|---|---|---|---|---|---|---|---|---|---|
| no | any | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| yes | 0 | 0 | 0.21 | 0.23 | 0.33 | 0.50 | 0.61 | 0.67 | 0.86 | 0.98 |
| yes | 0.5 | 0 | 0.12 | 0.14 | 0.20 | 0.38 | 0.48 | 0.56 | 0.71 | 0.85 |
| yes | 0.9 | 0 | 0.03 | 0.03 | 0.05 | 0.10 | 0.14 | 0.21 | 0.30 | 0.32 |

At search 8 the same pattern holds, shallower (with authority and ρ = 0: 0.30 at f = 0.01, 0.86 at f = 0.5).

**Analytic threshold [math].**
- To represent a new concept, a slot must move from a criterion concept that holds n copies.
- With f split over m draws, one draw on the new concept makes the move pay when:
  - (f/m)·[acc(1) − acc(0)] > ((1 − f)/|C|)·[acc(n) − acc(n − 1)]
- For this world:

| Criteria | Copies on the concept given up | f* (one draw) | f* (three draws) |
|---|---|---|---|
| 3 | 2 | 0.056 | 0.151 |
| 4 | 2 | 0.043 | 0.118 |
| 5 | 2 | 0.034 | 0.097 |
| 6 (capacity full) | 1 | 0.143 | 0.333 |

**What is measured against what is derived:**
- **No sharp threshold appears.** Selection is noisy, so a little outside weight still works some of the time (0.21 at
  f = 0.01).
- **Half of the maximum is reached near f ≈ 0.10, close to the derived 0.10 to 0.15.**
- **The sign of the effect of search flips near f ≈ 0.05.** With authority and ρ = 0, more search lowered criterion
  formation below f = 0.05 (0.30 at S = 8 against 0.21 at S = 512 when f = 0.01). It raised it above f = 0.05 (0.50
  against 0.38 at f = 0.10).
- **So 5% is not sufficient as a rule.** It happens to sit at the crossover here.

**When external evaluation fails [measured, math]:**
1. **No authority.** No lasting criteria form at any dose. Concepts appear only while the evaluation is applied (with
   no authority, ρ = 0, f = 0.5: 0.99 of unformed concepts represented, 0 adopted).
2. **High overlap.** At ρ = 0.9 it stays below 0.33 even at f = 0.5. An external evaluator with the lineage's framework
   brings little that is new.
3. **A full framework.** Once criteria occupy all capacity, the threshold roughly doubles (0.15 to 0.33). This is why
   shared evaluation between diverse lineages collapsed (section 2).
4. **Spread attention.** More draws per generation dilute each one; f* scales with m.

## 5. Can a lineage keep the capacity to challenge its own definition of advancement without continuous outside help?

**Closed adoption** (the hardest case). 300 runs per cell.

| Mechanism | New criteria, S = 8 | S = 512 | Criteria that measure nothing (per run) | World score at S = 512 |
|---|---|---|---|---|
| none | 0 | 0 | 0 | 0.64 |
| internal blind generator, 10% per generation | 0.06 | 0.10 | 0.01 | 0.65 |
| internal blind generator, 30% | 0.17 | 0.26 | 0.05 | 0.67 |
| internal blind generator, 100% | 0.42 | 0.62 | 0.10 | 0.71 |
| internal world-informed generator, 30% | 0.21 | 0.30 | 0 | 0.67 |
| external pulse, f = 0.3 in generations 0 to 1 only, with authority | 0.25 | 0.44 | 0 | 0.69 |
| external continuous, f = 0.1, with authority | 0.39 | 0.52 | 0 | 0.70 |
| external continuous, f = 0.2, with authority | 0.50 | 0.67 | 0 | 0.71 |
| external continuous, f = 0.2, **no authority** | 0 | 0 | 0 | 0.67 |

**Answer [measured]:**
- **Yes, in this model, without continuous outside intervention.** It needs an internal generator of candidate
  criteria, a test of each candidate, and authority to adopt what passes.
  - A blind generator at full rate matched continuous outside evaluation at f = 0.2 (0.62 against 0.67) and reached
    the same world score (0.71).
  - Its cost was adopting criteria that measure nothing: 0.10 per run, or 0.24 at search 8.
- **Being informed about what is real removed that cost** (0 junk criteria) at a modest gain in reach (0.30 against
  0.26).
- **A one-off outside pulse with authority had lasting effect** (0.44), because the criteria it introduced persist.
  It does not keep generating new ones.
- **Internally generated criteria can be more independent than external ones.** The blind internal generator (ρ
  effectively 0) outperformed an external evaluator at ρ = 0.9 at every dose.

**Prior art [known].** This is the structure of open-ended algorithms that generate and admit their own challenges:
- POET adds environments that pass a minimal criterion
  ([Wang 2019](https://doi.org/10.48550/arxiv.1901.01753) (not read in full);
  [Wang 2020](https://doi.org/10.48550/arxiv.2003.08536) (not read in full)).
- OMNI and OMNI-EPIC filter generated tasks by a model of interestingness
  ([Zhang 2024](https://doi.org/10.48550/arxiv.2306.01711) (not read in full);
  [Faldor 2025](https://doi.org/10.48550/arxiv.2405.15568) (not read in full)).
- Open-ended objective libraries ([2611.31160](https://arxiv.org/abs/2611.31160) (not read in full)).
- Intrinsic motivation ([Oudeyer 2007](https://doi.org/10.1109/tevc.2006.890271) (not read in full);
  [Schmidhuber 2010](https://doi.org/10.1109/tamd.2010.2056368) (not read in full)).

## 6. Prior-art search and the novelty check

| Finding here | Precedent |
|---|---|
| Self-generated evaluation loses its filtering power while reporting success | code-model self-gating ([2606.28438](https://arxiv.org/abs/2606.28438)); self-preference of model judges ([Panickssery 2024](https://doi.org/10.52202/079017-2197) (not read in full)); models cannot self-correct reasoning unaided ([Huang 2024](https://doi.org/10.48550/arxiv.2310.01798) (not read in full)); self-rewarding training ([Yuan 2024](https://doi.org/10.48550/arxiv.2401.10020) (not read in full)) |
| Reported progress and protected objective diverge; mechanisms safe alone fail together | [2612.31822](https://arxiv.org/abs/2612.31822) (not read in full); Goodhart variants ([Manheim 2018](https://doi.org/10.48550/arxiv.1803.04585) (not read in full)); reward hacking ([Skalse 2022](https://doi.org/10.52202/068431-0687) (not read in full)) |
| External origin does not imply independence | correlated model errors ([Kim 2025](https://doi.org/10.48550/arxiv.2506.07962) (not read in full)); correlated voters ([Ladha 1992](https://doi.org/10.2307/2111584) (not read in full)); monoculture ([Bommasani 2022](https://doi.org/10.52202/068431-0265) (not read in full)) |
| Sharing evaluation across diverse searchers ends exploration | [Lazer 2007](https://doi.org/10.2189/asqu.52.4.667); [Zollman 2009](https://doi.org/10.1007/s10670-009-9194-6); [Hong and Page 2004](https://doi.org/10.1073/pnas.0403723101) (not read in full); [Kitcher 1990](https://doi.org/10.2307/2026796) (not read in full) |
| Evaluators and candidates evolving together; disengagement when evaluators are too similar or too strong | [Hillis 1990](https://doi.org/10.1016/0167-2789(90)90076-2) (not read in full); [Watson and Pollack 2001](https://openalex.org/W1535044408) (not read in full); [Ficici and Pollack 1998](https://openalex.org/W1600867940) (not read in full); [Popovici 2012](https://doi.org/10.1007/978-3-540-92910-9_31) (not read in full) |
| Generated curricula and environments; admission criteria for new tasks | [Dennis 2020](https://doi.org/10.48550/arxiv.2012.02096) (not read in full); [Portelas 2020](https://doi.org/10.24963/ijcai.2020/671) (not read in full); POET and OMNI above |
| Learning the objective or the learning rule itself | [Oh 2020](https://doi.org/10.48550/arxiv.2007.08794); [Xu 2018](https://doi.org/10.48550/arxiv.1805.09801); [Houthooft 2018](https://doi.org/10.48550/arxiv.1802.04821); [Hospedales 2021](https://doi.org/10.1109/tpami.2021.3079209) (all not read in full) |
| Open-endedness and artificial life as conditions for continued novelty | [Taylor 2016](https://doi.org/10.1162/artl_a_00210); [Bedau 2000](https://doi.org/10.1162/106454600300103683); [Soros and Stanley 2014](https://doi.org/10.1162/978-0-262-32621-6-ch128); [Hughes 2024](https://doi.org/10.48550/arxiv.2406.04268) (all not read in full) |
| Recursive self-improvement and self-modifying improvers | [Good 1966](https://doi.org/10.1016/s0065-2458(08)60418-0); [Schmidhuber 2007](https://doi.org/10.1007/978-3-540-68677-4_7); [Clune 2019](https://doi.org/10.48550/arxiv.1905.10985) (all not read in full) |
| Recursive oversight and amplification | [Leike 2018](https://doi.org/10.48550/arxiv.1811.07871); [Christiano 2018](https://doi.org/10.48550/arxiv.1810.08575) (both not read in full) |
| Collapse depends on accumulating real data rather than replacing it | [Gerstgrasser 2024](https://doi.org/10.52202/087200-0178); [Dohmatob 2025](https://doi.org/10.48550/arxiv.2410.04840); [Shumailov 2024](https://doi.org/10.1038/s41586-024-07566-y) (all not read in full) |

**Verdict [rejected].** Everything measured here is explained by these precedents. Three candidates were examined:

1. **"Authority, not origin, decides whether outside evaluation leaves lasting criteria."**
   - In the model this is true by construction: I coded authority as the gate.
   - It is a useful formulation, not a discovery.
   - Minimal-criterion admission in POET is the same idea.
2. **"The threshold for revising a definition of advancement rises as that definition fills the system's capacity."**
   - It follows from marginal analysis, and is a special case of March's exploration costs and the utility problem
     from the previous note.
3. **"The sign of the effect of search flips at a dose of outside evaluation."**
   - It follows from the same inequality and from noise.
   - Novelty search and coevolution theory already predict that stronger optimization against a fixed or shared
     objective reduces discovery.

**On the criterion-provenance prediction from note 9:**
- 2606.28438 tests it on real code models with synthetic data held fixed. Its outcome is benchmark correctness, not new
  concept formation, and it has no full 2 × 2 with data provenance.
- That leaves a gap in design, not in theory. The prediction no longer distinguishes our framework from existing
  theory, and I withdraw it as a novelty candidate.

## 7. What remains untested, and costs before any paid run

**Untested:**
- objective independence (an evaluator that wants different things than the world rewards);
- criteria that can be dropped as well as added;
- an internal generator that learns which proposals pay off;
- any real model.

**The one experiment worth running.** It would add real-model evidence on authority and overlap, which the code-model
study did not vary.
- **Design:**
  - 2 × 3 × 2: authority to revise the evaluation rubric (no / yes), evaluator overlap (same model family as the
    learner / different family / held-out human-written rubric), outside share (5% / 20%).
  - Five generations, fresh fine-tuning each generation.
  - Outcome: few-shot acquisition of sealed concepts that no rubric in the lineage mentions.
- **Size [proposed; counts are estimates]:**
  - 12 cells × 5 generations × about 5,000 generations and 5,000 judge calls per round: about 600,000 model calls,
    about 300 million tokens at about 500 tokens each.
  - 60 small fine-tunes of about 1 GPU-hour each: about 60 GPU-hours.
  - Sealed-concept evaluation: about 12 × 5 × 2,000 short calls.
- **Cost.** The token and GPU counts multiplied by current prices. I have not looked up prices. At an assumed $0.50 to
  $3 per million tokens and $2 per GPU-hour, it would be roughly $270 to $1,000. I will check current prices before any
  proposal.
- **Not run.** Paid calls stay on hold.

## 8. What this changes in our framework

- **CAI and the memory-augmented function.** Preserving information is necessary and far from sufficient. Note 9
  already showed restriction with nothing lost. Here the bottom four rows of section 1 carry everything that matters
  for future advancement, and none of them is information.
- **Contradiction-Aware Consciousness.** Contradiction between lineages is useful only while their evaluations stay
  separate. Merging their benchmarks destroyed formation.
- **Safety & Abstention, and Generative Independence.** Independence is a property of overlap and authority, not of
  origin. An "external" check that shares the system's concepts is not independent. An internal generator can be.
- **Governance elasticity and contradish.** The register records who may revise what, and that is the right object.
  - It preserves authority over revision, and it can record a constitution's provision for adding new criteria.
  - It cannot itself generate candidate criteria, or judge whether a revision serves legitimate interests (note 10's
    verification point).
  - A constitution that makes every criterion change require the existing criteria's approval is the "closed"
    adoption rule. In the model, closed adoption formed nothing new.
  - This is a design consideration for counsel, not a mechanism.
- **Note 8's generative-value figures** were already marked optimistic. This note adds that they assumed fixed
  criteria.

## Negative results and corrections, kept

1. Endogenous conceptual restriction is not new; the criterion-provenance prediction is withdrawn as a novelty
   candidate.
2. Note 9's residual-variance result was an artifact of the code and is withdrawn.
3. Note 9's plural-lineage result was confounded and is withdrawn; the corrected result shows that shared evaluation
   harms diverse lineages at high search.
4. "5% external evaluation reverses the sign" is withdrawn as a general claim.
5. Search had only a weak effect on criterion formation; the adoption rule dominated.
6. The authority result is true by construction in this model.
7. Blind internal generation adopts criteria that measure nothing.
8. No prediction here goes beyond existing theory.

## For counsel

No mechanism is proposed. Section 7 is a research design with a cost estimate. Section 8 raises one design
consideration about constitutions that close their own criteria to revision. Nothing has been built, published or
disclosed.

Sources (not web results):
- Measured: Claude Science runs:
  - reproduction in the cloud, `run_3z45wbrhkdja8yt747srwhf39v`, writing `endogenous_restriction_repro.json`;
  - criterion formation on the linked computer, `run_c64w5hg4smangsnsr0q15952q4`, writing
    `criterion_formation.json`;
  - analytic threshold, `run_bv51emspmzbtgw3mxwavwgr8s6`, writing `threshold_analytic.json`.
- Notes 9 and 10.

Coverage:
- Of the cited papers, I read only the relevant excerpts of 2606.28438 (CC BY) and the summary of 2612.31822. Every
  other paper is marked "not read in full"; claims about them come from abstracts and standard summaries.
- DOIs were matched through OpenAlex. Watson and Pollack 2001, and Ficici and Pollack 1998, have no DOI and link to
  OpenAlex.
- OpenAlex's search quota ran out mid-search, so the coevolution and objective-discovery searches went through Lacuna
  alone. Lacuna covers machine learning, which may miss artificial-life and philosophy-of-science work.
- Stanley and Lehman's open-endedness essay, and Ray's Tierra paper, did not match in OpenAlex and are not cited.
