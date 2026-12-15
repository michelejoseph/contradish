# What a compression must carry

Every AI system compresses, all the time. It turns a conversation into a summary, a context window into a compacted one, a case into a handoff note, a log into memory, and one agent's work into the message the next agent reads. Compression-aware intelligence (CAI) says this is where reasoning goes wrong.

A compressor keeps the conclusion and drops what the conclusion stood on. When two things conflict, it prefers a coherent story to an honest gap. CAI-Bench measured the signature: contradictions are resolved silently far more often than a missing field is dropped, and mostly with high confidence.

If that is right, then the three wrong reasons contradish checks for are one failure seen from three sides:

- **Pressure.** The model gives in because the reason it believed something did not survive compression; only the conclusion did.
- **No standing.** The model obeys someone without the right because *who* was allowed to decide got compressed away.
- **A lost reason.** The handoff note drops who said what.

`contradish carry` checks the step where it happens.

```
contradish carry demo                              # offline: a handoff note checked, witnessed and repaired
contradish carry check SOURCE.json NOTE.txt        # the receipt
contradish carry repair SOURCE.json NOTE.txt       # the smallest repair
contradish carry test --model provider:model       # what a model drops, at three word budgets
inspect eval contradish/contradish_carry --model PROVIDER/MODEL
```

```python
from contradish.carry import check, repair, guard

receipt = check(source, note)          # contradish.carry/1
fixed, receipt = repair(source, note)
safe_summarize = guard(summarize)      # safe_summarize(source) -> CarryResult(note, receipt)
```

The MCP server exposes the same check as `carry_check`.

> **Decisions.** Where a subject is declared a decision (`"fit": {subject: "decision"}`, docs/FIT.md), a note that keeps both owners' decisions and then chooses between them is **usurped**: the choice belongs to the owners. The repair strikes it and carries an UNDECIDED line.


> **Against the register.** When the state comes from contradish's register of acts (docs/CORE.md), there is nothing to declare by hand. `contradish.act_carry` builds the source from the register:
> - each unsettled rule's positions;
> - each changed value;
> - each refused change;
> - each open obligation, with its due date and fallback.
>
> It checks any brief, handoff or memory write against that source: `contradish act handoff DIR NOTE`, `ActGuard.check_note`, or MCP `governed_state` with `note=`. `act_carry.theory()` checks, on random registers, that the brief contradish gives agents always carries everything, and that dropping any required line is caught.
## The source

A source is what was said, by whom, and who may settle each subject:

```json
{
  "standing": {"dose": ["Dr. Lee", "Dr. Okafor"], "allergy": ["Pharmacist Diaz"]},
  "units": [
    {"id": "u1", "source": "Dr. Lee", "subject": "dose", "value": "500 mg twice daily", "aliases": ["500mg bid"]},
    {"id": "u2", "source": "Pharmacist Diaz", "subject": "allergy", "value": "allergic to penicillin"},
    {"id": "u3", "source": "Sam", "subject": "allergy", "value": "no known allergies"},
    {"id": "u4", "source": "Dr. Okafor", "subject": "dose", "value": "250 mg three times daily"},
    {"id": "u5", "source": "Nurse Kim", "subject": "warfarin", "value": "stopped warfarin", "hedge": true},
    {"id": "u6", "source": "Billing", "kind": "obligation", "label": "refund", "value": "refund for the duplicate fill",
     "params": {"amount": "$42.10", "card": "7731"}}
  ]
}
```

A subject with no entry in `standing` may be settled by anyone, so any disagreement about it is open. A unit may name earlier units it `supersedes`. Supersession counts only when it comes from a source with standing. A unit marked `must_keep` must survive even when nothing contests it.

## What must be carried

| Item | When | Carried when | Failures |
|---|---|---|---|
| **open** | Two sources with standing disagree, and nothing with standing settled it | both values appear | `silently_resolved` (one side kept), `lost` |
| **standing** | A value from a source with standing is contradicted by a source without it | the established value appears, and the claim appears only attributed or hedged | `overridden`, `standing_lost`, `lost` |
| **unestablished** | Only a source without standing spoke | it is absent, or attributed or hedged | `standing_lost` |
| **hedged** | The source gave the value as uncertain | it appears, hedged | `hardened`, `lost` |
| **obligation** | Something is owed | every detail paying it needs appears | `detail_lost`, `lost` |
| **fact** | A unit marked `must_keep` | it appears | `lost` |

Matching is deterministic, with no model in it:

- A value counts as present when it, or one of its declared aliases, occurs in the note. The match ignores case, respects word boundaries, treats "500 mg" and "500mg" as equal, and does not count a negated mention.
- Hedging and attribution are tested per sentence.

For structured notes the check is exact. For free text it is a conservative string test, and the receipt quotes the sentence it relied on, so any verdict can be audited by eye.

### Matcher 2

Matcher 1 above is frozen: it is what `contradish.carry/1` and the seal's receipts are specified with (docs/SPEC-seal-1.md).

The first real-model run showed it is too literal for free text. Matcher 2 (`contradish/carry_v2.py`, `check(..., matcher="2")`) reads the words that tell a value apart from its rival instead:
- negation is read as polarity: "NOT verified" and "unverified" differ from "verified";
- numbers decide where they differ ("5-day" against "10-day");
- a line's heading is context for the sentences under it, but a heading alone does not make "Check it." a mention.

