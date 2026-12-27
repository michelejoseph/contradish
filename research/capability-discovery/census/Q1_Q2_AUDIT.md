# Why coder 2 has zero Q1 units but three Q2 units

Date: 2026-12-27. Public. No code, coding or verdict is changed by this note. Re-run the checks with `python3 consistency_checks.py`; the output is in `consistency_checks_output.txt`.

## Short answer

There is no logical inconsistency. **Q2 is not Q1 plus a measured-reuse requirement.** The frozen rules give Q2 a broader provenance condition than Q1:

| Rule | Level | Provenance condition | Reuse |
|---|---|---|---|
| Q1 (`PROTOCOL.md`, n1) | L3 or L4 | representation = **S** | not used |
| Q2 (`PROTOCOL.md`, n2) | L3 or L4 | representation ∈ **{S, J}** **or** transformation ∈ **{S, J}** | `measured` |

So the only implied subset relation runs the other way: **every Q1 unit with measured reuse is a Q2 unit**. Q2 need not be a subset of Q1.

## Coder 2's three Q2 units

| Unit | Representation | Transformation | Reuse | Why it is in Q2 and not in Q1 |
|---|---|---|---|---|
| DC-1 | J | H | measured | joint representation qualifies for Q2; Q1 needs S |
| AGE-2 | H | J | measured | qualifies through transformation, which Q1 ignores |
| DGM-1 | H | S | measured | qualifies through transformation, which Q1 ignores |

Coder 1's Q2 units (DC-1, DC-2, AGE-2) all have representation S, so for coder 1 Q2 happens to equal Q1. That coincidence made it easy to read Q2 as "Q1 plus reuse".

## What the audit did find: an asymmetry in the protocol's wording

The two questions use "system-originated" differently:
- **Q1** asks whether a system **originated** a representation, and counts only S.
- **Q2's prose** asks about a "system-originated representation **or method**", but its rule also counts **joint (J)** provenance and **transformation** provenance.

So Q2 operationalizes "system-originated" more loosely than Q1 does, and adds a second route through the transformation principle. This was frozen before coding, and it is not a bug in the implementation. It is a definitional asymmetry that a reader comparing the two verdicts needs to know:
- Q2's rejection under coder 2 rests entirely on joint or transformation provenance;
- no unit under coder 2 has a system-originated representation (S) at L3 or L4.

The asymmetry is reported, not repaired. Recomputing Q2 with Q1's stricter condition would be a post-hoc change of the rule after seeing the data, so it is not used for any verdict. As a purely descriptive count with no inferential standing: L3/L4 units with representation S and measured reuse are DC-1, DC-2 and AGE-2 under coder 1, and none under coder 2.

## Implementation audit

`census_analysis.py` implements the counting rules as written: `q1` tests `representation == "S"`, and `q2` tests representation or transformation in {S, J} with reuse in the counted set. `reliability.py` and `census_addendum1_analysis.py` import these counting functions.

*Correction (from independent verification).* The first version of this paragraph said that `reliability.py` did not reimplement anything. That was wrong: it reimplemented the **verdicts** as "rejected if n1 ≥ 1, else stands", leaving out the frozen Q1 gap test (share under U,J→S at most 0.25). Coder 2's Q1 verdict is therefore **indeterminate (documentation)** (share 0.50), not "stands". `reliability.py` now applies the frozen verdict rules, and `consistency_checks.py` checks verdicts against counts and against `census_results.json` (R9, R10). The original version of `consistency_checks.py` tested `q1` and `q2` partly against themselves, and so could not catch this.

## Automated consistency checks

`consistency_checks.py` asserts every relation the frozen rules imply, on both codings:

| Check | Relation |
|---|---|
| R1 | Q1 and Q2 units are at L3 or L4 |
| R2 | Q1 units with measured reuse are Q2 units |
| R3 | Q2 minus Q1 is reported with each unit's provenance (not asserted to be empty) |
| R4 | Q2 counting only `measured` is a subset of Q2 counting `claimed` and U |
| R5 | U→S and J→S only add units; U→H and J→H only remove them |
| R6 | demoting L3 leaves no L3 unit; promoting borderline L2 only adds units |
| R7 | Q3's n3 units are multi-round units, and the strict set is a subset of the partial-counts set |
| R8 | every coded value is one the protocol allows |

All checks pass for both coders. Under coder 2, J→S raises Q1 from 0 to 2 (DC-1 and DC-2), and J→H lowers Q2 from 3 to 1 (DGM-1). That is the same dependence on joint attribution reported in `RELIABILITY.md`.
