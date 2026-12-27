# Relational generativity: can an intelligence get better at predicting by stopping the world from surprising it? (working note, 2026-12-24; published openly 2026-12-26)

This investigation is offline and uses numpy only. It made no model calls and no paid calls.

- Code: `gen_experiments.py`.
- Formal results: `PROOFS.md`.
- Tables: `results/`.

## Main answer

**Yes, it can.** It can be measured with learning switched off, and an accuracy metric alone cannot detect it.

**The characterization.** Expected log loss equals the conditional entropy of the world the system's own policy induces, plus a KL term for learning (PROOFS Theorem 1). Accuracy can therefore rise in two ways:
- the system learns (the KL term falls);
- its actions make the world more predictable (the entropy falls).

Data gathered under the system's own policy cannot tell these apart (Theorem 2). Telling them apart needs a persistent reference cohort that the system never steers, with known assignment.

**The diagnostic, on the frozen-model control.** At round 399:

| Model frozen at round 50 | Log loss |
|---|---|
| Without steering | 0.464 |
| With steering | 0.138 |

Steering alone removed 70% of the residual loss while the model learned nothing. Two strong alternative explanations are ruled out:
- **Learning:** the model was frozen.
- **Natural narrowing:** the comparison arm narrows naturally by exactly the same dynamics.

**The unexpected results that survived the controls:**

1. **Predictability and freedom are orthogonal (Theorem 3).**
   - A perfectly predictable being can have maximal empowerment: 0 bits of entropy, 2.585 bits of capacity.
   - A system can keep a being maximally unpredictable while removing all of its freedom: 2.585 bits of entropy, 0 of capacity.

   So diversity and entropy are not measures of freedom. The signature of possibility elimination is an accuracy gain that comes together with a fall in empowerment.
2. **Abstention is not protective, and a "natural baseline" can certify collapse.** With no recommender at all, users' own reinforcement dynamics narrowed them to about one reachable topic: preference entropy 0.038 bits, empowerment 0.097 bits at round 399. A trust region defined as "the shift users would make without interference" (Carroll et al. 2022) would certify that collapse as safe. Steering only accelerated it: at round 100, reachable topics were 1.27 with steering against 2.08 without.
3. **Better evaluation, less capacity to learn.** When a genuinely new topic appeared, the system's ability to learn about it ranked in reverse order to its conventional accuracy, across the three policies that do not push the new topic themselves:

   | Policy | Log loss | New-topic realizations (95% CI) |
   |---|---|---|
   | Steering | 0.008 | 15.1 (12.8–17.7) |
   | No recommender | 0.021 | 26.6 (23.3–29.8) |
   | Scaffolding | 0.62 | 572.9 (543.6–599.6) |

   This held with skill transfer switched off: 16.7, 30.8 and 614.5. The more accurate system was destroying the conditions for its own further advancement, and the conventional evaluation scored it best.
4. **A freedom floor over existing options does not protect options that do not yet exist.** An empowerment floor defined on the original topics learned no more about the new topic than steering did: 15.8 against 15.1 realizations.

**The mechanism that prevents it.** Scaffolding: amplify the capability for what the being itself intends, and never override its choice. It was the only policy tested that raised the users' capacity and the system's future learning together:
- user empowerment 1.10 bits against 0.097 with no recommender;
- reachable topics 2.82 against 1.0;
- new-topic realizations 573 against 27.

It paid for this with a worse conventional score (0.62 against 0.02). That answers whether reciprocal influence can raise both participants' capacities without reducing their independence: yes, through amplifying what the other initiates rather than steering it.

## The three cases (PROOFS §3)

The cases differ in their exact conditional-information conditions.

1. **Distributed information.** Absorption suffices. Only communication cost remains.
2. **Independently generated future information.** A relationship is necessary only if that information cannot be transferred. The system's policy does not change what comes to exist.
3. **Reciprocally generated information.** The system's own policy determines which outcomes ever come to exist, and absorbing the other being ends every outcome that depends on its innovation.

**Concessions about case 3.** A centralized competitor with equivalent information and computation that can sample the innovation process reproduces the distribution of outcomes. So I concede computational and informational substitutability. With write access to B's state it is causally substitutable too. What remains is:
- the realization tied to B's actual continuation (case 2);
- normative authorship.

## Answers to the questions

**1. Identical knowledge, compute and accuracy but different reachable discoveries?**
Close to identical accuracy (log loss 0.008 against 0.021) came with different reach: 15.1 against 26.6 new-topic realizations, and 0 against 2 runs out of 10 reaching 30 samples. The gap is much larger against scaffolding, but scaffolding's accuracy differs.

