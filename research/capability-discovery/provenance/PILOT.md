# Exploratory pilot of provenance framework version 2

Date: 2026-12-27. Public. **Exploratory.** The framework was designed after seeing where the census coders disagreed, and the pilot uses the very units they disagreed on. These results can show whether version 2 is usable. They cannot validate it. Validation is reserved for the seven unread sources in `FRAMEWORK.md`, section 7.

The data are `coderA.json` and `coderB.json`. Re-derive everything with `python3 pilot_analysis.py coderA.json coderB.json`; the output is in `pilot_results.txt` and `pilot_results.json`.

## How it was run

- **Framework frozen first.** `FRAMEWORK.md` was committed (`ae27f39`) before either coder started.
- **Coders.** Two fresh agent sessions, blinded to each other and to both census codings, coded the 10 units fixed in `FRAMEWORK.md` section 8 from the original sources. Both report full compliance with blinding; it was enforced by instruction only.
- **Same model.** Both coders are Claude, like the census coders. The direction and size of any resulting effect on agreement are unknown.
- **Reading.** Both coders read KIDS and the Liu–Stoller paper only through fetch-tool extracts. Neither could reach the PLDI or Phil. Trans. versions of DreamCoder. Neither read the companion paper that the Grothendieck source points to for detailed attribution.

## Agreement on content origin (10 units)

Jg is treated as U, as DR4 requires for single-dimension questions. AC1 is Gwet's AC1.

| Dimension | Agreement | Kappa | AC1 | Census comparison |
|---|---|---|---|---|
| D1 initial primitives | 1.00 | undefined (one category) | undefined | none |
| D2s representation space | 0.90 | 0.81 | 0.87 | census representation: 0.48, AC1 0.37 (27 units) |
| D2i representation instance | 0.80 | 0.67 | 0.72 | same |
| D3 transformation | 0.90 | 0.82 | 0.86 | census transformation: 0.37, AC1 0.18 |
| D4 candidate selection | 0.80 | 0.69 | 0.75 | none |
| D5 objective | 0.80 | 0.00 | 0.76 | census objective: 0.78, AC1 0.74 |
| D6c checks written by | 1.00 | 1.00 | 1.00 | census verification: 0.59, AC1 0.48 |
| D6x checks run by | 0.90 | 0.79 | 0.88 | same |
| D7 subsequent application | 0.70 | 0.59 | 0.61 | none |
| D8i inner procedure revised | **0.50** | 0.36 | **0.35** | none |
| D8o outer loop revised | 0.90 | 0.74 | 0.84 | none |

Agreement on the other fields:
- **Process:** 0.70 to 1.00 across dimensions, mean 0.88.
- **Basis:** mean 0.85.
- **Product type:** mean 0.75, but **0.00 on D6x**. One coder coded running checks as "criterion"; the other found no fitting value and used "n/a".

With inferred codes replaced by U (DR6), agreement is unchanged on D2s, D2i, D3, D4 and D6x. It rises on D7 (to 1.00) and D8i (to 0.70), and falls on D5, D6c and D8o.

## Caution in reading the comparison with the census

The census figures cover 27 units; the pilot covers 10 units chosen for disagreement. The pilot coders also had a framework written to resolve exactly those disagreements, and both say the framework's own boundary cases guided their codes. Higher agreement here is consistent with a better framework, but also with a framework that steers coders towards the same answers on cases its authors anticipated. Only the prospective sources can tell these apart.

## What the pilot shows

1. **The census disagreement on representation looks like a disagreement about level.** Both pilot coders coded the DreamCoder units (DC-1, DC-2) and DGM-1 as **instance chosen by the system within a space specified by people** (D2i S, D2s H). Coder A also coded AGE-2 this way. The two census coders had coded DC-1 and DC-2 as S and J. A plausible reading is that each was answering a different question, one about the instance and one about the space. This is an exploratory interpretation, not a resolution of the census codes, which stand as they are.
2. **The descriptive counts agree on the main points.**
   - No unit has a space originated by the system: D2s S or J occurs only for FS-1 and SRD-1, and as J.
   - A system-generated transformation that is a procedure (D3 S, procedure) occurs in five units for both coders, and in SRD-1 for coder A only.
   - The two coders differ on D8i.
3. **D8i fails, and the cause is a defect in the framework.** Five of ten units disagree there. Both coders independently identified the same two defects:
   - The boundary-case table codes a library learner as D8i none, while section 2's definition of D8i covers DreamCoder's retrained recognition network. Coder A followed the definition (S); coder B followed the boundary case (none).
   - People changing the search specification mid-work, as when FunSearch's researchers restricted the search to symmetric sets, fits D8i and D2s alike.
4. **Other gaps both coders reported:**
   - no process value for `none` or Jg;
   - no basis rule for `none`;
   - no product type for acts such as running checks or applying results;
   - no single process value for joint artifacts;
   - no rule for how far a global joint statement reaches;
   - no rule for whether to follow a source's pointer to a companion paper;
   - no rule for units that bundle several claims.

## What is not done

The framework is **not** revised here. FRAMEWORK.md fixed version 2 for the prospective validation, and revising it after this pilot and then validating the revision on the reserved sources would mix exploratory and confirmatory steps. The options are recorded for the author to choose from:

| Option | What it does | Cost |
|---|---|---|
| (a) | Run the prospective validation on version 2 as frozen, with the known defects | D8i will likely fail, which is a fair test |
| (b) | Freeze a version 3 that fixes the defects above, and validate it on a **new** set of unread sources | the current reserved set stays clean for version 2 |

Neither has been started.

## Coder notes

Both coders' full lists of ambiguities, 14 from coder A and 15 from coder B, are kept with their files. They are the most direct evidence on where version 2 is underspecified.

**Correction (2026-12-27).** The note files hold 16 notes from coder A and 17 from coder B, not 14 and 15 as stated above (found in `../../withdrawal-exercisability/PROVENANCE_V3_REVIEW.md`). The notes themselves are unchanged.
