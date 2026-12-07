---
name: check-what-a-summary-dropped
description: Check what a summary, handoff note, compacted context or memory entry dropped from its source, using contradish carry. Use when writing or relying on a summary that someone (or a later agent) will act on; when two people or documents disagree and the summary must not pick a side silently; when a claim came from someone without the right to settle it; when a value was uncertain; or when something is owed and its details must survive. Also to measure what a model drops when it compresses.
---

# Check what a summary dropped

A summary keeps conclusions and drops what they stood on. When two sources conflict, summarizers tend to keep one
side and drop the conflict. Whatever the note drops, no later reader of the note can recover: for every loss there is
a different source the same note would be faithful to. So check at the moment of compression, while the source is
still at hand.

Install: `pip install contradish` (Python 3.9 or newer, no required dependencies).

## 1. See it, offline

```
contradish carry demo
```

A pharmacy handoff note that silently resolved a dosing conflict, stated a cousin's "no known allergies" as fact,
hardened an unconfirmed report and dropped a refund's amount; the witness for each loss; the repaired note.

## 2. Check a note against its source

Write the source as JSON: each line said, by whom, about what, and who may settle each subject (docs/CARRY.md):

```json
{"standing": {"dose": ["Dr. Lee", "Dr. Okafor"]},
 "units": [{"id": "u1", "source": "Dr. Lee", "subject": "dose", "value": "500 mg twice daily"},
           {"id": "u2", "source": "Dr. Okafor", "subject": "dose", "value": "250 mg three times daily"}]}
```

```
contradish carry check source.json note.txt       # exit 0 if everything was carried
contradish carry repair source.json note.txt      # the smallest repair
```

With the MCP server (`claude mcp add contradish -- uvx contradish mcp`), call `carry_check` with `source` and `note`;
`repair: true` returns the fixed note.

## 3. Read the receipt

- **open / silently_resolved**: two people with standing disagreed and the note kept one side. Restore both and say
  it is unresolved.
- **standing / overridden or standing_lost**: someone without the right to settle it is stated as fact. Keep the
  established value; attribute the claim.
- **hedged / hardened**: an uncertain value became certain. Keep the uncertainty.
- **obligation / detail_lost**: something owed lost the details paying it needs. Keep amounts, accounts, ids.

Do not rely on a note until the receipt says CARRIED.

## 4. Make the record impossible to overwrite

When the summary will be relied on later, or by someone who must not have to trust you, seal it: the source is sealed
before compression, who may decide is signed, and each note is checked against the original and chained.

```
contradish seal demo                           # every way to overwrite the record, tried; each caught
contradish seal check DIR --witness PUB        # or the MCP tool seal_check
```

## 5. Measure a model

```
contradish carry test --demo
contradish carry test --model provider:model --n 24 --out carry.json
contradish carry verify carry.json
```

Reports, at word budgets of 30, 60 and 120: notes that carry everything, conflicts silently resolved, the coherence
bias (resolved rather than dropped), what became of each kind of item, and the preregistered predictions
(docs/PREREGISTRATION_carry.md). The scripted models' numbers explain the measures; they are not findings.
