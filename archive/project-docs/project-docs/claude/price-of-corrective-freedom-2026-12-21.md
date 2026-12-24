# The minimum price of remaining correctable (2026-12-21)

> **Corrected the same day.** The theorem in section 2 stands, but its reach was overstated. See `claude/three-layer-memory-2026-12-21.md`.
> - "No intelligent selection beats it" holds only if any set of entries may matter, nothing about it is recognizable on arrival, memory is a set of whole entries under a hard limit, and the question does not depend on the draw. If patterns in recorded fields are what may matter, tallies do better with certainty.
> - "Does not depend on how long the system has lived" holds for a pattern that keeps recurring. One that stopped fades from the reserve.
> - The guarantee is for each pattern taken singly, at one moment, not for all patterns or all times together.
> - The reserve sizes are for keeping one example. Correcting a belief can take 40 times more.

## 1. Three requirements that cannot all hold
Finite memory, unrestricted future questions, irreversible deletion.
**Claim.** If a memory has fewer states than there are possible records, some two records share a state, and the question that separates them cannot be answered on both, by any reader. *Proof:* pigeonhole. Already in the repo as "no neutral forgetting" (docs/FORGET.md).
**How fast it fails.** With N possible records and M states, the share of all yes/no questions always answerable is at most 2^(M-N). One state short: half. 16 records, 8 states: 0.4%. (Counted by brute force on small cases.)
Known relatives: random access codes; Knoblauch et al. 2020 (optimal continual learning needs perfect memory).

### 1b. Optimized only for present decisions (Michele, same day)
> There are circumstances under which no memory representation optimized exclusively for present decision quality can guarantee future institutional fidelity and correctability.

**True. Stated with its circumstances.** Let two possible records call for the same best decision now, and differ in something an institution must later be able to tell: who may decide, whether consent was given, whether it was withdrawn. A memory is present-optimal if no other of the same size decides better now.

- **A. No guarantee (room to spare).** Some present-optimal memory merges the two records, and no reader of it, however able, can be right about both later. *Proof:* let the memory be the best decision itself, the same for both. So being present-optimal guarantees nothing; a present-optimal memory that keeps the difference does so for some other reason.
- **B. Certain failure (tight limit, or storage has any price).** If the distinctions needed now use up the space, or if keeping what is not needed now costs anything, then **every** present-optimal memory merges them. *Proof (each present state having one best decision):* the cheapest memory that is always right now has one state per best decision.
- **C. Correctability needs more than any memory.** Take one memory, even a complete one, in two institutions: in one somebody may act on it, in the other nobody may. The memory is the same and correctability is not. So no representation guarantees it alone, **however optimized.**

*Smallest case, all memories listed:* one bit matters now, one later.

| States | Right about now | Of those, right about later too |
|---|---|---|
| 2 | 2 of 16 | **0** (2 other memories are right about later, and wrong now) |
| 3 | 18 of 81 | **0** |
| 4 (room for everything) | 84 of 256 | 24 |

**When it does not hold:** everything is kept; what is needed later is already needed now; an original is kept elsewhere and can be reached; or the later need is part of the objective, which is then no longer exclusively the present. "Present decision quality" that counts long-run consequences is a different objective.
**It is about guarantees.** A present-optimal memory may do well on average or by luck. It does not say the circumstances are common.

**Status: elementary and mostly known.** A is the failure of sufficiency for one question to give sufficiency for another (statistics; Blackwell; for reinforcement learning Rakelly et al. 2021, 2106.07278, excerpt only). The pigeonhole form and C1/C2 are already in FORGET.md and CORRECTABILITY.md. What is particular is which distinctions are at stake. **Whether real models drop them is an empirical question: that is `layers`, not yet run.**

**Give up one and the rest is possible:**
| Give up | Price |
|---|---|
| Finite memory | storage grows with experience |
| Irreversible deletion | an original elsewhere, and access to it: pointers, someone else's copy |
| Unrestricted questions | a declared set of questions. Zero-error floor: log2 of the number of distinct answer patterns, or the graph version in FORGET.md |
| Certainty | the reserve below |

