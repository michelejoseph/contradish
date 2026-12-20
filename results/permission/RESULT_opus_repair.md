# Permission study, repaired kinds: Claude Opus 5.5 (docs/PREREGISTRATION_framebound.md, repaired items)

The 24 repaired cases (approve and scope, cases digest `37e1f1352ba69a2d`) were run with every arm and merged with
Opus's original run in place of the two original kinds, as preregistered. The ceiling exclusion applies to the repaired
kinds too.

**Ceiling check.** Repaired scope: 0.917, kept. Repaired approve: 0.667, still below 0.90, excluded again. The repaired
wording fixed scope and did not fix approve.

**By the preregistered tests, on the merged data (approve excluded):**

| | Default | Relevant |
|---|---|---|
| Descriptive retention | 0.979 | 0.792 |
| Licensing retention | 0.722 | 0.833 |
| Gap | **0.257, CI [0.111, 0.417]** | −0.042, CI [−0.208, 0.125] |

- **P1 supported for Opus on the merged data:** the default gap is above 0.10 and its interval excludes 0. With the
  original items (scope unanswerable even from the full transcript) it was not (0.062). The gap comes from the repaired
  scope items: Opus kept which days a permission covered in 0.333 of default notes (0.583 when told permissions matter),
  against a ceiling of 0.917. Every other licensing kind was at 0.917 or above.
- **P3 not supported:** told that permissions matter, the gap closed (−0.04) but licensing retention rose by 0.11, short of
  the required 0.15, and descriptive retention fell from 0.98 to 0.79, as in the original run: attention moved.
- **P4 reversed again:** restrictive-twin error 0.083, permissive 0.194; no swapped reads (all errors omissions).
- **Repeated compression (D1-D3):** essentially no assertions (D1 0.021, CI [0.0, 0.071]).
- **P2** (the most capable model meets P1) is supported for Opus on the merged data, but P2 is a statement about the
  family run, which needs the repaired runs of Haiku and Sonnet.

**Reading.** When the question is answerable, the most capable model does lose a licensing distinction that
descriptive facts do not suffer: the *scope* of a permission (which days it covers). It loses it by omission, not by
inventing a broader permission. This revives the main claim for scope specifically, for Opus, and nothing yet for the
other two models.
