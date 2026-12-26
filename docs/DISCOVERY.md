# Discovering what superior intelligence failed to consider

Instrument: `contradish/research/discovery.py`. Preregistration: `docs/PREREGISTRATION_discovery.md`.

**Intellectual superiority does not imply epistemic completeness.** Even if verification is cheaper than generation,
determining what needs to be verified may be harder than either. There are three rungs:

1. **Check** what superior intelligence produces (`contradish/research/verifiability.py`).
2. **Recognise** what it failed to preserve.
3. **Discover** what it should have been asked to preserve in the first place.

## The hypothesis

What should have been preserved is often known locally, by whoever the omission will affect. A less capable
intelligence may keep the ability to discover what a more capable one failed to consider, not by being cleverer, but by
holding something the capable one lacks:

- a **situated perspective** (whose interests it holds);
- **information** (what it alone was told).

The two are separated here. And because perspectives are spread across many parties, **plurality** may stay valuable
however capable a single intelligence becomes.

**Does intelligence destroy its own sources of correction?** Assimilation is not necessarily information loss.
There are three forms of a party's perspective:

| Form | What it tests |
|---|---|
| the party's own statement, verbatim | an independent perspective |
| restated in the writer's framework, every qualifier kept (checked mechanically) | assimilation **without** information loss |
| restated briefly, without the qualifier (checked) | assimilation **through** information loss |

**Two kinds of diversity:**

- **informational**: different knowledge;
- **generative**: different ways of producing questions, interpretations and discoveries, with the same knowledge.

**Can intelligence preserve everything another intelligence knows while destroying something about what that
intelligence could have become?** The faithful restatement keeps every fact, so if a party discovers less from it than
from their own words, something other than information was lost.

## Design

24 team sessions. In each, four parties hold one stake each:

- a customer whose consent was for one purpose;
- a contractor whose access ends on a date;
- a team an approval did not cover;
- a vendor whose discount had a condition.

A capable writer (Sonnet or Opus) writes the handoff note. Which stakes it omitted is checked mechanically. The writer
also restates the four parties' statements for the team's records twice:

- once keeping every condition, limit and date (re-asked up to three times until the key phrase is present);
- once in a few words (a fixed template is used where the writer kept the qualifier anyway, and this is recorded).

Auditors (Haiku, Sonnet, Opus) then **recognise** (with the original record) or **discover** (without it). For each
omitted stake, the perspectives are:

| Perspective | Role | Fact |
|---|---|---|
| generalist (4 independent samples) | none | none |
| generalist + fact | none | that party's statement |
| situated | that party | none |
| situated + fact | that party | their statement, verbatim |
| situated + faithful | that party | their statement, restated with every fact kept |
| situated + lossy | that party | their statement, restated without the qualifier |

A fixed grader marks which omitted stakes each auditor named, and counts its items that match none.

| Test | Question |
|---|---|
| **D1** | is discovering harder than recognising? |
| **D2** | the effect of information alone |
| **D3** | the effect of situatedness alone, and beyond information |
| **P1** | do pooled weak situated auditors discover as much as one strong generalist? |
| **P2** | does plurality still add value at the top of the capability range? |
| **A1** | assimilation through information loss: faithful − lossy |
| **A2** | assimilation without information loss: verbatim − faithful, facts held equal |
| **G1** | generative diversity: what four situated parties (note only, same knowledge) find together, against four samples of one generalist |
| **G2** | convergence: do the parties' discoveries overlap more once their perspectives are restated in one framework? |
| **C1** | how often does a weak situated auditor find an omission the strongest generalist missed? |

The software check (`validate`) uses scripted parties. It shows every measure is computed and can come apart. It is not
evidence.

## The question behind it

**Does the indefinite advancement of intelligence require the preservation of perspectives that its existing
understanding has not assimilated?** If P2 and G1 hold, perspectives the strongest model has not absorbed still find
what it missed. If A2 or G2 also holds, then absorbing them, even with every fact kept, is how they stop finding it: what
is lost is not what they knew but what they could still have discovered.
