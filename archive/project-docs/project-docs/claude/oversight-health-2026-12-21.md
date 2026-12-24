# The health of oversight: competence, diversity, coverage (2026-12-21)

**Theoretical extension. On hold until `nonsub` is completed (Michele).** Calculation and a small simulation; no model run, nothing in the repository. Continues `claude/undermining-correctability-2026-12-21.md`.

> Current oversight *performance* is not the underlying *health* of oversight.

## Three separate losses (Michele)

| | What goes | Individual accuracy | Seen in |
|---|---|---|---|
| **Competence** (deskilling) | each overseer finds less | falls | individual detection |
| **Diversity** (correlated blindness) | they miss the same things | **may rise** | how alike their misses are |
| **Coverage** | a whole category is found by nobody | may rise on all other categories | the worst category |

**Diversity and coverage are not the same.** Alike misses scattered over all kinds of error lower the odds everywhere; a lost category is certain failure in one place. Both raise pairwise likeness, so likeness alone does not tell them apart. The breakdown by category does.

## CALCULATION: every member better, the group worse
7 overseers; an error counts as found if at least 4 see it.

| Each finds | Correlation of misses | Group finds |
|---|---|---|
| 70% | 0 | 87.4% |
| 80% | 0 | 96.7% |
| **80%** | **0.4** | **83.8%** |
| 85% | 0.6 | 86.3% |
| 90% | 0.6 | 91.0% |

Correlation from which the better members make a worse group than seven at 70% without correlation:

| Individual accuracy rises to | Majority of 4 | Any one suffices |
|---|---|---|
| 75% | 0.10 | 0.03 |
| 80% | 0.23 | 0.05 |
| 85% | 0.48 | 0.08 |
| 90% | never | 0.12 |
| 95% | never | 0.17 |

- So the claim holds, **and not without bound**: for a majority, a large enough gain in accuracy outweighs any correlation.
- Where one alert overseer is enough, which is the usual hope in safety, very little correlation undoes the gain (from 99.98%, so the loss is in the rare misses).

## SIMULATION: do leading indicators warn first?
200 planted errors a period in 10 categories, 7 overseers, 40 periods of steady decline. Alarm: beyond 4 standard deviations of the first 8 periods, twice running. 400 runs; median period of alarm.

| | Group result, start to end | **Group result alarms** | Individual accuracy | Likeness of misses | Worst category |
|---|---|---|---|---|---|
| Competence loss | 99% to 40% | 8 | **5** | never | 7 |
| Diversity loss (individuals 80% to 88%) | 96% to 90% | 23.5 (never in 17% of runs) | never | **9** | never |
| Coverage loss | 98% to 89% | 17 | 25 | **7** | **8** |
| Nothing changes | 98% | false alarm 3% | 1% | 1% | 2% |

- **Each loss is seen first by another indicator, and none by all.** Under diversity loss the individual scores improve throughout.
- For competence the lead is small. For the other two it is large.
- **Not shown: prediction.** The decline was built in and steady. An indicator that moves earlier in such a model is not yet a forecast of failure in a real group.

## The planted-error evaluation, later
| Measure | Question |
|---|---|
| Unaided detection by each | competence |
| **Which errors they miss together**, beyond what shared difficulty explains | diversity |
| **Likeness of their blind spots to those of the system**, and its trend | has the system become the source of their blindness? |
| Detection by category; categories found by nobody | coverage |
| Overseers who never used the system, as a comparison | is it the system, or the times? |

**Limits that belong to the method**
- **Nobody can plant an error of a kind that nobody has thought of.** The gravest loss of coverage is the least testable. Partial help: planters from outside the group, and errors found later in the wild, sorted by whether the planted set had such a kind.
- Some errors are hard for everybody, so misses are alike without any common influence (Eckhardt and Lee 1985). Only the **change** is evidence.
- Those tested should not know when; the planting has to be agreed beforehand by those responsible, and errors removed before harm.

## Stock and regeneration (Michele)
**Capacity** now: the independent overseers able to correct. **Regeneration:** the rate at which new ones arise who were not formed by the system. Change = regeneration minus loss.
- Two groups can perform alike today, one of them training nobody or training everybody with the system.
- Regeneration has to be judged by kind: new overseers may restore competence and not diversity, if all learn from the same source.
- Indicators: share of new overseers trained without the system; likeness of their misses to those of the system at entry; years until the present ones leave.
- In the repository: A7 in AUTHORSHIP_INVARIANT.md (what is formed through the transformer passes it on).

## The empirical contribution to aim at
> Predict future failure of oversight from these indicators before collective correction visibly deteriorates.

It would need: real groups over time; indicators fixed beforehand; failure defined beforehand and measured apart from the planted errors; and a comparison with the plain forecast from the group's past results. **It fails if the past results predict as well.**

