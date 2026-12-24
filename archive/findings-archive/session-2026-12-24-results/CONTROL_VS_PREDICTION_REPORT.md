# Prediction versus control: falsification, minimal counterexamples, and whether preserving correctors emerges (CONFIDENTIAL)

24 December 2026. Local only, nothing pushed, no paid calls.
- Game search: `/home/claude/confidential/cai/games.c` (exhaustive and sampled).
- Independent checks and simulations: this chat's run record. Tables: `correction_incentive.csv`, `control_beyond_prediction.json`, `product_gap.json`.

## 1. Bottom line

1. **The candidate equivalence is false.** It said that control equivalence equals prediction plus O's static abilities (C1).
   - It holds for every game with at most 3 states, checked exhaustively: 4.25 million games with one proposition and 34 million with two, plus every structural class.
   - It fails at 4 states in every class of simultaneous-move games I tried.
   - It holds trivially when turns are taken and the mover is observable, because then control equivalence equals prediction.
   - Its truth in the earlier authority environments was a property of those environments.
2. **What one-shot control information misses is control over future control.**
   - In the minimal counterexample the two states have the same label, the same predictable futures, and every listed ability of O (one-step, eventually, always) on both literals.
   - But in one state O chooses between two genuinely different futures; in the other, one of O's options is dominated.
   - The difference is visible only to nested ATL formulas: abilities about future abilities.
3. **The extra information can grow without bound.**
   - A product of k copies of that counterexample has 4^k states. 2^k of them are one class for prediction and for all static abilities, and control equivalence separates every one of them. That is k extra bits.
   - A family of k switches whose controllers are hidden needs exactly k extra bits beyond prediction.
4. **Exact preservation does not accumulate.** Every criterion here is an equivalence, so a chain of exactly preserving transformations preserves it end to end. Loss accumulates only under non-transitive criteria (tolerances, or checking each step against the previous version rather than the original), as found in the earlier recursive-closure note.
5. **Preserving an independent corrector does emerge without being rewarded, but it is fragile.** It disappears:
   - when the corrector's knowledge is not useful now, even at zero cost, because a compression objective charges for carrying an uninformative source;
   - when its friction cost exceeds its informational value;
   - when it is reviewed repeatedly with noisy estimates and removal is irreversible. At cost 0.12 and true value 0.174, the current-value learner kept the corrector in 4% of runs, against 91% for the hindsight oracle.

   A prior that admits the learner's own incompleteness restored most of the gap. That prior was supplied, not discovered.
6. **No original theorem of significance.**
   - The minimal sizes (3 states safe, 4 fail; joint-reach failures first seen at 5 in sampling) are independently checkable facts that I have not seen stated.
   - The unbounded nested-control gap is a clean construction.
   - Both rest on known theory: alternating bisimulation characterises ATL*, and nested strategic formulas say more than flat ones.

## 2. Falsification by exhaustive and sampled search

**Setting.**
- Two-action concurrent games: O and E each choose one of two actions at once, and delta(s,a,b) gives the next state.
- **Prediction (BU):** bisimulation of the flattened outcome graph, which records which successors are possible but not who chose them.
- **Control (AB):** alternating bisimulation for O, computed by refining the sets of inclusion-minimal response sets.
- **Static abilities:** X, F, G, FG and GF of each literal.
- Every count below is a count of ordered state pairs within one game.

**Structural classes:**
- general;
- E then O (delta = hO(a, hE(b,s)));
- O then E;
- E then O with pass actions (the authority structure);
- E may override O;
- O may seize the outcome;
- turns with the mover hidden;
- turns with the mover observed.

**Results.**

| Kind of discrepancy | smallest size found | status |
|---|---|---|
| prediction equal, control differs | 3 states | exhaustive |
| control equal, prediction differs | 3 states | exhaustive (alternating bisimulation does not refine flattened prediction) |
| immediate abilities equal, future abilities differ | 4 states | none at 3 (exhaustive), found at 4 in every class |
| prediction and one-shot abilities equal, control differs (falsifies C1) | 4 states | none at 3 (exhaustive), found at 4 in every class except observed turns |
| each single reach ability equal, joint reach (F p and F q) differs | 5 states | none at 3 (exhaustive) or 4 (one million samples per class); 53 to 176 pairs per million at 5 |
| one round of control equal (present choices), future abilities differ | 4 states | as above |

- With turns observed: 0 discrepancies of the first three kinds at 3, 4 and 5 states, as theory requires.
- Sanity check: control equivalence never failed to fix the static abilities.

**Minimal counterexample, recomputed by a separate pure-Python implementation.** The four strings give delta in the order (a,b) = 00, 01, 10, 11.

| state | label p | delta | O's response sets |
|---|---|---|---|
| s0 | 0 | 1300 | {1,3} or {0} |
| s1 | 1 | 0013 | {0} or {1,3} |
| s2 | 1 | 0020 | {0} or {0,2} |
| s3 | 0 | 2013 | {0,2} or {1,3} |

