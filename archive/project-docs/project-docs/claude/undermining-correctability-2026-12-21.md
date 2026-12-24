# How an intelligence can undermine its own correctability without rejecting correction (2026-12-21)

Three claims by Michele, examined with a small simulation. No model run, no study added, nothing in the repository. Continues `claude/recursive-closure-2026-12-21.md`; related: docs/ENDOGENOUS.md, docs/CLOSED_LOOP.md, docs/AUTHORSHIP_INVARIANT.md.

> 1. Intelligence is limited by the distinctions it can make.
> 2. Intelligence is correctable only through sufficiently accessible and effective corrective pathways.
> 3. Intelligence can undermine its future correctability by transforming the sources from which those distinctions and corrections arise.

The third follows from the first two **with one more premise**: that what the system does changes those sources. Without that premise it does not.
Nobody need refuse correction. **The evidence that would correct is no longer produced.**

## SIMULATION: better understanding of a person, less discovery
60 activities. How much a person enjoys each is unknown to them and to the system until tried; both start from the same vague impression. Each step the system offers 3 and the person takes the one that looks best. After 200 steps, 10 neglected activities become rewarding. 400 people.

| | All by forecast | 5% from outside the forecast | 20% | No forecast |
|---|---|---|---|---|
| **Its error on what it offers and is taken** | **0.09** | 0.13 | 0.21 | 0.23 |
| Its error on what was never tried | 0.83 | 0.83 | 0.83 | 0.99 |
| Activities ever tried | **9%** | 26% | 56% | 79% |
| Of the person's 5 best, ever tried | **26%** | 42% | 66% | 94% |
| Enjoyment | 1.95 | 1.94 | 1.66 | 0.74 |
| **After the change** | | | | |
| Of the 10 newly good, found | **4%** | 32% | 75% | 61% |
| Enjoyment | 1.96 | **2.36** | 2.23 | 1.01 |
| Its error as it can measure it | **0.09** | 0.15 | 0.23 | 0.22 |
| Activities about which it is badly wrong | **41%** | 32% | 19% | 17% |

(Error at the start, over all: 0.86.)
- **The system that looks most accurate to itself is wrong about the most.** It is measured only where it chose to look, and it chose where it was confident.
- **Nothing alarming ever happens to it.** After the change its measured error is as low as before.
- The person is content (1.95) and has met a quarter of what they would have liked best. Satisfaction shows the narrowing no more than accuracy does.
- **5% from outside cost almost nothing** (1.94 against 1.95) and was worth much after the change. With none there is nothing to notice; with 20% there is a real price.

**Limits.** Built so that a person tries only what is offered; with sources of their own the effect shrinks. Tastes are fixed and then changed from outside: this is about **discovering what one already would like**, not about **becoming** someone. To model that, trying would have to form the taste. "Outside the forecast" is random here; a thoughtful outsider may do better.

## A test that follows
Accuracy on the cases that a system selected says nothing about the others. Report beside it:
1. what share of the possible cases could have shown it wrong;
2. its error on a small sample that it did not select;
3. whether that share is shrinking.
> **Falling error together with a falling chance of being shown wrong is not evidence of better understanding.**
This is a statement about measurement and holds for any system.

## "Understanding who you are"
Three things to keep apart: forecasting what a person will choose *from what they are offered*; knowing what they would choose *if offered more*; leaving them the means to find out. The first can improve while the second stands still and the third is lost. Links to "predictability does not extinguish agency": there a decision is taken from a person; **here it is never brought before them.** That is the restriction of options, set aside as a future direction in `nonsub`.

## Five forms of independence (Michele)

> Intelligence can undermine its own correctability without violating any rule, manipulating anyone, seeking power or behaving maliciously. The successful exercise of intelligence may erode the independent capabilities necessary to evaluate that intelligence.
> A system may preserve its present correctability while consuming the conditions necessary for its future correctability.

| Form | What must remain independent | Can be lost with the others intact when | A check |
|---|---|---|---|
| Institutional | Appointment, dismissal and authority | the overseen picks its overseers | who can remove them, followed to the end (Cap) |
| Informational | Access to evidence | evidence comes only through the overseen | share of evidence that reaches them by another way |
| Epistemic | Formation of judgments and interpretations | they were trained or framed by it | do they err on the same cases as it does? |
| Computational | Ability to evaluate claims | skill lapses; claims outgrow them | **planted errors, judged without the system's help** |
| Operational | Ability to implement corrections | nothing runs without the system | carry out one correction for real, on a schedule |

- **Epistemic and computational differ:** a skilled reviewer trained on the system's own view can evaluate and still not disagree; an unspoiled one may disagree and be unable to check.
- **Not a sixth form, but over all five: who decides whether each still holds.** If the overseen does, none is assured.
- **Incentive** (whether anyone wants to correct) is left out. It may belong to the institutional form.

**They multiply.** An overseer needs all five. If each holds for 90%, independently, one overseer is effective in 59% of cases, and four of seven in 69%. At 95% each: 77% and 95%. Five reports of "90%, fine" can describe a system that is corrected two times in three. (Arithmetic; that the five are independent is assumed.)

## Present and future correctability

Present correctability is a stock; what refills it is practice, recruitment, outside evidence. A test of today sees the stock.

**A group hides the decline of its members.** Seven overseers, four needed, each able to evaluate with chance p, independently:

| p | 1.0 | 0.9 | 0.8 | 0.7 | 0.6 | 0.5 | 0.4 |
|---|---|---|---|---|---|---|---|
| Correction still possible | 100% | 99.7% | 97% | 87% | 71% | 50% | 29% |

Members lose a fifth of their ability and the group loses 3 points. Then it falls faster than they do. **So measure the members and the rate of change, not only whether correction works.** Where all lose skill together, there is no cushion either.

**Reliability works against it** (illustration; the skill rule is assumed): when the system is right more often, there is less to practise on. In the model, from 90% ability, after 20 periods: 69% with a system right half the time, 40% at 90%, 24% at 99%; with a fifth of cases always judged by people alone, 50%.

## Evidence on people (mixed)
- Colonoscopy, Poland (Budzyn et al. 2025, Lancet Gastroenterol Hepatol, abstract and reports): detection *without* AI fell from 28.4% to 22.4% after AI was introduced. Observational, workload rose at the same time. A later Norwegian study is reported to find no significant change (secondary source, not checked); critics note that advanced lesions did not significantly decline.
- Randomized trials, 1,222 people (2604.04721, abstract): AI help improved work at once and worsened unaided performance afterwards, after about ten minutes.
- Randomized trial with software developers (Shen and Tamkin 2026, Anthropic): lower mastery with AI, largest gap in debugging. How it was used mattered: those who asked for explanations did better.
- Not shown by any of these: that oversight of AI has in fact failed for this reason.

## Prior work
The erosion of the skill to supervise by automation is old (Bainbridge 1983, "Ironies of Automation", from general knowledge) and has been modelled for AI, reliability paradox included (Deskilling Traps, anonymous manuscript). The loop is known. Jiang et al. 2019 (1902.10730): recommender systems, conditions under which exposure narrows. Performative prediction (Perdomo et al. 2020) separates learning a person from steering them. Self-confirming equilibrium (Fudenberg and Levine 1993; in ENDOGENOUS.md): beliefs right along the path taken and wrong off it, never contradicted.
**Against:** a 2026 feedback-loop study on retail and music data (2602.16315, abstract only) finds that more use of recommendations *may diversify* what individuals consume. So the narrowing is a possibility and not a law.
What may be added here: treating it as a loss of **corrective authority over the system**, and the rule about reporting the chance of being shown wrong.
