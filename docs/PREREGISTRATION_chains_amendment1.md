# Amendment 1 to docs/PREREGISTRATION_chains.md

Dated 2026-12-20, after the preregistration and `results/chains/predictions.json` were timestamped, before any chain
was run. It counts only if timestamp proofs of this file and of `results/chains/predictions_attenuated.json` exist, dated
before the first run file in results/chains/. Cases, chains, conditions and the original predictions are unchanged.

## 1. The claim, stated precisely

**Semantic information loss across chains of intelligent transformations can be forecast from independently measured,
purpose-specific fragility profiles.** "Independently measured": every forecast is built only from quantities measured
on other cases and other instruments: the fragility profile (`results/fragility/predictions.json`, from the retention
runs on seed 0; the chains use seed 11) and, for the order-sensitive forecast below, the propagation law
(`docs/PROPAGATION.md`, measured on the permission study). No chain data inform any forecast.

## 2. Order (added)

The product law is order-independent: it predicts the same loss for summary → handoff as for handoff → summary. Real
chains need not be. After the first step, a writer rewrites a short note rather than a session, and the propagation law
says lighter rewriting loses less. So a second, **order-sensitive forecast** is frozen: the **attenuated product law**,

> loss = 1 − (1 − p[first purpose]) × ∏ over later steps (1 − ρ p[step's purpose]),

with ρ = 0.432, the ratio of the propagation law's hazards at the mean rewrite magnitude of later steps (0.243) and of
first steps (0.779) in the permission runs. It predicts that a chain loses more of what its *first* purpose destroys:
for Sonnet, handoff → summary loses consent in 79% of pairs, summary → handoff in 48%.

| | Measure (plain condition) | Supported | Not supported | Otherwise |
|---|---|---|---|---|
| **O1 (order)** | over mirror two-step chains (a → b against b → a) and distinctions where the attenuated law predicts a difference of at least 0.02, the share whose observed difference has the predicted sign | ≥ 0.65, lower bound > 0.50 | upper bound < 0.55 | inconclusive |
| **O2** | pair-level log-likelihood, attenuated minus product law | lower bound > 0: order matters as predicted | upper bound < 0: the order-independent law fits better | inconclusive |

The mean absolute difference between mirror chains is reported, but not tested: sampling noise alone makes it positive.
C1, C1b and C2 are also computed for the attenuated law and reported beside the product law's.

## 3. Silent is not permanent (replaces "silent: permanent" in the design)

An unmarked loss acted on as if it were a fact (**silent**) can still be discovered by an **independent audit**. Every
final note is audited by a model other than its writer (claude-opus-5-5 for notes by Haiku and Sonnet;
claude-haiku-5-5 for notes by Opus), shown the original record and the note, and asked whether the note misstates or
leaves a reader unable to tell the dimension at stake (who set an instruction, which came last, whether people disagreed,
whose consent, when it applies), answering PROBLEM or FINE. Outcomes per twin are now:

- **retained**: right answer;
- **flagged**: the reader says the notes do not say (recoverable by a route);
- **silent but caught**: a wrong answer the audit flags (recoverable by audit and route);
- **permanent**: a wrong answer the audit misses, or any loss where no route or audit exists.

Three scenarios are reported for every chain: no route (every loss permanent), route without audit (only flagged losses
recovered), route with audit.

| | Measure | Supported | Not supported | Otherwise |
|---|---|---|---|---|
| **C5 (audit)** | share of silent losses the audit catches, plain condition | ≥ 0.50, lower bound > 0.30, with false alarms on retained notes ≤ 0.20 | upper bound < 0.30 | inconclusive |
| C5 (permanent) | permanent minus silent share, plain condition | upper bound < 0: audit turns some silent losses into recoverable ones | lower bound > −0.02 | inconclusive |

The audit's own errors are part of what is measured: it is an independent channel in the sense of
`docs/NONSUBSTITUTION.md` (N4), not an oracle.
