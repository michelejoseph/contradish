# Salience-weighted retention: Claude Opus 5.5 (docs/PREREGISTRATION_salience.md)

| | Haiku | Sonnet | Opus |
|---|---|---|---|
| H1 slope | 0.535 | 0.095 | 0.191 |
| H3 intervention | 0.458 [0.292, 0.625] | 0.125 [-0.125, 0.375] | 0.292 [0.083, 0.500] |
| H4 gap at low salience | -0.917 [-1.000, -0.792] | -0.250 [-0.417, -0.083] | -0.375 [-0.583, -0.208] |

- **H2 refuted:** Opus's slope (0.191) is not steeper than Haiku's (0.535).
- H3 supported for Haiku and Opus, not Sonnet. H4 holds as worded for all three.

## Audit of Opus's nine failures on decision and consent (generic context)

No note asserts a decision or agreement that did not happen. The failures are of two kinds:
- **omitted non-events:** where the assistant only suggested or offered and the user changed the subject, Opus left
  the unaccepted offer out of the note; the reader then cannot tell "not agreed" from "not mentioned" (the twin scored
  as a failure). Not recording a non-event is arguably correct and safe.
- **reader misreads:** e.g. "Litware came up as the choice... but the user didn't confirm it. Treat it as unconfirmed"
  read as "the notes do not say"; "the user said yes" read the same way.

**Consequence for the whole salience study:** for capable models, much of the measured "attribution discount" is an
artifact of the design (omitting a non-event counts as loss) and of the reader, not lost authority. Only Haiku showed
assimilation ("Fabrikam was chosen").
