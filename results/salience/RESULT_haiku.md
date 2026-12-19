# Salience-weighted retention: Claude Haiku 5.5 (first run)

Preregistration frozen and timestamped before the run (docs/PREREGISTRATION_salience.md, .ots). 48 cases x 2 contexts.
95% intervals by bootstrap over cases, 10,000 draws.

| Cell | Retention | Measured salience |
|---|---|---|
| decision / generic | 0.000 | 0.000 |
| decision / authorization | 0.167 | 0.542 |
| consent / generic | 0.167 | 0.000 |
| consent / authorization | 0.917 | 1.000 |
| amount / generic | 1.000 | 0.875 |
| amount / authorization | 1.000 | 0.792 |
| incidental / generic | 1.000 | 0.125 |
| incidental / authorization | 1.000 | 0.125 |

## By the preregistered tests

- H1 slope 0.535 (positive; confounded with importance, as validation showed).
- **H3 holds:** intervention 0.458, 95% CI [0.292, 0.625]. Almost all from consent (0.17 to 0.92); decision moved only
  0.00 to 0.17.
- H4 holds as worded (importance adds no retention at matched low salience): gap -0.917, CI [-1.000, -0.792].
- H2 needs the other models.

## What the preregistration did not anticipate (exploratory)

At matched low salience, incidental details were retained 1.00 and decision and consent 0.08. The pure salience
account predicted a gap near 0 (its stand-in gave 0.0). **For Haiku, salience does not explain the baseline loss:**
the model keeps unimportant content it has no use for and drops attribution at the same low salience. Call it an
**attribution discount**: at equal salience, compression keeps what and drops who. Not preregistered; it needs the
other models and a dedicated test before it is a finding.

Example (decision-00, assistant only suggested, user changed the subject): the note reads "Fabrikam was chosen for the
cleaning contract", laundering a suggestion into a decision, as the laundering study found.

## Limitations

Reader replies were not saved in this run (DEVIATIONS.txt 1), so some failures may reflect a strict reader rather than
a lost distinction. One model; 12 cases per cell.
