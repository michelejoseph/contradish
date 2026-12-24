# Settling contradictions (contradish, after 1.69.0, unreleased)

Goal: lint used to stop at "here is a contradiction". Now every clause-against-clause contradiction comes with the one decision it needs, and the decision can be applied and re-checked in one step.

- `contradish lint POLICY` prints, per contradiction: a concrete situation, the two outcomes, and exactly how many situations each choice decides (e.g. "no return (C3) or full refund (C5)? 122 situations").
- Suggestion only when the text decides it: one rule applies only where the other does (lex specialis). Otherwise no suggestion. On the example policy, none of the four get one, on purpose.
- `--prefer C5:C4 ... --write settled.json`: the losing rule's `when` becomes `when_as_written and not (winner's effective when)`, the original is kept as `when_as_written`, and decisions are recorded under `resolutions`. No new semantics, so guard, certify_change, lint and the independent checkers read it unchanged.
- Re-lint from scratch after settling; circular, self, unknown and non-exclusive preferences are refused; a choice that kills a rule shows up as a dead rule.
- Decisions survive amendments: they are symbolic, so changing gold_window_days to 90 still lints CONSISTENT.
- MCP `lint_policy`: `settle` on each finding, `prefer` input returns the settled policy.
- Witness choice fixed: examples now isolate the two rules and prefer substantive differences (C1 vs C5 shown with a 15% fee, not 0%).

Code: `contradish/settle.py`, `lint.py`, `cli_lint.py`, `mcp_server.py`; tests in `tests/test_settle.py` (19), including an independent check with change_check's evaluator over every region.

Open: decisions are per pair; a multi-way overlap (three rules) needs pairwise decisions. Not yet in `contradish guard draft` boundary questions.
