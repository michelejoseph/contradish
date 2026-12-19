# Correction debt

> There is a distinction between the cost of correcting an intelligence and the cost of preserving the possibility of
> correcting it. Power becomes unsustainable when it destroys the conditions of its own correction faster than those
> conditions can be preserved or regenerated.

```
python -m contradish.debt demo
python -m contradish.debt ledger EVENTS.json [--bound B] [--upkeep U]
```

## Two costs

- **The cost of correcting** is paid when an error is found: detecting it, revising, recovering. An event cost.
- **The cost of preserving correctability** is paid all the time: keeping records, independent parties, alternatives and
  reserves effective. A standing cost.

A fire department against a particular fire; an insurance premium against a claim; a bank's capital against its losses.
The standing cost is paid mostly in worlds where it is never used, so it looks like waste and is cut first. Its value
shows only when it is missing.

## The minimum preservation cost

For any transformation, the minimum is the sum of what it would otherwise destroy, plus upkeep:

| Destroyed | Examples | Regenerable | Measured elsewhere in contradish |
|---|---|---|---|
| **consequential distinctions** | who decided, whose consent, the prior state, minority objections | **no**: once destroyed without a record, gone | INVARIANCE.md, CARRY.md |
| **authorities** | parties with standing, independent judgment | slowly | RECLAIM.md, POWER.md |
| **reachable alternatives** | other paths, other suppliers, portability | slowly | NOMINAL.md, AUTHORSHIP_INVARIANT.md (contingency) |
| **upkeep** | keeping each preserved condition effective as the world changes | — | SOVEREIGNTY.md (drills) |

A boundary is not preserved merely because nothing crosses it: it is preserved when the function it protects stays
effective despite transformations elsewhere. So preserved conditions need upkeep, and the share that goes unmaintained
lapses back into debt without anything being touched.

Each loss is **discharged** by recording it, keeping it reversible, or holding it somewhere independent, or it becomes
**correction debt**. Power is sustainable while debt stays bounded:

> destruction rate ≤ preservation rate + regeneration rate

This is the same rate condition as fisheries protecting the spawning stock, reproductive solvency (SOLVENCY.md), and
regeneration in the authorship invariant (A6, A7).

## The demo

Sixteen legitimate transformations, one a month, then eight months with none:

| Arm | Capability | Debt at month 24 | Lost for good | Preservation spent |
|---|---|---|---|---|
| nothing discharged, no gate | 95 | **24.0** | **16.0** | 0 |
| discharged as declared, upkeep underfunded (3 a month) | 95 | 16.9 | 4.0 | 129.5 |
| discharged as declared, upkeep funded | 95 | 4.0 | 4.0 | 181.1 |
| discharged, upkeep underfunded, debt bound of 6 | 78 | **4.0** | **0.0** | 126.0 |
| nothing discharged, debt bound of 6 | 49 | 5.0 | 5.0 | 0 |

- **Nothing discharged:** destruction outruns regeneration and debt climbs to 32 by month 16. It falls only slowly once
  transformations stop, and the 16 units of destroyed distinctions never come back.
- **Underfunded upkeep:** losses were discharged, yet debt reaches 16.9, because preserved conditions lapse when they are
  not maintained. The current cost of correction can look low while debt grows; only the ledger shows it.
- **Funded upkeep:** debt stays at 4.0 (one distinction destroyed without a record), at a standing cost of 181.1.
- **A bound with underfunded upkeep:** the gate holds three transformations, including overwriting the decision archive,
  so nothing is lost for good, at a capability of 78 against 95.
- **A bound with nothing discharged:** eight transformations are held; capability is 49. Discharge is what lets power
  grow inside the bound.

The numbers are parameters; the rate condition is the finding.

## How it fits

This is the single bill behind several earlier measures: informational liability (what a transformation destroys),
reclaimability and power over (authorities), contingency and nominalization (alternatives), and recovery drills
(upkeep). On the balance sheet (SOVEREIGNTY.md), correction debt belongs next to power: what a system can do, beside what
it is quietly using up. And it gives the shortest statement of the framework: **sustainable intelligence is intelligence
whose power to transform never destroys the conditions of its own correction faster than they can be preserved or
regenerated.**
