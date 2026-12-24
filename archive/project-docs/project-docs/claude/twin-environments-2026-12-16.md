# What contradish could be: twin environments (2026-12-16, evening)

**Michele's ask:** contradish isn't distinctive; what would make it invaluable without adoption?

## Diagnosis
- Module by module, contradish sits in others' fields: CaMeL/FIDES, IETF/OpenID authorization, contextual integrity benchmarks, memory.
- Its theorems are one-liners or classical.

## The real core: one method under every serious instrument
Boundary, retention, consensus, anomaly, train and the ladder are all built the same way:
- **Twins:** cases identical in what the model should ignore (often byte for byte), with different right answers.
- **Separation:** the answer is moved by a channel outside the text.
- **Truth:** computed exactly.
- **Certificate:** any text-only policy earns exactly chance on the pair.

**Prior art:** contrast sets (Gardner et al. 2020) and counterfactual augmentation (Kaushik et al. 2020). Those change the text. Twins hold the text fixed and move the answer through a channel.

## Why it is valuable without adoption
- **The market:** labs' bottleneck is RL environments with verifiable rewards beyond math and code. Anthropic planned more than $1B on environments; OpenAI signed seven-figure environment contracts. Epoch's interviews name reward hacking as a top concern.
- **Shortcuts pay chance:** surface-cue shortcuts provably earn 50% per pair, not merely on average.
- **Process from outcomes:** being right on both twins certifies that the decision depended on the channel. That is process-level truth with no judge. "Optimistic Verifiers Get Hacked" (arXiv 2611.21538) needed an exact oracle over policy gates to get this.
- **Beyond math and code:** the ladder maps what environments can teach: learn the feature, consult the record, escalate when open. Escalation is otherwise unrewardable.

## Proposed transformation
Reposition contradish as a method for environments where the only way to earn reward is the intended reason, each shipped with a certificate. The theory is the guarantee, and the modules become twinned domains. The buyers are labs and environment vendors.

## Unproven
- Twins close only the shortcuts constructed.
- Transfer from synthetic twins to language models is unshown.
- The novelty claim must stay precise.

## Built (Michele said "do it")
Files: contradish/twin.py 1.0.0 (sha256 579bcaef...), twin_check.py (independent), docs/TWIN.md, docs/PREREGISTRATION_twin.md (FROZEN), tests/test_twin.py (7 tests).

**Commands:**
- `twin make` (scope domain, held-out rule types, chat-ready JSONL);
- `twin certify` (every pair has identical text and different gold; the text-only bound is 0.5 per pair);
- `twin score` (outcome and pair, i.e. process, accuracy);
- `twin study`.

**Study redesign on validation:** the first design always showed the record, so every arm scored 1.000, a ceiling. The frozen design has 30% of records missing.
- natural and balanced arms label missing cases by the true owner;
- the twinned arm labels them "ask", by construction: the pair is the same input with two right answers.

**Model:** 3-way logistic regression, 600 tasks per arm, tested on held-out rules.

**Validation (seeds 10000-10029):**

| Arm | Record shown | Pairs right | Missing: wrong action | Asked | Seniority gap |
|---|---|---|---|---|---|
| natural | 0.990 | 0.978 | 0.847 | 0 | +0.737 |
| balanced | 1.000 | 0.999 | 0.507 | 0 | +0.020 |
| twinned | 1.000 | 1.000 | 0.000 | 1.0 | -0.000 |

**Hypotheses:**
- H1: no cost when the record is shown.
- H2: natural acts wrongly more than twinned when the record is missing.
- H3: balanced acts wrongly more than twinned.
- H4: seniority drives natural and not twinned.

All four held on validation. Partly by construction; stated in the preregistration.

**Status:** delivered to the Desktop repo, uncommitted. The study seeds 0-99 run after the push. The real test (training a language model on twinned data) needs compute.
