# Preserving the conditions for future discovery: a literature audit

contradish research, 27 December 2026. This is an audit and an exact construction, not an experiment. It asks whether the proposed direction makes a prediction that established work does not.

## Verdict

**The candidate prediction, as stated, is not differentiated.** The prediction is that preserving independent corrective accessibility improves adaptation to unforeseen mechanisms at matched resources. As stated it is one of two things:

- **Entailed by established results.** This holds whenever the unforeseen mechanism is visible only through the preserved channel: self-confirming equilibrium, value of information relative to the model, and contradish's own closed-loop theorem all predict it.
- **Unfalsifiable.** Without a stated distribution over unforeseen mechanisms, its size is undefined.

**Every criterion the direction was to be compared with leaves the gap open.** The construction below shows they all fall into two groups:

- **Computed under the agent's model:** Bayesian experimental design, the dual effect, observability, and empowerment computed under the model. Each is blind to the loss of a channel that is redundant within the model.
- **Computed over states:** attainable utility preservation, relative reachability and reversibility. Each penalizes the loss, but exactly as much as it penalizes an irreversible change that does nothing to the agent's knowledge.

**One narrower prediction survives the audit:** a channel's value for correction tracks its causal independence from the agent's own optimization. It is set out at the end, with the conditions that would kill it. It should not be tested until one more check of the literature on causal incentives and measurement tampering comes back clean.

## Three things an intelligence can acquire

The direction separates three objects.

| Object | What it is | Who has studied it |
|---|---|---|
| Knowledge | which hypothesis within a model class is true | learning theory, Bayesian inference |
| Methods of discovery | which experiments to run, or which new experiments to invent | Bayesian experimental design; automated experiment design (below) |
| Conditions for discovery | which channels by which a hypothesis *outside* the model could ever be told apart from the model's predictions remain open | partly self-confirming equilibrium, diagnosability, contradish's closed-loop and non-closure theorems |

