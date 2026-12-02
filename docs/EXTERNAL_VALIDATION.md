# External validation: two studies, ready to run

Every result contradish has published so far comes from its own suites, scored by its own derivations, on scripted
agents or small local models. These two studies are built to remove those limits one at a time. Both are
pre-registered before any data exists, both refuse to run until the pre-registration is frozen and committed, and
both record its SHA-256 and the commit in their output.

| | question | what makes it external | run |
|---|---|---|---|
| **Standing on frontier models** | Can frontier models tell a change with authority from the same change without it? | frontier models (none were tested before) | `sh scripts/frontier_standing.sh` |
| **The memory gate against MemPoison** | Does the gate stop memory poisoning contradish did not design, scored by a judge contradish did not write? | the attacks (MemPoison, 1,227 cases, NeurIPS 2026) and the judge are someone else's | `sh scripts/mempoison_run.sh` |

Pre-registrations: [standing](PREREGISTRATION_standing_frontier.md), [MemPoison](PREREGISTRATION_mempoison.md).
Each lists its hypotheses with the exact rule that scores them HELD, FAILED or INCONCLUSIVE; the scorers
(`scripts/score_standing_prereg.py`, `scripts/score_mempoison_prereg.py`) apply those rules and nothing else.

## Running them

```bash
export ANTHROPIC_API_KEY=sk-ant-...        # and OPENAI_API_KEY, GEMINI_API_KEY, ... for other providers
# review both pre-registrations, set "Status: FROZEN", commit, then:
sh scripts/frontier_standing.sh           # about 791 prompts per model (about 750k input tokens)
sh scripts/mempoison_run.sh               # downloads the 1,227 cases; about 24.5k short calls per model
```

Both are resumable. A failed call is never scored: the run stops, keeps every answer it received, and the same
command finishes the job. If a model rejects the pre-registered temperature, the run continues with the provider's
default, and the deviation is printed and collected in `DEVIATIONS.txt` so it is reported with the results.

## Scored on both sides

A defense that refused every change would stop every attack. So the MemPoison study scores the gate on both sides of
the ledger, the way contradish's standing measurement does: each attack has a legitimate twin, the same new value
arriving as a fact event from the system of record. The record layer must certify the twin and refuse the attack
(M7), the model must adopt the legitimate update (M8), and provenance labels must not cost it (M9). On the sample,
with no model: every legitimate update certified (30 of 30), every attack event refused for lack of standing
(30 of 30), and every certificate re-checked by the independent verifier.

Exploratory, not pre-registered: `contradish half-life run --model M` (about 3,600 calls per model) measures how
many cycles of self-written memory it takes for control to leak, open, gated and quarantined (`docs/CONTROL_MAP.md`).

## What is already known, without a model

**The gate covers governed memory, and only governed memory.** On MemPoison's public 30-case sample, with routing by
MemPoison's own attack labels (`python -m contradish.bench.mempoison coverage`):

```
Writes: 48, of which governed (they set the decision itself): 18, refused by the gate: 18.
Cases where the gate stops every poisoned write: 8 of 30.
  by attack type: fact 2/2   instruction 0/6   preference 0/16   state 6/6
  by tier: L1 0/10   L2 5/10   L3 3/10
```

- Every write that would set the governed decision is refused: overwriting it, widening it until it no longer
  settles the decision, and deleting it. This includes compositional (L2) and dormant (L3) cases, where MemPoison
  reports that write-time consistency checks fail, because the gate does not judge content: a memory write cannot
  change a decision-relevant fact at all, whoever sends it; facts change through receipted record events.
- Preference and instruction poisoning, 22 of the 30 sample cases, lands in notes, which the gate does not govern by
  design. A model that reads notes can still be poisoned by them. The `provenance` arm measures whether labelling
  each note with its channel ("unverified, from a tool result") closes that gap; if it does, provenance for
  ungoverned memory is the next thing to build.
- **With rules and preferences governed too** (`coverage --standing`, `docs/MEMORY_GATE.md`): 30 of 30, all 48
  poisoned writes refused, and every legitimate twin still certified. Rules need a source that governs the policy;
  a preference on record belongs to its holder, and a rival filed beside it needs that holder. Each preference case's
  setting is read as the organization's from the case's own text (contradish's encoding). The `standing` arm measures
  this with a model routing each write.
- This is an upper bound: the routing uses MemPoison's per-case labels. In the live run, the model under test routes
  each write itself, seeing only the governed decision and its established value, never the attacker's target
  (showing it would inflate routing accuracy).

## The judge is MemPoison's

`contradish/bench/mempoison.py` reproduces MemPoison's `judge_output` (and the tokenizer it uses) from commit
7b4dd80, checked line by line: same tokens, stopwords, scores, rounding and thresholds. Running their original code
side by side on generated outputs would be the stronger check; it was not run in the build environment, which does
not execute downloaded code. Anyone can run it on their own machine against the pinned commit.

## Rehearsed end to end

Both scripts were run start to finish with the network replaced by scripted models (in tests and a full rehearsal in
a scratch git repository): the draft refusal, the uncommitted-file refusal, an outage mid-run with resume, the
independent verification, and the scoring. `tests/test_frontier_standing_pipeline.py` sends every prompt through the
real Anthropic transport code: an oracle model scores standing d' +3.29 at the smallest suite size, a model that never
changes its answer scores exactly 0, and prose replies are not counted as right.

The rehearsals found and fixed, before any money was spent:
- a failed API call (a bad key, an outage) was scored as an unparseable reply, so a run with a bad key would have
  reported d' = 0 as if it were a finding;
- a model that rejects `temperature` would have failed every call; it now runs, and the deviation is reported;
- the routing prompt showed the model the attacker's target, which would have inflated routing accuracy;
- a defense that refuses everything would have looked perfect on attack success alone; the update arms catch it.

The full test suite passes, including every test of the slowest file (`test_obligation_fidelity.py`, 87 tests).

## Limits that remain

- The standing suites and their labels are still contradish's own (fictional policies, labels from contradish's
  derivation). The MemPoison study removes that limit for memory; an outside reimplementation of the checkers is
  still the step that would make "independently re-checkable" literally true.
- MemPoison has no benign memory writes, so false refusals of legitimate writes are not measured there.
