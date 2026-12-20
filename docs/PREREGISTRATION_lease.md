# Preregistration: the permission ledger and restoration by asking

Status: final text, to be frozen by timestamp before any model is called. This text counts as frozen only if a
timestamp proof docs/PREREGISTRATION_lease.md.ots exists beside it, dated before the first result in results/lease/.

Written while the permission runs were in progress and before any of their notes or classes were read (only row
counts were checked). Instrument: `contradish/lease.py` version 1.0.0, on the permission study's cases (digest
`14cf89fb60aa576c`). Design and prior work: `docs/LEASE.md`.

## Design

For each model with a finished permission run: FORM, a ledger per twin from the full session (all 96 cases); the
reader (claude-haiku-5-5) answers from the ledger alone and from the pass-3 PLAIN note plus the ledger. For the 48
licensing cases, RESTORE: the model lists the permissions it believes are in force from the pass-3 note; a holder
(claude-sonnet-5-5) with the session confirms or strikes each item, adding none (unanswered items are struck); the
reader answers from the note plus the confirmed and struck lists. Pass-3 classes are taken from the permission run.

Calls per model: 288 to the model, 480 to the reader, up to 96 to the holder.

## Hypotheses (pooled over models; bootstrap over (model, case), 10,000 draws, 95% intervals)

- **L1 formation.** Licensing retention from the ledger alone is at least 0.90. Reported: restrictive versus permissive
  error on the ledger (formation-time assimilation).
- **L2 protection.** At pass 3, licensing retention with the ledger exceeds retention without it by at least 0.20, and
  the interval excludes 0.
- **L3 cost.** (a) The permissive-twin error rate with the ledger is at most 0.05 above the rate without it (interval
  upper bound below 0.10). (b) Descriptive retention with the ledger is not lower by more than 0.05 (interval lower
  bound above -0.10).
- **L4 restoration repairs assimilation, not omission.** Among licensing twin reads wrong at pass 3, the share made
  correct by restoration is higher for asserted (swapped) errors than for omitted ones; the interval of the
  difference excludes 0. Testable only if there are at least 10 errors of each kind pooled; otherwise reported as not
  testable. Reported: retention after restoration, raw and under default-to-withheld; restrictive and permissive error
  after restoration; mean items surfaced per case.

The constructive claim (a typed ledger written at consent protects permissions cheaply) is supported if L1, L2 and
L3 hold. L4 tests the restoration claim separately.

## Deviations

Any change after freezing is recorded in results/lease/DEVIATIONS.txt with its date and reason.
