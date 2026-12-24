# Compression awareness as a relational property; collective blindness (CONFIDENTIAL)

24 December 2026. Local only, nothing pushed, no paid calls. Tables: `mutual_correction_messages.csv`, `agreement_without_truth.csv`, `copying_dynamics.json` (this chat's run record).

## 1. Bottom line

1. **Mutual correction exposed limitations no participant could find alone, but only when the agents exchanged representations rather than conclusions.**
   - Three agents each saw two of five hidden dimensions; no evaluator existed. Each alone predicted no better than chance (log loss 0.693, on outcomes that depend on dimensions split across agents).
   - Exchanging what each observes gave each a gain of 0.351 nats, and 0.317 after a new dimension appeared that only one agent sees.
   - Exchanging calibrated posteriors gave exactly 0. Every posterior was "no opinion".

   This is the Geanakoplos and Polemarchakis result: agents who exchange posteriors can come to agree without pooling their information.
2. **Collective knowledge acquisition and collective awareness of incompleteness are different, and they separate cleanly.**
   - When a dimension appeared that no agent observes, pooled loss rose from 0.376 to 0.694 and every message's gain was 0.
   - With outcome feedback the group can know that something it cannot represent has happened. It cannot learn what, or which of them is missing it.
   - Without outcome feedback it cannot know even that.
3. **Collective blindness is measurable, and agreement becomes evidence of the wrong thing.** With no outcomes at all, three agents estimated their own accuracies from agreement rates alone (the Dawid–Skene construction).
   - With independent errors the estimates were exact: 0.749 against a true 0.750.
   - As the agents increasingly echoed a shared, partly wrong signal, agreement rose (0.62 to 0.96) and estimated accuracy rose (0.75 to 0.98), while true accuracy fell (0.75 to 0.65) and majority accuracy fell (0.845 to 0.651).
   - Overconfidence reached 0.325.
4. **No mechanism for preserving each other's independence emerged without reward.** With best-response dynamics, every agent chose to report the others' majority instead of its own signal in every round (copying weight 1.0 for all three). Pairwise agreement reached 1.0, and the reports carried no independent information.
   - In this simultaneous protocol immediate accuracy did not suffer: 0.73 for each, the same as an independent majority.
   - What was lost is the group's ability to evaluate itself. Agreement-based self-assessment would put accuracy at 1.0.

   Independence is a public good, and individually rational agents spend it.
5. **Novelty.** Each result is an instance of established theory:
   - agreement without aggregation (Aumann 1976; Geanakoplos and Polemarchakis 1982);
   - identifiability of rater accuracies under conditional independence (Dawid and Skene 1979; Platanios et al. 2014);
   - co-training's conditional-independence requirement (Blum and Mitchell 1998);
   - cascades and the informational externality (Banerjee 1992; Bikhchandani, Hirshleifer and Welch 1992);
   - the wisdom of crowds under network influence (Golub and Jackson 2010);
   - distributed knowledge (Fagin, Halpern, Moses and Vardi).

   The contribution is the separation in point 2 and the conditions in section 3, assembled into one statement. I do not claim a new theorem.

## 2. Experiments

**Experiment 1 (outcomes observed, no evaluator).**
- Hidden dimensions d1 to d5. Agent A sees (d1, d2), B sees (d3, d4), C sees (d2, d3); no one sees d5.
- The outcome is d1 XOR d3, then XOR d4 from one third of the way, then XOR d5 from two thirds, with 5% noise.
- Each agent's loss alone, and its gain from adding the others' messages:

| phase | agent | loss_alone | gain_from_calibrated_posteriors | gain_from_representations | share_of_no_opinion |
|---|---|---|---|---|---|
| phase 1: y = d1^d3 | A | 0.693 | 0.0 | 0.351 | 1.0 |
| phase 1: y = d1^d3 | B | 0.694 | 0.0 | 0.351 | 1.0 |
| phase 1: y = d1^d3 | C | 0.694 | 0.0 | 0.351 | 1.0 |
| phase 2: + d4 (seen by B) | A | 0.693 | 0.0 | 0.317 | 1.0 |
| phase 2: + d4 (seen by B) | B | 0.693 | 0.0 | 0.317 | 1.0 |
| phase 2: + d4 (seen by B) | C | 0.694 | 0.0 | 0.317 | 1.0 |
| phase 3: + d5 (seen by nobody) | A | 0.693 | 0.0 | -0.001 | 1.0 |
| phase 3: + d5 (seen by nobody) | B | 0.694 | 0.0 | -0.0 | 1.0 |
| phase 3: + d5 (seen by nobody) | C | 0.693 | 0.0 | -0.0 | 1.0 |

Pooled representations: loss 0.343, 0.376 and 0.694 in the three phases. The rise in phase 3 is visible to everyone but attributable to no one.

**Experiment 2 (no outcomes; agreement only).** Three agents with independent accuracies 0.70, 0.75 and 0.80. With probability "coupling", each instead repeats a shared signal that is right 65% of the time (a shared omission).

| coupling | true_accuracy_mean | agreement_estimated_accuracy_mean | overconfidence | mean_pairwise_agreement | majority_accuracy |
|---|---|---|---|---|---|
| 0.0 | 0.75 | 0.749 | -0.001 | 0.622 | 0.845 |
| 0.2 | 0.73 | 0.748 | 0.019 | 0.623 | 0.809 |
| 0.4 | 0.712 | 0.785 | 0.073 | 0.662 | 0.762 |
| 0.6 | 0.69 | 0.843 | 0.153 | 0.735 | 0.707 |
| 0.8 | 0.668 | 0.917 | 0.249 | 0.848 | 0.665 |
| 0.95 | 0.654 | 0.979 | 0.325 | 0.959 | 0.651 |

**Experiment 3 (no reward for independence).**
- Each agent reports either its own signal or the others' majority, choosing the copying weight that maximises its own accuracy.
- Private accuracies are 0.62, 0.66 and 0.70.
- Every round ended at copying weight 1.0 for all three: accuracy about 0.73 each, pairwise agreement 1.0.

## 3. Conditions

**Definitions.**
- Agent i's message algebra M_i is everything its messages can reveal.
- The group's evidence is the joint law of (M_1, ..., M_K), together with outcomes if they are observed.

**Theorem 1 (when mutual correction can replace an external evaluator).** For any property phi of the world, such as "agent i omits a relevant dimension" or "dimension d matters", a group of K agents with no evaluator can determine phi if and only if phi is identifiable from the joint law of their messages, together with outcomes if observed. For the properties studied here this splits into four conditions:
1. **Coverage:** every relevant dimension is measurable with respect to the combined message algebra.
2. **Joint transmission:** when value is synergistic across agents, the messages must carry the representations, not only posteriors. Posteriors can each be uninformative while the joint information is complete (Experiment 1).
3. **Independence, without outcomes:** with no outcome feedback, at least three agents with conditionally independent errors are needed to identify accuracies from agreement (Dawid and Skene). Correlated errors make agreement-based estimates biased upward, by an amount that grows with the correlation (Experiment 2).
4. **No echo:** messages must not be functions of other agents' messages. Once they are, the effective number of independent sources falls toward one.

*Proof.* Necessity: if phi is not identifiable, two worlds with different phi give the same evidence. Sufficiency: consistent estimation under identifiability; for item 3, the Dawid–Skene moment equations. ∎

**Theorem 2 (what stays undiscoverable with any number of agents).** No number of interacting agents can distinguish two worlds that induce the same joint law of all their observations and outcomes. In particular:
- **With outcomes:** a dimension that no agent observes can be detected only as an unexplained change in residual loss. It can be neither attributed nor localized. Phase 3 shows this: loss went from 0.376 to 0.694, and the gain from every message was 0.
- **Without outcomes:** such a dimension, and any omission shared by all agents, is not even detectable.
- **Agreement rate is then not monotone evidence of reliability.** It rises with error correlation as well as with accuracy, so a group that maximises its own agreement can move toward its least reliable configuration.

*Proof.* Identifiability. ∎

**Proposition 3 (independence is a public good).**
- If each agent is scored only on its own accuracy, copying the others' majority is a best response whenever that majority is more accurate than its private signal.
- The resulting loss of independent information falls on everyone else's ability to correct and to self-assess.
- So no agent has an individual reason to preserve its own corrective independence. Preserving it needs a reward, a norm or an institution.

This is the informational externality of cascades, applied to independence itself. It is consistent with the earlier impossibility result: self-regarding epistemic optimization cannot justify preserving independence that does not benefit oneself.

## 4. Comparison

| Field | Established result | Here |
|---|---|---|
| Distributed knowledge (epistemic logic) | what a group knows if it pools everything | coverage and joint transmission; posteriors are not pooling |
| Agreement theorems (Aumann; Geanakoplos and Polemarchakis) | agreement without aggregation | Experiment 1 |
| Information aggregation and cascades | individual rationality destroys public information | Proposition 3, Experiment 3 |
| Social epistemology and networks (Zollman; Golub and Jackson) | network structure controls whether consensus is wise | echo and coupling |
| Multi-agent learning; co-training | agreement-based learning needs conditionally independent views | condition 3 |
| Unsupervised rater evaluation (Dawid and Skene; Platanios et al.) | accuracies identifiable from agreement under independence | Experiment 2 |
| Collective intelligence | diversity of representation, not only accuracy, drives group performance | the separation of knowledge from awareness of incompleteness |

## 5. Answer and connection to Contradish and CAI

- **Can compression awareness be relational?** Partly. A group can become aware of each member's incompleteness when:
  - the missing dimension is observed by someone;
  - messages carry representations;
  - errors stay independent.

  It can become aware that the group as a whole is incomplete only through unexplained outcomes, and never of what it lacks.
- **Does mutual correction replace an external evaluator?** It does only under the conditions of Theorem 1. It does not do so automatically, and individually rational agents dissolve those conditions (Proposition 3).
- **For Contradish:** an institution that preserves independent authority is what keeps condition 4 (no echo) and condition 3 (independence) in force without any agent having to be rewarded for its own independence. Monitoring pairwise agreement is a usable warning sign: rising agreement with no outcome evidence of rising accuracy indicates coupling, not improvement.
- **For CAI:** compressing what agents share into conclusions (posteriors) rather than representations is itself a compression that destroys relational diagnostic capacity.

## 6. Limits and negative findings

1. Small designed worlds with binary dimensions; three agents.
2. In the simultaneous protocol of Experiment 3, copying did not lower immediate accuracy. Its cost appears only in self-assessment and in detecting later changes.
3. No preserving mechanism emerged.
4. All results are instances of known theory.
5. Nothing here concerns subjective love.