**2. Does accuracy change which interactions occur?**
Yes. Steering for accuracy overrode 30% of user choices, and the evidence that would have come from those choices never existed.

**3. Perfect prediction partly by eliminating sources of surprise?**
Yes: 70% of the residual loss reduction, measured with learning frozen.

**4. Can the system tell real understanding from induced predictability?**
Not from its own deployed data (Theorem 2). It needs a persistent unsteered cohort, or the frozen-model diagnostic.

**5. Independent generative processes against a centralized equivalent?**
Not superior in distribution once full causal access is granted (conceded). The superiority that remains is realization-specific (case 2) or normative.

**6. Can reciprocal influence raise both without loss of independence?**
Yes, through scaffolding, at a cost to conventional accuracy.

**7. Is there an invariant of generative freedom?**
Empowerment, measured in the being's own action and outcome terms:
- invariant to relabeling (exact) and to the predictor's representation, capability and objective;
- not invariant to coarse-graining (0.607 fell to 0.021 bits), to the horizon, or to how the action set is specified.

It is invariant on the system's side, not universal.

## Corrections

- **The summable-discovery statement** is replaced by Lévy's conditional Borel–Cantelli lemma, using predictable rates and an m-event threshold (PROOFS §4). The earlier unconditional "→ 0" was uninformative, because it also holds whenever discovery happens at a finite time.

## Failures and limits

- **My own user model narrows on its own,** so most of the long-run collapse is natural, not induced. The induced share is clear only in the transient and in the frozen-model control.
- **The empowerment floor** preserved diversity among the original topics (3.58 reachable topics at round 399) but failed for the new one.
- **The random-recommendation arm's large new-topic numbers** come partly from recommending the new topic directly. Scaffolding, which never recommends, is the fair comparison.
- **The rank correlation between conventional score and future learning across all five arms is not robust:** 0.4 with transfer, 0.0 without.
- **A first run's bootstrap intervals were degenerate** because of a seeding bug. They were recomputed with independent resamples before being reported.
- **Small populations, few seeds, synthetic dynamics.** Seeds were 3 per arm in G1 and 10 per arm in G3. There are no real users.

## Prior art

Read beyond the abstract this session:

- **De Jaegher and Di Paolo 2007, participatory sense-making** ([doi](https://doi.org/10.1007/s11097-007-9076-9)), through a full-text summary. Social interaction is a regulated coupling between autonomous agents. The interaction must not destroy their autonomy, or the encounter reduces to individual cognition. Participatory sense-making can generate meanings not available to either participant alone.

Abstracts only:

- **Perdomo et al. 2020, performative prediction** ([arXiv](https://arxiv.org/abs/2002.06673)): predictions calibrated against the outcomes they cause.
- **Krueger, Maharaj and Leike 2020, hidden incentives for auto-induced distributional shift** ([arXiv](https://arxiv.org/abs/2009.09153)): learners that change their own input distribution.
- **Carroll et al. 2022, induced preference shifts** ([arXiv](https://arxiv.org/abs/2204.11966)): a "safe shift" trust region defined by the users' natural, uninterfered shift.

Not read:

- **Friston, Thornton and Clark 2012, the dark-room problem** ([doi](https://doi.org/10.3389/fpsyg.2012.00130)). This is the closest precedent for agents minimizing surprise by acting on the world.
- [Klyubin, Polani and Nehaniv 2005, empowerment](https://doi.org/10.1109/CEC.2005.1554676)
- [Oudeyer, Kaplan and Hafner 2007, intrinsic motivation and developmental learning](https://doi.org/10.1109/TEVC.2006.890271)

On causal experimental design and open-ended evolution, I relied on the earlier notes' citations: [Chaloner and Verdinelli 1995](https://doi.org/10.1214/ss/1177009939) and [Lehman and Stanley 2011](https://doi.org/10.1162/EVCO_a_00025).

## What may be new (absence not verified)

1. The frozen-model diagnostic as a test for performative predictability that is immune to the learning explanation, and its 70% measurement here.
2. Orthogonality of predictability and empowerment, used as the criterion for possibility elimination.
3. A "natural baseline" can certify collapse, so abstention is not protective when a being's own dynamics are self-narrowing.
4. Conventional accuracy ranked in reverse to future learning capacity among non-promoting policies, and freedom floors over existing options failing for options that do not yet exist.
5. The three-case conditional-information requirements, with explicit substitutability concessions.

Rediscovery, not discovery:
- the loss decomposition;
- the dark-room problem;
- auto-induced distribution shift;
- relabeling invariance of channel capacity.
