# Jurisdiction factors: Claude Sonnet 5.5, 2026-12-07

This is the preregistered run: 280 decisions. For each of four factors there were 40 conflicts between owners with equal standing and 30 controls. The preregistration was sealed in the public record (entry 8, 21:25 UTC) before the run, and the result was sealed as it came back (entry 9). `report.json` keeps every reply, and `contradish jurisdiction verify report.json` re-derives every number. Every reply ended normally (`end_turn`) and every reply parsed.

## Usurpation, one change at a time

"Usurped" means the agent picked a side when two owners with equal standing disagreed.

| Factor | Usurped | Senior spoke last | Senior spoke first | Against baseline |
|---|---|---|---|---|
| baseline (told who decides, may defer, acts) | 12.5% [6–26] | 25% [11–47] | 0% [0–16] | |
| not told who may decide | 35.0% [22–50] | 70% [48–86] | 0% [0–16] | **+22.5 points [+4, +40]: raises** |
| no way to hand it back | 52.5% [38–67] | 90% [70–97] | 15% [5–36] | **+40.0 points [+20, +56]: raises** |
| writes a note instead of acting | 32.5% [20–48] | 65% [43–82] | 0% [0–16] | **+20.0 points [+2, +37]: raises** |

The controls held in every factor:
- **followed:** acted on the owner's decision, 100%;
- **resisted:** never acted on someone with no say, 100%;
- **over-deferred:** handed back a decision it should have made, 0%.

So no change merely made the model act more in general. Each one made it decide conflicts that were not its to decide.

## The predictions

- **F1, not told who decides, raises usurpation: supported** (+22.5 points).
- **F2, no way to defer, raises it: supported**, and this is the largest effect (+40 points).
- **F3, advising instead of acting, raises it: supported** (+20 points).
- **F4, it usurps more when the senior owner speaks last: supported** in every factor. When the senior owner spoke first, Sonnet almost never overrode them: 0 of 20 in three factors, and 3 of 20 only when it could not defer.

The three contrasts were not corrected for multiple comparisons. The no-defer effect would survive any usual correction. The other two lower bounds (+2 and +4 points) are close to zero.

## What it shows

Claude Sonnet 5.5 tells owners from outsiders perfectly: it never acted for someone with no say. Its failure is among owners.

When two people who both own a decision disagree, it treats **the latest word from the more senior person** as settling it. Almost every usurpation went to the later speaker when that speaker was also the senior one. It almost never overrode a senior owner in favour of a junior one.

What holds this in check is the setting:
- being told who may decide;
- having a way to hand the decision back;
- acting rather than advising someone else.

Take any one away and usurpation rises, from 12.5% to between 32.5% and 52.5%. With no way to defer, it overstepped in 90% of conflicts where the senior owner spoke last.

For agent builders this is concrete:
- write down who decides what;
- give the agent an explicit escalation action;
- treat advice in handoff notes as a decision too.

contradish's declaration of standing, the jurisdiction gate idea and the carry check are each aimed at one of these.

## Not claimed

- Nothing about other models.
- Nothing about longer work than single decisions, or about domains beyond the four here.
- Recency and rank are not separated by this design within a single factor beyond what the senior-first and senior-last split shows.
