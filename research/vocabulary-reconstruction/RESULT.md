# Falsification pilot: inventing variables a vocabulary lacks. Result: the direction is rejected as stated

27 December 2026.

**How this run was set up.**

- **Plan and kill criteria:** `PILOT_PLAN.md`, committed as `4c389d1bee698c05586804648eb08ce7b52b8b1c` and pushed to GitHub before any code existed.
- **Code:** `vocab.py`, committed as `99f8d476b3fa6eb74750f75d07355a768829f42f` before the results came in.
- **Data:** `pilot.csv` (per task) and `summary.csv`.
- **Seeds:** 1–9. Seed 0 was used to debug the code (more intervention contexts, three votes per table cell) and is excluded; the plan said 0–9.

This was a cheap pilot (about 18 minutes of compute), so it was not registered on OSF.

## Result

Median labels to 90% held-out accuracy, with solved tasks out of 45. A failure is counted at the 20,000-label cap.

| Learner | Arm L, R (seen types) | Arm L, H (held-out type) | Arm G (count over 8 inputs) |
|---|---|---|---|
| SYN0: synthesis, fixed vocabulary | 20,000 (12/45) | 20,000 (8/45) | 20,000 (0/45) |
| SYN+: synthesis given the true types (reference) | 428 (45/45) | 428 (45/45) | 20,000 (0/45) |
| MB: Markov boundary / Bayesian structure, then table | 1,028 (45/45) | 1,028 (45/45) | 20,000 (0/45) |
| ACT: interventional relevance, then a designed table | 675 (45/45) | 1,161 (43/45) | 20,000 (1/45) |
| DEC: Ashenhurst–Curtis decomposition from queries | 1,098 (45/45) | 1,566 (41/45) | 3,699 (40/45) |
| DEC + library: decomposition plus reuse | 450 (33/45) | 810 (39/45) | 675 (29/45) |
| CAND: DEC + symmetry/orbit invention + library | 475 (29/45) | 845 (39/45) | 567 (45/45) |

On set H, CAND's median labels divided by each comparator's, with 95% paired-bootstrap intervals in brackets:

| Comparator | Arm L, H | Arm G |
|---|---|---|
| DEC + library | 1.043 [1.01, 1.043] | 0.84 [0.84, 0.84] |
| DEC | 0.54 | 0.153 |
| ACT | 0.728 | 0.028 |
| MB | 0.822 | 0.028 |
| SYN+ (given the vocabulary) | 1.974 | 0.028 |

The ratios against ACT, MB and SYN+ in arm G are all 0.028 because each of those learners failed and was counted at the 20,000-label cap.

## What this shows

1. **A learner without the right vocabulary can still discover the variables, at modest cost.**
   - **Arm L:** fixed-vocabulary synthesis failed on most tasks. The decomposition learners invented the held-out type m3 ("at least two of three inputs equal 2") from equivalence classes of interventions.
   - **Arm G:** only learners that invent new variables succeeded. Every fixed-representation method (synthesis with or without the true types, Markov boundary, designed table) failed within the cap.
   - CAND solved all 45 arm-G tasks with a median of 567 labels. That is about 35 times fewer than the cap at which every non-inventing method stopped.
2. **Being given the vocabulary is still worth about a factor of two.** In arm L, synthesis given the true types needed half CAND's labels.
3. **The decomposition learners were less reliable than the cruder methods in arm L.** They solved 29–39 of 45 tasks, where ACT and MB solved 43–45. Pairing inputs from only 12 intervention contexts sometimes merges configurations wrongly.

## Kill criteria (applied exactly as written)

- **Criterion 1 (established methods within 1.1×): met in arm L, not in arm G.**
  - Arm L: DEC + library came within 1.043× of CAND (CAND slightly worse).
  - Arm G: DEC + library needed 1.19× CAND's median labels and solved 29 of 45 tasks against 45.
- **Criterion 2 (no component is new): met.** Every component of CAND that delivers an advantage has a named precedent:

| Component of CAND | Precedent |
|---|---|
| Finding relevant inputs by intervention | learning juntas, functions of a few relevant variables ([Mossel, O'Donnell, Servedio 2004](https://doi.org/10.1016/j.jcss.2004.04.002) (not read in full)) |
| New variables as equivalence classes of a block's effect on the output | Ashenhurst (1957) and Curtis (1962) functional decomposition; Nerode equivalence ([Nerode 1958](https://doi.org/10.1090/S0002-9939-1958-0135681-9) (not read in full)); learning from queries and counterexamples, L* ([Angluin 1987](https://doi.org/10.1016/0890-5401%2887%2990052-6) (not read in full)); causal states as minimal sufficient statistics ([Shalizi & Crutchfield 2001](https://doi.org/10.1023/A:1010388907793) (not read in full)); predictive state representations (Littman, Sutton & Singh, NeurIPS 2001) |
| New variables as orbits under discovered symmetry | symmetry reduction ([Emerson & Sistla 1996](https://doi.org/10.1007/BF00625970) (not read in full)); symmetric functions as a classical, learnable class |
| Reusing invented variables across tasks | library learning ([Ellis et al. 2021](https://doi.org/10.1145/3453483.3454080) (not read in full)) |

- **Survival rule (a component without precedent gives at least 1.5×): not met.** The one component that beat every established composition in arm G is orbit invention, which has precedent, and its margin there was 1.19×.

**Verdict: rejected.** On this evidence, discovering previously unrepresented variables is achieved by established constructions. Nothing here is a fundamentally different mechanism.

## What the pilot taught, beyond the verdict

**The vocabulary did not disappear. It moved.** CAND was given no vocabulary of hypotheses. It was given a vocabulary of **experiments**: change one input, swap two inputs, compare the effects of a block of inputs. Every variable it invented is a quotient of the input space by an equivalence that one of those experiments can detect:

- equal effect on the output gives Nerode or Curtis classes;
- invariance under swaps gives orbits.

A learner whose experiments cannot detect an equivalence cannot invent the variable it defines. In arm G, decomposition without the swap experiment needed 6.5 times the labels and failed 5 of 45 tasks. Adding a library cut that to 1.19 times the labels, but it then failed 16 of 45.

This narrows the original question. The variables discoverable from interaction are already characterized by Nerode equivalence and causal states. What remains open is whether a learner can **extend its own vocabulary of experiments and equivalences**: discover a new kind of test, rather than a new variable under tests it was handed. This is stated as a question, not a claim. Before anything is built, it needs:

1. a literature check against learned exploration, curiosity, meta-learned experimental design and automated discovery of symmetries;
2. a differentiated prediction that survives that check.

## Limitations

- Each learner is a small version of its method, not a published system. MB and Bayesian structure learning collapse to the same Markov-boundary search here, because the outputs are deterministic. SYN0 is greedy DNF, not a modern synthesizer.
- One seed was used for debugging. The intervention budgets (12 contexts) were chosen once and not tuned for any learner.
- Two arms with synthetic mechanisms only, and ternary inputs on a small input space (12 inputs).
