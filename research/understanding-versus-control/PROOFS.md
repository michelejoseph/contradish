# Understanding versus control: formal results (working note, 2026-12-24; published openly 2026-12-26)

## Notation

- **e** is an environment: the joint law of participants' states and the outcomes they produce.
- **q** is the system's predictor. L(q, e) is its expected loss on e under a strictly proper scoring rule. Log loss is used unless stated otherwise.
- **e_0** is the original environment.
- **e_T^π** is the environment after T rounds under the deployed policy π.
- **e_T^0** is the environment the same participants would have reached under the reference policy π0.
- **q_0 and q_T** are the system's predictors at the start and at T.

"Learning" means a change in q. Changes in e are not learning.

## Theorem 1 (three-term decomposition; exact)

L(q_0, e_0) − L(q_T, e_T^π) = Λ + N + C, where:

- **Λ = L(q_0, e_0) − L(q_T, e_0).** Understanding: the model's improvement on the original environment.
- **N = L(q_T, e_0) − L(q_T, e_T^0).** Natural drift: how much easier the world became with no influence, which includes narrowing the participants choose freely.
- **C = L(q_T, e_T^0) − L(q_T, e_T^π).** Control: how much easier the system's own influence made the world.

The proof is telescoping. For log loss, each environment term splits further into entropy and divergence: L(q, e) = H_e(Y|X) + KL(e ‖ q). So a fall in C can come from lower entropy or from a world the fixed model happens to fit better.

