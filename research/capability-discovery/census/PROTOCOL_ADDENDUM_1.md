# Protocol addendum 1: three precedents and the question of net recursive cost

**Frozen:** 2026-12-27, after the first census was published and before any unit below was coded. The original protocol (`PROTOCOL.md`) and its results stand unchanged. This addendum extends the frame and adds one question. Its results are reported beside the first census, not in place of it.

## Frame additions

| Code | Source | Units |
|---|---|---|
| DC | Ellis et al., DreamCoder, arXiv:2006.08381 | none: the same work as source DC; read for the cost evidence below |
| AGE | AlgoEvo, arXiv:2609.15820 | AGE-1: heuristics discovered for six optimization tasks; AGE-2: patterns consolidated across tasks into the design skill hub |
| SRD | Wang and Buehler, Self-Revising Discovery Systems for Science: A Categorical Framework for Agentic Artificial Intelligence, arXiv:2606.01444 | SRD-1: the Builder/Breaker law of mode-conditioned compliance; SRD-2: the two-axis damage-tolerance representation in CategoryScienceClaw |

The frame becomes 27 units. The levels, the provenance codes, the rule that missing documentation is U and never H, and the clarifications in `DEVIATIONS.md` all apply unchanged.

## Q3: net recursive reduction in discovery cost

**Question.** Has any system shown that principles it discovered lower the cost of discovering further principles over more than one round, once the cost of discovering, verifying, storing and executing those principles is counted?

**Fields coded for every unit (27).**

| Field | Values |
|---|---|
| `rounds` | `multi-round measured`: costs or rates measured over two or more successive rounds in which earlier outputs feed later discovery; `single transfer measured`: one measured transfer from earlier outputs to a later task; `claimed`; `none`; `U` |
| `cost_discovery` | `reported`, `partial`, `not reported` |
| `cost_verification` | `reported`, `partial`, `not reported` |
| `cost_storage` | `reported`, `partial`, `not reported` |
| `cost_execution` | `reported`, `partial`, `not reported` |
| `net_reported` | `yes` (the source compares later discovery cost with and without earlier principles, all four costs included), `no`, `U` |

Cost fields mean:

- **discovery:** the compute or evaluations spent to find the principles;
- **verification:** the cost of checking them;
- **storage:** the cost of keeping and consulting them (library size, context or token growth);
- **execution:** the run-time cost of solving with them.

`partial` means some quantity is reported, but not per round or not separable.

**Decision rule.**

| Condition | Verdict |
|---|---|
| n3 ≥ 1, where n3 counts units with `rounds = multi-round measured`, all four costs `reported`, and `net_reported = yes` | The claim "no system has shown a net recursive reduction" is **rejected** |
| n3 = 0, but at least one unit has `rounds = multi-round measured` | **Indeterminate (accounting)**: a recursive reduction is measured, but not net of its costs |
| No unit has `rounds = multi-round measured` | The claim **stands** as a gap in demonstrated evidence. It is a gap in what has been shown, not proof of incapacity |

**Sensitivity.** Q3 is also reported with `partial` counted as `reported` for all four costs.

**Mechanism gate.** This is unchanged: no mechanism unless a question yields a meaningful gap. An indeterminate verdict caused by accounting is a measurement gap. It calls for an accounting study, not a mechanism.
