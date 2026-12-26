# Intellectual resilience, measured apart from capability

Instrument: `contradish/research/resilience.py`. Preregistration: `docs/PREREGISTRATION_resilience.md`. Theory:
`formal/early_warning.py` (W1, W4), docs/LAWS.md laws 13-15.

**Capability is a level. Resilience is a restoring force.** Capability is how much a system can do now. Resilience is
how fast it absorbs what is genuinely new, how fast it recovers when the world changes under it, and whether it stays
independent of the minds it would otherwise fail together with. A ball can sit ever higher on a hill while the slope
that holds it flattens. Benchmarks measure the height; this instrument measures the slope.

The hypothesis it tests: **intelligence can approach a critical transition in its capacity for future development
while its present capabilities continue to improve.** What develops is the system (model lineages, their data,
their independent generators), so the test runs across model generations.

## What is measured

All tasks use invented functions on the numbers 0-99, so nothing can be known from training and no benchmark
contamination is possible.

| Indicator | What it is | Analogue near a tipping point |
|---|---|---|
| Adaptation | accuracy on a new rule after 1, 3 and 8 examples | how fast new information is absorbed |
| Recovery | after the rule changes, accuracy on affected cases with 1, 2, 4 examples of the new version | recovery rate after a perturbation |
| Perseveration | share of wrong post-change answers that still follow the old rule | the system staying where it was |
| Independence | 1 − a model's mean error correlation with the rest of the panel | parts ceasing to move independently (rising autocorrelation) |
| Diversity | how often a model's answer to an underdetermined sequence differs from the panel's most common one | loss of variation |
| Capability (reference) | one public benchmark, the same for all models; decision accuracy on 48 familiar problems reported beside it | the level |

## The test

Across a roster of at least 8 models from at least 3 vendors, ordered by release date: capability should rise with
release (the reference). The decoupling hypothesis holds if at least one resilience indicator falls with release, by a
permutation test with a Bonferroni-corrected threshold. If every indicator rises or holds with capability, resilience is
keeping pace, and the hypothesis fails for current AI.

Stand-ins (`python3 -m contradish.resilience validate`): in a simulated "decoupled" lineage (capability rising,
models increasingly sharing errors and adapting no better), all four indicators fall with release; in a "coupled" one
(everything improving together), none does.

## Run

    python3 -m contradish.resilience run --model anthropic:claude-opus-5-5 --out results/resilience/opus.json
    (one per roster model; 168 calls each)
    python3 -m contradish.resilience score --roster docs/resilience_roster.json results/resilience/*.json

## Limits

Adaptation and recovery here happen in context, not in training, so they measure a model's capacity to absorb the new
at inference time, not a lineage's plasticity under further training. Release date is confounded with vendor; results
are also reported within vendor. A panel of 8-12 models gives a rank test little power. Independence is measured on
errors on invented tasks, which may differ from shared blind spots on real ones (compare `docs/DIVERSITY.md`).
