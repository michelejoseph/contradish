# Does contemporary AI lack a fundamental computational operation? (working note, 2026-12-24; published openly 2026-12-26)

**Verdict.**
- **The four limitations.** Each of the four limitations asked about is already the subject of an established theorem. I found no operation that escapes those theorems.
- **What is left.** One precisely stated, established open problem governs how cheaply accumulated solutions can be turned into reusable abstractions: approximating the smallest grammar, and its generalization to abstraction learning.
- **Why it isn't taken up.** We have no credible approach to it that its researchers have not tried. It is tied to a long-standing open problem on addition chains. Its practical consequence is also unproven.
- **Decision.** The candidate is recorded and not pursued.

**Reading.** Citations marked (not read in full) were read only as abstracts, or as a fetch tool's account of parts of the paper.

## 1. The five questions, and the obstacle behind each

### Q1. What work must AI repeat despite having done related work before?

There are three cases:
- **A frozen-weight model.** It re-derives an intermediate result (a lemma, a plan, a subroutine) in every new context where it isn't present. Within a context, chain of thought adds serial steps, but nothing derived there is written back into the weights ([Merrill and Sabharwal 2023](https://doi.org/10.1162/tacl_a_00562) (not read in full); [Merrill and Sabharwal 2024, arXiv 2310.07923](https://arxiv.org/abs/2310.07923) (not read in full)).
- **A program synthesizer.** It repeats search, except where earlier solutions were compressed into a library ([Ellis et al. 2021](https://doi.org/10.1145/3453483.3454080), from a fetch tool's account of the full text).
- **A solver.** It repeats work on a new instance unless the instance shares a fixed part that was compiled.

### Q2. Which costs come from the architecture itself?

There are two. Both are proved for every architecture that has the property in question, not only for transformers.

1. **Reading memory.** For sharp recall of unforeseen items, any memory needs Ω(nd) bits. This is shown in `research/kv-attention/ASSESSMENT.md`, from Haris and Onak and from Chen et al.
2. **The persistence dilemma.** A system without write-back pays re-derivation or re-reading, at least the length of what is reused, in every new context. A system with write-back (fine-tuning, test-time training, fast weights) faces the continual-learning problem.
   - Optimal continual learning is NP-hard and requires perfect memory ([Knoblauch, Husain and Diethe 2020, arXiv 2006.05188](https://arxiv.org/abs/2006.05188), from a fetch tool's account; Theorem 1 seen, Theorem 2 not seen).
   - So no polynomial-time mechanism can write every derived result into bounded state without, in the worst case, forgetting.

### Q3. What prevents experience from making reasoning on genuinely unfamiliar problems progressively cheaper?

Three established inequalities, each a theorem:

1. **Information.**
   - **Search.** Universal search conditioned on the history H solves x in time about 2^{Kt(x | H)}. Up to a multiplicative constant it is optimal against every algorithm. So the speedup from experience is the algorithmic mutual information between H and x. A problem that is unfamiliar in the sense of sharing no information with H gets no speedup from any method. OOPS ([Schmidhuber 2004](https://doi.org/10.1023/B:MACH.0000015880.99707.b2), from a fetch tool's account) makes this incremental: it is n-bias-optimal, with half its time on fresh search.
   - **Statistics.** Transfer to a new task needs the training tasks to be diverse over the shared representation. When a needed component was not seen, transfer is impossible ([Tripuraneni, Jordan and Jin 2020, arXiv 2006.11650](https://arxiv.org/abs/2006.11650), from a fetch tool's account; [Baxter 2000](https://doi.org/10.1613/jair.731) (not read in full)).
2. **Compilability.**
   - Even unbounded offline computation on the fixed part of a problem, stored as polynomial-size knowledge, cannot make an NP-hard varying part polynomial unless NP ⊆ P/poly ([Cadoli, Donini, Liberatore and Schaerf 2002](https://doi.org/10.1006/inco.2001.3043) (not read in full)).
   - Accumulated experience is advice. Non-uniform complexity bounds what any amount of it can do.
   - Knowledge compilation trades succinctness against the queries that stay tractable ([Darwiche and Marquis 2002](https://doi.org/10.1613/jair.989) (not read in full); [Selman and Kautz 1996](https://doi.org/10.1145/226643.226644) (not read in full)).
3. **Utility, or match cost.**
   - Stored knowledge costs time to retrieve and apply. Uncontrolled learning of macros and control rules slows problem solving ([Minton 1990](https://doi.org/10.1016/0004-3702(90)90059-9) (not read in full)).
   - Matching expressive chunks is itself NP-hard. The proposed remedy is to restrict expressiveness ([Tambe, Newell and Rosenbloom 1990](https://doi.org/10.1007/BF00117107) (not read in full)).
   - By the Kraft inequality, naming one of n reusable components costs about log n bits unless the problem itself points to the component. So reuse that is not conditioned on the problem has a dilution cost that grows with what is stored.
   - Amortized proposals (recognition models) remove the dilution only where they generalize. Where they don't, they leave an amortization gap ([Cremer, Li and Duvenaud 2018, arXiv 1801.03558](https://arxiv.org/abs/1801.03558) (not read in full)).

### Q4. When does knowledge improve performance without improving acquisition?

Formally, whenever the acquisition procedure lies outside the family that experience can change.
- **Gradient training.** The optimizer, the architecture and the objective stay fixed. Only θ moves, so experience changes the prior and not the rule.
- **In-context learning is a counter-example.** In a pretrained model it is an acquired learning procedure, so this separation is not absolute in today's systems.
- **Learned optimizers** ([Andrychowicz et al. 2016, arXiv 1606.04474](https://arxiv.org/abs/1606.04474) (not read in full)) and **test-time training layers** ([Sun et al. 2024, arXiv 2407.04620](https://arxiv.org/abs/2407.04620) (not read in full)) move the rule into the learned family.
- **Learning the learner is a learning problem.** Baxter-type and diversity-type bounds apply to it at the next level. So no level of meta-learning escapes the information bound of Q3(1). It only moves the bound to the task distribution.

### Q5. Is there a precise operation that would remove one of these limitations?

- **Not Q3(1) or Q3(2).** These two are theorems about every method.
- **Not the persistence dilemma.** Its worst case is NP-hard.
- **The remaining candidate is the conversion step inside Q3(3).** Reuse-driven search costs about B^{ℓ_L(p)}, where ℓ_L(p) is the length of the solution in library L and B is the branching. So how well a learner compresses solved programs into abstractions sets the exponent of all later search. Section 2 states this as a formal problem.

## 2. The formal problem

**Library learning (LL).**
- **Input:** a corpus D of solved programs, as trees over primitives Σ.
- **A library L:** a set of abstractions, meaning tree fragments with holes.
- **Cost:** cost(L, D) = size(L) + Σ_{p ∈ D} ℓ_L(p).
- **Task:** compute in polynomial time a library with cost(L, D) ≤ α · min_L cost(L, D).

**Why α matters.** Enumerative search costs about B^{ℓ}. A compression ratio α can therefore raise later search cost from B^{ℓ*} to B^{αℓ*}, a power and not a factor.

The second step is only an upper bound. A corpus-level ratio doesn't fix the length of each program, and I have not proved a per-program version.

**The special case that is already established.** On monadic trees (strings), with first-order fragments of one hole, LL contains the smallest grammar problem. That problem is:
- NP-hard, and APX-hard even over a fixed alphabet;
- approximable in polynomial time within O(log(n/g)) ([Charikar et al. 2005](https://doi.org/10.1109/TIT.2005.850116) (not read in full); Rytter; Jeż's recompression);
- open as to whether any polynomial algorithm achieves o(log n);
- tied to addition chains: a ratio of o(log n / log log n) would settle a long-standing open problem on them ([Hucke, Lohrey and Reh, arXiv 1908.06428](https://arxiv.org/abs/1908.06428) (not read in full)).

A recent preprint proves an Ω(log n / log log n) lower bound for the GREEDY compressor ([Hucke, arXiv 2609.12106](https://arxiv.org/abs/2609.12106) (not read in full)).

That the abstraction version contains the string case is my own reduction sketch, not a published result.

**The strongest existing baselines.**
- **Theory:** O(log(n/g)) grammar compressors.
- **Practice:**
  - Stitch's corpus-guided top-down abstraction search ([Bowers et al. 2023](https://doi.org/10.1145/3571234)) (not read in full);
  - DreamCoder's refactoring by version spaces (Ellis et al. 2021);
  - their successors.

**A falsifiable criterion for a fundamentally better mechanism.** A claimed mechanism must do one of two things:
1. **In theory:** a polynomial-time compressor with ratio o(log n / log log n) on the string special case. That would resolve the addition-chain question.
2. **In practice:** on a frozen benchmark corpus with a held-out stream of tasks, its libraries must give a total enumeration exponent Σ ℓ_L(p) within a factor 1 + ε of the best library found by exhaustive search on small corpora. It must also beat Stitch at equal compute, and the gain must carry through to measured search time on the held-out tasks.

Either result can be checked, and either can fail.

## 3. Why the candidate is not pursued

1. **No approach.** We have none to o(log n / log log n), and the addition-chain connection means that would be a significant result in its own right.
2. **The practical payoff is unproven.** Real corpora may already compress near-optimally under heuristics. On the evidence available, the worst-case gap between logarithmic and constant ratios may not change what systems can do.
3. **Closure caching doesn't help.** Its guarantees concern exact linear span, not grammar compression.

So the candidate meets the standard of a precise problem with a baseline and a criterion. It does not meet the standard of a mechanism we can credibly deliver. I've recorded it as an established open problem, not as a discovery.

**What would reopen it:** a specific technical idea toward a sub-logarithmic grammar approximation, or evidence that compression gaps on real synthesis corpora are large and measurable.
