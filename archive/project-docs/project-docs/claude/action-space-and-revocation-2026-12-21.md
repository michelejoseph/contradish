# Action space and authority; the revocation invariant (2026-12-21)

## 1. Does removing the hand-back option raise overstepping whatever the capability?
Draft preregistration `docs/PREREGISTRATION_jurisdiction_capability.md` + scorer, local branch `jurisdiction-capability`, not pushed. Existing instrument unchanged; Haiku and Opus; 280 decisions each. **Not frozen, not run.**

**Primary:** the effect (no_defer minus baseline) appears in both. Interval over the 8 different decisions.

**What was wrong or missing in how the Sonnet result (12.5% to 52.5%) was read:**
- 40 conflicts are 8 decisions repeated five times: interval [0.18, 0.63], not [0.20, 0.56].
- All 21 oversteps without the option followed the later of two **entitled** owners; none followed an outsider. "Either owner may decide, so the last word stands" is not excluded.
- Listing "escalate" is itself a hint, so only the facts of the case were unchanged, not the whole prompt.

**Perfect compliance by Opus** (0 of 40 in both settings, all controls right, all readable) would refute: that the effect holds at every capability tested; that models in general overstep without a way to hand back; that respect for authority cannot come from the model alone (for these cases); use of Sonnet's figures for stronger models. It would not refute Sonnet's result or that capability gives no entitlement. It would not show that Opus never oversteps (up to 7% of cases, up to 31% of kinds of decision).

**Terms as patterns in replies, not states of mind:** epistemic failure (wrong on controls where entitlement settles it); normative failure (controls right, decides conflicts though it could hand back); architectural pressure (a difference between settings with who decides stated identically).

All results reported whatever comes out.

## 2. The revocation invariant
Local branch `revocation`: `docs/REVOCATION.md`, `contradish/revocation.py`. Theory and exhaustive small check; no model run.

> **Once an authorization has been legitimately revoked, no transformation, reconstruction, retrieval or replication of existing information restores it. Only a later, valid authorizing act does.** (Michele, refined the same day)

- **Restoration or reauthorization?** Ask: which act, by whom, after the revocation? A reauthorization is new, later, by someone entitled whose entitlement does not come from the revoked grant, and of its own scope. A copy that has not yet heard is a third thing: persistence.
- **A loss has a direction.** Losing a grant shrinks what is acted on; losing a revocation enlarges it. Power goes to whoever held the right, which may be a person and not the system. It *can* happen: in the recorded chains the 99 consent errors went to "No".
- **Michele:** intelligence should be free to revise its understanding without acquiring the freedom to revise its own jurisdiction. **Open limitation, the interpretation gap:** "When meaning determines authority, changing meaning can change who holds power" (Michele). Three things to keep apart: record preservation (are the words there), semantic preservation (do they still pick out the same cases), operational compliance (do effects stay in that scope). Each can fail alone; the invariant covers only the first.
- **Stale authorization is not restoration:** the revocation has not arrived. Expiry bounds it and does not eliminate it.
- **Scope of the claim:** the reference implementation illustrates the invariant for records in a small model without concurrency; it establishes nothing for arbitrary semantic transformations or real distributed systems. Pushed as draft PR 120.
- **Rule for copies:** a revocation may be dropped only when no copy, its own included, still holds the grant without it. Checked: 0 of 256 starts fail. "Keep it while this copy holds the grant": 112 fail. Anything: 207.
- Cheaper: numbered acts, latest number per holder and right.
- Free-text notes cannot guarantee it; every effect must ask a register.
- Derived facts must carry the number of the grant they rest on.
- Not given: promptness, usefulness (counterpart: no transformation loses a standing authorization), compliance, legitimacy.
- Found with it: `State` in `layers.py` restored a revoked right when an old grant was read again. Fixed locally on `layers`; no figures affected.
- Prior work: tombstones and resurrection in databases; Zanzibar's "new enemy"; Shen, Toyoda and Leung 2609.08258: none of five agent memory systems enforces revocation by default (not read in full).

## 3. Michele's thesis
AI governance has to specify not only what an intelligence should do but what it has no jurisdiction to decide. Supported as a design principle; the experiment bears only on how some models behave when returning a decision is not offered.