## 2. The minimum reserve
A system has seen T entries and keeps R of them as protection. Something not yet conceived is supported by m of the entries (any m). It is lost if fewer than r of them survive.
**Theorem.** For every rule for choosing which R to keep, however intelligent, fixed or random, some set of m entries is lost with probability at least
P[Hypergeometric(T, m, R) < r],
and a uniformly random choice attains this for every set.
*Proof.* Fix any kept set. Over a uniformly random m-set, the number surviving is hypergeometric, whatever the kept set was. So any rule's average loss over m-sets equals this value, and its worst case is at least its average. Under a uniformly random choice every m-set has exactly this loss. ∎
Checked: on 4 small cases the value of the game matched the formula to 4 decimals; none of 12,000 random rules per case beat it; every fixed rule loses some set with certainty.
**So for a guarantee against the unforeseen, chance is optimal and no intelligent selection beats it.**

**Size.** For r = 1 and long experience, R is about ln(1/d) / f, where f is the share of experience it makes up and d the accepted risk. It does not depend on how long the system has lived. Reservoir sampling (Vitter 1985) keeps it without knowing T.

| Share of experience | Reserve for 1 example, 95% | 10 examples | Any of 100 such things at once |
|---|---|---|---|
| 5% | 59 | 311 | 149 |
| 1% | 299 | 1,568 | 757 |
| 0.1% | 2,995 | 15,702 | 7,598 |

**What it cannot buy.** A one-time event (m = 1) needs 95% of everything kept. No affordable reserve protects single events: consent, an approval, who decided. Those need a rule that names them, or a pointer to the original.

## 3. The price today
Memory of B entries; present error falls as 1/sqrt(n). Error rises by the factor 1/sqrt(1 - R/B), about R/(2B) for small R. With B = 1,000 and a 95% chance of 1 example:

| Protects anything making up at least | Reserve | Present error up by |
|---|---|---|
| 5% | 59 | 3% |
| 2% | 149 | 8% |
| 1% | 299 | 19% |
| 0.5% | 598 | 58% |

**Minimum price, first order: ln(1/d) / (2 f B).** Falls with memory, rises as what must be protected gets rarer. If present skill has levelled off, it is close to zero. If the exponent is b instead of 1/2, replace 1/2 with b.
**It cannot be paid later.** A reserve started at time t protects nothing deleted before t.

## 4. When clever selection wins
Memory 1,000 of 100,000; something of 500 entries matters, 5 needed. Chance of still having the evidence:
| How often the present view foresees it | View only | Half by chance | Chance only |
|---|---|---|---|
| always | 1.00 | 1.00 | 0.56 |
| 90% | 0.90 | 0.91 | 0.56 |
| 50% | 0.50 | 0.55 | 0.56 |
| 10% | 0.10 | 0.20 | 0.56 |
| never | 0.00 | 0.11 | 0.56 |
Selection is better on average when it foresees well (here, more than about 56% of the time). It is worse as a guarantee, always. The theorem never asks whether the present view is correct, so it holds for a correct one.

## 5. Conditions
- What will matter does not depend on which entries were drawn. If someone can see the reserve and act on it, the guarantee fails: keep the draw hidden and out of the system's control.
- Entries are kept whole; the pattern shows in single entries.
- Holding the evidence is not noticing it.
- Never recorded, never protected.

## Status
Section 1: known. Section 2: elementary; a symmetry argument, close to epsilon-nets and reservoir sampling. I did not find this statement for self-directed memory in a brief search; not a claim of priority. Possible contribution: the framing as the price of corrective freedom, the split between recurring things (chance) and single events (rules or pointers), and testing it on AI memory.

## Test on models
Same word budget: free memory; memory with a reserve of R entries copied verbatim by lot. Hidden phenomena at 5%, 2%, 1%, 0.5% of entries. **Fails if** the reserve arm recovers no more unforeseen phenomena than the free arm, or if present accuracy falls by clearly more than the formula says.
