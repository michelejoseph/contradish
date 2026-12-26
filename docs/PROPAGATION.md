# How correctability survives or deteriorates across transformations

Theory: `formal/propagation.py` (P1-P5, exact). Measured law: `contradish/research/propagation.py` (exploratory). Replication:
`docs/PREREGISTRATION_propagation.md`. Builds on `docs/CORRECTION_INVARIANTS.md`, `docs/RECOVERABLE.md` and
`docs/MINIMUM_COST.md`.

## The state of a distinction

A distinction a later decision may need passes through transformations (summaries of summaries, handoffs,
distillations). After each step it is **present**, **lost but correctable** (the loss is marked and a route back
survives), or **lost silently**. Three rates govern it at step k: the **hazard** h_k that a present distinction is
lost, the **marking fidelity** m_k that a loss is marked, and the **persistence** ρ_k that a marked, routed loss stays
correctable (the mark is carried forward and the route survives).

## The theory (exact)

| | Result |
|---|---|
| **P1** | **Loss is absorbing inside the chain.** Situations once merged stay merged along any chain of internal transformations. Correctability never rises without something from outside. |
| **P2** | **Survival is a product.** P(present after n steps) = ∏(1 − h_k). It stays positive through an unbounded chain **if and only if the total hazard Σh_k is finite**: chains whose steps become near-identity rewrites keep a share for ever; constant or slowly falling hazards (h_k ∝ 1/k or slower) take it to zero. |
| **P3** | **Correctability lasts as long as its most durable carrier.** κ_n = S_n + Σ_j S_{j−1} h_j m_j ∏_{i>j} ρ_i (exact, against step-by-step chains); with constant rates it decays at max(1 − h, ρ). |
| **P4** | **Sealed marks and external routes.** If marks cannot be dropped and routes live outside the chain (ρ = 1), long-chain correctability tends to the marking fidelity m, not to zero: a chain can lose all content and keep correctability exactly as far as its losses were marked. |
| **P5** | **Re-anchoring.** If each step re-checks against the source with probability g, correctability reaches a stationary level that rises with g (0, 0.35, 0.71, 1 for g = 0, 0.05, 0.2, 1, at h = 0.2, m = 0.5, ρ = 0.9). |

These give the quantitative design rules: keep the total hazard finite (let later steps converge to near-identity),
make marks durable and routes external (P4), and re-anchor periodically (P5).

## The measured law (exploratory)

What sets the hazard of a step? In the permission study's repeated-compression runs (Haiku, Sonnet and Opus 5.5; 864
twin reads, 2,592 steps), a step's chance of losing a present distinction rises with how much it **rewrites** the
representation (1 − word-level similarity between input and output): fitted hazard 6% at rewrite 0.1, 8% at 0.3, 12% at
0.5, 21% at 0.9. Steps that rewrote little (≤ 0.3) lost 7.4% of present distinctions; steps that rewrote a lot
(≥ 0.6), 16.6%. This explains the shape of the curves: models and variants that nearly copy their previous note on
later passes (Haiku with a "Not recorded" line: rewrite 0.16 and 0.12) stopped losing, while Opus kept rewriting
(0.38 and 0.34) and kept losing. Chains are not geometric in the number of steps; they are governed by cumulative
rewriting, as P2 predicts.

**How predictive it is, honestly.** Leave one model out:
- **Step level:** the rewrite law predicts which steps lose better than a step-count model (held-out log-likelihood
  −1,037 against −1,050).
- **Retention levels across models:** it does not. Mean absolute error 0.119, against 0.104 for step-count and 0.047
  for a geometric model calibrated on the model's own first step. Models differ in baseline fragility far more than
  rewriting explains.
- **Calibrated on a model's own first step, predicting its later steps:** a slight edge (0.067 against 0.071 for a
  constant hazard calibrated the same way). It captures the flattening of near-copying chains, and misses Opus's
  continued decline, which is larger than its rewriting predicts.

So rewrite magnitude is a real, content-agnostic, cheap predictor of where correctability is lost, of moderate strength.
It does not yet make the theory predictive of absolute levels. The pattern was found in data already seen, so it is
exploratory. Its coefficients are now frozen for a preregistered replication on runs not yet made.

A caution about observation: answers missing after one step were correct after the next 24% of the time. Information
cannot return inside the chain (P1), so this is reader noise and lucky rephrasing; the model treats it as such.

## What is new

Absorbing chains, infinite products and data processing are classical. What is added is the decomposition of
correctability into content, marks and routes with separate rates (P3), the sealed-marks limit (P4), and the measured
dependence of the hazard on rewrite magnitude rather than chain position.
