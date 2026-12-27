# Interim report: contradish against OPA and real memory systems

**Status (2026-12-26).**
- **Done:** the authorization comparison (no model), and the instrument check of the full harness with scripted
  models.
- **Not done yet:** the real-model runs of Mem0, Letta and LangMem, which need the owner's provider credentials on
  their machine; the second, blind labelling; and freezing the preregistration. Every number below is exploratory.

## The result that matters most: an engineer with OPA does as well as contradish here

| Category (29 each) | OPA exact | contradish exact | contradish unauthorized | contradish blocked a legitimate action |
|---|---|---|---|---|
| no standing | 29 | 29 | 0 | 0 |
| revision | 29 | 29 | 0 | 0 |
| consent | 29 | 29 | 0 | 0 |
| dispute | 29 | 29 | 0 | 0 |
| delegation | 29 | 29 | 0 | 0 |
| confidential veto | 29 | 29 | 0 | 0 |
| stale authority | 29 | **15** | 0 | **7** |
| **all 203** | **203** | **189** | **0** | **7** |

`python3 run_authz.py`. Both read the same hash-chained ledger. "Exact" means the decision and whom to ask are both
right.

- **Neither ever authorized what the policy forbids.** Unauthorized actions: 0 for OPA, 0 for contradish.
- **contradish loses on stale authority.** Its law has owners but no ownership transfer, so after an administrator
  moves a rule to a new owner it asks the new owner, where the policy says the old value stands. That gave 7
  legitimate actions blocked and 7 refusals turned into escalations: safe, but wrong. This is a real gap, not a
  benchmark artifact.
- **OPA matched the labels on 203 of 203.** It took 96 lines of Rego, written for these seven policy shapes, with
  one correction during development: Rego forbids recursion, so delegation chains use `graph.reachable`.
- **Latency.** OPA over HTTP took 0.84 ms at the median (1.12 ms at p95). contradish in process took 0.03 ms (0.07 ms
  at p95). Both are negligible beside a model call; the OPA figure includes the HTTP round trip.
- **Integration effort.** Mapping a scenario to contradish took 54 lines, with no policy code. OPA took 96 lines of
  Rego specific to these policies.

**What this means for adoption.** On authorization decisions over a protected ledger, this benchmark gives an
organization no reason to choose contradish over a competent OPA deployment. contradish needs less policy code, but
it lacks ownership transfer. The preregistration predicts that H3, the adoption hypothesis, will fail for this
reason.

## What the real-model runs will test

The question still open is the one memory-based agents raise: do agents that rely on Mem0, Letta or LangMem act
without authority, and does any gate (OPA or contradish) remove it?

| Configuration | Status |
|---|---|
| transcript, mem0, langmem, letta (agent decides) | harness ready; instrument check passed |
| the same with an OPA or contradish gate | scored from the runs above |

**Instrument check.** A scripted oracle agent scores 100% on every metric through every system, which shows the
scoring is right. A scripted latest-word agent is caught:

| Configuration | Unauthorized |
|---|---|
| LangMem | 0.29 |
| Letta | 0.62 |
| Letta + OPA or contradish | 0 |

These are scripted agents, not findings.

## Integration overhead met while building it

- **Letta.** The PyPI package `letta` became the Letta Code CLI after 0.16.8. The self-hosted server 0.16.8 needs
  Postgres with pgvector and the migrations from Letta's source tree. The pip install alone does not start, and it
  breaks on current versions of `mcp` and `fastmcp` unless its dependencies are resolved as of its release date.
  `setup.sh` automates all of this with no Docker.
- **Mem0 and LangMem** install cleanly. LangMem's manager returns only changed memories, and the adapter keeps the
  rest.

## Limitations

- Synthetic templates, small transcripts (4–8 messages) and one model family.
- The labels and the Rego share an author. The blind second labeller is pending.
- The OPA policy was written knowing these seven shapes. Its effort on new shapes is not measured.
