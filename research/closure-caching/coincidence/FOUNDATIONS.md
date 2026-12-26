# Does the nested-frontier obstruction say anything foundational?

An assessment of the closure-caching line (`NESTED.md`, `RECTANGLE.md` and earlier notes) and of CAI's premises, against the question you posed:
- **The question.** Are there fundamental limits on a system's ability to restructure its representations while preserving computational accessibility, decision-making, efficient verification and authority?
- **The standard.** A result that would change an existing understanding of computation.

Status tags as before: **Proved**, **Certified** (exact computation), **Observed**, **Open**, **Classical**. I read none of the cited papers in full. DOIs were checked with Crossref.

## 0. The answer in brief

1. **The obstruction is indirection, not linear algebra (Proved).**
   - The nested-frontier phenomenon (gating, the exponential adaptive/non-adaptive gap, the failure of Alon–Füredi) appears exactly when inner content is addressed *relative* to outer content.
   - With absolute addressing, identification complexity is an exact direct sum of the levels' complexities, adaptively and non-adaptively. Nested *subsets* are the canonical example: there the adaptivity gap stays at h/⌈log₂(h+1)⌉ however many elements there are.
   - With pure relative addressing it is tree search. Nested flag cells sit in between, and Theorem 1.2 of `RECTANGLE.md` says exactly where.
