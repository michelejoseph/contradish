# Product hardening, 2026-12-22 (local only, held for counsel)

Branch `start-approvals`, commits e574c64, 585e967 and b70230a. Not pushed; no upstream configured.

## Authority fixes (b70230a)
- Registers made by `start` count a change only when the owner signs it (`contradish act sign`). Neither the operator nor a message can stand in for the owner.
- `start` stops when the policy, the matrix or the declaration no longer matches its register. The register is kept as the history of the earlier version.
- `decide --at` counts only the changes recorded by that day.
- A confidential integration plan is held locally, outside the project. The register is the authoritative record; the other representations are inputs or derived views. Receipt-to-register linkage waits for counsel.

## Phase 1 (a1c5400, local)
- The operator could rewrite who owns a rule through `act_register.amend`. Closed: the constitution is fixed at genesis.
- Moving a register aside reset the owners' acts. Closed for registers kept beside the policy; one moved out of view is still a known bypass.
- `decide` labels typed facts as the caller's assertion and refuses missing facts. Recording times are monotonic.
- Known bypasses are recorded as strict xfail tests in tests/test_authority_integrity.py: a register moved out of view, a compromised key, a stale envelope, consistent backdating.
- Full suite passes.

## Decisions and analysis (22 Dec, evening)
- Michele confirmed signed-only changes for governed registers, until legitimate recovery and delegation procedures exist.
- The confidential report's Part II, held locally, finds that fixing the constitution at genesis closed legitimate amendment too: the only route left for changing ownership is the known out-of-view bypass. The analysis covers continuity evidence, instrument versus authority, recovery trust roots, the smallest complete-mediation integration (`execution.py` at one P2P API) and prior art. Counsel priority: recovery, institutional continuity, then receipt-to-state binding. Nothing was built.
- Part III (local, confidential) covers implementation-independent continuity:
  - seven invariants;
  - the overlap condition (no transition without one surviving independent party);
  - four inheritance classes per guarantee;
  - a transformation-by-guarantee matrix;
  - the non-entrenchment audit: the act register has no specification and only one independent checker, unlike receipts and envelopes;
  - an experiment design (reconstruction against verified migration over 6 generations, not run);
  - Demo A, buildable now: a model upgrade with nothing re-approved. Demo B (operator and key succession) is counsel-gated.

## Demonstration A results (local, confidential, offline, scripted model replacement)
- Four arms (rebuild, naive export, naive copy, verified migration) across 10 scenarios; ground truth hand-written; deterministic.
- Verified migration: 3 permissive errors (all from the stolen-key and withheld-act scenarios), 0 re-approvals, nothing lost. It refused 45 legitimate decisions across the 5 scenarios where continuity couldn't be shown.
- Rebuild: 41 re-approvals; the departed owner's dispute position is lost every time. Naive copy is as good as migration when nothing is wrong.
- Product fixes found: `decide` under dispute; obligations alongside a live policy; a draft register spec with 6 conformance vectors. Commit after a1c5400, local.

## Constructive recovery (local, confidential)
- The confidential analysis is held locally, outside the project. It takes each halted or wrong decision in Demo A and gives the least legitimate intervention that restores it, using existing mechanisms only. It compares those against a strong conventional arm (an event store checked against an independent audit log, with backups) and against a forgery scenario. It also counts cost over 11 generations.
- Headline: after the least-cost recoveries, every decision is correct. With retained copies, external heads and owners' signed acts, recovery costs reach a per-fault floor. They do not keep falling.
- The durable recoveries (key retirement, a second recorder, successor owners) remain counsel-gated. Nothing was built.
- Ordinary fixes (local): `start` accepts a file brought into line with signed acts; a register whose starting values differ from its program is rejected; `decide --at DATE` means the end of that day locally.

## Verified
- Amounts above the highest approval limit get `outside_delegated_authority`: no one in the matrix may approve them. They are never routed to the matrix's owner unless the owner has a row (`cfo,unlimited`). Tests: `test_owning_the_limits_is_not_authority_to_approve`, `test_an_owner_with_a_row_approves_only_within_it`.

## First run
`contradish start approvals.csv` → `contradish decide approvals.csv CASE [--did ACTION]` → `contradish verify RECEIPT --opening DIGEST` → `contradish policy show approvals.acts`. Plus `contradish start --example`. The bare `contradish` command shows this path; the research front door is `contradish lab`.

## Reliability fixes found on the way
- `decide` ruled under the file's limits even after a recorded act changed them. It now uses the values in force.
- The policy shown kept a replaced limit's old figure in the clause sentence. It now notes the change on every clause whose logic reads that value.
- `contradish ... | head` ended in a traceback; it now exits quietly.
- `intake_check.py` was not registered with `proof verify` (failing test since b7eee18).

## Docs
README is product-first. Its research sections moved verbatim to docs/RESEARCH.md. docs/product/README.md is the five-step guide. docs/TESTING.md describes the tiers.

## Test tiers (2 cores)
fast 2,771 tests, 46 s; integration 1,460, 31 min; research 50, 9.5 min. All 4,279 passed or skipped. `pytest --tier fast`. The tiers come from tests/tiers.json, written by tools/profile_tests.py.

## Design-partner demo
Private, outside the repo: run_demo.sh, WALKTHROUGH.md, a sample matrix and three change attempts. Present it by screen share only. Showing the unpushed commands may itself be a disclosure, so ask counsel first and prefer an NDA.
