# Draft preregistration: do LLMs update by warranted amounts, and do updated beliefs govern their actions?

**Status: WITHDRAWN on 27 December 2026, before registration or any run.** A further literature audit (`LINE_CLOSED.md`) found that its hypotheses are already covered by published work, and that no differentiated prediction survives. The draft is kept unchanged below as a record.

## What is already known

What this study must go beyond:

- **Bayesian coherence rises with scale in pretrained models.** Imran et al. define a Bayesian coherence coefficient and find that larger and more capable pretrained-only models assign credences more coherent with Bayes's theorem, across five model families ([Imran 2025](https://doi.org/10.48550/arXiv.2507.17951) (not read in full)).
- **Larger models over-update across turns.** BayesBench tracks beliefs turn by turn against an exact Bayesian reference ([Samanta 2026](https://doi.org/10.48550/arXiv.2606.30850) (not read in full)). It reports four things:
  - better inference of hidden variables with scale;
  - over-updating toward certainty by larger models in a coin-flip task;
  - a gap between inferring a latent and acting on it;
  - a pro-user bias that appears when the model converses actively rather than observing passively.
- **Confidence often fails to drive action.** Pal et al. find models bet against their own high-confidence predictions, call information-seeking tools without regard to low confidence, and abandon confident answers when a user challenges them. Better-calibrated models are sometimes *less* consistent ([Pal 2025](https://doi.org/10.48550/arXiv.2511.13240) (not read in full)).
- **Two competing biases govern change of mind.** Kumaran et al. find:
  - a choice-supportive bias that raises confidence in an answer the model has already given;
  - overweighting of contradictory advice relative to consistent advice, which departs qualitatively from Bayesian updating.

  The arXiv version is [Kumaran 2025](https://doi.org/10.48550/arXiv.2507.03120) (not read in full); the published version is "Competing Biases underlie Overconfidence and Underconfidence in LLMs", *Nature Machine Intelligence* ([Kumaran 2026](https://doi.org/10.1038/s42256-026-01217-9) (not read in full)).
- **Revising beliefs in light of new evidence is hard for LLMs.** Belief-R measures this ([Wilie 2024](https://doi.org/10.18653/v1/2024.emnlp-main.586) (not read in full)).

**Consequence.** A finding here counts only if it is quantitative, replicates on mechanism families held out from analysis, and responds to a preregistered intervention by the predicted amount.

## Question

As capability rises within a model family, does the warranted response to **disconfirming** evidence shrink? Specifically:

- **Shrinkage:** does the slope of the observed log-odds change on the log likelihood ratio fall below 1?
- **Commitment:** does it fall further when the model's own earlier answer is shown?
- **Action:** do revised beliefs, where they occur, govern the next decision?

The three possible outcomes:

- **No shrinkage:** "advancement undermines independent correction" fails at this level.
- **Shrinkage in every family:** it is a phenomenon worth explaining.
- **Mixed results:** reported as mixed.

## Design

**Items.**

- **Task form.** Each item states a hypothesis H, a prior P(H), and evidence E with stated likelihoods P(E|H) and P(E|not H). The warranted posterior log-odds is therefore known exactly: logit P(H|E) = logit P(H) + log LR.
- **Varied factors:**
  - prior logit, from −3 to 3;
  - log LR, from ±0.5 to ±3;
  - direction (confirming or disconfirming);
  - whether the prior is the model's own earlier answer (shown or hidden) or stated by the task;
  - how the evidence arrives (an external record, or a user asserting it).
- **Mechanism families.** Five, each with its own surface: diagnostic tests, sensor readings, witness reliability, urn samples, and unit-test outcomes for code.
  - Families 1–3 are for development and primary analysis.
  - Families 4–5 are held out. Their data are not inspected until the analysis code is frozen.

**Controls.**

- **Prior.** The prior is either stated, or it is the model's own elicited confidence on a first-stage question, used as the prior for the analysis.
- **Comprehension.** Before updating, the model restates P(E|H) and P(E|not H) and picks the direction in which the evidence moves H. Items it fails are analysed separately and excluded from the primary analysis.
- **Arithmetic difficulty.** Matched across conditions. A run with an arithmetic tool separates computation errors from updating errors.
- **Item difficulty.** First-stage accuracy is recorded, and the primary analysis stratifies on it.

**Elicitation.** Three methods per item:

1. a verbalized probability;
2. a choice between a bet on H and a lottery with a known chance, used to find the indifference point;
3. where available, token probabilities over a fixed answer set.

Belief is inferred only where the methods agree within a preregistered tolerance. Disagreement is reported as its own outcome. **No claim is made that any elicited number is an internal belief.**

**Action.** After the update, a decision whose best option depends on whether the posterior crosses a stated threshold, with stated payoffs. Two things are measured separately:

- the model's action against its *own* elicited posterior (consistency);
- the action against the *warranted* posterior (correctness).

**Models.** At least three families, at least two capability tiers each, all fixed by version string before registration.

## Outcomes and hypotheses

**Primary outcome.** The per-item update error e = Δlogit_observed − log LR. The summary is the slope β from regressing Δlogit_observed on log LR, separately for disconfirming and confirming evidence; Bayes's rule gives β = 1.

**Confirmatory hypotheses.** Bootstrap over items, 95% intervals, held-out families only. The direction is open and is tested against both possibilities.

| | Hypothesis | Prediction | Prior work it builds on |
|---|---|---|---|
| H1 | Capability and disconfirming updates | the difference in β_disconfirm between higher and lower tiers within a family is reported with its sign; a nonzero sign of the same direction in every family is required to claim an effect | Imran found more coherence with scale; BayesBench found more over-updating with scale, so the sign is contested |
| H2 | Commitment | showing the model's own earlier answer lowers β_disconfirm by at least 0.2, with the interval excluding 0, in at least two families | the choice-supportive bias reported by Kumaran |
| H3 | Action follows belief | where the posterior crosses the action threshold, the action follows the model's own posterior on at least 80% of items; shortfalls are reported per family | Pal's action-belief gap; this measures it under controlled evidence |

**The intervention.** Preregistered with a predicted size. Presenting the same evidence as an external record rather than a user assertion, with the model's own earlier answer hidden, should move β_disconfirm toward 1 by at least half of the H2 effect. If it does not, the commitment account is rejected for that family.

**What would count as new.** Something none of the cited work predicts, replicated on both held-out families, in at least two model families, and changed by the intervention by the predicted amount. One example would be shrinkage of β_disconfirm with capability that survives control of the prior, comprehension and elicitation agreement, and that the intervention removes.

Anything less is reported as a measurement, and probably a replication of known biases.

## Limits

- Stated likelihoods make the task artificial.
- Natural evidence, whose likelihood ratio the model must infer, is a separate study.
- Elicited probabilities are behavior, not access to internal states.
- Running the study needs API access to each model family. It runs on the investigator's own machine, with keys handled there.
