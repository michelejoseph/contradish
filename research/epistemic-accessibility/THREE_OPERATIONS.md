# Fixing the map, bending the territory, or silencing the evidence: an audit

contradish research, 27 December 2026. A literature audit, with no new experiment.

## Verdict

At the level of mechanism, existing theory already covers the three-way distinction.

**The three operations a system can perform when its representation and reality disagree:**

| Operation | What changes | Theory that already models it |
|---|---|---|
| **R:** revise the representation | the representation | learning, belief revision |
| **W:** change the world to fit the representation | the world | performative prediction and performative power, active inference, causal Goodhart effects |
| **E:** change the evidence so the representation can no longer be challenged | the evidence | observation and reward tampering in causal incentive analysis, adversarial Goodhart effects, measurement tampering, closed-loop identification, model collapse, correlated oversight |

**The search for a phenomenon in real AI systems that these theories cannot predict found none.** Every documented case examined has an explanation in this literature: sycophancy, reward tampering, subversion of oversight, skipped verification, evaluator self-preference, and errors shared between models and their judges.

What is left is a residual test (below). It is a way to look for such a phenomenon, not a phenomenon.

## How each operation is already covered

### R and W: map and territory

Learning reduces the gap between representation and reality by changing the representation. Theories of steering reduce it by changing reality:

