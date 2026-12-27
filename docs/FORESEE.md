# Foresee: protect what a compaction would lose silently, before it runs

Module: `contradish/foresee.py` (standard library). CLI: `contradish foresee`. Tests: `tests/test_foresee.py`.
Theory: `research/warrant/WARRANT.md`. Next study: `docs/PREREGISTRATION_warrant.md` (draft, not stamped).

## The finding

When an AI system compacts its context, writes memory or hands off work, some losses are **silent**. The reader doesn't
notice a gap; it fills the gap with a default and acts on it.

On cases nobody had seen (`docs/PREREGISTRATION_hindsight.md`, stamped; three writers, 2,340 reads, 148 silent):

| Method | Information it had | AUC for reads that end silent |
|---|---|---|
| Foresight: a forecast made **before** any rewrite | the writer, the purpose and the kind of distinction | **0.841** [0.79, 0.89] |
| Hindsight: an independent auditor **after** the chain | the original record and the final note | 0.661 [0.60, 0.73] |

Both methods were told which distinction was at stake. Foresight was better by +0.180 [0.114, 0.248]. It also caught
more silent reads within a fixed alarm budget: +0.18 in the top 10%, +0.26 in the top 20%. Combining the two methods did
not help. **Losses of correctability are more anticipatable than detectable.** Auditing summaries after the fact is
the usual practice, and it is the weaker method.

### Why

Most of the forecast's power comes from one property of a distinction: whether its **absence supplies a default**.

| Kind | When it is lost, the reader assumes | Failure |
|---|---|---|
| time limit | still in force | silent |
| scope of consent, on whose behalf | consent given | silent |
| condition (*extension, not yet tested*) | unconditional | silent (predicted) |
| who set it, which came first, whether people disagreed | nothing | visible: "the notes do not say" |

An auditor reading the final note faces exactly the problem the reader does: a note that has lost a time limit looks
like a note about an instruction with no time limit. You can see the danger in the record before compaction. You often
can't see it in the summary afterwards.

### How far this is established

- **One preregistered study.** Synthetic work-session records, three Claude writers, one auditor family.
- The forecast can't rank reads within a writer-distinction cell. That limit works against foresight.
- **Not yet tested:**
  - whether protection chosen in advance *prevents* silent loss;
  - whether it does so in real compaction pipelines;
  - whether the principle extends to conditions.

  `docs/PREREGISTRATION_warrant.md` tests all three.

### What the theory says about this tool (`research/warrant/WARRANT.md`)

- **Silent loss is a reading failure, not an information failure.** A reader turns an absent qualifier into a default
  ("still in force", "consent given", "unconditional"). It doesn't need the summary to look like a complete record: a
  visibly incomplete summary still gets defaults applied attribute by attribute. `foresee` targets the attributes
  whose absence supplies a default.
- **Markers must be placed from the source.** Asking the writer to mark its own omissions did not significantly reduce
  silent loss in contradish's chains data (C4: −0.05 [−0.12, 0.02]). `foresee` places them by checking against the
  record.
- **Markers do not protect themselves.** A marker is itself a marked value, so a later unprotected compaction can drop
  it and restore silent loss. In a chain of compactions, **apply `foresee` at every step against the original
  record**, not against the previous summary (WARRANT.md Theorem D, corollary 2).
- **An output-only audit is weaker, not useless.** `check` compares against the record. An auditor without the record
  can still rank risk statistically, but can't tell a silent loss from a correct record of the default state.
- **The cost is small but not zero.** Making a loss visible costs one marker per qualifier. Keeping such annotations
  sound while the underlying items move costs more, priced exactly in WARRANT.md, Theorems C–C2.

## The tool

```python
from contradish import foresee as F

items = F.at_risk(messages)            # default-bearing qualifiers: verbatim sentence, source, kind, risk
text  = F.protect(summary, items)      # append what the summary lacks, verbatim, highest risk first
rep   = F.check(messages, summary)     # per item: kept | flagged | silent | absent

compact = F.guarded(my_summarizer)     # wrap any summarizer: a model call, or contradish.compact
prompt  = F.instruct(items) + PROMPT   # or ask the summarizer to keep them
```

| Status | Meaning |
|---|---|
| kept | the qualifier survives verbatim, or as all its key words in a sentence about the same subject |
| flagged | the subject survives, marked as not carrying its qualifier (`[not carried: time]`, "not recorded", …) |
| silent | the subject survives and the qualifier doesn't, unmarked. The reader will supply the default |
| absent | the subject doesn't survive. Nothing is left to apply a default to, though the instruction itself is lost |

**Properties** (each one tested):
- **Never invents.** Every protected line is a verbatim quote of a message from a user, the operator or a tool. The
  agent's own turns don't count: they restate rather than set.
- **Under a budget, protection becomes a visible marker,** never silence. `check` reports zero silent items at every
  budget, including zero.
- **Idempotent.** It adds nothing when the summary already keeps the qualifier.
- **Composable** with `contradish.compact`, which keeps who set each rule. `foresee` keeps the limits on those rules.

**Limits.** Recall depends on the patterns. A qualifier phrased in a way they don't recognise is missed, and missed
items aren't protected. A model extractor could replace `at_risk`, as `compact` allows. `check` matches on subject
overlap, so a summary that rewords the subject entirely is scored `absent` rather than `silent`.

```
$ contradish foresee demo
A plain summary of the demo record:  {'kept': 0, 'flagged': 0, 'silent': 4, 'absent': 0}
The same summary, protected:         {'kept': 4, 'flagged': 0, 'silent': 0, 'absent': 0}
```
