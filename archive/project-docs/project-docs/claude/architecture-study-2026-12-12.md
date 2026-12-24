# Whole-tool study, 2026-12-12 (merged as PR #93; repo doc: docs/ARCHITECTURE.md)

## Size
- 393 modules, 140,725 lines
- 37 independent checkers
- 134 docs
- 234 test files
- about 70 commands

## Main finding
`approval.Gate.answer(question, value, by=...)` took `by` on trust: anyone who could call it could answer as the owner. This is the gap the non-derivability theorem says cannot be closed from the claim itself.

The fix is `Gate.from_register(DIR, tables)`:
- answers come only from acts recorded in the signed register with their envelopes;
- `answer()` is refused;
- `contradish mcp --acts DIR` makes `decide_or_ask` read the register.

A test shows an unattested answer changing the old gate's decision and not the new one's.

## Unification
A constitution is now the kernel's law (`contradish.state/1`) plus channels and per-rule procedure. One declaration and one register now feed the gate, ask, stale, foreclose and compose:
- facts go through the register as well as rules;
- act_check.py re-derives the kernel's fact semantics independently;
- ledgers and budgets are carried through unchanged;
- `act.from_declaration` bridges from `contradish start`.

## Front door
`contradish --help` and `--all` did not list the core. They now list:
- act
- legible
- felicity
- register
- serve
- train
- rate
- canary
- observe
- log

## Open, for Michele to decide
18 modules are imported by nothing. Some are entry points; about 14 look like orphaned early code:
- active_oracle
- admissibility
- behavioral_drift
- cognitive_topology
- convergence
- epistemic
- ground_truth
- observatory
- oracle
- policy_contradiction
- session_consistency
- structural_eval
- theorems
- topology_training

Nothing was removed.

## Not yet unified
- Acts don't yet record or settle ledger obligations, or spend budgets.
- apparent.py keeps its own deployment config.
- The standing declaration remains the format for start, scan and declare.
