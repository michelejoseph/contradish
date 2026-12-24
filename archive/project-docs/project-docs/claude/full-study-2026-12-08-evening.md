# contradish, studied in its entirety (evening, 2026-12-08)

This follows the morning study (claude/full-study-2026-12-08.md) after ten more pull requests (#44 to #53).

What was studied: the full code on the `inquiry` branch, which holds everything; main at #48; every new demo run; every preregistration matched to its results; repository traffic.

## Progress on the recommendations (same evening, PR #54)

1. **Evidence sprint: built, not yet run.** `contradish sprint` runs the whole backlog, about 1,900 calls per model, around $16 per model at $3/$15 per million tokens. It needs an API key, which this environment does not have.
2. **One declaration: done for drift and inquiry.** contradish/hub.py reads both from standing/1 and reproduces the hand-written versions exactly. Preservation and institution keep their own small theory tables.
3. **Merging.**
   - #51 to #53 were retargeted to main, and should be merged as #53 alone, which contains all of them.
   - #53's CI exposed two real bugs, both fixed on #53:
     - the fork race in execution receipts;
     - Python 3.12's change to `sum()` breaking the inquiry pin on 3.9 to 3.11, fixed with math.fsum and recorded in the preregistration before any run.
   - **The `validate` check blocks #53.** It is an old CAI-Bench workflow that runs on any `results/**.json` change and validates every top-level result file, and the judge-era files fail its schema. Changing it is Michele's decision; I was stopped from editing it. main is unprotected, so merging past it is also hers to decide.
   - Cleanup: removed the 4 truly unreferenced modules and two leftover folders. **Correction:** the morning's "31 dead modules" was too loose; by a strict test only 4 were dead.
4. **A design partner: still needs a team.**
5. **An outside review: packet ready** (docs/REVIEW.md), with six rules and the questions that would change the design.

## State of the merges

- **Main holds #44 to #48.**
- **#49 (memory bench) and #50 (drift) show as merged but are not on main.** They were stacked PRs. Their bases (`scope-capture`, `memory-ops`) had already been merged, so they merged into dead feature branches.
- **Fixed in this session:** #51, #52 and #53 were retargeted to main. Each contains every commit below it, so merging #53 alone brings #49 to #52's code onto main.
- **Lesson:** stacked PRs need retargeting to main as each lower one merges.

## Size (morning, then evening)

| Measure | Morning | Evening |
|---|---|---|
| Modules | 340 | 372 |
| Lines of Python | 128,761 | 136,195 |
| Tests passing | 3,158 | 3,254 (with #54) |
| Docs | 99 | 108 |
| Preregistrations | 19 | 21 |
| Independent checkers | 14 | 21 |
| CLI subcommand names | 97 | 116 |

## What today added: one theory, extended along five axes

The fidelity note's idea is that a decision should be a function of what ought to govern it. Today's work extends "what governs" along five axes:

1. **Who.** The standing/1 spec and AP2 interop (#47); scope capture and the specification gap (#48).
2. **Where acts happen.** Execution receipts (#46), plus a concurrency fix found today: receipts are chained under concurrent requests, and a replay runs once.
3. **As a quantity.** Conservation (#51): bearer binding, so a model swap is a transfer; and budgets with one conservator, so forks cannot double-spend.
4. **Over time.** Drift (#50): a grant's meaning changes when the definitions it refers to change. Owning a definition is not the right to widen the grants that name it.
5. **Across implementations and groups.** Memory bench (#49); preservation (#52, three theorems). Inquiry (#53) adds what is worth finding out next.

Every piece runs offline in under 10 seconds (memory-bench in about 4 minutes), with an independent standard-library checker.

## Problems, ranked

1. **Evidence has fallen behind construction.**
   - Ten of 21 preregistered studies have no real-model results: admission, challenge, consolidation, ledger, mempoison, referee, rl, voice, drift and inquiry.
   - None of today's PRs added real-model evidence.
   - The real Mem0/Graphiti harness is built but unrun.
   - The standing-era evidence is still Claude 5.5 only.
2. **Formats multiplied.** Drift and inquiry now read standing/1 through the hub. Preservation and institution still have their own tables.
3. **Toy instances.** Preservation and institution prove theorems on small self-contained models. Inquiry's study problems are generated, not taken from a team.
4. **Surface area.** 116 commands, 108 docs, and eleven PRs in one day, against morning recommendation #7 (one release a week).
5. **No outside adoption signal.**
   - 15 stars, 3 forks.
   - 127 views and 77 unique visitors in 14 days, unchanged.
   - Clones of 6,348 (466 unique sources) are almost certainly automation.
   - Contributors are Michele's two accounts, Claude and the record bot.
6. **Still open:** splitting the judge era into its own package; an outside review; design partners.

## Recommendations, in order

1. **Run `contradish sprint`** on Claude Haiku, Sonnet and Opus 5.5, plus one GPT and one Gemini model, with `--seal`.
2. **Decide the validate workflow,** then merge #53 and #54.
3. **Freeze features for a week.** Use it to split the judge era into a separate package.
4. **One design partner,** end to end: start, lint, declare, scan --compare, receipts and a conservator.
5. **Send docs/REVIEW.md to one reviewer** in formal methods or access control.