2. **It does generalize beyond subspaces, but into established theory.**
   - Indirection is pointer chasing. Its cost under adaptivity limits is the classical rounds-of-interaction theory ([Nisan–Wigderson 1993](https://doi.org/10.1137/0222016)).
   - Its dynamic form, "restructure, then answer queries cheaply", is the cell-probe theory of dynamic data structures ([Fredman–Saks 1989](https://doi.org/10.1145/73007.73040); [Pătraşcu–Demaine 2006](https://doi.org/10.1137/s0097539705447256)).
   - There the open frontier is exactly *adaptivity*:
     - polynomial lower bounds are known for non-adaptive dynamic structures ([Brody–Larsen 2015](https://doi.org/10.4086/toc.2015.v011a019));
     - for "layered" adaptivity ([Ko–Weinstein 2020](https://doi.org/10.1109/FOCS46700.2020.00075));
     - not for general adaptive ones ([Pătraşcu 2010](https://doi.org/10.1145/1806689.1806772), the multiphase conjecture).
3. **Each of the four properties already has a foundational theorem, and none is CAI's.**
   - accessibility under restructuring: the chronogram and cell-probe bounds;
   - decision-making: Blackwell's comparison of experiments ([1953](https://doi.org/10.1214/aoms/1177729032));
   - verification: memory checking needs logarithmic overhead ([Blum et al. 1994](https://doi.org/10.1007/bf01185212); [Boyle–Komargodski–Vafa 2024](https://doi.org/10.1145/3618260.3649686)), and self-verification meets Löb's theorem ([1955](https://doi.org/10.2307/2266895));
   - authority: noninterference ([Goguen–Meseguer 1982](https://doi.org/10.1109/sp.1982.10014)) and bisimulation.

   What our results add are small, specific instances. **I found no sense in which the current results support a new joint limit.**
4. **So the honest conclusion is negative, and §4 sets it out.** Any strong impossibility theorem of the requested kind, stated in the standard model of "restructure, then access", would at once be a lower bound for adaptive dynamic data structures, a recognized open problem. Anything weaker is already classical.
5. **CAI's premises (§5).** Where they have been made precise, each reduces to a classical notion:
   - authority-preserving change is bisimulation or refinement;
   - "cannot certify itself" is a weak form of Löb's obstacle;
   - the cleanest empirical result (surfacing a hidden latent Z reduces collateral damage) has a classical explanation, label noise and gradient interference, that it has not yet been tested against.
6. **The most promising direction (§6).** Adaptivity under indirection in dynamic data structures, where a genuine result would matter. For CAI as science: a preregistered test that separates its mechanism from the label-noise explanation. Continuing the nested-frontier combinatorics is worthwhile only as a self-contained problem; it is not foundational.

## 1. What the obstruction actually is

**Setting.** A hierarchical state space Ω = Ω_0 × Ω_1 × … × Ω_{h−1} and a family of yes/no queries. By Theorem 1.2 of `RECTANGLE.md`, nested caches give rectangle yes-sets Q_0 × … × Q_j × Ω_{j+1} × ….

**Two kinds of addressing.**
- **Absolute:** every yes-set has exactly one nontrivial factor. An inner fact can be tested without knowing anything about outer levels.
- **Relative:** the inner factor can be tested only together with a restriction on the outer factors.

**Theorem 1.1 (direct sum under absolute addressing) [Proved].** Let every query have one nontrivial factor. Let Q_i and N_i be the adaptive and non-adaptive identification complexities of factor i, using its own queries.
- **(a)** Adaptive complexity is Σ Q_i.
  - *Upper bound:* identify each factor in turn.
  - *Lower bound:* the adversary answers factor-i queries with an optimal factor-i adversary, which looks only at factor-i queries. Any learner then spends at least Q_i queries on factor i, whatever the interleaving.
- **(b)** Non-adaptive complexity is Σ N_i.
  - A factor-i query separates two states only if they differ in coordinate i.
  - So the queries on factor i must by themselves separate all of Ω_i.
- **(c)** The adaptivity gap is at most max_i N_i/Q_i, since (Σ N_i)/(Σ Q_i) ≤ max_i N_i/Q_i.
- **(d)** For the residual frontier, R(t) ≤ min over splits Σ t_i = t of ∏ R_i(t_i): run the per-factor optima. Equality is **Observed** in all 129 cases tested:
  - all 7 nested-subset cases;
  - 122 random products of two random factor query systems (`addressing_checks.py`, Part C).

  It is **Open** in general. A learner may reallocate queries after seeing answers, so the lower bound is a max-min against a min-max.

**Corollary 1.2 (nested subsets) [Proved; Certified on 7 cases].** Take W_{h−1} ⊂ … ⊂ W_0 ⊆ [n] with membership queries "e ∈ W_ℓ".
- **The state.** It is the level function λ: [n] → {0, …, h}, and "e ∈ W_ℓ" means λ(e) > ℓ. Every query is absolute.
- **The costs.** Q = n⌈log₂(h+1)⌉ and N = nh.
- **The gap.** h/⌈log₂(h+1)⌉, independent of n.
- **With fixed sizes |W_ℓ|** (the Boolean analogue of a Schubert profile) the state space is no longer a product. The measured gap was still at most 1.71 on the 6 cases computed.

**Contrast with pure relative addressing.** Theorem 2.2 and Corollary 2.4 of `NESTED.md` give Q = Σ(a_i − 1) against N = ∏a_i − 1. With binary blocks that is h against 2^h − 1: an exponential gap in log of the number of states.

**Where flag cells sit (Proved, from `RECTANGLE.md` Theorem 1.2).**
- An inner query's outer factor is the hyperplane H_c, whose coefficient vector c is nonzero on the inner pivot row. So the outer factor is unrestricted, and the query absolute, exactly when every outer row the test uses (pivot and support) has size 1.
- Gating, the failure of Alon–Füredi, and the dependency-aware allocation F all come from rows of size more than 1. Those are outer rows with hidden freedom, through which inner content is addressed.

**What this settles.** The phenomenon studied in the nested-frontier notes is the cost of indirection.
- Linear geometry is one way to produce indirection: inner subspaces are expressed in the outer subspace's unknown basis. Distributive structures (sets) do not produce it.
- This matches the earlier coincidence results, where distributive and complemented-modular lattices behaved differently.

## 2. Does it generalize? Yes, into classical theory

**Static.**
- Identifying a leaf of a tree with "is it below v?" queries is search in a tree-like poset ([Linial–Saks 1985](https://doi.org/10.1016/0196-6774%2885%2990020-3); [Ben-Asher–Farchi–Newman 1999](https://doi.org/10.1137/s009753979731858x)).
- Exponential separations between adaptivity levels under indirection are the classical subject of round lower bounds for pointer chasing ([Nisan–Wigderson 1993](https://doi.org/10.1137/0222016)).

**Dynamic.** "Restructure a representation, then keep facts cheaply accessible" is the update/query problem of cell-probe dynamic data structures.
- The chronogram method gives logarithmic tradeoffs ([Fredman–Saks 1989](https://doi.org/10.1145/73007.73040); [Pătraşcu–Demaine 2006](https://doi.org/10.1137/s0097539705447256)).
- Maintaining *absolute* addresses under restructuring is online labeling, with tight Ω(log² n) lower bounds in the polynomial-label-space regime ([Bulánek–Koucký–Saks 2012](https://doi.org/10.1145/2213977.2214083)).
- **The choice between relative and absolute addressing, which §1 isolates, is the classical trade:**
  - Relative addressing keeps restructuring cheap: changing the outer frame leaves inner relative coordinates valid (`RECTANGLE.md` §3, translation invariance) but gates access.
  - Absolute addressing makes access ungated, but forces relabeling when the frame changes.

**Where the open problem is.**
- [Brody and Larsen](https://doi.org/10.4086/toc.2015.v011a019) prove polynomial cell-probe lower bounds for non-adaptive dynamic data structures.
- [Ko and Weinstein](https://doi.org/10.1109/FOCS46700.2020.00075) extend this to general updates with "layered" adaptive queries.
- General adaptive lower bounds remain open: Pătraşcu's multiphase conjecture ([2010](https://doi.org/10.1145/1806689.1806772)).
- Our static results, where adaptivity under indirection is fully understood, are a toy version of exactly the phenomenon that this frontier cannot yet handle.

## 3. The four properties, and what CAI adds

| Property | Natural formalization | Foundational result already known | What our results add |
|---|---|---|---|
| Computational accessibility under restructuring | Dynamic cell-probe complexity: update time against query time | Fredman–Saks chronogram; Pătraşcu–Demaine; online labeling; non-adaptive polynomial bounds (Brody–Larsen) | The static indirection dichotomy of §1. Nested-cell frontiers as worked examples |
| Decision-making (causal decisions) | One representation is at least as good as another for every decision problem | Blackwell's theorem: iff it is a garbling ([1953](https://doi.org/10.1214/aoms/1177729032)); Bahadur sufficiency | `RETRACTION.md`'s value-exact versus decision-exact distinction is a special case |
| Efficient verification | Memory checking; certificate versus query complexity | Logarithmic overhead is necessary for memory checking ([Blum et al. 1994](https://doi.org/10.1007/bf01185212); [Boyle–Komargodski–Vafa 2024](https://doi.org/10.1145/3618260.3649686)). A system cannot prove its own soundness schema (Löb; the tiling-agents obstacle) | None |
| Authority | Noninterference; bisimulation of authorization; capability attenuation | [Goguen–Meseguer 1982](https://doi.org/10.1109/sp.1982.10014); capability security. The project's own `authority-preserving-transformation` note already identifies its criterion as bisimulation | None in the mathematics. The project's empirical contraction and expansion measurements are its own |

**On verification.**
- The [2024 memory-checking result](https://doi.org/10.1145/3618260.3649686) shows that verifying a large remotely stored memory with small trusted local storage costs roughly logarithmic overhead per access. It is the first general lower bound to establish a read-write query-complexity trade-off, ending a question open since the original 1991/1994 construction.
- The self-verification limit is older: under Löb's theorem a formal system cannot prove its own soundness schema. In AI this is known as the Löbian obstacle for self-modifying "tiling" agents (Yudkowsky and Herreshoff, 2013; no DOI).

**Is there a joint limit beyond these?** I looked for an interaction effect in our results, meaning a cost for preserving two properties at once larger than the sum of the separate costs.
- The only candidate is the indirection effect itself, and it is a property of addressing, not of preserving several properties together.
- Nothing in the closure-caching line constrains verification or authority at all.

## 4. Why the current results cannot support a foundational claim

**Proposition 4.1 (where a strong theorem would land).** Formalize "restructure a representation while preserving computational accessibility" in the standard way:
- a sequence of restructuring operations (updates) interleaved with access operations (queries);
- cost counted in memory probes;
- the requirement that queries be answered correctly after every update.

That is the definition of a dynamic problem in the cell-probe model. So any theorem asserting that some explicit such task cannot have both polylogarithmic-cost updates and polylogarithmic-cost queries, for adaptive data structures, is a super-polylogarithmic dynamic cell-probe lower bound.
- Such bounds are a recognized open problem. The multiphase conjecture is the standard candidate (Pătraşcu 2010), and only restricted cases are known (Brody–Larsen; Ko–Weinstein).
- Conversely, any version restricted enough to prove with present methods (non-adaptive, layered, static, or logarithmic) is already covered by that literature.
- This is a statement about where results land. It is not a theorem that new results are impossible.

**What this rules out.**
- Our nested-frontier theorems are static. They concern hidden-state identification, not maintenance under updates, and the static adaptivity question they answer is classical in kind.
- The rectangular adversary is the restriction adversary of decision-tree complexity. The new elements in `RECTANGLE.md` are its tightness in these geometric families, and the reduction to unmixed play.
- So the honest classification of the whole line is:
  - **Genuinely new, modest:**
    - the refined allocation conjecture R = F with its certificates;
    - the failure of the always-"no" adversary;
    - the rectangular tightness data;
    - the outer-decision theorem;
    - the indirection dichotomy as an organizing statement.
  - **Classical in new terminology:**
    - Alon–Füredi residuals;
    - tree-poset search;
    - laminar atoms;
    - building retractions;
    - Blackwell and Bahadur sufficiency;
    - restriction adversaries;
    - Mikkelsen's advice theorem;
    - McEliece–Posner covers.

None of the new items changes an existing understanding of computation.

## 5. Challenging CAI's premises

1. **"Hallucination, memory distortion and reasoning instability share a mechanism: compression of unresolved contradiction."**
   - **Evidence so far** (the account-level CAI record):
     - 292 real answers across model tiers produced 0 violations;
     - the prospective toy claim failed twice before a positive partial correlation;
     - the shared-capacity mechanism appeared only in an architecture built to have it;
     - the cleanest positive result is that surfacing a hidden latent Z reduces collateral damage, monotonically in the noise level.
   - **The classical explanation.** A target that is partly unpredictable from the inputs is label noise. Label noise is known to raise gradient variance and interference, and so collateral forgetting, with no reference to contradiction or compression.
   - **What that means.** Until the Z result is tested against a matched label-noise control, it does not discriminate CAI from the classical account. Example control: irreducible noise of the same Bayes error, introduced without any second constraint.
2. **"A representation can expand without expanding authority."** Made precise, this is preservation of the authorization map under a transformation: bisimulation or data refinement, with noninterference for the "who may change it" level. Your project note on authority-preserving transformation already reaches this conclusion. The open part is empirical: how often real rewriters contract or expand authority.
3. **"An intelligence cannot certify its own correctability."** This is an informal cousin of Löb's theorem and the tiling-agents obstacle. The formal version is stronger and older.
4. **"Fundamental limits on intelligent systems."** None of the limits above uses intelligence as a parameter. They hold for every computation in the model. A limit specific to intelligence would need a model in which capability is a variable and the bound degrades with it. I know of no such result in this project, and the closure-caching results are not of that kind.
5. **The closure-caching mathematics as evidence for CAI.** It is about query complexity and lattice combinatorics, and it supports CAI's informal language only by analogy. Section 4's classification applies.

## 6. More promising directions, ranked by foundational stakes

1. **Adaptivity under indirection in dynamic data structures.** If anything here could change an existing understanding of computation, it is this.
   - **A concrete first step.** Formalize level-gated queries, the static structure of §1, as a restriction on query adaptivity, then compare it precisely with Ko–Weinstein's layered adaptivity. If it is a new intermediate model, ask whether multiphase lower bounds extend to it.
   - **What to read first.** Brody–Larsen and Ko–Weinstein in full, before any claim.
   - **Odds.** A real contribution here is hard and unlikely in the short term, but its value is unambiguous.
2. **CAI as empirical science.** Run a preregistered test whose two outcomes separate the contradiction-compression mechanism from the label-noise account:
   - matched Bayes error;
   - with and without a second constraint sharing the latent variable;
   - several seeds and two architectures;
   - success criterion fixed in advance.

   This uses the infrastructure already built and gives CAI a chance to make a prediction that rival theories do not.
3. **The nested frontier conjecture R = F as a self-contained combinatorics problem.** It is well posed and certified in 1,793 cells, and there is a candidate proof route (an adversary that chooses inner values). It is worth a short paper. It is not foundational, and I would not present it as evidence for CAI.

## 7. Files

All in `research/closure-caching/coincidence/`.

| File | sha256 | Produces |
|---|---|---|
| `addressing_checks.py` | 80050ee7a3cc8ca946f0ba4fe0744b3250357059ec9ee91cb51b932bc44155ba | `results/addressing_checks.csv`: Theorem 1.1 on nested subsets (Part A), fixed-size chains (Part B), and random products of factor query systems (Part C) |

Part C uses seed 1 and factor sizes 3 to 6 and 2 to 4. Each trial draws two random factor query systems and keeps the trial only if both factors are identifiable. It then computes the exact minimax frontier of the product and compares it with the split-product formula.
