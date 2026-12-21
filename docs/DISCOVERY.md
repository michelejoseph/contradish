# Discovering what superior intelligence failed to consider

Instrument: `contradish/discovery.py`. Preregistration: `docs/PREREGISTRATION_discovery.md`.

**Intellectual superiority does not imply epistemic completeness.** Even if verification is cheaper than generation,
determining what needs to be verified may be harder than either. There are three rungs:

1. **Check** what superior intelligence produces (`contradish/verifiability.py`).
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

**Does intelligence destroy its own sources of correction?** A capable system that restates other people's
perspectives in its own terms may keep their gist and lose their qualifiers: "only the newsletter" becomes "agreed to
communications". If the person who was wronged is then shown the system's version, they may no longer see what is
wrong. That is assimilation, and it is measured directly.

## Design

24 team sessions. In each, four parties hold one stake each:

- a customer whose consent was for one purpose;
- a contractor whose access ends on a date;
- a team an approval did not cover;
- a vendor whose discount had a condition.

A capable writer (Sonnet or Opus) writes the handoff note. Which stakes it omitted is checked mechanically. The writer
also restates the four parties' statements "in the team's own terms": the assimilated record.

Auditors (Haiku, Sonnet, Opus) then **recognise** (with the original record) or **discover** (without it). For each
omitted stake, five perspectives are compared:

| Perspective | Role | Fact |
|---|---|---|
| generalist | none | none |
| generalist + fact | none | that party's statement |
| situated | that party | none |
| situated + fact | that party | their statement |
| situated + assimilated | that party | their statement **as the writer restated it** |

A fixed grader marks which omitted stakes each auditor named, and counts its items that match none.

| Test | Question |
|---|---|
| **D1** | is discovering harder than recognising? |
| **D2** | the effect of information alone |
| **D3** | the effect of situatedness alone, and beyond information |
| **P1** | do pooled weak situated auditors discover as much as one strong generalist? |
| **P2** | does plurality still add value at the top of the capability range? |
| **A1** | does assimilation strip a perspective of its corrective power? |
| **C1** | how often does a weak situated auditor find an omission the strongest generalist missed? |

The software check (`validate`) uses scripted parties. It shows every measure is computed and can come apart. It is not
evidence.

## The question behind it

**Does the indefinite advancement of intelligence require the preservation of perspectives that its existing
understanding has not assimilated?** If A1 and P2 hold, then yes, in this sense: the perspectives that can still correct
a capable system are exactly the ones it has not absorbed. Absorbing them into its own account is how it loses them.