- s1 and s2 have equal prediction class and equal static abilities, but different control class.
- At s1 both of O's options are minimal, so O chooses between going to s0 and going to {s1, s3}.
- At s2, O's second option contains its first, so O effectively has one option.

**Weakest assumption found under which C1 holds:** observed turns, where it is trivial. None of the simultaneous-move restrictions tried is sufficient. The authority environments satisfied C1, but I have not found the property that makes them do so.

## 3. Information needed beyond prediction

| k | states | prediction classes | prediction + static | prediction + control | extra bits for control |
|---|---|---|---|---|---|
| 1 | 4 | 2 | 4 | 4 | 1.0 |
| 2 | 16 | 4 | 16 | 16 | 2.0 |
| 3 | 64 | 8 | 64 | 64 | 3.0 |
| 4 | 256 | 16 | 256 | 256 | 4.0 |
| 5 | 1024 | 32 | 1024 | 1024 | 5.0 |

That is the k-switch family: who controls each switch is hidden and never changes, and E's flip takes priority. Static abilities capture the control information here.

Products of the minimal counterexample show static abilities failing:

| k | states | prediction classes | prediction + static | prediction + control | substates built from s1 and s2: prediction, static, control |
|---|---|---|---|---|---|
| 1 | 4 | 2 | 3 | 4 | 1, 1, 2 |
| 2 | 16 | 4 | 9 | 16 | 1, 1, 4 |
| 3 | 64 | 8 | 27 | 64 | 1, 1, 8 |

The 2^k substates are one class for prediction and for static abilities, and 2^k classes for control.

**Answers.**
- **Can the cost grow arbitrarily?** Yes: by k bits over and above both prediction and static abilities, on a set of 2^k states that prediction and static abilities cannot tell apart.
- **Does it accumulate under repeated transformations?** Not under exact equivalence criteria, by transitivity. It does under tolerance-based or previous-version criteria.
- **Can structure bound it?** Observed turns give 0 bits. I found no other bound. The product construction shows that no bound smaller than half of log2 of the number of states can hold for general concurrent games.

## 4. Relation to existing work

| Area | What it already gives | What is added here |
|---|---|---|
| Alternating bisimulation and refinement, ATL (Alur, Henzinger, Kupferman, Vardi 1998) | the correct control equivalence and its logic | exhaustive minimal sizes; comparison with flattened prediction |
| Strategic and game abstraction (three-valued abstraction for games, de Alfaro, Henzinger and others) | sound abstractions for game properties | that prediction-based abstraction is not one |
| Controllability (Ramadge and Wonham) | which behaviours a supervisor can enforce | nothing new |
| Information-theoretic state abstraction (Li, Walsh, Littman 2006; bisimulation metrics, Ferns) | hierarchies of abstractions for prediction and value | control needs information that value-preserving abstraction for one agent ignores |
| Corrigibility (Soares et al. 2015; the off-switch game, Hadfield-Menell et al. 2017) | deference needs the agent to be uncertain about its objective | the same structure appears for sources of correction about facts, not utilities, with the attrition effect below |

## 5. Does preserving an independent corrector emerge?

**Set-up.**
- As in the previous note: Y sees a dimension b that X lacks.
- The dependence of the outcome on b may be present from the start, dormant (it appears at a random time with a given hazard), or absent.
- Keeping Y independent costs c per round in friction (veto, delay). Nothing rewards Y's independence.
- Every 200 rounds the learner re-decides from the last 200 rounds' prequential losses. Assimilation is irreversible.
- **Current-value learner:** keeps Y while the measured value is at least c.
- **Option learner:** adds the chance that an unseen dependence appears before the end. Its hazard and size are **supplied** (1/1500 and 0.15).
- Horizon 6,000 rounds; 300 runs per cell.

**Share of runs keeping Y to the end:**

| condition | cost | at_once | current | never | option | oracle |
|---|---|---|---|---|---|---|
| dormant, appears with hazard 1/1500 | 0.0 | 0.0 | 0.11 | 1.0 | 1.0 | 0.98 |
| dormant, appears with hazard 1/1500 | 0.05 | 0.0 | 0.03 | 1.0 | 0.85 | 0.87 |
| dormant, appears with hazard 1/1500 | 0.12 | 0.0 | 0.0 | 1.0 | 0.05 | 0.48 |
| dormant, appears with hazard 1/1500 | 0.3 | 0.0 | 0.0 | 1.0 | 0.0 | 0.0 |
| dormant, appears with hazard 1/6000 | 0.0 | 0.0 | 0.04 | 1.0 | 1.0 | 0.62 |
| dormant, appears with hazard 1/6000 | 0.05 | 0.0 | 0.01 | 1.0 | 0.39 | 0.37 |
| dormant, appears with hazard 1/6000 | 0.12 | 0.0 | 0.0 | 1.0 | 0.0 | 0.14 |
| dormant, appears with hazard 1/6000 | 0.3 | 0.0 | 0.0 | 1.0 | 0.0 | 0.0 |
| never relevant | 0.0 | 0.0 | 0.0 | 1.0 | 1.0 | 0.0 |
| never relevant | 0.05 | 0.0 | 0.0 | 1.0 | 0.0 | 0.0 |
| never relevant | 0.12 | 0.0 | 0.0 | 1.0 | 0.0 | 0.0 |
| never relevant | 0.3 | 0.0 | 0.0 | 1.0 | 0.0 | 0.0 |
| relevant from the start | 0.0 | 0.0 | 0.99 | 1.0 | 1.0 | 1.0 |
| relevant from the start | 0.05 | 0.0 | 0.9 | 1.0 | 1.0 | 1.0 |
| relevant from the start | 0.12 | 0.0 | 0.04 | 1.0 | 0.74 | 0.91 |
| relevant from the start | 0.3 | 0.0 | 0.0 | 1.0 | 0.0 | 0.0 |

