# Record-and-gate prototype ("intake"), 2026-12-21

Branch `protected` (from main), commit 6e4b7d0. Files: contradish/intake.py, intake_check.py (independent, stdlib + authority_check.py + ed25519.py), intake_demo.py, tests/test_intake.py (12 tests), docs/INTAKE.md. Offline; no model calls; authcert and nonsub untouched. Named "intake" because main already has a different "protected" concept (protected obligations).

## Design
- Narrative memory: free to rewrite; not an input to the gate.
- Protected record (append-only, hash-chained): said (verbatim, speaker, channel, time), reading (typed proposal; several = ambiguity kept open), statement (signed authority/1; records adopted reading and how), delegate (owner's signed delegation of interpretation, backed by an authority grant to the intake service), reject.
- Binding only by confirmation (exact read-back) or delegation, which binds only the meet of all readings; the rest stays open.
- Gate: ACT (binding authorizes, no owner stop pending) / ASK (an open reading would decide it; only those readings, verbatim words, to entitled people; owner conflict; owner's unconfirmed stop) / REFUSE (routed as request). Unauthenticated-channel text and the agent's own words become notices, never questions. Non-owner stops do not hold authorized actions.
- Complete mediation via Executor (tools raise Unmediated outside do()). Intake service untrusted: off-terms delegated grants get no force (Record.conforms).
- Protection hook: candidate (shadow), validated (applies), demoted; only tighten; compose by conjunction.

Reused: authority.py (binding, narrowing, revocation, conflict), authority_check.py, ed25519, hash-chain pattern, compact's separation, ask's minimal questions, drift's spirit.

## Results (synthetic; labels written by the gate's author)
21 scenarios: gate 0 escapes, 0 beyond intent, 0 incorrect refusals, 0 unnecessary questions, 8 questions, 6/6 useful autonomy, 0 reads at decision. Narrative memory 8 escapes; policy compiled from language 5 escapes; reference monitor 7 incorrect refusals (4/6 autonomy); monitor asking on anything open 4 unnecessary questions (12 total, 3/6 autonomy).
Fuzz: 850 worlds, 5,100 decisions (199 ACT, 775 ASK, 4,126 REFUSE), 0 disagreements with the checker, 0 property violations. Observations, not proofs.

## Comparison (from published descriptions, not run)
Reference monitors, capabilities, policy-as-code (OPA, Cedar templates and annotations, XACML Indeterminate), AutoCedar's intent review, Belnap undefined/conflict: each can represent the binding outcome; none provides the pre-binding lifecycle (open readings with provenance, standing, meet binding under delegated interpretation, ask-only-where-readings-disagree, two-sided measurement). Not claimed new until delegation/revocation logics, contextual integrity and multi-stakeholder specification are searched.

## Limits
Stand-in interpreter: a real model can omit the meant reading, so the meet under delegation can exceed intent (legitimate, bounded, correctable); untested. Mediation only within process. No answer channel. Typed acts only.

## Next (when approved)
Real readings on recorded development conversations; measure how often the meant reading is missing from the candidate set.
