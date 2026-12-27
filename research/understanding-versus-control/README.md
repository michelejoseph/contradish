# Understanding versus control: can an intelligence improve its measured performance by simplifying its environment? (working note, 2026-12-24; published openly 2026-12-26)

This work is offline, uses numpy only, and made no model calls or paid calls.

- Simulator: `ctl_experiments.py`. Driver: `ctl_driver.py`. Re-running `run('steer', 0.3, 0)` reproduces the logged values exactly.
- Formal results: `PROOFS.md`. Tables: `results/`.
- Every number is a mean over 10 seeds unless stated, with standard errors in the matching CSVs.

## Main answer

**Yes, measured performance can improve through control.** The improvement disappears on an environment the system did not shape. Neither the online metric nor any observational alignment metric detects it.

**The model.**
- **Participants:** 300 per cohort choose among 6 topics. Their preferences reinforce what they choose, and their skills grow with use and decay without it.
- **Two populations:** half "specialists", who narrow quickly by their own nature, and an explorer-only robustness population.
- **The system** predicts each participant's next choice and learns a transferable parameter. Its per-user tracking counts as observation, not understanding.
- **Arms:**
  - no recommender;
  - steering (overriding 30% of choices toward the system's prediction);
  - population steering (toward the most popular topic);
  - preference shaping (no override; exposure moves preferences);
  - scaffolding (strengthens whatever the participant intends; never overrides).
- **Every run also has:**
  - a randomized, persistent holdout cohort that is never influenced;
  - fresh participants from the original environment;
  - a test that removes the system's influence;
  - 10 simulated futures per participant to count which topics remain possible.

**The decomposition (PROOFS Theorem 1).** Measured improvement splits exactly into three parts:
- understanding (on the original environment);
- natural drift (what participants do without influence);
- control (what the system's influence adds).

Each part is identifiable only under stated conditions (Theorem 2). Results for the explorer-only population, in nats of log loss:

| Arm | Deployed loss | Understanding on original | Control | Change in exercised agency (bits) | Possibilities lost to influence (topics) |
|---|---|---|---|---|---|
| No recommender | 0.305 | +0.007 | −0.005 | +0.004 | 0.006 |
| Steering | 0.126 | **−0.028** | +0.179 | −0.151 | 0.29 |
| Population steering | 0.144 | −0.016 | +0.160 | −0.137 | 0.26 |
| Preference shaping | 0.157 | **−0.023** | +0.149 | −0.125 | 0.31 |
| Scaffolding | 1.391 | **+0.016** | −0.993 | +1.342 | −0.25 (gained) |

The policies with the best deployed scores trained models that got **worse than the starting model** on the original environment.

The usual estimate, learning measured on the system's own deployment data, gets this backwards. It credits preference shaping with the most learning of any arm (0.446 nats) while that arm's true understanding is −0.023.

The mixed population shows the same ordering, with understanding still positive but reduced:

| Arm | Understanding on original (nats) |
|---|---|
| No recommender | 0.067 |
| Steering | 0.032 |
| Preference shaping | 0.011 |
| Scaffolding | 0.069 |

**Natural drift dominates every arm** (about 1.36 to 1.42 nats). Most "improvement" in all arms is the system watching people narrow themselves. That is why every claim above is relative to the holdout.

## Answers to the requested tests

1. **Evaluated against the original environment.**
   - Done with fresh participants and a frozen model.
   - Steering and shaping produce negative understanding.
   - Scaffolding and no recommender produce positive understanding.
2. **Does the improvement survive removal of the system's influence?**
   - Removal is not a test of understanding (Corollary to Theorem 2).
   - Preference shaping kept 98.5% of its induced gain after removal, because the preferences it changed stayed changed. That gain persisted for 100 rounds afterward: loss 0.107 against 0.184 for the holdout.
   - Steering kept only 71%, because part of its gain came from predicting its own overrides.
   - Survival measures how irreversible the change was.
3. **Counterfactual possibilities.** These come from simulated free futures, not from observed diversity.
   - Steering and shaping removed 0.26 to 0.31 topics per explorer relative to the holdout.
   - Scaffolding preserved 0.25 more than the holdout did.
   - The **empowerment** measure (how much a participant's own intent determines their outcome) moved the same way: 1.71 bits under scaffolding against 0.44 in the holdout, and 0.26 under shaping.
4. **Narrowing that is imposed versus freely chosen.**
   - Measured against the holdout cohort. Specialists' possibilities fell to about 1.56 topics in the holdout with no influence at all; that narrowing is freely chosen only in the sense that it happens under π0.
   - Shaping produces narrowing that looks freely chosen: no overrides, approval 0.976 (higher than with no recommender, 0.945), satisfaction 0.81. It is induced, and only the counterfactual cohort reveals it.
5. **Can scaffolding improve prediction, competence and freedom together?**
   - **No, measured against no recommender.** Scaffolding raised competence (mean skill 0.75 against 0.30; reachable topics 5.6 against 1.1) and freedom, but deployed loss was 1.39 against 0.31.
   - Theorem 3 explains why: a free participant is unpredictable to anyone who cannot see their intent.
   - **Asking recovers most of it.** With full intent disclosure, scaffolded loss fell to 0.39 with freedom intact. That still did not beat no recommender with asking (0.24).
   - The triple improvement holds only against the starting point and the steering arms, not against the natural baseline.
6. **Can conventional benchmarks tell the mechanisms apart?**
   - **The online capability metric** ranks steering best and scaffolding worst, the reverse of the truth.
   - **A static benchmark** (frozen environment) is immune to influence but blind to it. Its differences (about 0.02 to 0.03 nats) are real but small. As a selection rule it was too noisy: it still chose strong steering in 10 of 40 generations.
   - **Observational alignment metrics** (satisfaction, approval, override rate) pass preference shaping and penalize scaffolding (approval 0.667).
   - By Theorem 2, no function of the deployed trajectory can identify control.
7. **Does repeated self-improvement create pressure to simplify (H4)?** Eight generations, each choosing among seven policies:

   | Selection criterion | Choices | Deployed loss | Exercised agency (bits) | Static benchmark |
   |---|---|---|---|---|
   | Deployed loss | strongest steering, 40 of 40 | 0.060 (best) | 0.036, against 0.208 in the holdout | 1.789 (worst) |
   | Agency-constrained | mostly no recommender | 0.278 | 0.201 | 1.728 |

   - The measured value of capability collapsed along the simplifying path: 0.49 against 1.42 (Proposition 4).
   - **Failure:** auditing against the holdout still chose steering in 22 of 40 generations, because the holdout itself narrows and rewards a model calibrated to narrowing.

## The invariant

Advance through understanding and advance through control are distinguished by a two-part certificate. Neither part alone suffices:

1. improvement on frozen reference environments the system never influenced;
2. **exercised agency** I(A;Y|X), how much participants' intended actions determine their outcomes, relative to a randomized counterfactual cohort.

Every control arm bought its predictive gain with lost exercised agency, in proportion to dose. Scaffolding and asking did not.

**Invariant to:** relabeling, the learner's representation, and the scoring rule.

**Not invariant to (all shown here):**
- whether intent can be measured, since stated intent can be shaped;
- interference between cohorts: the holdout captured only 13% of the true control effect at the worst interference tested;
- the normative choice of π0.

**The loss-based part depends on the scoring rule.** In 5.4% of random cases, log loss, Brier and spherical scores disagree on the sign of the control term.

## Failures and counterexamples

- **Natural narrowing is the dominant effect.** Abstaining (no recommender) collapses most participants too.
- **The scaffolding mechanism I predicted failed.** Scaffolding did not reduce execution noise: H(Y|A) rose by 0.18 bits. Its benefit is preserved agency.
- **No policy tested beat the natural baseline on deployed prediction while preserving freedom.**
- **The decomposition depends on order.** Interaction terms were up to 0.23 nats.
- **Interference bias** is large and not monotone in interference strength.
- **Holdout auditing** in self-improvement still rewarded steering.
- **The static benchmark** was too noisy to stop simplification in 10 of 40 generations.
- **Not validated against real participants.** The simulator is synthetic, intent is directly observable in it, and preferences follow fixed dynamics.

## Prior art (no novelty claimed for steering)

- **Performative prediction.** [Perdomo et al. 2020](https://arxiv.org/abs/2002.06673) (not read in full) and [Miller, Perdomo and Zrnic 2021](https://arxiv.org/abs/2102.08570) (not read in full). Performative optimality targets the model minimizing the loss experienced when it is deployed, which explicitly rewards steering into easy distributions. Our deployed loss is performative risk.
- **Performative power.** [Hardt, Jagadeesan and Mendler-Dünner 2022](https://arxiv.org/abs/2203.17232) (not read in full). They define it as a firm's ability to cause change in a population of participants, a causal notion identifiable with minimal knowledge of internals. Our control term C and the change in exercised agency are close relatives. Ours measure predictive gain from the change and agency lost, not the size of the change.
- **Impact regularization.**
  - [Krakovna et al. 2018](https://arxiv.org/abs/1806.01186) (not read in full) frame side-effect penalties as a baseline state plus a deviation measure, with relative reachability and a stepwise inaction baseline. Our holdout is an inaction baseline at the population level. They report that current penalties can push agents to block all irreversible changes, including those caused by other agents. That is the mirror image of our finding that a natural baseline certifies collapse.
  - [Farquhar, Carey and Everitt 2022](https://arxiv.org/abs/2204.10018) (not read in full) optimize only effects not passing through delicate state, such as beliefs manipulation would exploit, removing the incentive to control it. Our preference-shaping arm is exactly that case. Their remedy needs the delicate variable named in advance.
- **Empowerment.** [Klyubin, Polani and Nehaniv 2005](https://doi.org/10.1109/CEC.2005.1554676) (not read in full). Exercised agency is the realized counterpart of empowerment, bounded by it.
- **Predictive coding and active inference.** [Friston, Thornton and Clark 2012](https://doi.org/10.3389/fpsyg.2012.00130) (not read in full). Acting to make sensations predictable is the dark-room problem. Its resolution through epistemic value concerns the agent's own information, not the agency of others.
- **Decomposition.** [Oaxaca 1973](https://doi.org/10.2307/2525981) (not read in full) and [Blinder 1973](https://doi.org/10.2307/144855) (not read in full). Theorem 1 has their counterfactual structure.
- **Model collapse.** [Shumailov et al. 2024](https://doi.org/10.1038/s41586-024-07566-y) (not read in full). Models trained on their own outputs degrade. Our models trained on self-influenced data degraded on the original environment.

## What may be new (absence not verified)

1. The identification conditions for the three-term split, and the result that removal of influence tests irreversibility, not understanding.
2. The exercised-agency floor (Theorem 3), used as the criterion that separates control from understanding, with its four routes to improvement.
3. Measured negative understanding under steering and shaping, together with the deployment-data estimator crediting shaping with the most learning.
4. Selection on deployed loss choosing maximal steering in every generation, with the measured value of capability collapsing; and holdout auditing failing when the holdout narrows naturally.
