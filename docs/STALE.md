# Decisions that outlive their present (`contradish stale`)

An agent decides on what it knows at that moment. Later, something arrives that was already true then: a record
that synced two days late, an answer that was sent before the decision but read after it. Or a rule is decided now
and takes effect next week. Logs keep one time per event, so none of this can be told apart afterwards: was the
agent wrong, was it unlucky, or has the world simply moved on?

contradish keeps four times and rechecks every stamped decision against everything known now.

## Four times

| field            | meaning                                                        |
|------------------|----------------------------------------------------------------|
| `at`             | when it happened, or when the owner decided it                 |
| `effective_from` | when it takes effect, if later than `at`                       |
| `known_at`       | when the system received it; defaults to `at`                  |
| `decided_at`     | on a decision stamp: when the agent decided                    |

An event is true from the later of `at` and `effective_from`, and known from `known_at`. What the agent could
know at time T is every event true by T **and** known by T. What should have been decided at T is every event
true by T, whenever it became known.

Times are read as `act` reads them (docs/CORE.md, "Time"): in the law's `"timezone"` (UTC when absent;
`act.law(constitution)` carries the constitution's zone). A bare date is midnight in that zone, a time without an
offset is read in that zone, and a time with an offset or `Z` is that instant. Times are compared as UTC instants,
and stamps record `decided_at` as a UTC time ending in `Z`. Until December 2026 this module read dates and times
without an offset as UTC whatever zone the constitution declared; `tests/test_stale_timezone.py` pins the
correction.

## Stamps

`contradish.stale.stamp(law, events, tables, action, decided_at, agent)` records the decision, or the questions
asked, together with the ids of every event it rested on and their digest. `Gate.check(table, situation, at=...,
agent=...)` does the same and attaches `result.stamp`.

## Five verdicts

| verdict             | when                                                                                     |
|---------------------|------------------------------------------------------------------------------------------|
| `STANDS`            | right then, and still right now                                                          |
| `STALE`             | right on what was known, but an event already true then and known later changes it; names the fewest such events |
| `SHOULD_HAVE_ASKED` | it acted, but with everything true then, rightful owners disagreed: it should have asked them; names whom |
| `SUPERSEDED`        | right then; something that happened or took effect later changes it now; names those events |
| `MISRECORDED`       | the stamp does not match the log: its basis, its decision or its time is not what the log shows |

A STALE decision is not the agent's fault, and a SUPERSEDED one is not wrong. The point is to tell those apart from
each other and from a bad record, and to name the events responsible. `sweep()` groups the results by event, so one
late record shows every decision it touched, across agents.

```bash
contradish stale demo                                             # a pharmacy, a record that syncs late, a rule effective later
contradish stale check contradish/templates/stale_example.json --now 2026-12-03
contradish stale certify FILE --out cert.json && python contradish/stale_check.py cert.json
contradish stale theory                                           # five properties on random histories
```

In the demo, two agents release refills on Nov 20 and 21. A record dated Nov 18 saying no refills were left
arrives on Nov 22: both decisions are STALE, named to that one record. A decision on Nov 26 is SUPERSEDED by the
owner's 7-day rule (decided Nov 25, effective Dec 1) together with the Dec 2 refill. A decision on Dec 2 STANDS.

```python
from contradish.approval import Gate
g = Gate()
...
r = g.check("refill", {"days_early": 5}, id="rx1", at="now", agent="agent-a")
g.answer("refills_left", 0, by="records", at="2026-11-30", known_at="2026-12-03")
g.recheck([r.stamp])        # STALE, and the record responsible
```

## Properties

`contradish stale theory` checks these on random histories (two owners for one rule, so conflicts occur):

1. **Arrival order.** Shuffling the event list never changes a verdict.
2. **No blame from the future.** Dropping every event after a decision never turns STANDS into anything, and only
   ever turns SUPERSEDED into STANDS.
3. **Exactness.** STALE exactly when what should have been decided then differs from what was decided.
4. **The named events.** With the decision's basis they give the stated outcome, and none of them can be dropped.
5. **Records.** A stamp altered in any field is MISRECORDED (a moved decision time, whenever it implies different
   knowledge).

On seed 7 with 1,000 histories all five hold: 421 stand, 262 stale, 7 should have asked, 310 superseded.

## Certificates

`contradish stale certify` writes a `contradish.recheck_cert/1`. `contradish/stale_check.py` uses only the
standard library and imports nothing from contradish (it loads `ask_check.py`, which loads `kernel_check.py`). It
re-derives what was known at each stamp, what should have been decided, what would be decided now, every verdict
and every named event. On 300 random certificates it agreed with contradish on every one, and it rejects a changed
verdict, a dropped event name, and a `known_at` moved to blame the agents after the fact.

## Limits

- The times are what the events say. contradish can show that a stamp disagrees with the log; it cannot show that
  the log's own times are honest. Signed events (docs/EXCHANGE.md) record who said what.
- The named events are a set none of which can be dropped. It is not guaranteed to be the smallest such set:
  decisions are not monotone in the events, so finding the smallest is a search over subsets.
- Only decisions made through decision tables are rechecked. A free-form action needs a table first.
- A recheck reports. It does not undo anything; what to do about a STALE release is the owner's decision.
