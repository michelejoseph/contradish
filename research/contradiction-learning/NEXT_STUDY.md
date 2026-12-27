# The next question: does contradiction-guided acquisition of experience help?

Status: a gate, not a plan. Nothing here has been run. Written 27 December 2026.

## What the first study did and did not test

The first study tested **reuse**. Every learner that used queries had the same procedure for gathering experience: find a witness pair, search bit by bit, then group. They differed only in what they kept between tasks. That procedure says nothing about whether choosing *which experience to acquire* from contradictions beats other ways of choosing it.

The next question separates two steps the first study bundled together:

1. **Detecting an inadequate representation.** A witness pair, two inputs that agree on every kept feature but disagree on the label, proves that the representation cannot express the target. Detection is cheap and needs no queries beyond the data already in hand.
2. **Identifying the experience needed to repair it.** Which interventions, chosen in which order, pin down the missing variable at least cost? This is the expensive part. In the first study, bit search and grouping took most of the labels on held-out tasks.

## Prior theory this must be measured against

**Queries and interventions.**

- Learning from membership queries is classical ([Angluin 1988](https://doi.org/10.1007/BF00116828)). Parities and other targets learnable from such queries are solved exactly by queries plus linear algebra.
- Flipping one input bit and observing the label, as the witness search does, is an intervention on an input.
- Interventional causal representation learning proves that latent factors can be identified from such data:
  - up to permutation and scaling, given suitable interventions per latent ([Ahuja 2023](https://doi.org/10.48550/arXiv.2209.11924) (not read in full));
  - for linear models, one intervention per latent suffices and a missing one leaves the model unidentifiable ([Squires 2023](https://doi.org/10.48550/arXiv.2211.16467) (not read in full));
  - nonparametrically, paired perfect interventions per node suffice ([von Kügelgen 2023](https://doi.org/10.48550/arXiv.2306.00542) (not read in full)).

**Disentanglement.** Unsupervised disentanglement is impossible without inductive biases or supervision ([Locatello 2019](https://doi.org/10.48550/arXiv.1811.12359) (not read in full)). Identifiable models need auxiliary information, such as a conditioning variable ([Khemakhem 2020](https://doi.org/10.48550/arXiv.1907.04809) (not read in full)). The first study's query learners got that supervision through chosen labels, and this has to be said plainly.

**Information gain.** Choosing the query that most reduces uncertainty over hypotheses (BALD: [Houlsby 2011](https://doi.org/10.48550/arXiv.1112.5745) (not read in full)) is the strong default for experiment selection.

So "contradictions lead to interventions, and interventions identify latents" is not new. Most of the first study's mechanism is a special case of interventional identifiability applied to a known input space.

## The gate: is there a prediction this theory does not already make?

One candidate, stated so that it can fail:

> **P (misspecification).** Information-gain query selection over a fixed hypothesis class H is near-optimal when the target lies in H. When it does not, because a needed variable is missing, information gain within H keeps choosing queries that separate hypotheses which are all wrong.
>
> Contradiction-guided selection is driven by evidence that H is inadequate, not by uncertainty within H. Its cost to locate one missing variable grows with the logarithm of the input size, plus a constant per variable.
>
> **Prediction:** at matched total compute (operations, not just labels),
> - the label advantage of contradiction-guided selection over information gain is about zero when no variable is missing;
> - it grows with the number of missing variables;
> - it disappears if information gain is allowed an enlarged hypothesis class containing every candidate variable, at the cost of compute exponential in their number.

**Why this may not pass the gate.**

- The claim that information gain fails under misspecification is itself known from the active-learning literature on sampling bias. This has not yet been checked against sources: it is a lead, not a citation.
- With unlimited compute, information gain over the enlarged class should match or beat contradiction-guided selection, so the only claim left is a trade-off between compute and labels. That may be real, but it is modest.
- Unless a pilot shows a compute-matched separation that a strong baseline cannot close, this direction should **not** be pursued.

**Baselines a test of P must include, at matched labels and matched operations:**

1. information gain within H, and BALD-style selection;
2. information gain over an enlarged class (all parities up to degree k; tractable only for small inputs);
3. an interventional causal representation learner given the same intervention budget;
4. classical query learning (membership queries plus Gaussian elimination);
5. random interventions;
6. the first study's success-library and no-library learners.

## Confirmatory study of the mixed-mechanism finding (preregistration draft, not frozen)

The exploratory result was that, when the curriculum hides mechanisms inside XOR tasks, splitting groups against later contradictions recovers more genuine mechanisms and cuts labels on recombination tasks. It must be confirmed as a separate study, not with new seeds of the same generator.

**New generators, none used before:**

- **C:** mechanisms that are modular sums over Z₃ inputs.
- **D:** mechanisms that are thresholds of small sets of inputs (majority of three).
- **E:** mechanisms on continuous inputs with correlated input coordinates.

**Held-out mechanism families.**

- Training uses C and D only.
- Testing includes E, a family never seen, so the test can tell "found reusable mechanisms" apart from "fitted this generator".

**Entangled curriculum.** Training tasks combine mechanisms through functions that hide them: XOR for C and D; for E, the generator's equivalent.

**Primary outcome.** Labels to 90% held-out accuracy on new combinations of seen mechanisms. Mechanism ÷ success library, ratio of medians, with 95% CIs from a paired bootstrap.

**Decision rule.** The upper CI end below 0.70 in all three generators. Equivalence, if claimed, needs a margin fixed in advance: proposed ±10% on the ratio scale, tested by TOST at α = 0.05.

**Reuse versus supervision. Required secondary outcomes:**

1. How many true mechanisms are recovered exactly, and how many merged.
2. Labels spent on the curriculum.
3. Transfer to tasks of an unseen generator that reuse recovered mechanisms (a C or D mechanism embedded in a new input encoding).
4. An ablation with supervision matched: the success library given the mechanism learner's exact query log as extra labelled data.

If (4) closes the gap, the benefit is supervision, not mechanism discovery.

**Seeds.** Ten world seeds per generator, fixed before any run. The analysis code is frozen first and written by someone who has not seen the results.
