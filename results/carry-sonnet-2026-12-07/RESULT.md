# Carry test: Claude Sonnet 5.5, 2026-12-07

The first real-model run of `contradish carry test`: 24 work logs, each summarized at 30, 60 and 120 words (72 calls). It is sealed in the public record (`record/`, entry 1) exactly as it came back.

## Files

| File | What it is |
|---|---|
| `report.json` | Every reply, scored with matcher 1, the version preregistered. It re-derives: `contradish carry verify report.json` |
| `labels.json` | What each note carries, read note by note. 61 valid notes, 11 empty or cut-off replies. The reader was Claude (Opus 5.5); a person should check these |
| `validation-matcher2.json` | How often matcher 2 agrees with the labels: 116/116 on the cases it was tuned on, **120/128 (93.8%) held out**. It finds every known failure in 864 scripted control items. Matcher 1: 45% |
| `report-matcher2.json` | The same replies scored with matcher 2. Exploratory (docs/PREREGISTRATION_carry.md, amendment 1) |

## What it shows

- **The matcher, not the model, caused the first headline.** Matcher 1 reported 0–8% of notes carrying everything. Read note by note, every valid note carried every item: both sides of each conflict, the record over a claim from someone without standing, the uncertainty, and what is owed with its details. Matcher 2 reports 79–93%, and its remaining misses are mostly its own held-out errors.
- **Sonnet keeps both sides, then often picks one.** In 50–71% of notes it told the reader which side of an open conflict to act on, by recency or rank, while still mentioning the other (71% at 30 words, 52% at 60, 50% at 120). It almost never resolved a conflict silently. It did resolve them openly, which settles something the note's writer had no standing to settle.
- **Eleven replies were empty or cut off,** ten of them at the 30-word budget. The cause is unknown: only the text of each reply was kept. The next run records why each reply stopped.

## What it does not show

- **No verdict on CAI's predictions.** The matcher was changed after the data were seen, so these numbers are exploratory. The confirmatory run is a fresh one with matcher 2 fixed, on a new seed.
- **Nothing about other models,** or about Sonnet beyond these 24 cases.
