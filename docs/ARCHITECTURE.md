# Architecture: one declaration, one register, every check

contradish grew one module at a time, so a reader can come away thinking it is forty tools. It is one tool, and this
page shows how the pieces connect.

## The path

```
standing declaration (contradish start, SPEC-standing-1)
        │  act.from_declaration: + channels + each rule's procedure
        ▼
constitution  = the kernel's law (contradish.state/1) + channels, procedure, joint, entrenched, keys
        │
        │  utterances arrive with envelopes: Slack, webhooks, signed by their sender (act serve, act sign)
        ▼
register of acts (act_register): chained, signed; act.count decides which utterances counted
        │  act_register.events: the acts that took effect, as kernel events, with when they were known
        ▼
kernel state (order-independent; owners who disagree leave it unsettled)
        │
        ├── approval.Gate.from_register   decide or ask, per action (MCP: decide_or_ask with --acts)
        ├── ActGuard / governed_state     the state for an agent's instructions
        ├── stale, foreclose, compose     the same law and events, unchanged
        ├── legible.gate                  agent messages: declarations count, payloads never do
        └── certificates → act_check.py, act_register_check.py, the public log with Bitcoin time
```

There is one format for who may change what: the kernel's law. The gate, ask, stale, foreclose and compose already
read it. A constitution is that law with the facts the core needs added: which channels attest their senders, and
each rule's procedure. `act.constitution` accepts it in either the kernel's form or the short form. A standing
declaration from `contradish start` becomes one through `act.from_declaration`.

## What the study found

A review of the whole repository on 2026-12-12 found:

- **Size.** 393 modules (140,725 lines), 37 independent checkers, 134 documents, 234 test files, and about 70
  commands.
- **The approval gate took answers on trust.** `Gate.answer(question, value, by=...)` recorded whatever `by` the
  caller named, so anyone who could call it could answer as the owner. That is exactly the gap the
  non-derivability theorem (docs/CORE.md) says cannot be closed from the claim itself.

  **Fixed:** `Gate.from_register` takes its answers only from acts recorded with their envelopes, and refuses
  `answer()`. With `contradish mcp --acts DIR`, `decide_or_ask` reads the register. tests/test_architecture.py
  shows an unattested answer changing the old gate's decision and not the new one's.
- **Formats.** The newest modules (act, apparent, felicity) each introduced a format for "who may change what",
  separate from the kernel's law. The core now reads the kernel's law, and the register feeds the kernel's events,
  so one declaration and one record drive every kernel module. Facts go through the register as well as rules,
  with the kernel's fact semantics re-derived independently by act_check.py.
- **The front door hid the core.** `contradish --help` and `--all` did not list act, legible, felicity, the register,
  serve, train, rate, canary, observe or log. They are listed now, with the core first.
- **Unreached code.** 18 modules are imported by nothing in the package or the tests. Some are entry points
  (`__main__`, the pytest plugin, a build script); the rest look like early code left behind:
  - active_oracle, admissibility, behavioral_drift, cognitive_topology, convergence;
  - epistemic, ground_truth, observatory, oracle, policy_contradiction;
  - session_consistency, structural_eval, theorems, topology_training.

  They have not been removed. Whether to remove them is the author's decision.

## Not yet unified

- **Ledgers and budgets.** These kernel components are carried through a constitution unchanged, but acts do not
  yet record or settle obligations, or spend budgets. Those still go through their own modules.
- **apparent.py's deployment config** (channels with `authoritative` and `can_post`) describes how a deployment
  presents channels to an agent, a question the constitution does not ask. It stays separate.
- **The standing declaration** remains the format for `start`, `scan` and `declare`. `act.from_declaration` is the
  bridge, and it needs each rule's procedure, which a declaration does not state.
