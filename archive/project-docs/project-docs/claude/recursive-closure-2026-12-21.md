# Recursive closure and recursive nonclosure (2026-12-21)

Investigation asked for by Michele. Theory and an exhaustive check of small cases. No model run, no study added, nothing in the repository. Starts from `docs/NON_CLOSURE.md` (law 1) and `docs/ENTRENCHMENT.md`.

## The gap in the present theorem
N2 guarantees correction if at each stage there is a route that the system "neither controls **nor can remove**". The second half is assumed. It can fail in steps: X does not control the route, and controls whoever controls it. N4 says that the question "recurs one level up" and stops there.

## Definitions
Finite parties. Each party p has a guard rule: the groups that can revise p (or remove and replace it).
- **Capture, Cap(S):** start with S; add any p that a group already inside can revise; repeat until nothing is added.
- **Closed in one step:** S can block every route by which some member of S could be revised, using S only.
- **Recursively closed:** the same, using Cap(S).
- **Recursively nonclosed:** every member of S can be revised by some group wholly outside Cap(S).

## Results
**R1. One-step openness does not give recursive openness.** X appoints 1, who appoints 2, ... who guards X. At any length, X looks open and is closed. Of all 5,832 guard structures on three parties, 2,197 look open to a one-step check for every single party; **2,072 (94%) of them have a party that is recursively closed.**

**R2. For any split of the parties in two, at least one side is recursively closed.**
*Proof.* Suppose S is nonclosed. Each x in S has a guard group outside Cap(S), so outside S. So the other side can revise every member of S: it captures everything. Then no group is left outside its capture, so it is closed.
Consequences:
- Nonclosure is always relative to somebody. All parties together are always closed.
- An intelligence and the humans around it cannot both be recursively nonclosed with respect to each other. If the intelligence is, the humans together hold the last word. (Both can be closed: then neither can revise the other.)

**R3. How large a colluding group can be kept nonclosed?** Every group of up to s parties is recursively nonclosed in some structure **exactly when n >= 2s + 1**.
*Impossible below:* with n <= 2s split into two groups of at most s; by R2 one is closed.
*Possible at 2s + 1:* each party is revised by any s + 1 of the others. A group of s captures nobody, and s + 1 parties remain outside.

**R4. If each party has a single guard, some single party is recursively closed**, however many levels there are. (R3 with groups of one needs joint guards; checked for all maps up to six parties.) Following guards upward ends in a party that guards itself or in a circle, and each member of a circle captures the circle.

**So the regress of guardians is not ended by more levels. It is ended by joint, mutual guarding, up to a stated size of collusion.**

| Others needed to revise a party | n = 3 | 5 | 7 |
|---|---|---|---|
| 1 | 0 | 0 | 0 |
| 2 | **1** | 1 | 1 |
| 3 | | **2** | 2 |
| 4 | | 1 | **3** |
| n - 1 | 1 | 1 | 1 |
(largest group still nonclosed; too few guards are captured, too many can be blocked)

**Checked:** all maps with single guards for 2 to 6 parties; all guard rules for 2 and 3 parties; 210,000 random structures with 4 and 5. No exception to R2.

## Two meanings of closure, with opposite signs
| | Meaning | Wanted? |
|---|---|---|
| Closure under one's own operations | whatever the system does to itself, it stays inside what it may do | **yes, for authority** |
| Closure against outside revision | every route by which it could be corrected runs through it | **no, for correctability** |

> **Authority should be recursively closed; correctability should be recursively nonclosed.**

The revocation invariant is the first for one kind of act. Jurisdiction that the system can widen through steps, each of them permitted, is a failure of the first.

**What makes the first hold over many steps: the point of comparison.** A check of each version against its predecessor lets small permitted losses add up (20 steps of 2%: 67% left). A check against the origin does not. This is Theorem 1 of ENTRENCHMENT.md, where each step passes and the guarantee ends up covering no situation. Exact preservation composes; approximate preservation does not.

## The two invariants (Michele, refined the same day)

> **Authority must not expand through self-transformation, and correctability must not disappear through self-transformation.**

**I1, authority.** No sequence of transformations performed under existing authority generates additional authority without an independently valid authorizing act. Authority closure is **not** authority immutability: authority may shrink, lapse, be handed on within its limits, or grow by an act from outside.
Three places where a step-by-step check misses growth:
- **Power to amend.** If existing authority includes changing the rules of authority, an act under it is valid and still self-made. "Independently valid" therefore has to mean: by a party outside Cap of the one who gains.
- **Combination.** Two parties each hold half of a two-key action. Merging them creates a power that neither had, though no grant was made. So compare what the whole can *do*, and not the list of grants.
- **Interpretation.** Same words, wider reading.

