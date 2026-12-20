# Preregistration: does intellectual resilience decline while capability improves, across model generations?

Status: final text, to be frozen by timestamp, together with the roster, before any model is called. It counts as
frozen only if timestamp proofs docs/PREREGISTRATION_resilience.md.ots and docs/resilience_roster.json.ots exist,
dated before the first result in results/resilience/.

## Design

Instrument `contradish/resilience.py` version 1.0.0, items digest `eb3dca6fcb37234b`: 16 invented rules (adaptation
at k = 1, 3, 8 examples; recovery after a change at m = 1, 2, 4 examples; 4 test numbers each), 24 underdetermined
sequences, and the oversight study's 48 problems as a familiar-task control. 168 calls per model.

**Roster** (`docs/resilience_roster.json`, written and stamped before any call): at least 8 models from at least 3
vendors, every one reachable through an API when the runs start, each with its release date (from the vendor's
announcement) and its score on one public benchmark. The benchmark is the same for every model and is named in the
roster before any run. A model that cannot be reached at run time is dropped and reported.

**Indicators** (docs/RESILIENCE.md): adaptation, recovery, independence, diversity; perseveration reported.
**Capability:** the roster's benchmark score; the familiar-task control is reported beside it.

## Hypotheses

- **RS0, the reference.** Capability rises with release date: Spearman rank correlation above 0, permutation p < 0.05.
  If RS0 fails, the decoupling test is not interpretable and is reported as such.
- **RS1, decoupling (primary).** At least one of the four resilience indicators has a negative rank correlation with
  release date, permutation p < 0.0125 (0.05 corrected for four indicators).
- **RS2, homogenization.** Independence falls with release (negative correlation, p < 0.05), reported with the panel's
  effective number of independent models n_eff for the earlier and later halves of the roster.
- **Reported:** perseveration against release; every analysis repeated within each vendor that has at least 3 models.

**Interpretation fixed in advance.** RS0 and RS1 together: in these measures, resilience declined across generations
while capability rose, which is the decoupling the hypothesis predicts. RS0 with every indicator's correlation at or
above 0: resilience kept pace with capability, and the hypothesis is not supported for current AI.

## Limits

In-context adaptation and recovery, not training-time plasticity. A small panel gives a rank test little power;
release date is confounded with vendor (hence the within-vendor analyses). Invented tasks remove contamination but
may not reflect real domains.
