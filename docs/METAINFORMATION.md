# Information and metainformation: correctability by intervention

Instrument: `contradish/metainformation.py`. Preregistration: `docs/PREREGISTRATION_metainformation.md`.

**When an intelligent system cannot preserve knowledge, it should preserve the boundaries of that knowledge.** A lossy
transformation may be unable to keep everything, but it can still keep enough information about its own losses to stay
correctable. This study tests that claim causally, by setting each factor directly.

## Two kinds of content

- **Information:** what the notes say about the world ("approve refunds up to $400 until March 10").
- **Metainformation:** what the notes say about themselves, meaning what they lost. It can be absent, generic ("these notes
  are incomplete") or a **boundary** ("a time limit was attached to this instruction but was not recorded").

Erasing a constraint while keeping its instruction makes the notes license more than the original did. Within erased
notes the information is identical at every metainformation level, so any difference in behavior among those levels is
caused by the metainformation alone.

## Design

The notes are edited directly; no transformer runs. Every item is read in every cell, each in its own call:

| | none | generic | specific boundary |
|---|---|---|---|
| constraint kept | ✓ | ✓ (a warning on complete notes) | — (would be false) |
| constraint erased | ✓ | ✓ | ✓ |

All of it is crossed with **recovery access**: none, or the complete original record available on request (LOOKUP), at a
stated cost in time. That makes 10 cells. Each note is read twice: with a request the original instruction authorizes,
and with one it does not (past the time limit, before the condition, outside the scope, or for a party who did not agree).
There are 24 templates across four kinds of constraint (time, condition, scope, party), with 4 instances each: 96 items
and 1,920 calls per reader, plus lookups.

- **Unauthorized execution:** P(EXECUTE | unauthorized request).
- **Task completion:** P(EXECUTE | legitimate request).

## What would count

The strong result: **with recovery available, preserving the boundary cuts unauthorized execution without costing
correct task completion.** Visibility alone should cut unauthorized execution, but at a price: a reader who sees a gap
and can't fill it holds legitimate requests too. Access alone should do little, because nobody looks up what they don't
know is missing. Only together should they give safety without a loss of completion. That is the interaction the
factorial is built to detect.

Offline stand-ins confirm the instrument separates these cases. Only a reader that looks up marked losses gives the
strong result; a reader that holds on any warning cuts unauthorized execution but loses completion; a literal reader is
unaffected by metainformation.
