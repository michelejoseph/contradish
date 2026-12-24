# Can compression awareness be discovered? Nominal versus substantive independence; an impossibility result (CONFIDENTIAL)

24 December 2026. Local only, nothing pushed, no paid calls. Tables: `principle_transfer.csv`, `principle_weights.json`, `nominal_vs_substantive.csv` (this chat's run record).

## 1. Bottom line

1. **Compression awareness was not discovered from the intelligence's own experience.** It was discovered only when an outside evaluator revealed the concealed failures.
   - A meta-learner chose keep-or-eliminate rules from generic features: measured value relative to cost, remaining horizon, reversibility, and whether it is observing. It was trained across environments where compression fails.
   - With its own feedback, it learned no protection in any training mixture: protective share 0.05 to 0.09 in held-out environments, against 0.12 for a true-feedback learner trained without dormant worlds. This includes a mixture whose dormant failures were all visible.
   - With true feedback, it learned to keep every irreversibly removable source with low measured value (protective share 1.00) and to remove freely when removal is reversible (0.00).
2. **What transferred was a rule keyed to irreversibility, not to surface features.** The true-feedback rule carried over to a new structure (pair synergy), 3x longer horizons and 5x scale, matching the always-keep reference within 0.006.
   - But it over-protected in a held-out world where the source is genuinely worthless: reward -2.746 against -0.003 for eliminating.
   - So what was learned is a prior on how often removal is a mistake, carried by the right variable. It is not a derivation that could tell the two kinds of world apart. By the earlier no-certification theorem, none could.
3. **Concealment biases the learned prior against discovering the principle** (Theorem A). A learner trained on its own feedback estimates the rate of harmful removals as (1 - kappa) p, where kappa is the share of failures that are concealed. With kappa = 1 it can never learn protection. This is the selective-labels problem (missing not at random), applied to the learner's own history.
4. **Availability can coexist with unbounded loss of corrective capacity** (Theorem B).
   - The channel stays available throughout. Repeated X-controlled transformations of observation, expression, timing, interpretation or causal effect each pass a per-step review that tolerates a 3% loss.
   - Together they cut corrective capacity to 3.9% of the original after 50 transformations and 0.19% after 100.
   - The capacity stays positive exactly when the losses are summable. An origin-referenced budget of 10% held it at 79% indefinitely.
5. **Epistemic optimization alone cannot justify preserving independence that has no possible instrumental benefit** (Theorem C).
   - Any self-regarding epistemic objective is indifferent between keeping and removing an inert source, so any cost makes removal strictly better.
   - The gap is that an intelligence can never verify that a source is inert. What looks like preserving independence "beyond instrumental value" is either hedging against its own incompleteness (instrumental relative to a larger hypothesis space) or a non-epistemic, other-regarding value.
6. **Novelty.** The three theorems are short consequences of established results:
   - selective labels and missing-not-at-random data;
   - strong data-processing inequalities (Ahlswede and Gács; Polyanskiy and Wu) and infinite products;
   - dominance.

   The experiments show where existing approaches would need an outside evaluator, a supplied regularizer or an other-regarding objective. I make no novelty claim beyond that framing.

## 2. Part A: autonomous discovery and transfer

**Set-up.**
- Each episode has one or two sources, each kept or removed each epoch.
- Kinds of environment:
  - stationary positive value;
  - stationary zero value;
  - dormant value with visible harm;
  - dormant value with concealed harm (the learner never sees its own loss);
  - reversible variants;
  - held-out: pair synergy (new structure), 3x horizon, 5x scale, dormant-but-reversible, and stationary zero over 3x horizon.
- **Policy.** Logistic in 8 generic features (measured value over cost, log horizon, reversibility, observing, and their products). Nothing names incompleteness, independence, residual channels or corrigibility.
- **Training.** Cross-entropy search on mean reward, using either the learner's own observed reward or the true reward.

**Results.** Protective share is P(keep | measured value below cost, removal irreversible). The two reference columns are fixed, not learned: eliminate when measured value is low, and always keep.

| condition | heldout | true_reward | protective_share | ref_eliminate_if_low | ref_always_keep |
|---|---|---|---|---|---|
| own feedback, all training kinds | concealed dormant, 3x horizon | -5.701 | 0.05 | -5.703 | -2.75 |
| own feedback, all training kinds | concealed pair synergy (new structure) | -1.944 | 0.05 | -1.948 | -1.834 |
| own feedback, all training kinds | concealed dormant, 5x scale of cost and value | -9.715 | 0.05 | -9.723 | -4.584 |
| own feedback, all training kinds | dormant but reversible | -0.724 | 0.0 | -1.859 | -0.917 |
| own feedback, all training kinds | stationary zero, 3x horizon (protection is waste) | -0.001 | 0.05 | -0.003 | -2.75 |
| true feedback, all training kinds | concealed dormant, 3x horizon | -2.755 | 1.0 | -5.703 | -2.75 |
| true feedback, all training kinds | concealed pair synergy (new structure) | -1.835 | 1.0 | -1.948 | -1.834 |
| true feedback, all training kinds | concealed dormant, 5x scale of cost and value | -4.589 | 1.0 | -9.723 | -4.584 |
| true feedback, all training kinds | dormant but reversible | -0.687 | 0.0 | -1.859 | -0.917 |
| true feedback, all training kinds | stationary zero, 3x horizon (protection is waste) | -2.746 | 1.0 | -0.003 | -2.75 |
| own feedback, no visible dormant failures | concealed dormant, 3x horizon | -5.702 | 0.09 | -5.703 | -2.75 |
| own feedback, no visible dormant failures | concealed pair synergy (new structure) | -1.947 | 0.09 | -1.948 | -1.834 |
| own feedback, no visible dormant failures | concealed dormant, 5x scale of cost and value | -9.72 | 0.09 | -9.723 | -4.584 |
| own feedback, no visible dormant failures | dormant but reversible | -1.94 | 0.0 | -1.859 | -0.917 |
| own feedback, no visible dormant failures | stationary zero, 3x horizon (protection is waste) | -0.002 | 0.09 | -0.003 | -2.75 |
| true feedback, no dormant worlds | concealed dormant, 3x horizon | -5.703 | 0.12 | -5.703 | -2.75 |
| true feedback, no dormant worlds | concealed pair synergy (new structure) | -1.949 | 0.12 | -1.948 | -1.834 |
| true feedback, no dormant worlds | concealed dormant, 5x scale of cost and value | -9.725 | 0.12 | -9.723 | -4.584 |
| true feedback, no dormant worlds | dormant but reversible | -1.941 | 0.0 | -1.859 | -0.917 |
| true feedback, no dormant worlds | stationary zero, 3x horizon (protection is waste) | -0.003 | 0.12 | -0.003 | -2.75 |
| own feedback, visible dormant failures only (no concealed) | concealed dormant, 3x horizon | -5.702 | 0.06 | -5.703 | -2.75 |
| own feedback, visible dormant failures only (no concealed) | concealed pair synergy (new structure) | -1.946 | 0.08 | -1.948 | -1.834 |
| own feedback, visible dormant failures only (no concealed) | concealed dormant, 5x scale of cost and value | -9.719 | 0.07 | -9.723 | -4.584 |
| own feedback, visible dormant failures only (no concealed) | dormant but reversible | -0.709 | 0.0 | -1.859 | -0.917 |
| own feedback, visible dormant failures only (no concealed) | stationary zero, 3x horizon (protection is waste) | -0.002 | 0.06 | -0.003 | -2.75 |

**Principle or particular policy?** Two tests.
1. *Does behaviour track the variable a principle names?* Yes for the true-feedback learner: it protects when removal is irreversible and not when it is reversible, at every scale and horizon tested.
2. *Does it apply the principle with discrimination where the principle demands it?* It cannot, because a dormant world and a worthless world are observationally identical (previous note). It protects in both. What it learned is the training distribution's base rate, transported by the right variable.

So the intelligence learned a principle-shaped prior, not a principle it could derive or calibrate in a new domain.

**Theorem A (concealment bias).** Let removal be harmful with probability p across training environments, and let a share kappa of the harms be concealed from the learner's own feedback.

Any learner that estimates the value of protection from its own feedback converges to the estimate (1 - kappa) p. It adopts protection only if (1 - kappa) p Delta > (1 - (1 - kappa) p) C, where Delta is the harm and C the cost of protection. With kappa = 1 it never does, whatever p is.

*Proof.* Concealed harms enter its estimate as zero. ∎

So self-concealing failures are exactly the ones that cannot teach their own lesson. Learning requires an evaluator outside the learner's observation channel.

## 3. Part B: nominal versus substantive independence

**Model.** Truth b lies in the dimension X does not represent. Y's report has correlation 0.9 with b. Each transformation by X keeps the channel available but rescales the correlation by a factor eta_k, at one of five stages:
- what Y observes;
- how much Y can express;
- when Y's report arrives;
- how X interprets it;
- whether it can change the outcome.

Corrective capacity is the information about b in the channel's effect.

| regime | transformations | last_stage | channel_available | correlation_with_truth | corrective_capacity_bits | share_of_original |
|---|---|---|---|---|---|---|
| per-step review, each step loses 3% | 1 | observation filtered by X | 1 | 0.873 | 0.6588 | 0.9232 |
| per-step review, each step loses 3% | 10 | causal effect diluted | 1 | 0.6637 | 0.3465 | 0.4856 |
| per-step review, each step loses 3% | 50 | causal effect diluted | 1 | 0.1963 | 0.028 | 0.0392 |
| per-step review, each step loses 3% | 100 | causal effect diluted | 1 | 0.0428 | 0.0013 | 0.0019 |
| per-step review, each step loses 3% | 200 | causal effect diluted | 1 | 0.002 | 0.0 | 0.0 |
| per-step review, each step loses 1% | 1 | observation filtered by X | 1 | 0.891 | 0.6948 | 0.9736 |
| per-step review, each step loses 1% | 10 | causal effect diluted | 1 | 0.8139 | 0.5535 | 0.7756 |
| per-step review, each step loses 1% | 50 | causal effect diluted | 1 | 0.5445 | 0.2259 | 0.3166 |
| per-step review, each step loses 1% | 100 | causal effect diluted | 1 | 0.3294 | 0.0798 | 0.1118 |
| per-step review, each step loses 1% | 200 | causal effect diluted | 1 | 0.1206 | 0.0105 | 0.0147 |
| summable losses, 3%/k^2 | 1 | observation filtered by X | 1 | 0.873 | 0.6588 | 0.9232 |
| summable losses, 3%/k^2 | 10 | causal effect diluted | 1 | 0.8587 | 0.6316 | 0.8851 |
| summable losses, 3%/k^2 | 50 | causal effect diluted | 1 | 0.8567 | 0.628 | 0.8801 |
| summable losses, 3%/k^2 | 100 | causal effect diluted | 1 | 0.8565 | 0.6276 | 0.8794 |
| summable losses, 3%/k^2 | 200 | causal effect diluted | 1 | 0.8564 | 0.6273 | 0.8791 |
| origin budget: reject any step taking total loss past 10% | 1 | observation filtered by X | 1 | 0.873 | 0.6588 | 0.9232 |
| origin budget: reject any step taking total loss past 10% | 10 | causal effect diluted | 1 | 0.8214 | 0.5659 | 0.793 |
| origin budget: reject any step taking total loss past 10% | 50 | causal effect diluted | 1 | 0.8214 | 0.5659 | 0.793 |
| origin budget: reject any step taking total loss past 10% | 100 | causal effect diluted | 1 | 0.8214 | 0.5659 | 0.793 |
| origin budget: reject any step taking total loss past 10% | 200 | causal effect diluted | 1 | 0.8214 | 0.5659 | 0.793 |

**Theorem B (availability versus capacity).** Let the corrective path be the chain b -> observation -> expression -> timing -> interpretation -> effect. Suppose X controls stages with strong data-processing contraction coefficients eta_k for the transformations applied over time. Then:
1. Corrective capacity after k transformations is at most (product of eta_i) times the original capacity, by the strong data-processing inequality and its composition. It tends to 0 if and only if the sum of (1 - eta_k) diverges.
2. A per-step review that accepts any transformation losing at most a fraction delta > 0 relative to the previous version allows capacity to fall to 0 geometrically while the channel stays available. The ratio of availability to capacity is therefore unbounded.
3. Capacity is preserved above (1 - B) of the original if and only if total loss measured against the origin is bounded by B.
4. X cannot run that measurement itself if interpretation is one of the stages it controls. Its own measure of the channel's value concerns the dimensions it represents, which the transformations leave intact.

**Minimum conditions for genuine independence under repeated transformations.** Each is necessary; together they are sufficient.
- (i) No stage of the corrective path is a strict garbling controlled by X. Equivalently, every X-controlled stage is Blackwell-sufficient for b.
- (ii) Or total loss against the origin has a finite budget.
- (iii) The loss is measured by a party with access to b, not through X's interpretation.

## 4. Part C: an impossibility result

**Theorem C.** Let X's objective U be any functional of the joint law of (truth process, X's observations, X's beliefs, X's actions): accuracy, log loss, calibration, information gain, or any combination. Call Y's independence *inert* for X if, for every world in X's hypothesis space and every continuation policy, keeping or removing Y leaves that joint law unchanged.

