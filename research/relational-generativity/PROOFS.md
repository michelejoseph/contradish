# Relational generativity and prediction by possibility elimination: formal results

This is offline work, using numpy only. The code is in `gen_experiments.py`; the tables are in `results/`. Simulation numbers are means over seeds, with bootstrap 95% intervals given where they were computed.

## 1. Accuracy has two sources

**Theorem 1 (loss decomposition).** Let A use policy π, which induces the outcome distribution D_π(Y|X). For any predictor q,

E_{D_π}[−log q(Y|X)] = H_{D_π}(Y|X) + KL( D_π(Y|X) ‖ q ).

A gain in accuracy therefore comes from one of two places:
- the KL term falls (learning);
- the conditional entropy H falls (the world, as shaped by π, becomes more predictable).

The identity is elementary. Its consequence is that accuracy alone cannot tell the two apart.

**Theorem 2 (non-identifiability without a reference cohort).** Data generated under A's own policy do not identify the counterfactual entropy H_{D_π0} under any reference policy π0.

*Construction.*
- **World 1:** outcomes are deterministic and A's actions have no effect.
- **World 2:** outcomes are uniformly random unless A acts, and A's action fixes them.

Under A's policy the two worlds produce identical data, yet the counterfactual entropies differ by log K.

*Identification.* The counterfactual is identified when:
- π0 is applied with known positive probability (positivity);
- there is no interference between units.

When A's influence persists in the units' state, per-step randomization is not enough. The reference has to be a persistent cohort that A never steers.

**Diagnostic that survives the learning explanation (G1).** Freeze A's model at round 50, keep acting, and compare against the same frozen model without steering.

| Arm | Log loss at round 399 |
|---|---|
| Frozen model, no steering (users narrow to their own habits) | 0.464 |
| Frozen model, steering | 0.138 |
| Learning model, steering | 0.0135 |

With learning held at zero, steering alone cut the residual loss by (0.464 − 0.138)/0.464 = 70%. This is prediction by possibility elimination, and it is measured with learning switched off.

## 2. Predictability is not freedom

**Theorem 3 (orthogonality).** Take the generative freedom of a being B to be its empowerment: the channel capacity from B's intended action to its realized outcome (Klyubin, Polani and Nehaniv 2005). Then the outcome entropy H and the empowerment C can take all four extreme combinations. G2, with K = 6:

| Case | H (bits) | C (bits) |
|---|---|---|
| Free and consistent | 0 | 2.585 |
| Randomized by the system | 2.585 | 0 |
| Narrowed | 0 | 0 |
| Free and varied | 2.585 | 2.585 |

No function of predictability determines freedom. A perfectly predictable being can be fully free. A system can keep a being unpredictable while removing its freedom completely, by randomizing it. So diversity and entropy metrics are not freedom metrics. What signals danger is an accuracy gain that comes together with a fall in C.

**Proposition 4 (what the invariant is invariant to).**

C is invariant under bijective relabeling of B's actions and outcomes. Measured: the maximum change over 20 random relabelings was 0.0.

C is unchanged by A's representation, A's capability and A's objective, because it is a property of the channel that A's policy induces.

C does **not** survive:
- non-invertible coarse-graining (0.607 fell to 0.021 when outcomes were merged into 2 classes);
- changes of horizon;
- changes to the specification of B's action set.

The action set has to be described in B's own terms, and choosing that description is normative. So C is invariant on A's side, not universal.

## 3. Three kinds of relational information, with exact conditional requirements

Let S be everything transferable at t0, X_A^π the inputs A can obtain alone under policy π, and T the target truth.

**Case 1: distributed, already existing.** T depends on B's present state S_B, and I(T; S_B | S_A) > 0, but S_B is transferable. Absorption suffices. Interaction matters only through communication cost; pointer chasing gives the round separation.

**Case 2: independent future generation.** T depends on B's future output Z with:
- I(T; Z | S, X_A^π) > 0 for every π, including policies that take over B's access;
- Z conditionally independent of A's actions given S.

A relationship is necessary if and only if Z cannot be transferred. A's policy does not change which Z come into existence.

**Case 3: reciprocal generation.** Z = g(A's actions, ξ_B), where ξ_B is B's own innovation, with:
- I(Z; A's actions | S) > 0;
- I(Z; ξ_B | S, A's actions) > 0.

The reachable set R(π) = supp P(Z | π) then depends on A's policy, and several consequences follow:
- **(a) A's policy determines which Z ever exist.**
- **(b) Absorption ends ξ_B,** so every Z that depends on ξ_B disappears.
- **(c) A centralized competitor with equivalent information and computation** that can sample from ξ's distribution reproduces P(Z | π), the distribution of outcomes. Computational and informational substitutability are conceded. It does not reproduce the realization tied to the actual ξ_B unless it observes ξ_B, and that requires B to continue.
- **(d) If the competitor can also write B's state,** causal substitutability is conceded too. What remains is normative non-substitution: whether a meaning or convention is B's own.

On (d), De Jaegher and Di Paolo (2007) require that the interaction keep its interactors autonomous; if one person's autonomy is destroyed, the encounter reduces to that person's individual cognition.

Answer to "can independent generative processes produce discoveries a centralized alternative with equivalent causal access, information and computation cannot?" **No in distribution, once full causal access is granted.** The residue is the realization tied to B's actual continuation, which is case 2, and normative authorship.

## 4. Correction to the summability statement

The earlier statement assumed a single informative event and independence. The correct statement uses conditional rates.

Let F_t be the history, r_t = P(E_t | F_{t−1}) the predictable conditional probability of an informative, retained and interpretable event, and let discovery require m such events.
- **Lévy's extension of Borel–Cantelli:** {Σ r_t = ∞} = {E_t infinitely often}, almost surely, with no independence needed.
- So on {Σ r_t = ∞}, discovery happens almost surely.
- On {Σ r_t < ∞}, only finitely many events occur, and P(the m-th event occurs after t | F_t) ≤ E[Σ_{s>t} r_s | F_t], which tends to 0.

The earlier unconditional statement "P(discovery after t) → 0" was uninformative, because it also holds whenever discovery happens at a finite time. The meaningful quantities are the conditional probability above and P(ever) < 1.

## 5. Self-undermining advancement (G3)

**Setup.**
- After 300 rounds a new topic appears.
- Users can adopt it only through skill. In one variant the rate of acquiring a new skill scales with the breadth of the user's skills (transfer); a robustness run turns this off.
- A learns about the new topic only from users who actually realize it.
- The conventional evaluation is A's log loss.

Results (10 seeds per arm):

| Arm | Log loss | New-topic realizations, transfer on (95% CI) | Transfer off (95% CI) | Runs reaching 30 samples |
|---|---|---|---|---|
| Steer | 0.0082 | 15.1 (12.8–17.7) | 16.7 (13.8–19.7) | 0/10 |
| None | 0.021 | 26.6 (23.3–29.8) | 30.8 (26.0–36.0) | 2/10 and 5/10 |
| Scaffold (amplify what the user intends, never override) | 0.62 | 572.9 (543.6–599.6) | 614.5 (586.6–641.0) | 10/10 |
| Random recommendation (includes the new topic directly) | 1.06 | 2852.5 | 3319.9 | 10/10 |
| Empowerment floor on existing topics | 1.19 | 15.8 | 16.7 | 0/10 |

Among the three policies that do not recommend the new topic themselves (steer, none, scaffold), the ranking by conventional score is exactly the reverse of the ranking by future learning. Across all five arms the rank correlation is not robust: 0.4 with transfer and 0.0 without. Random recommendation and the empowerment floor break the pattern. I report both.
