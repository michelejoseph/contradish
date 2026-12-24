# The absorption bottleneck: what limits cumulative advancement, and what does not

**CONFIDENTIAL. Local only, pending counsel.** 22 December 2026. The tenth note in the series.

Labels:
- **[math]**: elementary argument given
- **[known]**: in the cited literature
- **[measured]**: run here, offline, on a toy model
- **[proposed]**: hypothesis
- **[rejected]**: a claim this note gives up

## Verdict first

1. **The bottleneck is real, but it is not a property of achievements as such [measured].** It depends on what is
   handed over. Here is what happened when weaker recipients received a stronger originator's achievements and then
   attempted unseen extensions, with no access to the originator:
   - **Answers and executables** (perfect behavioural distillation) gave almost no ability to extend.
   - **A factored framework** (the originator's reusable abstractions) gave full recombinational extension at a
     recipient cost that stayed flat while the originator's cost rose ten-thousandfold.
2. **Transparency matters only for modification [measured].** An opaque framework (abstractions usable as black boxes)
   was as good as a transparent one for recombination and transcendence. It was much worse for changing the inside
   of an abstraction: 0.03 against 0.66 success at the deepest setting.
3. **A method without its outputs does not transfer cheaply [measured].** When the recipient received only the
   discovery method plus stepping-stone tasks, its absorption cost grew roughly exponentially with achievement depth.
   It recovered 1.5 of 6 abstractions at the deepest setting.
4. **Generative value compounded, then stopped [measured].** Across eight generations of equal-budget recipients,
   inheriting every earlier abstraction gave perfect success for five generations, then collapsed to zero. The
   collapse came from the inherited vocabulary growing past what a fixed budget can search, not from loss. Pruning the
   vocabulary delayed some failures and caused others; neither compounded indefinitely.
5. **Preserving a framework obstructs discovery of its inadequacy when it replaces the base vocabulary, not when it
   supplements it [measured, close to by construction].** Section 4 has the numbers.
6. **Novelty [rejected].** Library learning, the utility problem of explanation-based learning, the teacher–student
   capacity gap in distillation, teaching dimension and logical depth jointly explain every result. A narrow candidate
   prediction remains (section 7). I could not show it is absent from the library-learning literature.
7. **Cheap verification does not resolve governance [math, measured].** Checking an answer against a specification
   is cheap and constant. Whether the specification represents legitimate interests is a separate question that no
   check can settle. In the model, a one-point specification accepted a wrong answer every time.

## 1. Four costs, kept apart

| Cost | What it measures | In the model |
|---|---|---|
| **Transmission** | bits to hand the achievement over | answers 288 bits; executables 2,304; source 120–359; framework 40–120 |
| **Verification** | work to check the artifact does what it claims | 64 lookups per function, constant in depth |
| **Absorption** | recipient work to turn the artifact into usable capability | 0 for a framework; 90–918 substring scans for source; 295 → 95,181 evaluations for method + curriculum |
| **Extension** | recipient work to solve genuinely unseen tasks that build on it | measured per task family (section 3) |

**The ordering.** The largest artifact (executables) was the least extendable. The smallest (framework) was the most
extendable. Verification cost was the same for all. Portability, independent verifiability and transfer of capability
come apart, as the brief supposed.

## 2. The model

**The world [measured; toy].** A function is a permutation of 64 values, and programs compose 10 bijective primitives.
- The originator's framework lacks one primitive, *q*.
- Hidden structure: 6 reusable abstractions, each a chunk of *c* primitives (*c* = 2, 3, 4, 6), drawn without *q*.

**The originator.** It discovers the 6 abstractions through stepping-stone tasks, then produces 6 headline
achievements, each a composition of 3 abstractions (3*c* = 6 to 18 primitives). I simulated the originator as
succeeding and charged it the exhaustive search cost, 110 to 1,111,110 evaluations as *c* rises.

**Recipients.**
- Each gets 20,000 evaluations: a breadth-first search over its alphabet, deduplicated.
- No access to the originator.
- 4 worlds per *c*, 8 tasks per family.

**What each recipient received:**

| Code | Received | Corresponds to |
|---|---|---|
| R0 | nothing (primitives only) | independent discovery |
| R2 | headline functions as callable black boxes | answers / executables / perfect behavioural distillation |
| R3 | headline programs as source; extracts repeated fragments itself | demonstrations with explanations |
| R4o | the framework as black boxes, plus primitives | opaque alternative representation |
| R4 | the framework transparent: after half its budget, it searches one-edit variants of each abstraction | explanation of the framework's internals |
| R5 | the framework plus the originator's vocabulary only (no *q*) | preserved conceptual framework |
| R5f | R5 for half the budget, then all primitives | framework preserved, with fallback |
| R6 | the discovery method plus the stepping-stone tasks; builds its own library with its own budget | transfer of the discovery method |

**Extension families (never seen, harder than or orthogonal to the achievements):**
- **E1 recombine:** new compositions of three abstractions.
- **E2 modify:** an abstraction with one inner primitive changed, composed with another.
- **E3 transcend:** two abstractions joined by *q*, which the originator's framework lacks.
- **E4 new abstraction:** an abstraction composed with a new chunk the originator never formed.

## 3. Results

**Success rate** (columns: abstraction length *c* = 2, 3, 4, 6; headline achievement length 6, 9, 12, 18):

| Recipient | E1 recombine | E2 modify | E3 transcend | E4 new abstraction |
|---|---|---|---|---|
| R0 primitives | 0.03 / 0 / 0 / 0 | 1.00 / 0.28 / 0.03 / 0 | 0.31 / 0 / 0 / 0 | 1.00 / 0.12 / 0.12 / 0 |
| R2 executables | 0.03 / 0 / 0 / 0 | 0.69 / 0.22 / 0.03 / 0 | 0 / 0 / 0 / 0 | 0.62 / 0 / 0.09 / 0 |
| R3 source fragments | 0.47 / 0.84 / 0.22 / 0.75 | 0.81 / 0.50 / 0.06 / 0.06 | 0.53 / 0.78 / 0.53 / 0.84 | 0.75 / 0.12 / 0.19 / 0.03 |
| R4o framework, opaque | 1 / 1 / 1 / 1 | 1.00 / 0.50 / 0.22 / 0.03 | 1 / 1 / 1 / 1 | 1.00 / 0.19 / 0.25 / 0 |
| R4 framework, transparent | 1 / 1 / 1 / 1 | 1.00 / 0.84 / 0.69 / 0.66 | 1 / 1 / 1 / 1 | 1.00 / 0.22 / 0.25 / 0 |
| R5 vocabulary only, no *q* | 1 / 1 / 1 / 1 | 1.00 / 0.59 / 0.22 / 0.03 | 0 / 0 / 0 / 0 | 1.00 / 0.34 / 0.25 / 0 |
| R5f vocabulary, then fallback | 1 / 1 / 1 / 1 | 1.00 / 0.38 / 0.19 / 0.03 | 1 / 1 / 1 / 1 | 1.00 / 0.06 / 0.25 / 0 |
| R6 method + curriculum | 1 / 1 / 1 / 0 | 1.00 / 0.84 / 0.69 / 0.03 | 1 / 1 / 1 / 0.03 | 1.00 / 0.22 / 0.25 / 0 |

**Recombination cost** (median evaluations when solved):

| Recipient | c = 2 | c = 3 | c = 4 | c = 6 |
|---|---|---|---|---|
| R4o framework | 3,101 | 3,101 | 3,560 | 3,623 |
| R3 source fragments | 4,409 | 4,233 | 5,339 | 7,933 |
| Originator's own discovery cost | 110 | 1,110 | 11,110 | 1,111,110 |

R6's absorption cost was 295, 2,647, 21,195 and 95,181 evaluations, and its learned library held 6, 6, 6 and 1.5 of
6 abstractions.

**What this answers:**
- **Can a more capable intelligence produce more sophisticated achievements that a weaker one can absorb and extend
  at bounded cost? Yes, for recombination, when the achievement comes as its reusable parts.** Recipient cost rose
  17% while originator cost rose 10,000-fold.
- **Not as answers or behaviour.** R2 had perfect behavioural copies and still failed to extend (E1 at most 0.03).
  The extra black boxes also enlarged its search and lowered E4 success at c = 2 (0.62 against 1.00).
- **Modification needs transparency**, and its cost grows with abstraction length.
- **A new abstraction the originator never formed** was out of reach for every recipient once it was longer than the
  recipient's budget allowed (c ≥ 3). No inherited representation helped there.
- **Transferring the method alone works only while each stepping stone is within the recipient's own budget.** That
  is the cleanest form of the absorption bottleneck here.

## 4. Preservation, reproduction, transfer, extension, transcendence

| Property | Satisfied by | Failed by |
|---|---|---|
| Preservation (the achievement survives intact) | every artifact | none |
| Reproduction (the recipient can regenerate the achievement) | framework, method within budget | answers alone |
| Transfer (the recipient can use it in new combinations) | framework, source with luck | answers, executables |
| Extension by modification | transparent framework | opaque framework, executables |
| Transcendence (going beyond the originator's framework) | framework plus the full base vocabulary | framework replacing the base vocabulary |

**Does preserving the framework obstruct discovery of its inadequacies?**
- **Replacing the base vocabulary (R5): yes, completely.** E3 success was 0 at every depth. This is close to true by
  construction: it shows only that obstruction is total when the framework becomes the recipient's whole language.
- **Supplementing it (R4o): no.** E3 success was 1.00.
- **Preserved with fallback (R5f):** it found *q* only after spending its first phase. Median cost was 13,135 to
  13,595 evaluations, against 3,135 to 3,595 for R4o, about four times as much. The excess is the budget spent inside
  the framework before abandoning it, so its size is set by the fallback rule, not discovered.
- **The real finding:** obstruction depends on whether inheritance retains access to the layer beneath the framework.
- **A cost cuts the other way.** On E4 at c = 3, the narrower vocabulary of R5 searched better (0.34 against 0.19),
  because it had fewer items. Keeping the base layer is not free.

## 5. Does generative value compound?

**Setup [measured].**
- Eight generations, each a recipient with 6,000 evaluations.
- Each generation must form 16 concepts. Each concept composes one concept from the previous level with one from any
  lower level.
- Two worlds: lower levels drawn uniformly, or recency-weighted (70% from the previous level).
- Mean primitive length by generation 8: 34.5 (uniform world) and 133.8 (recency world).

**Share of the generation's concepts formed:**

| World | Inheritance | g1 | g2 | g3 | g4 | g5 | g6 | g7 | g8 |
|---|---|---|---|---|---|---|---|---|---|
| recency | cumulative | 1 | 1 | 1 | 1 | 1 | 0.12 | 0 | 0 |
| recency | last two levels | 1 | 1 | 1 | 0.96 | 0.81 | 0.56 | 0.33 | 0.10 |
| recency | last level | 1 | 1 | 0.92 | 0.85 | 0.60 | 0.33 | 0.12 | 0 |
| recency | answers only | 1 | 0.71 | 0.04 | 0 | 0 | 0 | 0 | 0 |
| uniform | cumulative | 1 | 1 | 1 | 1 | 1 | 0.48 | 0.06 | 0.02 |
| uniform | last two levels | 1 | 1 | 1 | 0.73 | 0.35 | 0.21 | 0.06 | 0 |
| uniform | last level | 1 | 1 | 0.88 | 0.54 | 0.21 | 0.04 | 0 | 0 |
| uniform | answers only | 1 | 0.77 | 0.23 | 0.02 | 0 | 0 | 0 | 0 |

**Reading:**
- **Compounding happened.** By generation 5, equal-budget recipients formed concepts 12 to 26 primitives long. That
  is far beyond what any of them could find from primitives (answers-only had failed by generation 3).
- **Then absorption stopped it.** The cumulative vocabulary reached 74 items at generation 5 and 90 at generation 6.
  A two-step search over 90 items needs 8,100 evaluations, more than the 6,000 available, so the collapse came on
  schedule [math]. Nothing was lost; the inheritance grew too large to use.
- **Which pruning wins depends on the world.** When the world reuses recent concepts, pruning wins after the
  collapse. When it reuses old ones, cumulative inheritance wins until it collapses. No universal law appears.
- **What would sustain compounding [proposed, untested here]:** recompressing the inherited library each
  generation, so that the vocabulary stays within budget while depth keeps growing.

## 6. Cheap verification is not governance

**[measured]** For one fixed target, the recipient's framework search accepted the first candidate matching a
specification of *k* points:

| Spec points | 1 | 2 | 4 | 8 | 16 | 64 |
|---|---|---|---|---|---|---|
| Share of accepted answers that were wrong | 1.00 | 0.50 | 0 | 0 | 0 | 0 |

Here a specification of four points was enough, because this function space is sparse. The general point does not
depend on that [math]:
- Verification establishes that the artifact meets the specification. It cannot establish that the specification
  (the premises, the objective, what was left out) is the right one for the people affected.
- Checking a proof is cheap. Checking that its premises encode legitimate interests is not a computation over the
  proof at all. It needs those whose interests are at stake, or an authority entitled to speak for them.
- Delegated computation and probabilistically checkable proofs make the first kind of check nearly free
  ([Babai 1991](https://doi.org/10.1145/103418.103428) (not read in full);
  [Goldwasser 2015](https://doi.org/10.1145/2699436) (not read in full)).
- Debate and reward modelling address the second only by asking humans to judge
  ([Irving 2018](https://doi.org/10.48550/arxiv.1805.00899) (not read in full);
  [Leike 2018](https://doi.org/10.48550/arxiv.1811.07871) (not read in full)).
- For contradish, this is the distinction between verifying that an act was signed by an entitled party and
  deciding whether the constitution grants the right entitlements. The register does the first and cannot do the
  second.

## 7. Prior art and the novelty check

| Result here | Already explained by |
|---|---|
| A framework of reusable abstractions makes extension cheap and bounded | library learning: [Ellis 2021](https://doi.org/10.1145/3453483.3454080) (DreamCoder) (not read in full); [Bowers 2023](https://doi.org/10.1145/3571234) (Stitch) (not read in full) |
| Answers and behaviour transfer little capability | logical depth: [Bennett 1988](https://openalex.org/W7249193779) (not read in full); proof systems where short proofs are hard to find: [Cook and Reckhow 1979](https://doi.org/10.2307/2273702) (not read in full) |
| Students learn poorly from much stronger teachers; intermediate teachers help | [Mirzadeh 2020](https://doi.org/10.1609/aaai.v34i04.5963) (not read in full); [Cho 2019](https://doi.org/10.1109/iccv.2019.00489) (not read in full); distillation: [Hinton 2015](https://doi.org/10.48550/arxiv.1503.02531) (not read in full) |
| The right examples and order make learning cheap | teaching dimension: [Goldman and Kearns 1995](https://doi.org/10.1006/jcss.1995.1003) (not read in full); machine teaching: [Zhu 2015](https://doi.org/10.1609/aaai.v29i1.9761) (not read in full); curriculum: [Bengio 2009](https://doi.org/10.1145/1553374.1553380) (not read in full) |
| Growing inherited vocabulary eventually slows search | the utility problem: [Minton 1990](https://doi.org/10.1016/0004-3702(90)90059-9) (not read in full) |
| Transferring a learning method | meta-learning: [Finn 2017](https://doi.org/10.48550/arxiv.1703.03400) (not read in full) |
| Cumulative advancement needs faithful transmission, and can be lost | cumulative culture: [Tennie 2009](https://doi.org/10.1098/rstb.2009.0052) (not read in full); [Henrich 2004](https://doi.org/10.2307/4128416) (not read in full) |
| Each generation needs more training to reach the frontier | the burden of knowledge: [Jones 2008](https://doi.org/10.1111/j.1467-937x.2008.00531.x) (not read in full); [Bloom 2020](https://doi.org/10.1257/aer.20180338) (not read in full) |
| The opposite direction: weak supervisors and strong students | [Burns 2023](https://doi.org/10.48550/arxiv.2312.09390) (not read in full) |

**Verdict [rejected].** "Absorption is a fundamental limit on cumulative advancement" is not supported as a general
law. Where the bottleneck appears, existing theory predicts it.

**Narrow candidate [proposed].** Three claims that could be tested on real systems:
- Hold the recipient fixed and give it the originator's achievements in a factored form. Then extension cost is
  independent of originator capability for recombination, and grows with abstraction length for modification only
  when the framework is transparent.
- Inherited frameworks obstruct transcendence if and only if they replace the recipient's access to the layer
  beneath them.
- Under cumulative inheritance with a fixed budget, compounding halts at the generation where vocabulary size raised
  to the composition depth exceeds the budget, unless the library is recompressed.

Each part is implied by library-learning practice and the utility problem, but I found no paper that tests them
together as a weak-recipient transfer experiment. I have not searched for such a paper systematically, and it should
be searched before any claim of novelty.

## 8. Design for real models [proposed; not run]

**Originator:** a strong model solves a set of hard tasks in a formal domain with exact checking, such as
program-synthesis or competition-mathematics problems ([Hendrycks 2021](https://doi.org/10.48550/arxiv.2103.03874)
(not read in full)).

**Recipient:** a weaker model under a fixed token or compute budget. It receives one of six artifact types:
- final answers;
- worked solutions;
- a distilled checkpoint;
- an extracted library of lemmas or functions, opaque or with source;
- the discovery prompt or method;
- nothing.

**Tests:** held-out extensions in the four families: recombine, modify, transcend (needing a tool or lemma withheld
from the originator), and new abstraction.

**What would refute the narrow claim:**
- recipient cost on recombination rises with originator strength when the factored library is held fixed;
- opacity hurts recombination as much as modification;
- vocabulary-replacing inheritance does not lower transcendence relative to supplementing inheritance.

Cost to be estimated before any run. This needs paid calls, which stay on hold.

## 9. Integration with the series

- **The previous note** found that inherited evaluation criteria restrict concept formation. This one finds that
  inherited vocabulary restricts transcendence only when it replaces the base layer. Together:
  - what a successor inherits should keep the layer beneath the framework;
  - its criteria should include some it did not write.
- **Generative value:**
  - note 8 modelled generative value as compounding;
  - this note tested that, and compounding stopped for absorption reasons within five generations;
  - the eighth note's generative-value figures assumed constant absorption, which these results contradict;
  - they should be treated as optimistic.
- **Compression and CAI:**
  - a factored framework is a compression that raises accessibility for successors;
  - an opaque one compresses further but blocks modification;
  - CAI's attainable/accessible distinction fits this well;
  - the governing variable is grain and access to lower layers, not information quantity.
- **Governance elasticity and contradish:**
  - a verifiable artifact does not give a successor the capability to correct or replace it;
  - the earlier replaceability analysis should require that contradish's decision semantics be handed over as a
    factored, transparent specification, not only as passing conformance vectors;
  - the conformance vectors check outputs, which is R2 here.

## Negative results, kept

1. The general bottleneck claim is rejected; existing theory explains the results.
2. Answers and perfect behavioural copies did not transfer extension capability, and enlarged search.
3. Source with automatic fragment extraction was erratic (E1 0.22 to 0.84).
4. Method transfer failed once stepping stones exceeded the recipient's budget.
5. No artifact helped form a genuinely new abstraction beyond the recipient's budget.
6. Compounding stopped within five generations under every inheritance rule tested.
7. The framework-replacement result is close to true by construction.
8. The fallback cost reflects the fallback rule, not a discovered quantity.
9. Note 8's generative-value figures are now marked optimistic.

## For counsel

Nothing here is a mechanism. Section 8 is a research design. Nothing has been built, published or disclosed.

Sources (not web results):
- Measured: Claude Science runs on the linked computer:
  - `run_v9wjjappme3r371q5z52fxrsvg`, writing `extension.json`;
  - `run_2bp8mhd3cjhmg2qzb97zezpd13`, writing `compounding.json`;
  - `run_tx6hr8d1m0a3x46d1zcth1edj3`, writing `spec_check.json`.
- Earlier notes 1 to 9.

Coverage:
- Every paper cited is marked "not read in full"; claims about them come from abstracts and their standard
  summaries.
- DOIs were matched through OpenAlex. Bennett 1988 has no DOI and links to OpenAlex.
- Polanyi's *The Tacit Dimension*, Collins on tacit knowledge, and Krakovna's specification-gaming list did not match
  in OpenAlex and are not cited.
- The originator was simulated as succeeding and charged its search cost; it did not actually search.