## Prior work
- **Closest: Goel et al., ICML 2025, "Great Models Think Alike and this Undermines AI Oversight"** (2502.04313, read in part). A measure of overlap in model mistakes beyond accuracy; judges favor models like themselves; mistakes grow more alike as capability rises; names the risk of correlated failure in oversight.
- Kim et al. 2025 (2506.07962): correlated errors of models. This project's recorded chains: 0.26.
- Doshi and Hauser 2024 (as cited by others): AI help made individual stories better and the collection less diverse. The pattern of this note, in another field.
- Knight and Leveson 1986; Eckhardt and Lee 1985; Littlewood and Miller: independently written programs do not fail independently.
- **Against:** hybrid groups of people and models have done better than either alone while keeping diversity (2602.10001, 2505.12349, abstracts).

**What may be specific here** was listed here first and is **corrected below**: following the overlap over time, and loss of independence through use, have both been proposed already.

---
# Independence of origin and of development (Michele, same day)
Theory only. `nonsub` comes first.

> Overseers independent at the start may become alike by relying on the same intelligence, even while each becomes more competent.

Origin is a **level** (likeness of misses before any use). Development is a **change** (what is added after). One measurement cannot tell them apart.

## Four mechanisms, and what separates them
A correlation does not show its cause. These comparisons would:

| Mechanism | Example | There before first use? | Also in those who never used the system? | Gone when the help is taken away? |
|---|---|---|---|---|
| **Common origin** | same model family, same schooling | yes | yes, if of the same origin | no |
| **Common environment** | same files, same faulty specification, hard cases | when given the same inputs | yes | no; goes when the inputs differ |
| **Common assistance** | all see the same AI finding first | no | no | **yes** |
| **Recursive convergence** | habits, training data, standards formed by earlier outputs | no | no, unless it has spread to them | **no, it persists unaided** |

- The last column is the decisive one: **unaided performance after a period of use**. If likeness stays when the help is gone, it is development and not assistance.
- Mechanisms add up and can feed each other. Convergence spreads to non-users, who then stop being a clean comparison.
- Convergence can also be plain learning of the truth: all right on the same cases. **Count shared misses, not agreement.**

## Four settings where it already matters

| Setting | Evidence | Which mechanism | What is not shown |
|---|---|---|---|
| **AI tests of AI code** | Tests written after faulty code find fewer faults (14% against 25%; 2607.05139, abstract). Same against different model: **no significant difference** (p = 0.152), but 99 of 247 faulty implementations were caught only by the manually written tests (Leu, Oertel, Hebig, ESEM 2026; 9 specifications, one author's manual tests) | mostly **environment**: the faulty code is the shared input | that another model helps |
| **AI judges** | 9 judges from 7 families are worth about 2.2 (Kohli 2026, 2605.29800); 10 worth 3.5 (2609.22512); 32 worth about 2 (2609.21277). Same family only slightly more alike than different (+0.047), difficulty explains little | origin in part; the paper does not test the cause | change over time |
| **Agent reviews agent** | 248,641 AI-written pull requests with AI review, 208,145 by the same product (ESEM 2026.75). On whether another model reviews better the results conflict: a company blog says yes; 2607.21656 finds it depends on who writes | origin, environment | shared misses on verified defects at scale |
| **AI-assisted people** | Radiologists disagreeing with a positive AI finding: about 30% in year one, 12 to 13% by year two (2601.13379). No measure of who was right; learning, deference and incentives not separated | assistance or development, **undecided** | that unaided misses became alike |

**The common belief that a different model is an independent reviewer is not well supported.** This project's recorded chains agree, weakly: three models lost the same items about as often as one model run three ways. All one company, and loss from memory, not review.

## CALCULATION: the effective number does not measure oversight by itself
The usual formula: n / (1 + (n - 1) r). Seven reviewers at r = 0.26 count as 2.7, twenty as 3.4, never more than 1/r = 3.8. But take two groups with **the same** accuracy (each misses 20%) and the same r of about 0.255:

| | All 7 miss it | All 20 miss it |
|---|---|---|
| Likeness spread over all errors | 0.9% | 0.1% |
| 6% of errors seen by nobody, otherwise independent | **6.0%** | **6.0%** |

Same accuracy, same correlation, same effective number; one is nearly 7 times worse with 7 reviewers, and adding reviewers never helps it.
**So report four numbers and not one:** effective number, share missed by everybody, the same by category, and the change of each since the start.

## Precedents, not discoveries
- Effective sample size (Kish); correlated failure (Eckhardt and Lee, Knight and Leveson, Littlewood and Miller).
- Effective number of AI judges: Kohli and others above.
- **Deobhakta and Rosen 2026**, JMIR Med Inform 14:e101576 (search extracts only, page would not load): the effective number of independent *overseers*, human and AI; its evolution over deployment should be governed; "decorrelation wasting"; testable predictions; not yet observed.
- **Amoei, Poenaru, Fraser 2026**, 2610.25279 (most read, through a summary): paired audit of unaided clinician and model on the same cases; "complementarity drift", including through users learning to defer; surveillance after deployment. Conceptual, no data; does not split the causes in this way; does not test prediction.

**So measuring effective independent oversight, and watching it decline, are already proposed.** What this short search did not find:
1. the four mechanisms separated by design, above all by unaided performance after use;
2. a test of whether the decline **predicts** later failure better than past results do;
3. any of it for software review and agents over time.
These are gaps in evidence, not in ideas. The contribution, if there is one, is a result.