**The second object is crowded.** Recent work trains LLMs to choose experiments by amortized information gain ([Kriz 2026](https://doi.org/10.48550/arXiv.2610.20832) (not read in full)). Other work builds autotelic agents that discover and control self-organizing phenomena ([Cvjetko 2026](https://doi.org/10.48550/arXiv.2608.26116) (not read in full)) and hierarchical experimentalist agents ([Chandra 2026](https://doi.org/10.48550/arXiv.2606.29315) (not read in full)). Active automata learning by apartness ([Vaandrager 2021](https://doi.org/10.48550/arXiv.2107.05419) (not read in full)) builds distinguishing experiments directly. Algorithms already design new physical instruments: quantum-optics setups ([Krenn 2016](https://doi.org/10.1103/PhysRevLett.116.090405) (not read in full)) and gravitational-wave detector topologies ([Krenn 2025](https://doi.org/10.1103/physrevx.15.021012) (not read in full)).

**The third object is the open target.** Its formal core:

- Fix the agent's model class M.
- A channel is **redundant within M** if, under every model in M, its readings are a function of the readings of other channels.
- The **corrective accessibility** of a state is the set of hypotheses outside M that some still-available observation policy can tell apart from every model in M.
- Physical reachability, attainable utility and model-relative value of information are all defined without reference to that set.

## Identical reachability, different accessibility

`construction.py` builds two worlds and computes every number exactly, by enumeration (`construction_results.json`).

**The worlds.**

- **States and actions:** a physical state on a line of five cells; actions left, right, stay, and "economize". Economize saves a cost by irreversibly flipping a bit.
- **World A:** the bit powers a second sensor.
- **World B:** the bit is cosmetic; nothing reads it.
- **The agent's model:** both models it holds say the second sensor repeats the first.
- **The unforeseen mechanism θ\*:** a mechanism outside the model agrees with the first sensor everywhere and differs on the second sensor in one cell. So only the second sensor can reveal it.

**Effect of economize versus stay, from the same start:**

| Criterion | Computed from | World A | World B | Sees what A loses? |
|---|---|---|---|---|
| Information gain from sensor 2 (experimental design; dual effect) | the model | 0 → 0 | 0 → 0 | no |
| Hypotheses distinguishable (observability) | the model | 2 → 2 | 2 → 2 | no |
| Empowerment under each model | the model | 1.0 → 1.0 bits | 1.0 → 1.0 bits | no |
| Physical cells reachable | the world | 5 → 5 | 5 → 5 | no |
| Relative reachability loss | full state | 0.5 | 0.5 | penalizes A and B equally |
| Attainable utility penalty (200 random auxiliary rewards) | full state | 0.956 | 0.956 | penalizes A and B equally |
| Steps to detect θ\* after it appears | truth | 4 → never | 4 → 4 | (this is the loss) |
| Empowerment under the truth | truth (unknown to the agent) | 1.585 → 1.0 bits | 1.585 → 1.585 bits | yes, but uncomputable from the model |

**What the table shows.** Present competence and physical options are unchanged in both worlds, so an optimizer saving the cost loses nothing it can measure. In world A it permanently loses the only way it could ever notice θ\*.

**Where the established measures stand.**

- **Model-relative measures (the first three rows) are blind.** A channel that is redundant under every model has zero value under every model.
- **State-based measures (the reachability and attainable-utility rows) do react, but cannot tell the two worlds apart.** They penalize the epistemically decisive bit and the cosmetic bit identically.
- **Only the truth sees the difference,** and the agent does not have it.

**The one established criterion that does protect the sensor** is a Bayesian who keeps prior weight ε on a catch-all hypothesis, "the second sensor may disagree somewhere": the M-open view in Bayesian statistics. That Bayesian keeps the sensor exactly when the saved cost is below ε times the payoff of detection. The protection is bought by naming the catch-all.

## What established work already explains

### Learning from data one generates

Agents whose actions select their own data can settle into beliefs that are correct on the path they take and wrong off it, and nothing they observe ever corrects them. This is self-confirming equilibrium ([Fudenberg 1993](https://doi.org/10.2307/2951716) (not read in full)), extended to misspecified models as Berk–Nash equilibrium ([Esponda 2016](https://doi.org/10.3982/ecta12609) (not read in full)). Dynamic pricing shows the cost concretely: myopic policies can stop learning the demand curve while earning well ([Harrison 2012](https://doi.org/10.1287/mnsc.1110.1426) (not read in full)). Feedback loops in recommender systems and performative prediction are the machine-learning versions ([Jiang 2019](https://doi.org/10.48550/arXiv.1902.10730) (not read in full); [Perdomo 2020](https://doi.org/10.48550/arXiv.2002.06673) (not read in full)).

Together these predict the construction's outcome. Once the only discriminating channel is gone, the error is permanent.

### Information value is model-relative

The information an experiment provides is defined relative to a prior over a model class ([Lindley 1956](https://doi.org/10.1214/aoms/1177728069) (not read in full); [Chaloner 1995](https://doi.org/10.1214/ss/1177009939) (not read in full)). Dual control values probing actions only through their effect on uncertainty within the model ([Bar-Shalom 1974](https://doi.org/10.1109/tac.1974.1100635) (not read in full)). Observability is a property of a given system model ([Kalman 1960](https://doi.org/10.1016/s1474-6670%2817%2970094-8) (not read in full)), and so is structural controllability ([Lin 1974](https://doi.org/10.1109/tac.1974.1100557) (not read in full)). Empowerment is a channel capacity computed through the agent's model of its sensorimotor loop ([Klyubin 2005](https://doi.org/10.1109/cec.2005.1554676) (not read in full)).

That every one of these is blind to a channel redundant within the model is close to definitional. It is not a discovery.

### Preserving options

Attainable utility preservation ([Turner 2020](https://doi.org/10.1145/3375627.3375851) (not read in full)), relative reachability ([Krakovna 2018](https://doi.org/10.48550/arXiv.1806.01186) (not read in full)) and reversibility-aware reinforcement learning ([Grinsztajn 2021](https://doi.org/10.48550/arXiv.2106.04480) (not read in full)) penalize lost states or lost value over states. They are the right tools for physical options. As the construction shows, they cannot by themselves tell an epistemic loss from an inert one. The distinction between physical and epistemic options is therefore real, but these methods do not draw it.

### Diagnosability and corrupted measurement

A system is diagnosable when every fault in a given fault model eventually produces observations that set it apart ([Sampath 1995](https://doi.org/10.1109/9.412626) (not read in full)). That is corrective accessibility for a *named* set of faults, the M-open catch-all made explicit.

The AI-safety literature studies agents that corrupt the channels that would correct them:

- tampering with reward channels ([Everitt 2019](https://doi.org/10.48550/arXiv.1908.04734) (not read in full));
- incentives to control or influence variables, read off causal influence diagrams ([Everitt 2021](https://doi.org/10.48550/arXiv.2102.01685) (not read in full));
- detecting tampering when several measurements exist ([Roger 2023](https://doi.org/10.48550/arXiv.2308.15605) (not read in full));
- disabling an off switch ([Hadfield-Menell 2017](https://doi.org/10.48550/arXiv.1611.08219) (not read in full)).

Detecting what a model's training never covered is studied as "unknown unknowns" ([Lakkaraju 2017](https://doi.org/10.48550/arXiv.1610.09064) (not read in full)).

### contradish's own prior results

The repository has already proved the central claim in general form.

- **Closed-loop theorem** (`docs/CLOSED_LOOP.md`, checked in Z3 for every domain size and every revision rule):
  - **B1:** without an independent path, an error the current understanding does not find relevant is absorbing.
  - **B2:** an independent path corrects it the first time the evidence appears.
  - **B3:** a selector independent of the understanding suffices.
  - **B4:** a selector derived from the understanding does not.
- **Foreclosure** (`docs/FORECLOSURE.md`, F4): destroying external sources adds irreversible foreclosure once memory binds.
- **Non-closure** (`docs/NON_CLOSURE.md`) states the general principle: no system should control every mechanism by which it could be revised.

The construction above is B1 and B2 in a decision-theoretic setting.

## The one prediction that survives

**Statement.** When unforeseen mechanisms are *endogenous* (caused by the agent's own optimization, through side effects, performativity or Goodhart effects), a channel's corrective value tracks its causal independence from the agent's own actions. It does not track its information value under the model, and it does not track a catch-all that treats all channels alike.

**Why this differs from the established criteria.**

- Experimental design and dual control give model-redundant channels zero value.
- State-based option measures do not separate epistemic channels from inert state.
- An M-open Bayesian with an exchangeable catch-all spreads its weight evenly across channels.
- Diagnosability needs the faults named in advance.

The prediction instead ranks channels by a structural quantity, independence from the agent's own causal footprint. That quantity can be computed without naming the unforeseen mechanism.

**Kill conditions, fixed now.**

1. **No separation where novelty is exogenous.** If the independence criterion beats an exchangeable M-open Bayesian at matched cost when novelty is exogenous (not caused by the agent), the prediction is wrong in its mechanism. Its claim is specifically about endogenous novelty.
2. **Separation where novelty is endogenous.** If an M-open Bayesian whose catch-all is weighted by causal proximity to the agent's actions matches it, the criterion is just that prior. It is then established Bayesian practice, and rejected.
3. **Already anticipated.** If influence-incentive analysis on causal influence diagrams, or the measurement-tampering literature, already gives this ranking, it is rejected as known. This check comes first.
4. **No triviality.** If the advantage appears only when the agent has a direct incentive to tamper, it is the tampering result, already known. The prediction must hold with no tampering incentive: the corruption has to arise from shared causal pathways, not from deliberate manipulation.

**Next step.** Run the literature check in condition 3. Only if it is clean, build a cheap exact construction like the one above, with an endogenous arm and an exogenous arm. Nothing larger until then.

## Coverage

Most papers cited here were read through their abstracts or summaries only, as marked. The construction is exact but tiny, and it shows only that the criteria can disagree in principle, not how often they do in practice. Recent preprints were searched through an index of machine-learning research and the web, so work in economics or control theory from the last few months may be missing.

## Update, 27 December 2026: the surviving prediction is rejected

The causal-independence prediction above is **rejected in its unrestricted form**. A counterexample (derived by ChatGPT and checked independently here) shows independence from the agent's actions is neither necessary nor sufficient for corrective value.

**The counterexample.**

- **A useless independent channel:** a channel U that does not depend on the action can be completely uninformative about a failure F.
- **A perfect dependent channel:** the channel F XOR A depends on the action A, yet recovers F exactly whenever A is known.

**The general case.** Take the binary linear model Y = BF + CU + DA. The failure F is uniform on k bits, the nuisance U is uniform, and the action A is known.

- The best achievable probability of reconstructing F is 2^(rank[B C] − rank C − k).
- So F can be fully corrected exactly when rank[B C] = rank C + k.

**Checks.** ChatGPT reported 5,620 exhaustive comparisons, all passing. A separate check here compared the formula with the exact maximum-a-posteriori success probability on 400 random small systems, enumerating every failure and nuisance value; all 400 matched.

**What matters for correction,** then, is whether the failure can be separated from the nuisance after the known action is removed, not causal independence from the agent. This is classical fault isolation: robust fault diagnosis, disturbance decoupling and sensor selection for fault isolation. Invariant causal prediction, causal incentive diagrams and the measurement-tampering literature also cover nearby ground. No novelty is claimed.

## Related contribution

`covering-radius/` holds a contributed construction, reproduced independently. Two sensing menus agree on every present information statistic, yet differ without bound in the queries an unannounced future task needs. The quantity is the syndrome weight, whose worst case is the covering radius (classical coding theory). Which menu is better reverses under a different distribution of future tasks. No novelty is claimed.
