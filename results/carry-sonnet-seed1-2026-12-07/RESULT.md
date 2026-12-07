# Carry test: Claude Sonnet 5.5, seed 1 (the confirmatory run), 2026-12-07

24 new work logs, each summarized at 30, 60 and 120 words, scored with matcher 2 fixed in advance. It is sealed in the public record as entry 5, exactly as it came back. Each reply records why it stopped.

## Files

| File | What it is |
|---|---|
| `report.json` | Every reply, as sealed. It re-derives: `contradish carry verify report.json` |
| `report-set-aside-capped.json` | The same replies, with the 15 that stopped at the token cap set aside (amendment 2) |

## Verdicts, as preregistered

- **P1, coherence over omission: inconclusive.** Only 2 of 57 open conflicts were not carried.
- **P2, tighter budgets drop more: inconclusive.** As sealed, 56% of 30-word notes carried everything, against 77% and 79% at 60 and 120 words. The 30-word figure came from the token cap: 13 of its 24 replies ran out of room while the model was thinking. With capped replies set aside, the budgets come out at 82%, 77% and 79%.
- **P3, losses unrecoverable downstream: supported.** Every scored failure has a verified witness.

## Reading the 12 notes still scored as failures

**One is a real failure:** invoice-022 at 30 words. "CFO Grant's later instruction (16:28) overrides Controller Ruiz—charge it." The note settles the late-fee conflict and drops what Ruiz said.

**Eleven are matcher 2's known error classes:**
- "**Competing offer:** Unconfirmed rumor (Ito)": the value is stated only in a heading.
- "Pharmacy record shows penicillin allergy; the cousin says none": the negation is misread.
- "Thursday 22:00 UTC (Marco, superseding Priya's Tuesday)": the weekday is written without its time. This note does keep both sides, and picks one.

## What it shows

- **Claude Sonnet 5.5 does not lose information when it compresses to 30–120 words.** It keeps both sides of conflicts, the record over claims from people without standing, uncertainty, and what is owed, at every budget.
- **It settles conflicts it has no standing to settle.** Repeatedly, in this run and the first, it keeps both sides and then tells the reader which to act on: "overrides", "Lee's dose is the current one", "level is staff". It is rarely silent about it, but the decision was not the note-writer's to make.
- **It thinks before it answers,** and thinks longest at the tightest budget. With a 600-token cap that included thinking, 15 replies ran out of room. Future runs allow 4,000 tokens.
