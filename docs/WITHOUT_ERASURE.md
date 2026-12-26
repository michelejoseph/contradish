# contradish integrate: integration without erasure

```
contradish integrate demo
contradish integrate run CASE.json [--reader R]
contradish integrate bench
```

Most systems that integrate what an agent is told integrate by erasure:
- a summary keeps one version;
- a memory store overwrites the older fact;
- a vote keeps the majority.

What disappears is the disagreement, who held each position, and who had the right to hold one.

`contradish integrate` does the opposite. It merges positions only where the parties with standing agree. It drops nothing anyone said: claims from sources without standing are kept and marked as not in effect. Every decision is computed from the positions, never chosen among them. It is the view of contradish's record in which nothing is erased.

## The report

`integrate(law, events, actions, reader=None)` returns six sections:

| Section | Holds |
|---|---|
| unified | Components where every party with standing agrees: the value, and each party holding it. |
| settled | Components where parties with standing disagree and a *declared* precedence settles it: the value, the precedence, and the overruled positions, kept with their holders. |
| distinct | Components where parties with standing disagree and nothing declared settles it: every position with its holder, and whom to ask. Never settled by recency, rank or majority. |
| not in effect | Everything said by sources without standing: who said what, and why it changes nothing. |
| decisions | Each action AUTHORIZED, PROHIBITED or UNRESOLVED, with whom to ask (`contradish.kernel`, `contradish.rewrite`). |
| plan | The actions treated as options. If one can be done now, the plan shows which, and whether it survives every permitted revocation or who could revoke it. If none can, the plan shows the fewest parties to consult and who blocks every option. |

With `reader=`, positions and claims appear only as that reader may see them. Decisions are still computed from the whole record, and a decision can itself reveal something (`docs/DIFFERENTIATION.md` §7).

It composes the kernel and the rewrite layer and adds no new semantics.

## How much other ways of integrating erase

`contradish integrate bench`, run on 1,000 generated histories, seed 0. The histories contain 4,862 standing positions and 271 disagreements among parties with standing. The table shows the share of each that a method still holds, with the right holder.

| Method | Standing positions kept | Disagreements kept |
|---|---|---|
| latest word wins | 0.616 | 0 |
| content consolidation | 0.580 | 0 |
| receipt projection (ATLAS, as read) | 0.619 | 0 |
| 4-event window | 0.537 | 0.262 |
| `compact` (smallest exact memory) | 0.652 | 1.000 |
| `integrate` | 1.000 | 1.000 |

The histories are synthetic. `compact` keeps every disagreement a decision depends on, and nothing else. `integrate` keeps everything. An agent works from decisions and compact memory; the record, viewed through `integrate`, is where no one's position is lost.

## What it does not claim

contradish makes no claim about experience, consciousness or love. Integration here means one thing: keeping every party's position, with its provenance and its standing, while computing what can be decided.

The design does take one stance, which fits the view of AI as a mirror. The agent's decisions reflect the record of people's positions. The agent does not author authority, and nothing it writes changes who holds what.