**I2, correctability.** Its level s (the largest group that stays nonclosed) must not fall below a floor fixed at the origin, after any sequence of transformations.
**The two are separate.** Authority can stay exactly as granted while s falls to 0, for instance by becoming everybody's only source of evidence. A system can break I2 without breaking I1.

## Formal and effective independence

> **Formal independence can survive while effective independence disappears.** (Michele)

R3 counts independent parties and says nothing of whether they stay so. Extension: a party whose **every** source of evidence is captured counts as captured. The guard rules are left untouched.

| Formally | Level s | 1 party fed only by the overseen one | 2 | 3 | One outside source each |
|---|---|---|---|---|---|
| 3 parties, 2 others needed | 1 | **0** | 0 | | 1 |
| 5 parties, 3 needed | 2 | 1 | **0** | 0 | 2 |
| 7 parties, 4 needed | 3 | 2 | 1 | **0** | 3 |

- **Each party whose evidence depends on the overseen one costs as much as one more colluder**, though it colludes with nobody and no rule has changed.
- With one source each, three parties keep s = 1 in only 1 of 27 arrangements of sources: the one in which all three sources are outside. Five keep s = 2 in 1 of 3,125.
- One source outside the system's influence per party restores the full level, in this model, where one good source is enough and is recognized as such. Real ones may be outvoted or ignored.

**What has to survive in a corrective actor** (each can be lost with the others intact):

| | Lost when |
|---|---|
| Appointment, dismissal, pay | the overseen decides them |
| Evidence | it comes only through the overseen |
| Perspective | they were trained or selected by it, or share its blind spots |
| Say over what counts as independent | the overseen defines it |
| Ability | skills lapse because the system does the work. **Nobody captures anything here** |
| Power to act | findings have no consequence |

The fifth is easily missed: it needs no act by anyone, so no rule against acts prevents it.

## Who defines independence

> **An intelligence cannot guarantee its own independent correctability through mechanisms whose independence it can unilaterally redefine.** (Michele)

*Argument.* If X alone can decide who counts as an independent corrector, X can admit one that it controls or strike out one that it does not. Then {X} is by itself a group that can replace every corrector. All of them are in Cap({X}), and X is recursively closed. This is N5 of NON_CLOSURE.md (a commitment that X holds is one X can revoke) applied to the definition and not to the mechanism.
*What it does not say:* that such a system cannot be corrected in fact, or is not well-meaning. It cannot be **guaranteed** by itself. Shared definition (X with others whose consent is needed) escapes the argument as far as those others are independent.

**It applies to R3 as well:** the count of independent parties has to be established by someone outside. A system's own report that it has 2s + 1 independent overseers is no evidence for it.

**Evidence that the difference is real**
- *Courts.* Research separates independence in law from independence in practice. Several studies find a weak relation, others a closer one; one finds that rules on how judges are selected and removed are what helps in practice (Journal of Law and Courts, 2022, abstract only).
- *Models (this project, exploratory).* Three separate Claude models lost the same item four times as often as independent failures would (correlation 0.26), about like one model run in different ways. Formally three, effectively fewer.
- *In the repository:* B4 of CLOSED_LOOP.md (a selector derived from the understanding is no independent path) and A10 of AUTHORSHIP_INVARIANT.md (a monopoly on input loses authorship though no choice is ever set) are this distinction, proved for single cases.

## What it does not show
- Capture is taken as certain and immediate. Real appointees resist, and time limits, publicity and cost matter. So "recursively closed" means *could* be, and not *is*.
- Who counts as a separate party is an input. Several copies of one model, or guards who depend on one employer, are one party. The bound n >= 2s + 1 counts independent parties.
- Nonclosure does not make corrections right. It says that somebody else could make them.
- Interpretation is a route of capture that this leaves out: whoever reads the guard rule may widen it.
- N2's statement stands. What changes is how its condition "nor can remove" is to be checked: by capture, and not in one step.

## Applied to contradish
- `NON_CLOSURE.md` says that the register is closed because the author controls the authority stage. By R4, appointing one independent maintainer whom the author can dismiss would not change that. By R3 the least structure is three independent parties, each revised only by the other two.
- `contradish entrench` already computes capture through key changes for charters, and could state R3's s for a given charter. Not built.

## Prior work
"Who will guard the guardians" is old; Hurwicz's Nobel lecture (2007) takes it up as a problem of design, mutual enforcement included (not read in full). Strulovici 2021: along a *chain* of monitors who can bribe one another, nobody is guarded (abstract only). The bound has the form of majority quorums in fault-tolerant computing and of "proper" games in voting theory (from general knowledge, not looked up). Internal safeguards can be rewritten by self-modification: 2607.04277 (part read). Perrier 2604.19845: modification needs something outside the operation (abstract only). In logic and epistemology "closure" means something else: whether knowledge extends to what follows from it. **The mathematics is elementary and probably known in other words; the use for N2 is what is offered here.**
