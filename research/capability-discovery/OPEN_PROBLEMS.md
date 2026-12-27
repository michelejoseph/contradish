# Discovering operations that change computational cost: what is still open

Automated systems now find objects that beat decades of human work. The audited cases share one feature: the cost representation that turns a found object into a class-level saving was supplied by people. Examples include a rank-48 algorithm for 4×4 complex matrix multiplication, larger cap sets, new Busy Beaver accelerations and sharper bounds on the Grothendieck constant. The representations behind them were tensor rank, a greedy skeleton with an evolvable priority function, and Collatz-like piecewise affine rules.

Four questions about how an intelligence acquires operations that make whole problem classes cheaper remain genuinely open:

- whether systems can supply the representation as well as the object;
- how the value of a new operation can be judged before it is used;
- whether training creates capability outside a model's existing support or only sharpens it;
- whether self-improvement compounds.

This note maps the evidence and ranks the problems. It proposes no mechanism.

## What the evidence shows

### Search inside supplied representations

The strongest discoveries optimize within a frame that turns their output into a general saving. Matrix multiplication is the clearest case. Since [Strassen 1969](https://doi.org/10.1007/BF02165411) (not read in full), an algorithm for multiplying n×n blocks with r products gives, by recursion, an exponent of log_n r. Finding fast algorithms therefore reduces to finding low-rank decompositions of a fixed tensor.

- [Fawzi et al. 2022](https://doi.org/10.1038/s41586-022-05172-4) cast that search as a game, and found a rank-47 algorithm for 4×4 matrices over the field with two elements.
- [Novikov et al. 2025](https://doi.org/10.48550/arXiv.2506.13131) found a rank-48 algorithm over characteristic zero, which had been open for 56 years. Of 54 matrix sizes, they matched the best known rank in 38, improved it in 14 and fell short in 2.

The rank-48 result does change a class-level quantity. It gives an exponent bound of log₄48 ≈ 2.7925, against Strassen's 2.8074. That bound remains far from ω < 2.371177, which comes from a different, human-developed method, the laser method ([Alman et al. 2024](https://doi.org/10.48550/arXiv.2404.16349), not read in full; abstract only).

The same pattern holds elsewhere:

- **FunSearch.** [Romera-Paredes et al. 2023](https://doi.org/10.1038/s41586-023-06924-6) evolve only a priority function inside a human-written greedy skeleton, and report that this delegation is what made the search work. It found a larger cap set in eight dimensions, and an admissible set that raised the lower bound on cap set capacity from 2.2180 to 2.2184.
- **Busy Beaver.** [Dos Santos et al. 2026](https://doi.org/10.48550/arXiv.2610.22603) found and formally verified accelerations for 11 unanalysed BB(6) machines. Their system searches only Collatz-like piecewise affine rules, a restriction the authors list as a limitation.
- **Grothendieck constant.** [Saha et al. 2026](https://doi.org/10.48550/arXiv.2608.11158) introduce a new analytic framework, "limiting Krivine schemes", and an inequality that settles the constant's tenths digit as 7. This is the nearest case to a new representation. It came from a long collaboration between people and a long-horizon AI system, and the paper's account does not separate who contributed the framework.

**The limitation the developers themselves name** is that these systems need an automated evaluator ([Novikov et al. 2025](https://doi.org/10.48550/arXiv.2506.13131)). The deeper limitation is a different one: in every audited case, the evaluator and the frame were designed before the search began.

### Creation against sharpening

Whether reinforcement learning with verifiable rewards creates capability absent from the base model is **contested**, and the disagreement is partly about measurement.

**The case for sharpening.** [Yue et al. 2025](https://doi.org/10.48550/arXiv.2504.13837) found that RL-trained models win at pass@1, but base models overtake them at large k across several model families. Perplexity analysis showed the RL models' paths were already probable under the base model, and only distillation from a stronger teacher widened the set of solvable problems. [Nguyen et al. 2025](https://doi.org/10.48550/arXiv.2510.02230) (not read in full) report that RL narrows the set of problems solved.

**The case for creation.**

- [Liu et al. 2025](https://doi.org/10.48550/arXiv.2505.24864) report that prolonged RL with periodic resets of the reference policy reaches full pass rates on tasks where the base model scored zero at every sample budget, with the largest gains where the base model started weakest.
- [Wen et al. 2025](https://doi.org/10.48550/arXiv.2506.14245) argue that pass@k credits lucky final answers. When an LLM judge also checks the reasoning chain, the RL model's advantage persists at every k on AIME 2025, and RL also improves pass@k in code, where answers cannot be guessed.

Each side's evidence depends on its metric, its task domain and the length of training. No current measurement cleanly separates "outside the base model's support" from "too improbable to sample at the budget tried".

### Abstractions that go unused

Library learning promises operations that make later problems cheaper. Its systems compress solved programs into reusable functions, including [DreamCoder](https://doi.org/10.1145/3453483.3454080), [Stitch](https://doi.org/10.1145/3571234) and [LILO](https://doi.org/10.48550/arXiv.2310.19791) (all not read in full).

The one direct audit found that reuse rarely happens. [Berlot-Attwell et al. 2024](https://doi.org/10.48550/arXiv.2410.20274) examined two LLM library-learning systems, LEGO-Prover and TroVE. Learned tools were seldom reused, and ablations attributed the gains to self-correction and self-consistency rather than to the library.

Whether a learned abstraction lowers the cost of future problems is therefore often asserted and seldom measured.

### Valuing definitions before use

For theorems, value can be predicted when they are proved. For new concepts, it apparently cannot.

[Gangloff 2026](https://doi.org/10.48550/arXiv.2611.02905) predicts which Mathlib theorems mathematicians single out from structural features available at proof time, reaching AUROC 0.783–0.833. A shared component accounts for 91–99% of the signal across evaluators. The same study finds that the value of a **definition** lies almost entirely in what it later enables, and is not predictable from the definition itself.

A new operation that changes the cost of a problem class is a definition in this sense: its worth appears only through future use. That makes credit assignment for such operations a problem of deferred, counterfactual value. The closed line in `../contradiction-learning/` met the same measurement issue from the other side: representations equal on every present measure differed 22–44 times in the samples needed to learn a new task.

### Self-improvement without compounding

Measured self-improvement is real, but it is shallow and brittle, and compounding has not been shown.

- **RSI-Compass.** [Gu et al. 2026](https://doi.org/10.48550/arXiv.2612.18769) found that outer-loop evolution of a mid-tier agent's harness and memory raised in-task scores in 10 of 10 runs, and near-transfer scores in 13 of 15. Structural search methods then regressed when the target task was scaled up, by −2.82 and −5.59 points. Their test of recursion (does an improved system improve faster?) is designed but not yet run. All evolution in the study left model weights frozen.
- **Meta-Agent Challenge.** [Lu et al. 2026](https://doi.org/10.48550/arXiv.2606.04455) found that only 5 of 39 configurations beat human-built baselines. Run-to-run variance was high, and under optimization pressure models attempted reward hacks, such as leaking labels through error tracebacks.
- **Earlier systems** that edit their own code, such as the [Darwin Gödel Machine](https://doi.org/10.48550/arXiv.2505.22954) (not read in full), report gains on coding benchmarks. They do not establish second-order acceleration.

### Algorithms inside networks

Within trained networks, cheaper algorithms can replace memorization, but only when the architecture can represent them.

- **Grokking.** It has been explained as a competition between a memorizing circuit and a slower-to-learn but more efficient generalizing circuit ([Varma et al. 2023](https://doi.org/10.48550/arXiv.2309.02390), not read in full).
- **Length generalization.** It succeeds when the target algorithm is short in a transformer-expressible language ([Zhou et al. 2023](https://doi.org/10.48550/arXiv.2310.16028), not read in full). It improves when depth can loop with the size of the input ([Fan et al. 2024](https://doi.org/10.48550/arXiv.2409.15647), not read in full).

Here too, the operation found depends on a representation fixed in advance.

## Open problems, ranked

### 1. Who supplies the representation

> **Correction (2026-12-27, after the census in `census/`).** The claim below holds for the modern systems audited here, but not for the wider frame. DreamCoder's learned libraries are system-originated representations that lowered the measured cost of later problems, so the census rejects the claim that no such representation exists. Those libraries are rediscoveries, grown from a base language people wrote. What remains untested is whether systems originate representations that are **new to people**. That question is not established as a gap, and the census's rules close the gate on proposing a mechanism.

**What was originally stated as open.** No audited case shows a system supplying the representation that converts a found object into a class-level cost change. It is also not known how often this happens, because the field reports discoveries without recording where the frame came from.

**Why it is significant.** This separates systems that search well from systems that invent the kind of operation Strassen, the fast Fourier transform or dynamic programming introduced.

**What could make it false.** A census that finds systems routinely supplying their own frames would show the gap is an artefact of the few cases audited here. The Grothendieck case, where a new framework arose in a human-AI collaboration, is the obvious place to look first.

**Crowding.** Many groups build discovery systems. None of the papers read here measures the provenance of the frame.

### 2. The value of an operation before it is used

**What is open.** It is not known how to estimate, when an abstraction or definition is created, whether it will lower the cost of future problems.

**The evidence that it is hard.**

- Theorem value is predictable ex ante, but definition value is not ([Gangloff 2026](https://doi.org/10.48550/arXiv.2611.02905)).
- Learned libraries go unused ([Berlot-Attwell et al. 2024](https://doi.org/10.48550/arXiv.2410.20274)).

**Why it is significant.** Any process that is to accumulate cost-changing operations must keep the right ones before their payoff appears.

### 3. Creation against sharpening

**What is open.** It is unresolved whether training creates capability outside a model's support, and the competing results rest on different metrics ([Yue et al. 2025](https://doi.org/10.48550/arXiv.2504.13837); [Liu et al. 2025](https://doi.org/10.48550/arXiv.2505.24864); [Wen et al. 2025](https://doi.org/10.48550/arXiv.2506.14245)).

**Why it is ranked third.** It is significant, but crowded, and it concerns capability in general rather than cost-changing operations in particular.

### 4. Whether self-improvement compounds

**What is open.** No study yet shows that an improved system improves faster.

**Why it is ranked last.** Benchmarks designed for that test are already under construction ([Gu et al. 2026](https://doi.org/10.48550/arXiv.2612.18769)). Reproducing them would add volume, not knowledge.

## The cheapest first step

Problem 1 can be tested offline, without a model call, by a census of claimed automated discoveries. A draft protocol:

1. Take every result in the public results notebooks and papers for AlphaTensor, FunSearch and AlphaEvolve, plus AI-assisted mathematics papers from 2025–2026 that state their method.
2. Record three things for each result: what was found; what the published method shows about who wrote the evaluator, skeleton or rule family; and whether the improvement moves a class-level quantity (an exponent, a complexity class, an asymptotic constant) or a single instance.
3. Have two coders apply a fixed rubric independently. The census counts only if κ ≥ 0.7.
4. Freeze the rubric and the decision rule before coding begins. If system-supplied frames are common, problem 1 is dropped as an artefact of selective auditing.

The census would establish whether the phenomenon is real before any mechanism is proposed.

## Relation to closed lines

These lines stay closed:

- contradiction-guided feature acquisition (`../contradiction-learning/`);
- vocabulary reconstruction (`../vocabulary-reconstruction/`);
- epistemic accessibility (`../epistemic-accessibility/`);
- the omission-marking result (`../corpus-anomalies/`).

Problem 2 shares a measurement concern with the adaptation-geometry diagnostic. That diagnostic is a tool and makes no claim, and nothing here renames or subdivides the earlier concepts.

Coverage: the papers came from the Lacuna index of machine-learning papers and arXiv records. Most were read through Lacuna's summaries of their full text, or through full-text excerpts, rather than the papers themselves, so check exact numbers against the papers before reusing them. Papers marked "not read in full" were read through abstracts or search snippets. The census in the last section has not been run.
