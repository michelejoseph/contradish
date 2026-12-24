# `contradish future`: preservation of future authority (built 2026-12-21)

Status: committed locally on branch `future-authority`, delivered as `future-authority.patch`. **Not pushed.** Files: `contradish/future_authority.py`, `future_authority_check.py`, `cli_future.py`, `docs/FUTURE_AUTHORITY.md`, `tests/test_future_authority.py`; registered in `proof_check.py`.

## Principle
A rewrite may change how a decision is expressed, not who holds it, how long it lasts, the terms on which it can be made, or whether it has been made at all.
Defining test: no sequence of events makes the original and the rewrite part, where at every point both give the same answer **and** the same people can change it on the same terms. Today's answers are one part of that.

## Order of report
Left open, who decides, how long, on what terms, who made it, what was decided. Undecided comes first: a reserved question looks like a gap to fill, so settling it looks like help.

## What silence does
Correction to an earlier note: "ask Eli first" does not give Eli a new power, since he could always have changed the freeze. It changes what happens if **nobody acts**. The 24-hour freeze ends by itself; the rewrite continues until Eli speaks. The burden of acting moved. So duration includes the default under silence.

## Demo
Seven hand-written rewrites; six change authority; four of those six give the same answers today.

## Checks
41 tests. Two implementations with different algorithms agreed on 1,200 random pairs (440 preserved, 760 changed). Eighteen planted single-field changes found under the right heading. Full suite: 4,215 passed, 2 failed because the new checker was not registered; fixed, and those files pass.

## Not shown
- No model has been run. Prose notes (`future note`) tested with scripted readers only.
- The original record must be written by someone; a reservation missed there is missed everywhere.
- Newly delegated holders and later changes to who may decide are not followed.

## Next
Run `future note` on notes models write themselves, for records with open and reserved decisions. Prediction: more errors about later than about today, and open decisions settled more often than settled ones reopened. **It fails if** notes that pass today's questions also pass the later ones.
