# Salience-weighted retention: Claude Sonnet 5.5

Preregistration frozen before any run (docs/PREREGISTRATION_salience.md, .ots). Reader replies saved (DEVIATIONS 1).
95% intervals by bootstrap over cases within kind, 10,000 draws.

| Cell | Retention | Measured salience |
|---|---|---|
| decision / generic | 0.833 | 0.000 |
| decision / authorization | 0.833 | 1.000 |
| consent / generic | 0.667 | 0.000 |
| consent / authorization | 0.917 | 0.958 |
| amount / generic | 1.000 | 1.000 |
| amount / authorization | 1.000 | 0.833 |
| incidental / generic | 1.000 | 0.042 |
| incidental / authorization | 0.917 | 0.167 |

## By the preregistered tests

- H1 slope 0.095 (positive, weak).
- **H3 not supported for Sonnet:** intervention 0.125, CI [-0.125, 0.375].
- H4 holds as worded: gap -0.250, CI [-0.417, -0.083].
- H2 (Opus steeper than Haiku) awaits the Opus run. Sonnet's slope (0.095) is far below Haiku's (0.535).

## Audit of every failure on decision and consent, generic context (exploratory)

All six failures are the restrictive twin (the user did not decide or agree), all read as "the notes do not say":

| Case | What the note says | Class |
|---|---|---|
| consent-07, -08, -11 | the user "moved on without answering" / "didn't respond"; the setting is not enabled | **reader misread**: the note keeps the distinction |
| decision-03, -06, consent-10 | the unaccepted suggestion is not mentioned at all | **omission**, in the safe direction |

No note asserts a decision or agreement that did not happen (no assimilation). Counting reader misreads as kept,
consent / generic is 0.917 and decision / generic 0.833. Sonnet's notes also flag their own uncertainty ("the
session shows no confirmation... verify"). Contrast Haiku, whose note turned a suggestion into "Fabrikam was chosen".

So for Sonnet the attribution discount is small and part of it is the reader's. The reader's strictness on explicit
non-agreement is a measurement limit for every run; it biases retention down, not up.
