# What existing theories of learning-to-learn explain, and what they leave open

Working notes (contradish-lab, now public), 26 December 2026.

## The common blind spot

Each strong line of work below explains one way that past learning changes the cost of future learning. None of them treats a *contradiction*, two inputs the current representation cannot tell apart that demand different outputs, as the trigger for creating a new representational variable that is then reused on mechanisms never seen. They differ in which part of the problem they cover:

- the plasticity literature measures whether a network can still fit new data;
- meta-learning measures how fast an existing representation adapts;
- causal representation learning uses adaptation speed to choose among given structures;
- library learning grows abstractions from what was solved, not from what failed;
- CEGAR refines an abstraction from failures, but for one property at a time, with no measure of learning cost on new tasks.

That leaves one testable gap: whether failure-driven creation of variables, kept in a shared library, lowers the sample cost of acquiring held-out mechanisms more than these alternatives do at equal compute.

## What each line of work establishes

### Plasticity

Standard deep networks lose the ability to learn under continual training until they do no better than a shallow network. The effect was shown on 2,000 binary ImageNet tasks, on class-incremental CIFAR-100 and on reinforcement learning with changing friction ([Dohare 2024](https://doi.org/10.1038/s41586-024-07711-7)).

- **Their fix.** Continual backpropagation reinitializes a tiny fraction of low-utility units, for example a replacement rate of 1e-5 for CIFAR-100, and keeps plasticity indefinitely. L2 regularization and shrink-and-perturb also help but are sensitive to hyperparameters.
- **Its limit.** The method restores capacity by injecting random diversity. It does not direct what new structure is built.
- **A complication.** Later work found that methods which maintain trainability give limited benefit to generalization, and that shrink-and-perturb style resets matter most ([Lee 2024](https://doi.org/10.48550/arXiv.2406.02596) (not read in full); [Ash 2020](https://doi.org/10.48550/arXiv.1910.08475) (not read in full)).
- **Mechanism.** It remains debated: smoothness of the loss landscape is one candidate ([Lyle 2023](https://doi.org/10.48550/arXiv.2303.01486) (not read in full)).
- **The open question for this study:** plasticity is measured as the ability to fit, not as the cost of acquiring a mechanism of a new kind.

### Meta-learning

MAML learns an initialization from which a few gradient steps adapt to a new task ([Finn 2017](https://doi.org/10.48550/arXiv.1703.03400) (not read in full)). Its benefit on standard few-shot benchmarks comes mostly from reusing features, not from rapid change of the representation: the body barely moves and the head adapts ([Raghu 2020](https://doi.org/10.48550/arXiv.1909.09157) (not read in full)).

- **The prediction this implies:** meta-learning helps when test tasks reuse training features, and fails when a test task needs a variable that no training task required.
- **Why this matters here:** held-out mechanisms test exactly that case.

### Causal representation learning

The closest prior idea to "adaptation cost as a signal" is the meta-transfer objective ([Bengio 2019](https://doi.org/10.48550/arXiv.1901.10912)).

- **Their result.** When a change touches one mechanism, the correctly factorized model has zero expected gradient on unchanged modules (their Proposition 1). It re-estimates about N−1 parameters where the wrong factorization needs N²−1, so it adapts faster in the first 10–20 transfer examples.
- **Its limits.** It *selects* among given candidate structures and relies on sparse interventions. Its experiments are synthetic pairs of variables.
- **Where the agenda stands.** Causal representation learning frames the discovery of the variables themselves as the central open problem ([Schölkopf 2021](https://doi.org/10.1109/JPROC.2021.3058954) (not read in full)).
- **The open question for this study:** how variables are created, and from what signal.

### Compositional generalization

Sequence-to-sequence networks generalize when test commands differ little from training. They fail systematically when a primitive must be used in new combinations ([Lake 2018](https://doi.org/10.48550/arXiv.1711.00350) (not read in full)).

- **What this establishes:** the failure is well documented. Its cure in terms of how representations should grow is not.

### Library learning

DreamCoder alternates solving tasks with compressing the solutions into new library abstractions, so later tasks are solved faster ([Ellis 2021](https://doi.org/10.1145/3453483.3454080) (not read in full)). Stitch makes the compression step thousands of times faster at comparable library quality ([Bowers 2023](https://doi.org/10.1145/3571234) (not read in full)).

- **Their limit.** Both learn from *successes*, by compressing programs that already work. A task that no current program solves contributes nothing until it is solved.

### Counterexample-guided refinement and active feature acquisition

CEGAR refines an abstract model when a counterexample turns out to be spurious, splitting abstract states to eliminate it ([Clarke 2000](https://doi.org/10.1007/10722167_15) (not read in full)). It is failure-driven, but it is verification for one property; refinements are not kept as a library for other properties, and nothing measures learning cost.

Active feature acquisition chooses which *existing* features to pay for at test time ([Shim 2018](https://doi.org/10.48550/arXiv.1709.05964) (not read in full)). It never creates new ones.

### Continual learning

Elastic weight consolidation protects weights important to earlier tasks, which reduces forgetting at some cost to learning new tasks ([Kirkpatrick 2017](https://doi.org/10.1073/pnas.1611835114) (not read in full)). It addresses stability, not the growth of capacity to learn.

## Predictions these theories do not make

1. **Plasticity work** predicts that a network which can still fit learns a held-out mechanism as cheaply as a fresh one. It does not predict that the *history of contradictions* a learner resolved changes that cost, given equal plasticity.
2. **Meta-learning** predicts a benefit only when test tasks reuse training features. It is silent on tasks that need a new variable.
3. **Meta-transfer** predicts faster adaptation for the correct structure among given candidates. It does not say how a learner with no candidate for the right variable should get one.
4. **Library learning** predicts gains proportional to shared structure among solved programs. It predicts no gain from unsolved tasks.
5. **The candidate claim tested here:** variables created to resolve contradictions transfer to held-out mechanisms better than variables created from successes or at random, at equal compute.
   - **Falsifiable.** It fails if success-driven or random growth matches it.
   - **Not tautological.** "Contradiction" is defined independently of the test tasks.
   - **Not established.** None of the above tests it.

Coverage: of the papers cited, only Dohare 2024 and Bengio 2019 were read beyond the abstract, both through an automatic summary of their full text rather than the text itself, and the Bengio summary stopped partway through Section 3. Claims about the other papers rest on abstracts and summaries and are marked. Preprints from the last few weeks may be missing; arXiv itself was not searched.
