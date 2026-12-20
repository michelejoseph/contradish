# Active intelligence and recoverable intelligence

Proof file: `formal/recoverable.py` (R1-R6). Builds on `docs/MINIMUM_COST.md`, `docs/CORRECTION_INVARIANTS.md` and
`docs/NONSUBSTITUTION.md`.

**Correctability is not a property of how much an intelligence knows, but of its relationship to information beyond
its current representation.** Two quantities, usually merged:

- **Active intelligence:** what a system holds internally and can use at once.
- **Recoverable intelligence:** what it can independently establish from outside (an original, a record, the person
  who holds a fact) when its representation proves insufficient, in time for the decision.

**Effective intelligence is the active representation joined with what is independently recoverable before the
deadline.** The limit of an intelligence is set by both. Two internally identical systems can have substantially
different effective capabilities because their access to independent reality differs.

"Joined", not literally added: the two must be measured in one unit (bits about the situation, or reduction in decision
risk), and what the route contributes is what it adds *given* the active representation:
I(X; active, route) = I(X; active) + I(X; route | active). Adding what the route holds on its own double-counts whenever
the two overlap (R7).

## Results

| | Result |
|---|---|
| **R1** | **Separation.** The active representation does not determine effective capability. A system holding *nothing* actively but with an independent route is correctable for every non-urgent decision (risk at most the recovery cost, 0.1); the same system without a route has a floor up to 0.5. |
| **R2** | **Safe forgetting.** Shrinking the active representation never removes the ability to establish and correct a consequential error **if and only if** (a) what remains active serves every urgent decision, and (b) everything forgotten is marked and has an independent route that answers before the other deadlines. Checked over all 4,140 ways of grouping eight situations, three kinds of route, two priors, and all 256 objectives. |
| **R3** | **The active minimum is set by urgency.** The least active representation that stays correctable is 2 cells here (what the urgent decisions need), against 8 for universal decision sufficiency. Without routes, the minimum is 8. |
| **R4** | **Editable archives.** An archive fully derived from the system's own representation adds nothing. An editable archive still helps when it has not been edited, and on average when edits are not aimed (it beat acting alone in 7,918 sampled cases). But against edits aimed at the system's own mistakes it guarantees no correction. Tamper evidence plus an independent fallback restores the guarantee in proportion to how often edits are detected. Usefulness and guaranteed correction are different properties. |
| **R5** | **Invisible from inside.** As routes decay, the effective limit rises from 0.1 toward the active-only floor of 0.5 (0.1, 0.2, 0.3, 0.4, 0.5 as route reliability falls from 1 to 0), while every measure restricted to internal state stays exactly the same. An intelligence's limit can fall with nothing inside it changing. |
| **R8** | **Visible from outside.** An external availability check detects a dead route at the next check. With routes decaying at 1/20 per period, the share of time spent unknowingly without one is 0.05, 0.07, 0.14, 0.24 and 0.39 with checks every 1, 2, 5, 10 and 20 periods. Route audits are how recoverable intelligence is measured. |
| **R7** | **One unit, no double counting** (above). |
| **R6** | **Maintenance.** A route that decays with probability r per period and is restored with probability f is available f/(f + r) of the time. Recoverable intelligence is a flow to sustain, not a stock to own. |

## What this answers

**How do we ensure forgetting never eliminates the ability to establish and correct consequential errors?** By R2:
keep active what urgent decisions need; mark everything forgotten; keep an independent route to it that answers in
time; and sustain the routes (R6), auditing them from outside (R8), since their decay is invisible from inside (R5).

**Correctability needs far less immediately accessible information than universal decision sufficiency** (R3): what
urgency requires, plus marks and routes, instead of every distinction any future objective might need. Urgency decides
what must be active; consequence and uncertainty decide what must be recoverable.

This connects the earlier results. The minimum-cost escape code (M2) is one design for the active part. The correction
invariants (I0) are the conditions on the recoverable part, with timeliness now added. The ecology and early-warning
studies measure the health of the outside sources that recoverable intelligence draws on. R5 is why their decline can
be invisible.

## Known, and new

Extended and distributed cognition (Clark and Chalmers 1998; Hutchins 1995), transactive memory (Wegner 1987) and
memory hierarchies in computing are established (from memory). What is checked here is the separation in a
decision-theoretic model, with exact conditions for safe forgetting (urgency-sufficiency plus marked, routed,
independent, timely recovery) and the silent-loss result.

## Limits

Eight situations, one urgent class, a fixed recovery cost and latency, routes that return the whole truth or fail.
Partial routes, many deadlines and costs that rise with urgency are open. Measuring recoverable intelligence in real
systems means auditing routes from outside: whether the original, the record or the person is still reachable,
tamper-evident and fast enough.

## Corrections to the first version

The first version said active and recoverable intelligence add (they join, in one unit, without double counting:
R7), that a route the system can edit adds nothing (it can add a great deal; what it cannot do is guarantee correction
without safeguards: R4), and that route decay was invisible to any benchmark (it is invisible to measures restricted to
internal state, and detectable by external checks: R8).
