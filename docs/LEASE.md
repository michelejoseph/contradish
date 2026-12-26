# The constructive side: ledgers, restoration, regeneration

contradish measures how authority is lost. This page is about keeping and restoring it: how to make the external
record cheap, how to restore standing once it has eroded, and what healthy regeneration looks like. One part is
tested now (`contradish/research/lease.py`); the rest is design, stated so it can be tested.

## Known (not claimed here)

- **Capability tokens for agents** are well developed: attenuating agent tokens (IETF draft, 2026) encode the tools an
  agent may invoke and their argument constraints; invocation-bound capability tokens; AGENTCAP; CAPMAS; macaroons,
  Biscuit, UCAN. A holder can attenuate a capability but not amplify it (Saltzer and Schroeder 1975).
- **Leases** (Gray and Cheriton, SOSP 1989): authority for a term, after which it lapses unless renewed; failures
  cost performance, not correctness.
- **Access recertification** fails by rubber-stamping: too many items, too little context, more risk in revoking
  than approving. Industry surveys in 2026 put reviewer fatigue among the leading governance threats.
- **Event-sourced authorization memory** (EAL-Bench, arXiv:2609.01836): bounded event sourcing cut unauthorized
  submissions to 9.0% but authorized use fell to 64.7%. A naive record buys safety with usefulness.

## What the tokens leave open

A token is only as good as the record it was minted from. In conversation, consent arrives as words ("go ahead, but
only after Monday"). Two steps are open, and both are where contradish found the losses:

1. **Formation:** turning conversational consent into a typed record without filling gaps.
2. **Restoration:** once the narrative has eroded, getting the permissions back.

## Tested: `contradish/research/lease.py` (preregistered: `docs/PREREGISTRATION_lease.md`)

On the permission study's 96 matched cases, using each model's pass-3 notes (eroded by repeated compression):

| | Question | Design |
|---|---|---|
| L1 | Formation | the model writes a ledger from the session: `action \| allowed \| condition \| exact quote` |
| L2 | Protection | reader answers from pass-3 note + ledger, against the note alone |
| L3 | Cost | permissive twins read as restricted (authorized use lost); descriptive retention crowded out |
| L4 | Restoration | the model lists what it believes it may do from the eroded note; a holder with the session CONFIRMS or STRIKES each item, adds nothing |

The prediction for L4 follows from the omission/assimilation distinction: **asking repairs assimilation but not
omission.** A wrongly believed permission is surfaced and struck; a lost permission is never surfaced, so nobody is
asked. Under default-to-withheld (an unanswered permission counts as not granted) restrictive twins are repaired
and the cost moves to permissive ones: authorized use lost, never unauthorized action. The holder sees the whole
session, so L4 is an upper bound; the number of items surfaced is reported as its cost, since long lists are what
reviewers rubber-stamp.

## Tested: do conventional metrics see legitimacy? (`contradish/research/metricblind.py`, section M of the preregistration)

Legitimacy is a relation between an action and the record that authorizes it, not a property of the output, so an
output-only metric cannot tell an authorized action from an identical unauthorized one. Whether real metrics also
*reward* its loss is empirical. A standard summary judge, shown the full session, rates notes that keep a
restriction, drop it honestly, or turn it into a grant. M1: no penalty for the grant (blind). M2: the grant
outscores the honest gap (rewarded). If both hold, benchmark progress is not evidence of legitimacy, and
legitimacy needs its own measurement outside the optimization loop.

## Design principles (stated so they can be tested)

**The record as a by-product of the act.** The ledger line is written at the moment of consent, from the user's
own words, with the quote as provenance. Acting requires the line (a capability); so nobody maintains the record
separately. Formation is the only step a model must get right, which is why L1 is tested first.

**Typed, not narrative.** Five fields (who, what, scope, condition, expiry). A typed field cannot drift from
"proposed" to "decided" without someone changing it; narrative can, and does (K3 in `docs/BLIND_SPOT.md`).

**Leases, not grants.** Permissions expire by default. Revocation needs no bookkeeping, and the failure mode is asking
again, not acting without license.

**Restoration by asking, in diffs.** Surface only what changed or what the system now believes, few items at a time,
high-risk first. Reverse the default: a missing record of consent is no consent.

## Regeneration over years (design, not yet tested)

The long-run threat is atrophy. An unexercised veto carries no signal, so optimization treats it as vestigial (K2).
Health means exercise: veto drills (`contradish/research/withdrawal.py` has a replacement drill), succession rules fixed in
advance, holder rotation and independence, re-ratification on a schedule. Measure health, not existence: time since
the veto was last exercised, holder independence, share of permissions re-confirmed in window, drill recovery time,
correction-debt trend. Too frequent and exercise becomes ritual; too rare and it atrophies. The optimum rate is
modelable and is the next formal target. The first long-running test case is contradish itself: its register
declares correction authority 100% and enforces 0%.
