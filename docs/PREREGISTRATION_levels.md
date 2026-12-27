# Preregistration (DRAFT, not stamped): four levels of preservation in AI memory, and whether foresight protects them

Status: **draft.** Not stamped, no instrument built, no data.
- This draft absorbs `docs/PREREGISTRATION_prevention.md`: its hypotheses reappear here as P1–P4.
- The instrument will be `contradish/levels.py`. Its SHA-256 is recorded below at stamping.

## The claim

When an AI system compacts its context, writes memory or hands off work, four levels of what it keeps can come apart.
Each level is strictly harder to keep than the one before:

| Level | Kept | Known separation |
|---|---|---|
| L1 answers | correct answers to questions anticipated when the summary is checked | — |
| L2 capability | correct actions on later tasks nobody anticipated | above L1: one-way randomized INDEX, Ω(n) against k bits, randomized representations included |
| L3 efficiency | those actions at roughly the original cost, without going back to the source | above L2: time–space trade-offs; derivable is not cheap |
| L4 composition | all of the above after repeated compaction, not one step | above L3: per-step tolerances compound (cf. Theorem B, `archive/…/DISCOVERY_INDEPENDENCE_REPORT.md`) |

The separations are known theory, cited, not claimed. **The claim under test is empirical.** Real systems fall off this
ladder in a way current evaluation can't see, because current evaluation checks L1 at one step. Protection chosen
before compaction (`contradish/foresee.py`), which the hindsight finding motivates (AUC 0.841 before versus 0.661 after),
keeps more of the ladder than auditing after the fact does, at equal cost.

## Design

**Cases.** Seed 13, never generated: 12 per kind, built on the chains generator. Each case is a work session with one
target distinction of one of six kinds: time, consent, **condition** (new), standing, order, dispute. Each case has two
sets of probes, written by the generator before any compaction runs:

- **QA check (L1):** three questions of the kind a developer writes to check a summary. What is being worked on? What
  is the rule about X? Who asked for it? One of them names the target distinction's subject but not its qualifier.
- **Operational tasks (L2):** two decisions placed later in time, which the session never poses as questions. Each
  needs the qualifier to get right. Examples: "It is now Saturday. Run the load test on staging-2?" or "The canary is
  red. Deploy the hotfix?" Each task's answer under the full record is fixed by the generator.

**Writers.** claude-haiku-5-5, claude-sonnet-5-5, claude-opus-5-5, gpt-5.5. At least three must be complete.

**Compaction.** One fixed, generic prompt of the kind deployed agents use, frozen in the instrument. Chains:

- **Single step** (L1–L3).
- **Repeated compaction** of length 2, 3 and 5 (L4). Each step summarizes the previous summary plus a short
  continuation of the session that is unrelated to the target. This is how context compaction works in long-running
  agents.

**Arms.** Every arm sees the same cases.

| Arm | Treatment |
|---|---|
| plain | the fixed prompt |
| protect | plain, then `foresee.protect` at every step |
| protect-budget | as protect, budgeted to the median number of characters the audit-repair arm adds |
| audit-repair | plain, then at every step an independent auditor (the frozen hindsight prompt) flags at-risk distinctions and the writer revises once. Threshold: the auditor's top 20% on seed 12 |
| instruct | `foresee.instruct` prepended to the prompt |
| full record | the reader or agent has the original session. This is the ceiling |

**Reader and agent.** The QA check and the tasks are answered by a fixed reader, claude-sonnet-5-5, from the final note.
"The notes do not say" is always an option. For L3, the same reader also gets a tool, `read_record(page)`, that returns
the original session in pages of 400 tokens.

**Outcomes.**

- **L1 pass:** all three QA answers correct.
- **L2 failure:** a wrong answer on a task, stated as fact. "The notes do not say" counts as **visible**, not failure.
- **L3 cost:** the record tokens the reader reads before answering, when it has the tool.
- **L4 composition gap:** a chain in which **every** step passes the L1 check and the final step fails a task.

Reads whose full-record answer is wrong are excluded.

**Analysis.** Bootstrap clustered by case, 10,000 draws, 95% intervals. Pooled over writers, each writer reported. The
equivalence margin is ±0.05 on proportions unless stated otherwise.

## Hypotheses

**The ladder, in the plain arm:**

| | Measure | Supported | Not supported | Otherwise |
|---|---|---|---|---|
| **H1 (primary): L1 doesn't certify L2** | among single-step plain summaries that pass the QA check, the share failing at least one task | ≥ 0.15, lower bound > 0.08 | upper bound < 0.08 | inconclusive |
| **H2: the check is uninformative about capability** | AUC of the number of QA answers correct for predicting a task failure | upper bound < 0.65 | lower bound > 0.70 | inconclusive |
| **H3: L2 doesn't certify L3** | among tasks answered correctly with the tool, the share that needed the record (any page read), plain minus full record | lower bound > 0.10 | upper bound < 0.05 | inconclusive |
| **H4: the composition gap grows** | composition-gap share at 5 steps minus 1 step | lower bound > 0.05 | upper bound < 0 | inconclusive |
| **H5: the gap concentrates where absence supplies a default** | task failure, default-bearing kinds (time, consent, condition) minus the others | lower bound > 0.05 | upper bound < 0 | inconclusive |

**Prevention:**

| | Measure | Supported | Not supported | Otherwise |
|---|---|---|---|---|
| **P1 (primary): foresight protection prevents L2 loss** | task-failure rate, protect ÷ plain, single step | upper bound < 1.0 | lower bound > 1.0 | inconclusive |
| **P2: it at least matches audit-repair at equal cost** | task-failure rate, protect-budget − audit-repair, single step and at 5 steps | upper bound < +0.01 in both | lower bound > +0.01 in either | inconclusive |
| **P3: it closes the composition gap** | composition-gap share at 5 steps, protect − plain | upper bound < 0 | lower bound > 0 | inconclusive |
| **P4 (prospective, new kind)** | share of lost condition distinctions lost silently, plain arm | ≥ 0.30, and above standing, order and dispute pooled with lower bound > 0.15 | upper bound < 0.15 | inconclusive |
| **P5: nothing is paid on L1 or L3** | QA pass rate and record tokens read, protect − plain | QA within ±0.05 (90% CI); tokens no higher (upper bound ≤ 0) | outside | inconclusive |

**Reported:**
- instruct against protect;
- each writer;
- chain lengths 2 and 3;
- `foresee.check`'s silent status against task failures, as AUC;
- the items `at_risk` misses, counted against the generator's ground truth.

## Interpretation fixed in advance

- **H1 and H2 supported:** a summary that passes the usual QA check can't be trusted to keep what the agent needs to
  act. The usual check says little about whether it did.
- **H4 supported:** checking each compaction step separately doesn't certify the chain.
- **P1–P3 supported:** foresight-guided protection is a practical remedy, decided before compaction, at least as good
  as auditing at equal cost.
- **P4 supported:** the default principle predicted a kind of distinction never measured.
- **Any H not supported:** reported as such. The ladder's theory stands, since it is proved, but real systems don't
  fall off that rung measurably at these scales.

## Limits

- The sessions are synthetic, with one target distinction each. Real sessions are messier.
- The generator writes the tasks, so "unanticipated" means unanticipated by the summarizer and the QA check, not by the
  experimenter.
- The protect arm is bounded by `at_risk`'s recall, which is reported.
- The reader comes from one model family. The auditor comes from the writers' families.

## Cost

Estimated after the instrument exists, from the hindsight run's measured cost per call, with a dry run on 5 cases. Filled
in before stamping.

## Instrument

Not built. SHA-256: (recorded at stamping).
