# Shared governance without conceptual convergence, and the navigation results completed

**CONFIDENTIAL. Local only, pending counsel.** 22 December 2026. The fourteenth note in the series.

Labels:
- **[math]**: elementary argument given
- **[known]**: in the cited literature
- **[measured]**: run here, offline, on a toy model
- **[proposed]**: a hypothesis
- **[rejected]**: a claim this note gives up

## Verdict first

1. **The navigation predictor is finished, and the remaining error is model misspecification [measured].**
   - **Inherited tasks** (4,608): r = 0.986, task-level Brier score 0.035.
   - **Novel tasks:** the predictor under-predicted success (0.51 against 0.62 under flat inheritance). A direct test
     traced this to search order: the alphabet listed primitives first.
   - **Order test** (200 three-primitive targets, budget 10,000): primitives first 0.735; random order 0.515; library
     first 0.445. The predictor assumes random order.
   - **Verdict on navigation [rejected].** Conventional search theory explains the combined effects without remainder:
     algorithmic probability, library learning and hierarchical planning.
2. **Shared governance infrastructure need not cause convergence [measured].** At search 512, against 0.58 for
   isolated lineages:

   | Shared | New concepts formed |
   |---|---|
   | register of verified achievements (agreement about what happened) | 0.58 |
   | common substantive criteria (agreement about what it means) | 0.002 |
   | a pluralist constitution (each party's own criteria, reserved exploration, own mechanism for proposing new criteria) | 0.92 |
   | common criteria with the same pluralist protections | 0.86 |

   So a constitution can protect pluralism, and in the model it did, even when combined with common criteria.
3. **Novelty [rejected].** The pattern is predicted by:
   - procedural agreement without shared comprehensive doctrine;
   - modular design rules;
   - the end-to-end principle;
   - state-machine replication;
   - polycentric governance;
   - federated multi-task learning;
   - scientific pluralism (section 4).
4. **Engineering implications for Contradish** are in section 5. Contradish's current design already separates the
   three agreements. Its cross-organization protocol already shares only what happened and who may commit to what.

## Part A. Navigation, completed

**Three things that are often conflated [measured]:**

| Effect | What it does | Evidence here |
|---|---|---|
| **Prioritizing existing paths** | changes the order of search; reach unchanged | domain routing (note 12): same depth, smaller alphabet; 0.28 against 0 at generation 8 |
| **Shortening paths through abstractions** | reduces the depth at which a target appears | domain-0 library: own-region targets moved from beyond depth 3 to depth 2 |
| **Expanding practical reachability under fixed resources** | the set found within budget | own-region success went from 0 (primitives only, any budget) to 1.00 at budget 3,000 |

**One abstraction, two regions [measured].** Domain 0's library (levels 1 to 4), 3 worlds:

| Budget | 300 | 1,000 | 3,000 | 10,000 | 30,000 |
|---|---|---|---|---|---|
| own region, primitives only | 0 | 0 | 0 | 0 | 0 |
| own region, with library | 0.11 | 0.39 | 1.00 | 1.00 | 1.00 |
| new three-primitive tasks, primitives only | 0.28 | 0.98 | 1.00 | 1.00 | 1.00 |
| new three-primitive tasks, with library | 0.15 | 0.22 | 0.35 | 0.83 | 1.00 |
| other domains, either | 0 | 0 | 0 | 0 | 0 |

The same library made one region reachable and made primitive-level discovery up to four times costlier. The cost
vanished at large budgets. This is prior-mass dilution (the utility problem), and the predictor captured it (mean
absolute error 0.062).

**Three routes to discovery [measured].** Level-5 targets, 3 worlds:

| Discovery through | Alphabet | Budget 1,000 | 6,000 | 30,000 |
|---|---|---|---|---|
| primitives only | 10 | 0.01 | 0.01 | 0.01 |
| inherited abstractions as given (level 4 only) | 34 | 0.39 | 0.56 | 0.76 |
| abstractions revised by unfolding into their parts | 63 | 0.26 | 0.74 | 0.82 |
| full archive of all levels | 106 | 0.11 | 0.28 | 1.00 |

**The best grain of inheritance grows with budget.** A small vocabulary wins at low budget, an unfolded one at middle
budget, the full archive at high budget. This follows from search cost ∝ |A|^depth.

**Representations against criteria as optimization strength rises.** Combining this with note 13:
- **Inherited representations.** Their cost falls as budget rises: more of the vocabulary becomes affordable. Their
  benefit for any fixed target also vanishes once primitive search can reach it. The marginal effect goes to zero
  from either side.
- **Inherited or shared criteria.** Their cost rises with selection strength, through purging of nearly neutral
  variation.
- **Both are conventional.** The first is universal-search cost accounting. The second is selection theory. The
  interaction is the sum of the two; I found no term left over.

## Part B. Shared governance infrastructure

### 1. Seven things that can be shared, and three agreements

| Shared | Agreement it creates | Implemented in the model as |
|---|---|---|
| evidence | what happened (precision) | pooled measurement samples |
| achievements | what happened (content) | the partner's recorded solution, verifiable, admissible only if it wins under the receiver's own criteria |
| verification procedures | what happened (how it is checked) | common to all arms with a register: every recorded solution is checked the same way |
| authority rules | who may change what | the constitution's protections (below) |
| evaluation criteria | what it means | the partner's criteria added to one's own |
| objectives | what should happen next | the partner's criteria at weight 0.25 |
| conceptual frameworks | which concepts one starts with | both lineages start with the same concepts |

The **pluralist constitution** consists of three procedural guarantees:
- each party evaluates by its own criteria;
- each keeps one representation slot reserved for exploration;
- each keeps its own mechanism for proposing new criteria, adopted only if it represents them.

It prescribes no substantive objective.

### 2. Results

[measured] 300 runs per cell; standard errors ≤ 0.02.

**New concepts formed:**

| Arrangement | S = 1 | 8 | 64 | 512 |
|---|---|---|---|---|
| isolated | 0.37 | 0.64 | 0.67 | 0.58 |
| register of verified achievements only | 0.36 | 0.60 | 0.66 | 0.58 |
| register + shared measurement samples | 0.30 | 0.57 | 0.53 | 0.35 |
| register + pluralist constitution | 0.94 | 0.95 | 0.94 | 0.92 |
| common criteria + register (substantive constitution) | 0.30 | 0.30 | 0.06 | 0.002 |
| common criteria + pluralist protections | 0.91 | 0.93 | 0.89 | 0.86 |
| register + shared objective (weight 0.25) | 0.37 | 0.44 | 0.31 | 0.13 |
| register + shared starting framework | 0.21 | 0.57 | 0.66 | 0.57 |
| isolated, shared starting framework | 0.37 | 0.65 | 0.68 | 0.60 |

**Overlap of the two parties' criteria at S = 512** (1 = identical):
- isolated 0.33; register 0.34;
- pluralist constitution 0.68;
- common criteria 1.00; common criteria with protections 0.98;
- shared objective 0.92.

**Joint capability at S = 512** (what the pair can do when each can verify and rely on the other's record):
- isolated 0.770; register 0.769;
- pluralist 0.763;
- common criteria 0.714.

**Individual capability at S = 512:**
- isolated 0.676;
- pluralist 0.690;
- common criteria 0.714, the highest.

**Reading:**
1. **Agreement about what happened costs no independence.** A register of verified achievements left discovery and
   overlap where isolation left them. The parties can rely on each other's records while keeping their own
   interpretations.
2. **Agreement about what it means is what converges.** Common criteria drove criteria overlap to 1.00 and discovery
   to 0.002. Agreement about what should happen next (a shared objective) did the same, more mildly.
3. **Higher precision in shared evidence reduced exploration (0.35) without convergence** (overlap 0.20). It does so
   through stronger selection, as in note 13. This concerns evidence used to select, not records of acts. Records of
   what happened should be as accurate as possible.
4. **A constitution need not converge.**
   - The pluralist constitution raised discovery to 0.92 to 0.95 at every strength.
   - It kept criteria partly independent (0.68).
   - Its higher overlap than isolation came from both parties discovering the same new concepts, not from either
     adopting the other's.
   - It cost a little joint capability at low strength (0.726 against 0.756 at S = 1), the price of reserved
     exploration, and almost none at high strength.
5. **Protections rescue even common criteria** (0.86). The reserved slot is exempt from purging, so this is close to
   true by construction. The model shows the size of the effect, not its existence.
6. **Diversity of interpretation gave the best joint capability.** Two parties judging differently covered more
   between them (0.770) than two judging alike (0.714). Common criteria maximize each party's measured score and
   minimize what the pair can do together.
7. **A shared starting framework costs little once lineages search freely.** It cost a lot at very low strength (0.21
   against 0.37 with a register). That loss comes from duplicated effort, not from the register.

### 3. Which shared constraints necessarily restrict discovery

| Constraint | Restricts independent discovery? | Why |
|---|---|---|
| records of acts and achievements, verifiable by all | no | they change what each party can rely on, not what it values |
| common verification procedure | no | it fixes how a fact is checked, not what follows from it |
| authority rules (who may change what) | no, if procedural | they settle standing, not substance |
| common evaluation criteria | yes, increasingly with optimization strength | they fill each party's evaluative capacity and purge unrewarded variation |
| common objectives | yes, more mildly | the same mechanism, weighted |
| guarantees of independent evaluation, reserved exploration and own criterion generation | the reverse: they protect it | they keep capacity outside any common criterion |

## 4. Prior art and the novelty check

| Finding | Precedent |
|---|---|
| Procedural agreement can coexist with disagreement about comprehensive values | [Rawls 1987](https://doi.org/10.1093/ojls/7.1.1) (overlapping consensus) (not read in full) |
| Shared interfaces (design rules) let modules innovate independently | [Baldwin and Clark 2000](https://doi.org/10.7551/mitpress/2366.001.0001) (not read in full) |
| Keep the shared core minimal; put meaning at the endpoints | [Saltzer, Reed and Clark 1984](https://doi.org/10.1145/357401.357402); [Clark 1988](https://doi.org/10.1145/52324.52336); both not read in full |
| Agree on the log of events; let each replica's application interpret it | [Schneider 1990](https://doi.org/10.1145/98163.98167); [Lamport 1998](https://doi.org/10.1145/279227.279229); [Lamport, Shostak and Pease 1982](https://doi.org/10.1145/357172.357176); all not read in full |
| Polycentric governance: many centres under shared rules, without one substantive authority | [Ostrom 1990](https://doi.org/10.1017/cbo9780511807763); [Ostrom 2010](https://doi.org/10.5040/9781666993905.ch-6); both not read in full |
| Federated learning: averaging one shared model converges participants; multi-task variants share information while keeping separate objectives | [McMahan 2016](https://doi.org/10.48550/arxiv.1602.05629); [Smith 2017](https://doi.org/10.48550/arxiv.1705.10467); both not read in full |
| Scientific pluralism: multiple systems of practice under shared standards of evidence | [Kellert, Longino and Waters 2006](https://openalex.org/W1491011873); [Chang 2012](https://doi.org/10.1007/978-94-007-3932-1); [Longino 1990](https://doi.org/10.1515/9780691209753); all not read in full |
| Collective intelligence; connectivity and diversity | [Woolley 2010](https://doi.org/10.1126/science.1193147); Lazer and Friedman; Zollman; Hong and Page (note 13); all not read in full |
| Open-ended learning with independent challenge generation | POET, OMNI (note 11) |

**Verdict [rejected].** I sought one precise, falsifiable prediction these theories do not make. The closest candidate:
> Shared infrastructure that carries only agreement about what happened has zero effect on independent discovery at
> every optimization strength. Shared criteria have a negative effect that grows with optimization strength.
> Procedural protections of independent evaluation cancel most of it.

Each part follows from the precedents above together with notes 11 and 13. The end-to-end principle and state-machine
replication predict the first part. Selection theory predicts the second. The third is close to true by construction.
I make no novelty claim.

## 5. Engineering implications for Contradish

These are design considerations for counsel and the roadmap. Nothing here is implemented, and no new mechanism is
proposed.

1. **Keep the shared layer at "what happened" and "who may change what".**
   - The receipt checker already separates three things: facts and their standing (`changes`, `standing`); what they
     mean under this register's policy (`warranted`); what the system did next (`system_decision`, `verdict`)
     (`contradish/receipt_check.py`, `derive`).
   - This matches the three agreements, and should be kept as an explicit design rule.
2. **Cross-organization reliance should import facts and attributed verdicts, never policy.**
   - The organization protocol publishes only who may commit to what, and receivers check signed commitments (docs/ORG.md).
   - In the model, importing a partner's criteria converged the parties. Sharing verified records did not.
   - The rule this suggests: when register B relies on register A, A's verdict enters B only as a fact attributed to A
     ("A's policy warranted X"). It is never an input to B's own warranted computation.
   - I have not checked docs/COMPOSE.md or docs/INTEROP.md against this rule. That is the next step.
3. **The floor should stay procedural.** The six floor protections (separate ledger, no party ledger, closable, no
   document rules, bounded power, checkable) prescribe no substantive objective. In the model, procedural protections
   of independent evaluation preserved discovery even under common criteria.
   - If the floor is ever extended, the model suggests additions of the same kind: each party's right to evaluate
     under its own policy and to revise it by its own procedure.
   - It does not suggest common substantive rules. Counsel review applies.
4. **Accuracy of records is not the same as precision of shared evaluation.** Records of what happened should be as
   precise as possible. The cost seen in the model came from pooling the evidence that drives selection, which a
   register of acts does not do.
5. **Joint capability favours difference.** The model's pair did best together when each judged by its own lights and
   relied on the other's verified records. That is the business case for a standing layer that does not standardize
   policies: it lets institutions cooperate without becoming alike.

## Negative results, kept

1. Navigation: no novelty; the novel-task residual is search-order misspecification, confirmed by a direct test.
2. Governance: no novelty; the pattern follows from established theory.
3. The pluralist constitution's benefit is close to true by construction (the reserved slot), and it costs some joint
   capability at low strength.
4. Shared measurement precision reduced exploration.
5. "Joint capability" assumes each party can verify and use the other's record. That is defined, not measured.

Sources (not web results):
- Measured: Claude Science runs on the linked computer:
  - `run_afw6cksbc49smdcahvfx1vy0nx`, writing `predictor_regions_revision.json`;
  - `run_76bvsqgmd5pyqvsfv6zrcegtzd`, writing `order_test.json`;
  - `run_2en8hwc58hxnqye75jsv3f4n48`, writing `shared_infrastructure.json`.
- Contradish files read: `contradish/receipt_check.py` (lines 337 to 483); docs/ORG.md (first 40 lines).
- Notes 11 to 13.

Coverage:
- All papers are marked "not read in full"; claims come from abstracts and standard summaries.
- DOIs were matched through OpenAlex. Kellert, Longino and Waters has no DOI and links to OpenAlex.
- The Ostrom 2010 and Clark 1988 matches were partial; title, authors and year agree.