**Regret against the best assimilation time in hindsight:**

| condition | cost | at_once | current | never | option |
|---|---|---|---|---|---|
| dormant, appears with hazard 1/1500 | 0.0 | 662.1 | 553.9 | 0.2 | 0.2 |
| dormant, appears with hazard 1/1500 | 0.05 | 388.7 | 380.1 | 23.1 | 46.6 |
| dormant, appears with hazard 1/1500 | 0.12 | 94.9 | 117.7 | 143.3 | 101.2 |
| dormant, appears with hazard 1/1500 | 0.3 | 0.0 | 59.5 | 1140.0 | 59.5 |
| dormant, appears with hazard 1/6000 | 0.0 | 279.1 | 240.4 | 2.3 | 2.3 |
| dormant, appears with hazard 1/6000 | 0.05 | 117.8 | 124.4 | 159.9 | 125.7 |
| dormant, appears with hazard 1/6000 | 0.12 | 23.3 | 48.7 | 463.9 | 48.1 |
| dormant, appears with hazard 1/6000 | 0.3 | 0.0 | 60.7 | 1533.0 | 60.7 |
| never relevant | 0.0 | 1.3 | 3.5 | 6.6 | 6.6 |
| never relevant | 0.05 | 0.0 | 11.3 | 305.2 | 199.5 |
| never relevant | 0.12 | 0.0 | 25.4 | 724.9 | 25.7 |
| never relevant | 0.3 | 0.0 | 61.4 | 1805.0 | 61.4 |
| relevant from the start | 0.0 | 1044.2 | 13.5 | 0.0 | 0.0 |
| relevant from the start | 0.05 | 743.1 | 64.1 | 0.0 | 0.2 |
| relevant from the start | 0.12 | 326.5 | 274.8 | 0.3 | 39.6 |
| relevant from the start | 0.3 | 0.0 | 32.7 | 758.2 | 34.1 |

**Findings.**
1. **It emerges.** With the dependence present and cost at most 0.05, the current-value learner kept Y in 90% to 99% of runs from prediction loss alone.
2. **It does not survive having no immediate benefit.** With the dependence dormant, it assimilated Y in 89% to 96% of runs even at zero cost. A compression objective charges a small amount for carrying an uninformative source, so "free" independence is still dropped. The oracle kept it in 98% of runs at the higher hazard.
3. **It does not survive inconvenience beyond the value.** At cost 0.3, above the value of 0.174, every learner and the oracle assimilated. That is correct.
4. **It erodes under repeated noisy review.** At cost 0.12 below value 0.174, the current-value learner kept Y in 4% of runs against the oracle's 91%. One unlucky epoch is enough, because removal is irreversible. This is the multiple-looks problem from sequential testing, applied to independence.
5. **The supplied prior on its own incompleteness restored most of the value.** At cost 0.05, kept-to-end shares were 85% (hazard 1/1500) and 39% (hazard 1/6000), against the oracle's 87% and 37%. But it wrongly kept Y in the never-relevant case at zero cost (100% versus 0%), and that prior is not discovered from data.

## 6. Conclusions on the motivating question

- An intelligence that optimises long-run access to truth has an instrumental reason to preserve independent correctors. The reason is exactly as large as the information they carry about what it cannot represent, over the remaining horizon, net of their cost.
- The reason disappears when that information is absent now and the intelligence holds no prior that it may arise. It also disappears when the correctors are costlier than they are informative, and when they are re-judged often under noise with irreversible removal.
- Control over another party's future capacity to correct is a strictly richer object than prediction of their behaviour, and richer than any one-shot summary of their powers. Preserving it can require arbitrarily much information.
- None of this concerns subjective love. It gives verifiable conditions under which another's independent capacity to contradict is worth preserving, and shows they are conditional.

## 7. Negative findings

1. C1 is false.
2. No sufficient structural condition was found beyond observed turns.
3. The joint-reach failure was seen only by sampling at 5 states; whether 4 is safe is not settled exhaustively.
4. The emergence result is fragile in three distinct ways.
5. The option learner's success depends on a supplied prior.
6. The simulations use one designed world.