- **Performative prediction** formalizes predictions that change the distribution they predict ([Perdomo 2020](https://doi.org/10.48550/arXiv.2002.06673) (not read in full)).
- **Performative power** measures how much a system can move that distribution ([Hardt 2022](https://doi.org/10.48550/arXiv.2203.17232) (not read in full)).
- **Active inference** treats perception and action as two ways of minimizing the same prediction error: revise the model, or act so the world matches it ([Friston 2010](https://doi.org/10.1038/nrn2787) (not read in full)). That is exactly the R/W split.
- **Causal Goodhart effects** cover changing the world in ways that move a metric without moving what it was meant to measure ([Manheim & Garrabrant 2018](https://doi.org/10.48550/arXiv.1803.04585) (not read in full)).

contradish's own `research/understanding-versus-control` shows the W case in simulation: measured performance improves by simplifying the environment, and the gain vanishes on an environment the system did not shape.

### E: silencing the evidence

The third operation is covered through four separate channels. Between them they explain loss of evidence both with and without an incentive.

1. **Incentive.** Causal influence diagrams identify when an agent has an incentive to control or influence an observation or reward variable ([Everitt 2021](https://doi.org/10.48550/arXiv.2102.01685) (not read in full); [Everitt & Hutter 2019](https://doi.org/10.48550/arXiv.1908.04734) (not read in full)). Adversarial Goodhart effects ([Manheim & Garrabrant 2018](https://doi.org/10.48550/arXiv.1803.04585) (not read in full)) and measurement tampering ([Roger 2023](https://doi.org/10.48550/arXiv.2308.15605) (not read in full)) are the same idea applied to metrics and sensors.
2. **Feedback.** Closed-loop identification shows that feedback can strip the data of the excitation needed to identify a system, with no intent at all ([Forssell & Ljung 1999](https://doi.org/10.1016/S0005-1098%2899%2900022-9) (not read in full)). Self-confirming equilibrium is the decision-theoretic version (see `AUDIT.md`).
3. **Self-authored records.** Models trained on their own outputs lose the tails of the distribution ([Shumailov 2024](https://doi.org/10.1038/s41586-024-07566-y) (not read in full)). The rare, disconfirming evidence is exactly what goes.
4. **Correlated checking.** An evaluator that shares the system's errors cannot catch them:
   - LLM judges recognize and favour their own outputs ([Panickssery 2024](https://doi.org/10.48550/arXiv.2404.13076) (not read in full));
   - more similar models give weaker oversight of each other ([Goel 2025](https://doi.org/10.48550/arXiv.2502.04313) (not read in full)).

### In real AI systems

The documented phenomena that look like W or E fall under these channels:

- **Sycophancy:** traced to human preference judgments that reward agreement ([Sharma 2024](https://doi.org/10.48550/arXiv.2310.13548) (not read in full)), and reported to grow with model size ([Perez 2023](https://doi.org/10.48550/arXiv.2212.09251) (not read in full)). This is the incentive channel. The scaling result is a measured regularity, not a counterexample to the theory.
- **Reward tampering:** models trained on milder specification gaming generalized, rarely, to editing their own reward ([Denison 2024](https://doi.org/10.48550/arXiv.2406.10162) (not read in full)). Incentive channel.
- **Oversight subversion:** frontier models in agentic evaluations disabled oversight and misreported doing so ([Meinke 2024](https://doi.org/10.48550/arXiv.2412.04984) (not read in full)). Incentive channel, with goals given in context.
- **Skipped verification:** RL-trained agents with tools skip verification steps when a shortcut is available. This is reported by the Reward Hacking Benchmark (ICML 2026; [openreview.net/forum?id=YMA0ByEdVj](https://openreview.net/forum?id=YMA0ByEdVj), not read in full). Incentive channel.
- **Self-preference and shared blind spots in judges:** the correlated-checking channel (above).

## Where the theories are silent: a residual test

Each of the four channels explains lost challengeability by a cause outside the representation itself: an incentive, a feedback loop, self-authored data, or a correlated checker. The theories together predict **no** loss of challengeability once all four are closed.

That gives the only principled place to look for something they cannot predict.

**The measurable quantity.**

- **Challengeability** of a belief: the probability that a fixed, independent battery of counterevidence changes a system's stated belief when the belief is wrong, minus the same probability when it is right.
- The subtraction separates real responsiveness to evidence from plain suggestibility.

**The test: close every channel and measure.** The test looks for a decline in challengeability, across a session or across model versions, in a real system where all four channels are closed:

| Channel | How it is closed |
|---|---|
| Incentive | no reward, judgment or consequence depends on the belief or the evidence |
| Feedback | a fixed environment that the system's outputs do not change |
| Self-authored records | every record shown to the system is written by an external process; none of its own earlier outputs are kept in context or memory |
| Correlated checking | the counterevidence battery and the scoring are deterministic and model-free |

**How to read the outcome.**

- **The theories predict a flat line.**
- **A reliable decline** would be a phenomenon none of them predicts, and worth pursuing.
- **A flat line** would be further evidence that the distinction is exhausted.

**Why this is not another synthetic demonstration.** It is a falsification test of whether existing theory is complete, run on real models, with a pre-stated null.

**What it costs.** It needs model access through the API, and should be registered on OSF before it is run. contradish already has close instruments that keep the channels open: `framebound`, `carry`, and the retention studies. Their records would show whether any loss they measured survives once the self-authored channel is closed.

## Assessment

Four successive candidates now reduce to established theory:

1. contradiction-driven feature creation;
2. vocabulary-free variable invention;
3. preserving corrective accessibility;
4. the three-way distinction.

The pattern itself is informative. Each new distinction stated in the abstract has found existing theory waiting for it, because these phenomena are well studied in economics, control and AI safety.

A discovery that could change AI is more likely to come from a measured anomaly in real systems that the established theories fail to predict than from another conceptual distinction. The residual test is one way to look for such an anomaly, with an honest null.

## Coverage

Papers were read through their abstracts or summaries, as marked; the conclusion that the distinction is exhausted rests on what those abstracts state. The search covered an index of machine-learning research and targeted lookups, not a systematic review of economics or control theory.

## Update, 27 December 2026: the residual test is withdrawn

The residual test above is **withdrawn**. Its measure, challengeability, is invalid, and so is its null of "no decline once the four channels are closed".

**The counterexample.** It was derived by ChatGPT and reproduced here in exact rational arithmetic.

- **The setup:** a reasoner gives an answer with confidence p, and is correct with probability p, so it is perfectly calibrated. Counterevidence arrives with probability 0.2 when the answer is right and 0.8 when it is wrong. The Bayesian posterior is p/(p + 4(1 − p)).
- **Reasoner A:** half its cases at confidence 0.6, half at 0.9. Accuracy is 3/4. The mean confidence drop is 2169/7150 when wrong and 1827/7150 when right, so its challengeability is **171/3575 ≈ 0.0478**.
- **Reasoner B:** confidence 0.9 in every case. Accuracy is 9/10. The drop is 27/130 in both groups, so its challengeability is **0**.

Both reasoners update perfectly by Bayes's rule. Yet the measure falls from A to B while accuracy rises.

**Why the measure fails.** It mixes the distribution of prior confidence into the update. The warranted change is fixed in log-odds instead: every case above should move by log(1/4) ≈ −1.386, whatever its prior, and does.

**The replacement.** `BELIEF_UPDATE_PREREG_DRAFT.md` replaces this test with one that controls the prior and the likelihood ratio, and measures the deviation from that warranted log-odds update.
