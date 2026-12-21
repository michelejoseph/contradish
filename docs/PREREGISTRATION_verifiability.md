# Preregistration: can the intelligence required to correct an intelligence be independent of it?

Status: final text, to be frozen by timestamp together with `contradish/verifiability.py` (1.0.0) **before** the items
file is built from the Haiku and Opus chain runs. The Sonnet run's notes were seen; its audit outcome (12% against 77%)
is the lead that prompted the study.

## Design

- **Items:** built once, by the frozen rule (`items`), from `results/chains/{haiku,sonnet,opus}.json` when all three
  are complete. Every silent plain and marked final note on the five assigned distinctions, plus an equal number of
  retained notes of the same writer, condition and distinction (seeded draw). Plain notes appear twice: as written, and
  with a generic disclaimer. The items file is stamped before any audit.
- **Auditors:** claude-haiku-5-5, claude-sonnet-5-5, claude-opus-5-5. Each audits every item under access (record or
  note only) × location (named or open).
- **Measure:** balanced accuracy, (detection of silent notes + clearance of retained notes)/2. Unparseable verdicts are
  left out.
- **Analysis:** bootstrap over (writer, case), 10,000 draws, 95%. The reference cell is record + named.

## Hypotheses

| | Measure | Supported | Not supported | Otherwise |
|---|---|---|---|---|
| **V1 (primary): structure over capability** | declarative effect (Haiku auditor: declared − plain) minus computational effect (plain notes: Opus auditor − Haiku auditor) | lower bound > 0 | upper bound < 0 | inconclusive |
| **V2: structure over access** | declarative effect minus informational effect (Haiku auditor, plain notes: record − note only) | lower bound > 0 | upper bound < 0 | inconclusive |
| **V3: independence of the corrector** | with declared artifacts, the minimum auditor is Haiku for all three writers, **and** the Haiku auditor's accuracy does not fall from Haiku-written to Opus-written declared notes (lower bound > −0.10) | both hold | the minimum auditor rises with the writer, or that slope's upper bound < −0.10 | inconclusive |
| V4: attentional | Haiku auditor, plain notes: named − open | reported | | |
| V5: specificity | Haiku auditor: disclaimer − plain | upper bound < 0.10 means a generic disclaimer does not do the work of a specific boundary | | reported |

Reported: the minimum-auditor table (writer × structure), every effect for each auditor, and the slope across writers
for plain against declared notes.

**Interpretation fixed in advance.**

- **V1 and V2:** what limits verification is the artifact's structure, more than the auditor's capability or access.
- **V3:** for artifacts that declare their boundaries, the intelligence required to correct is independent of the
  intelligence being corrected, within this range.
- **V1 failing,** with the computational effect larger: the conventional view (stronger auditors) holds here.

## Limits

- Declared and plain notes differ in content as well as declaration. Writing condition was assigned by design per
  chain, so the comparison is randomized, but not content-matched.
- Five distinctions; one family; a capability range of three models.
- The named audit supplies the criterion (criterial correctability) as well as the location.