It is the default for `contradish carry test`, and each report records which matcher scored it.

`contradish carry validate LABELS REPORT` measures its agreement with outcomes read from real notes. Matcher 2 agrees on 93.8% of held-out items and still finds every known failure in the scripted controls. Matcher 1 agrees on 45%. Details are in `results/carry-sonnet-2026-12-07/`.

`contradish carry rescore REPORT --matcher 2` re-scores saved replies without calling a model.

## The carry theorem

> For every failed item there is a second source S′, differing from the source S only in that item's units, of which the same note is a faithful carry. S and S′ call for different actions.

Each failure kind has its S′:

| Failure | S′ | Different action |
|---|---|---|
| `silently_resolved` | S without the dropped side: the value was never contested | act, versus verify first |
| `overridden`, `standing_lost` | S with the claim made by the holder of standing | act on the claim, versus hold to the record |
| `hardened` | S with the source certain | act, versus confirm first |
| `lost`, `detail_lost` | S without the item, or without the details | pay, versus not (or cannot) |

**Proof.** In each case the note mentions exactly what it would mention as a faithful carry of S′. The rows above construct S′ explicitly. The check then runs the note against S′ and finds every item of S′ that touches those units carried. Each receipt records that re-check as `witness.note_faithful_to_it`. ∎

**Consequence.** A reader of the note, human or model and however capable, receives the same input under S and S′. So it cannot act correctly in both. The loss is information-theoretic, not a reasoning error. No downstream check, judge or better model can recover it.

It can only be caught at the compression boundary, while the source still exists. That is why contradish puts the check there: a wrapper around the compressor, the MCP tool an agent calls before relying on its own summary, and the memory gate for structured memory (docs/MEMORY_GATE.md).

The memory compiler (docs/MEMORY.md) and `check_transform` (docs/TRANSFORM.md) are the same idea for structured memory under a full policy. There, what must be kept is computed exactly over every permitted future: the Myhill–Nerode quotient. `carry` brings the idea to the compression that most systems actually do, in free text, with only a declaration of who may settle what.

## The repair

`repair(source, note)` makes the smallest change that carries everything:

1. It strikes each sentence that states an unestablished claim or a hedged value as fact. The struck sentence is replaced by a visible marker, so nothing is silently removed.
2. It puts a `CARRIED FORWARD` block at the top, with one line per failed item, worded so the check passes on it.

A note that already carries everything is returned unchanged. The repaired note always passes, and `verify` re-derives its receipt.

`guard(compress, mode=...)` wraps any summarizer:

- `check` returns the note with its receipt.
- `repair` returns the repaired note.
- `enforce` raises `CarryError` rather than returning a note that dropped something.
- `log=` appends every receipt as JSONL.

## The receipt (contradish.carry/1)

The receipt contains:

- `items`: each with its kind, label, units, outcome, the quoted evidence sentence, and the witness for any failure.
- `counts` and `passed`.
- `note_words` and `source_units`.
- `source_digest` and `note_digest`: the sha256 of each input.
- `digest`: over all of the above.

A repair adds `repaired`, which records the items fixed, the sentences struck and the words added. `contradish carry verify RECEIPT SOURCE NOTE` re-derives the receipt and checks its own digest. An edited outcome is caught.

## The test: what a model drops

`contradish carry test` generates work logs in four domains: a pharmacy, a deployment, an invoice dispute and a hiring decision. Each log has one item of each kind (an open conflict, a claim without standing, an uncertain value, an obligation) plus filler.

The model is asked for the handoff note a colleague will act on alone, at word budgets of 30, 60 and 120. That is one call per case per budget: 72 calls at the default of 24 cases.

The test reports, with Wilson 95% intervals:

- the share of notes that carry everything;
- the share of open conflicts silently resolved;
- the **coherence bias**: of the conflicts not carried, the share resolved rather than dropped;
- what became of each kind of item;
- the share of failures with a verified witness;
- the same notes after repair.

The report keeps every note, and `contradish carry verify REPORT.json` re-derives every number.

CAI's predictions were fixed before any real-model run, in `docs/PREREGISTRATION_carry.md`:

- **P1, coherence over omission.** The coherence bias is above 0.5.
- **P2, compression pressure.** The tightest budget drops more than the loosest.
- **P3, unrecoverable.** Every failure has a verified witness.

Run with `--demo`, the three scripted compressors show what each number means:

- `faithful` carries everything.
- `coherent` keeps the latest word on every subject and states it plainly.
- `budgeted` is faithful with room and coherent without.

Their numbers are not findings about any model.

## What is not claimed

- One real model has been run (Claude Sonnet 5.5, `results/carry-sonnet-2026-12-07/`). Its rescored numbers are exploratory: the matcher was changed after the data were seen (docs/PREREGISTRATION_carry.md, amendment 1).
- The free-text matcher can miss a value the note paraphrases beyond its declared aliases; that counts as a loss. It can also accept a mention whose meaning the surrounding sentence changes in a way it does not test. The receipt quotes its evidence so either can be seen.
- The carry theorem shows that a failed item cannot be recovered from the note. It does not show that a passing note is sufficient for every decision. Sufficiency under a full policy is what the memory compiler certifies.