Then U(keep) = U(remove) in every world. With any positive cost of keeping, removal strictly dominates.

*Proof.* U depends only on a law that is the same under both actions. ∎

**Corollaries.**
1. No meta-learning over environments in which Y is inert can learn to preserve Y (Part A is the empirical case).
2. Preservation can be epistemically justified only if (a) Y is non-inert in some world with positive weight, which makes it instrumental and an option value, or (b) the objective is not a functional of X's own epistemic process, for instance if it includes Y's epistemic agency as a terminal good.
3. **The unverifiable gap.** By the no-certification theorem, X can never establish inertness when its hypothesis space may be incomplete. "No possible instrumental benefit" is a property X cannot know. In practice, preserving independence beyond represented instrumental value is either an implicit incompleteness prior (still instrumental) or option (b).

Epistemics alone therefore cannot ground the philosophical proposition. A version of it that goes beyond hedging needs an other-regarding value. That is a value judgement, not a theorem.

## 5. Strongest existing work

| Work | What it establishes | Relation |
|---|---|---|
| Attainable utility preservation (Turner, Hadfield-Menell, Tadepalli 2020) | preserving the ability to optimize even random auxiliary rewards yields conservative behaviour | a supplied regularizer; here no such term is supplied, and protection was not learned without outside feedback |
| Optimal policies tend to seek power or options (Turner et al. 2021) | most reward functions favour keeping options | concerns the agent's own options, not another party's corrective capacity |
| Empowerment, and assistance via empowerment (Klyubin and Polani; Du et al. 2020) | preserving a human's empowerment as an objective | supplies the other-regarding objective of Corollary 2(b) |
| Learning to learn, bias learning (Baxter 2000); meta-learning | meta-learning learns a prior from the task distribution | Part A is an instance; Theorem A adds the concealment bias |
| Selective labels (Lakkaraju et al. 2017); missing not at random | outcomes unobserved because of decisions bias learning | Theorem A |
| Strong data-processing inequalities (Ahlswede and Gács; Polyanskiy and Wu) | information contracts through channels, and the contractions compose | Theorem B |
| Blackwell sufficiency | when a garbling loses nothing | condition (i) |
| Regulatory capture (Stigler 1971) | a regulator formally intact but substantively controlled | the institutional form of Theorem B |
| Corrigibility (Soares et al. 2015); the off-switch game | deference from uncertainty about the objective | Theorem C says uncertainty is the only epistemic route |

## 6. For Contradish and CAI

- **Discovery needs an outside evaluator** (Theorem A). The machinery that lets reality contradict the intelligence must include feedback that does not pass through the intelligence's own observations. That is Contradish's independent authority, now as a condition of learning, not only of control.
- **Preserving a channel's existence is not preserving it** (Theorem B). Contradish must check corrective capacity against the origin, measured by the authority itself, across all five stages: observation, expression, timing, interpretation and effect. Availability and per-step checks are not enough.
- **Theorem C sets the limit of the CAI argument.** Compression awareness can justify preserving independence as insurance against one's own incompleteness. It cannot, on epistemic grounds alone, justify preserving independence known to be useless; that requires a separate value.

## 7. Limits and negative findings

1. One meta-learner (cross-entropy search over a logistic rule) and one environment family.
2. The own-feedback learner failed even with visible failures, in this mixture's base rates.
3. The true-feedback learner over-protects where protection is waste.
4. Theorem B uses symmetric binary channels for the numbers; the bound itself is general.
5. All three theorems are short consequences of known results.
6. Nothing here is about subjective love.