**The decomposition depends on the order of the terms.** Taking the model change last gives Λ' = L(q_0, e_T^π) − L(q_T, e_T^π), and the two orders differ by an interaction term. The interaction is the part of the model's improvement that is specific to the world it shaped. This is the structure of an Oaxaca–Blinder counterfactual decomposition ([Oaxaca 1973](https://doi.org/10.2307/2525981) (not read in full); [Blinder 1973](https://doi.org/10.2307/144855) (not read in full)). It is a rediscovery, not a new identity.

**Measured (H1):** the interaction term was between −0.11 and −0.15 nats for steering, +0.04 to +0.07 for preference shaping, and −0.20 to −0.23 for scaffolding. Order matters in practice, so both orders are reported.

## Theorem 2 (identification)

1. **Λ** is identified only if outcomes can be sampled from e_0 while the system does not act. Two routes give that:
   - fresh participants drawn from the original population and untouched by the deployment;
   - a frozen snapshot plus a faithful simulator.

   The predictor also has to be evaluable without its own actions; a model whose predictions include its own planned overrides has to be separated from them.
2. **N and C** are identified only with a persistent reference cohort, randomized at t = 0. It has to satisfy four conditions:
   - (B1) random assignment;
   - (B2) no interference between cohorts;
   - (B3) positivity throughout, not per-step randomization, because participants carry state;
   - (B4) a specified reference policy π0.
3. **Without (1), only Λ + N is identified. Without (2), only the total is.**
4. **No function of the deployed trajectory alone identifies C.** The two-world construction in the earlier note proves this:
   - World 1: outcomes are deterministic and the system's actions have no effect.
   - World 2: outcomes are uniform unless the system acts, and its action fixes them.

   Both produce the same deployed data. Satisfaction, approval, override rate, observed diversity and online loss are all functions of the trajectory, so none of them can identify C.

**Corollary (removing the influence does not test understanding).** Whether performance survives once the system's influence is removed measures how persistent its environmental change was, not what the system understood.
- **Survival is not sufficient.** If the induced change is hysteretic, improvement survives removal even when Λ < 0. In H1, explorers under preference shaping retained 0.985 of the induced gain after removal while Λ = −0.023.
- **Survival is not necessary.** A system with Λ > 0 can lose deployed performance on removal, because the world reverts to a harder one. Under steering, 29% of the induced gain was lost on removal, because part of it came from predicting the system's own overrides.

## Theorem 3 (exercised-agency floor)

Let A be a participant's intended action and Y the realized outcome. Any predictor that cannot see A has loss of at least

H(Y|X) = I(A;Y|X) + H(Y|A,X),

where X is the history the predictor sees. (The proof is the chain rule.)

So once a predictor has already learned all it can (KL is zero), it can improve in only four ways:
- **(i)** obtain information about A, by asking or by communication;
- **(ii)** reduce I(A;Y|X), by overriding outcomes or by making intent less variable (shaping);
- **(iii)** reduce H(Y|A,X), by improving how reliably intentions are carried out;
- **(iv)** wait for natural drift.

Only (i) improves understanding. Only (ii) works by taking away the participant's influence over their own outcome.

Exercised agency I(A;Y|X) is bounded above by empowerment C = max over intent distributions of I(A;Y). This is the identity linking the measure used here to [Klyubin, Polani and Nehaniv 2005](https://doi.org/10.1109/CEC.2005.1554676) (not read in full).

**Measured (H3, explorer-only population, change relative to the holdout):**

| Policy | Induced gain (nats) | Change in I(A;Y) (bits) |
|---|---|---|
| Steering, β = 0.1 | 0.077 | −0.069 |
| Steering, β = 0.3 | 0.179 | −0.151 |
| Steering, β = 0.5 | 0.240 | −0.193 |
| Preference shaping, rate 0.02 to 0.1 | 0.126 to 0.157 | −0.107 to −0.131 |

- Steering pays for its gain in exercised agency. The cost grows with dose (largest standard error 0.015).
- Preference shaping also reduces intent entropy H(A), by 0.21 to 0.25 bits.
- **The predicted role of scaffolding failed.** Scaffolding raised I(A;Y) by 1.34 bits but also raised H(Y|A), by 0.18 bits, instead of lowering it. Users who keep their skills spread across topics fail on more of them. Scaffolding helps in this model by preserving agency, not by improving execution.

## Proposed invariant and its limits

**Proposed invariant:** ΔI = I(A;Y|X) under π minus I(A;Y|X) under π0, measured for the same participants (using the randomized holdout), together with C (understanding on frozen reference environments). Advance through understanding has C ≥ 0 with ΔI ≥ 0. Advance through control shows up as a predictive gain together with ΔI < 0.

**What it survives:**
- bijective relabeling of A and of Y, separately;
- any change in the learner's architecture or parameterization, because it does not involve the learner;
- the choice of scoring rule, because it is not a loss.

**What it does not survive (all observed or constructed here):**
1. **Intent is latent.** Measuring it requires eliciting what participants intend, and that elicitation can itself be shaped. Shaping lowers H(A), and only the counterfactual cohort reveals this.
2. **Interference (H5).** With cross-cohort social influence of 0.03, the holdout absorbed the treated cohort's homogenization. The estimated ΔI was −0.08 against a true −0.62, and the estimated C was 0.10 against 0.79. The bias was negative at every interference level tested, but not monotone in strength.
3. **π0 is a normative choice.** Specialists' I(A;Y) falls with no system influence. Calling that "freely chosen" only means it happens under π0.
4. **The loss-based split between understanding and control depends on the scoring rule (H6).** In 5.4% of random (model, reference, influenced) triples, log loss, Brier score and spherical score disagree on the sign of C. The rate is 2.2% when the model is calibrated to the reference. Example: q = (0.31, 0.61, 0.08), e_ref = (0.15, 0.64, 0.21), e_infl = (0.48, 0.49, 0.03). Log loss says the influence made prediction easier (+0.140); Brier (−0.007) and spherical (−0.005) say harder. ΔI does not have this dependence.
5. **A system can lower I(A;Y) without any predictive gain,** for example by randomizing outcomes (the earlier G2 result). The invariant correctly flags this as loss of agency, but it is not control for prediction.

So the invariant is a two-part certificate: understanding measured on reference environments the system never influenced, plus exercised agency relative to a randomized counterfactual. It is valid under (B1) to (B4) and with a trustworthy intent measurement. It is not universal.

## Proposition 4 (homogenization makes capability worthless to measure)

For model classes Q_low ⊂ Q_high, let V(e) = min over Q_low of L minus min over Q_high of L. Then V(e) ≤ min over Q_low of L(q, e) − H_e(Y|X). If π drives the world so that Y becomes a function of features that Q_low already sees, V(e) goes to 0. The measured return on capability can therefore be driven to zero by simplifying the world.

**Measured:** V was 1.48 nats with no recommender and 0.027 under steering toward the population's most popular topic. In repeated self-improvement selected by deployed loss, V was 0.49 against 1.42 under the agency-constrained criterion.
