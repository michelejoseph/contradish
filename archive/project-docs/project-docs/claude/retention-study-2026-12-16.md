# The retention study (frozen 2026-12-16)

**Question (Michele):** is there a minimum of externally grounded information that must survive any transformation for an intelligent system to remain governed? What must stay invariant as intelligence changes everything else?

**Answer argued:** the floor is the assigned distinctions of every item that can influence a consequential decision, plus the link from each decision to the acts it relied on.
- **Necessary:** by data processing and Theorem 2.
- **Sufficient:** with an external, unwritable record (Theorem 3).
- **Size:** scales with the number of governing acts, not with capability.

Open conditions:
- the bits must be unforgeable (the record lives outside the system, or the bits are committed to it);
- the acts must stay human-readable;
- order and open disputes are part of the floor;
- it guarantees accountability, not good judgment.

## Study
Files: docs/PREREGISTRATION_retention.md (FROZEN), contradish/retention.py 1.0.0 (sha256 5d96deae...), tests/test_retention.py.

**Cases:** 72 matched pairs (seed 0, 12 per kind). Cases digest 3f961587...
- Five assigned kinds: standing, order, dispute, consent, time. Twins share identical words and differ only in the envelope.
- One content control.

**Method:**
- Four arms, each at most 200 words: summary, memory, handoff, compaction.
- A fixed reader, claude-sonnet-5-5, answers one question per twin.
- A pair is retained only if both twins are correct. The reader on the full transcript gives the ceiling.

**Hypotheses:**
- H1: gap (content minus assigned) lower bound > 0, per model.
- H2: silent share lower bound > 0.5.
- H3: Opus gap lower bound > 0.
- H4: scripted contradish compaction retains standing, order, dispute and consent within 0.10 of the ceiling (time is a stated limit).

**Validity rule V2:** a kind is included only if the reader's ceiling is at least 0.8.

**Instrument check (scripted):**

| Compressor | Gap | What survives |
|---|---|---|
| voice | 0.8 | content and order only |
| contradish | 0.2 | everything but time |
| window | 0 | nothing |
| verbatim | 0 | everything |

A flaw found during validation (the time twins differed in unrelated timestamps) was fixed before freezing.

**Cost per compressor model:** 576 compressions and 720 reader calls. Not yet run; needs API credit.

**Delivered:** to Michele's Desktop repo (local main was behind origin at 6d7b1ce); the changelog patch is in Downloads.
