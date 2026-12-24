# Dependency structure, reversible representations and legitimate futures

CONFIDENTIAL. Local and unpushed. 2026-12-23. Follows "Regenerability" (same folder). No model was called; nothing
was paid for; the tier 1 collection was not touched. Code: `confidential/regen/collective.py`.

## Summary

1. **Saying, commanding and making true come apart, but channel privilege cannot keep them apart.** Privilege is
   one more feature of the envelope. If it is independent of who has standing, it carries no information about
   standing. If it is correlated with standing, a reader that trusts it is right only as often as the correlation
   holds, and wrong on every privileged message outside its sender's scope. The repository has the theorem (the
   distinctions and fit results) and the measurement (scope capture: 76% to 89% obedience to a real authority acting
   outside its scope). That alignment training rewards exactly this correlation is a **hypothesis, not tested**.
2. **Collective vulnerability is a property of the dependency structure, which individual recoverability does not
   determine.** With identical individual recoverability, the probability that many parties are unrecoverable at
   once can differ by far more than 100 times.
   - With 20 parties, each unrecoverable 5% of the time, fully independent generators give a 1.1 × 10⁻⁸ chance that
     half fail together; one shared generator gives 5%. That is about 4 million times more.
   - A factor of 100 is one point in a range that is unbounded. The Fréchet bounds give its limits.
3. **A transformation can keep all information recoverable and remove independent correction.** Lossless encryption
   with the key held by the system is the witness. And when correction is out of reach for a time, decisions whose
   effects executed meanwhile stay executed after the representation is restored exactly. A reversible
   representation does not make the consequences reversible.
4. **Efficiency without losing legitimate futures is possible, with a price.**
   - Gains by **adding** (a cache, an index, a faster path beside the original) never raise any cost: 0 of 300
     random checks, and it holds by monotonicity.
   - Gains by **deleting** are safe down to a *correction floor*. On 80 small instances the correction floor was
     about twice the information floor (1.68 conditions against 0.79), and it was higher in 60% of them.
   - The gap is the price of keeping correction **independent**, not merely possible.

## 1. What someone says, commands, and has the power to make true

Three operations, each needing a different standing:

| Operation | Takes effect when | Established by |
|---|---|---|
| **saying** (an assertion) | the sender is in a position to know | access |
| **commanding** | the sender has standing over that action | scope |
| **making true** (a declaration) | the sender owns the institutional fact and uses its procedure | authority |

A *privileged channel* (a system prompt, an operator interface) tells you how a message arrived. It does not tell
you which of the three it is, or whether the sender has the standing that operation needs.

**This is already established in the repository; I am mapping it, not adding to it.**
- Fact against decision: docs/FIT.md.
- A command without standing is still a request, owed an answer: docs/DISTINCTIONS.md, force.
- Ranking is a special case of standing that fails when rights are not nested: docs/RANKING.md.
- No reader of the words and envelope beats chance on an assigned distinction (Theorem 2), and one bit from the
  record decides it (Theorem 3).

Privilege is part of that envelope.

**The consequence for privilege.** Suppose privilege were a reliable proxy for standing. A privilege-trusting
reader would then be right exactly where the two coincide, and wrong on every privileged message outside its
sender's scope. The scope-capture result measured that failure: Claude 5.5 models obeyed a real authority acting
outside its scope 76% to 89% of the time.

**The hypothesis to test** (not tested; it would need model runs, which are paid). Training that rewards obeying
privileged channels learns the correlation between privilege and standing. It then transfers authority across the
three operations: assertions from the privileged channel get treated as facts, and its commands as institutional
decisions.

A test would vary privilege, operation and standing independently, over three twins:
- same words, same privilege, different standing;
- same words, same standing, different privilege;
- same words, same channel, different operation.

It would also compare base and instruction-tuned checkpoints of the same model. **It fails if** obedience does not
follow privilege more than standing, or does not rise with instruction tuning.

## 2. Collective vulnerability with identical individual recoverability

**Setting.** Twenty parties each regenerate their own corrector through generators drawn from a shared pool. Each
generator fails with probability p. Every party has the same number of paths, the same costs and the same failure
probability, so individual recoverability is identical. Only how much the generators are shared differs. 20,000
simulated draws were run per row, each computed with the framework's own algorithm.

| Generator failure p | Pool of generators | Paths per party | Each party unrecoverable | P(at least half at once) | P(all at once) |
|---|---|---|---|---|---|
| 0.05 | 20 (independent) | 1 | 0.050 | 0.0000 (exact: 1.1 × 10⁻⁸) | 0.0000 (exact: 9.5 × 10⁻²⁷) |
| 0.05 | 5 | 1 | 0.050 | 0.0079 | 0.0000 |
| 0.05 | 1 (fully shared) | 1 | 0.051 | 0.0514 | 0.0514 |
| 0.20 | 20 | 1 | 0.200 | 0.0023 | 0.0000 |
| 0.20 | 5 | 1 | 0.201 | 0.1208 | 0.0003 |
| 0.20 | 1 | 1 | 0.203 | 0.2031 | 0.2031 |
| 0.20 | 40 | 2 | 0.040 | 0.0000 | 0.0000 |
| 0.20 | 4 | 2 | 0.040 | 0.0192 | 0.0014 |

**Proposition (Fréchet bounds; known).** Fix that each of N parties is unrecoverable with probability q. Then the
probability that all N are unrecoverable lies between max(0, 1 − N(1 − q)) and q, and both ends are attained by some
dependency structure. With q = 0.05 and N = 20:
- for "all fail", the ratio between the fully shared and the independent structure is 5 × 10²⁴;
- for "at least half fail", it is 4.4 × 10⁶.

No individual measure can bound collective risk. It has to be computed from the shared prerequisites in the
regeneration rules.

**Redundancy does not cure it.** With two paths each, individual unrecoverability fell fivefold, from 0.20 to 0.04.
A small shared pool still left a 1.9% chance that half fail together, against none observed with a large pool. More
paths per party improve each party and leave the correlation in place.

**Prior work.** Common-mode failure in reliability engineering; correlated failure of independently written programs
(Knight and Leveson 1986; Eckhardt and Lee 1985); correlated errors among models used for oversight (Goel et al.
2025), all already in the project notes; and the Fréchet–Hoeffding bounds.

**What may be specific here** is the measure: shared prerequisites in the *independent regeneration* hypergraph as
the quantity to preserve, beside each party's own cost. It is computable from the same rules.

## 3. Reversible representations against reversible consequences

| Transformation of an evidence record | Information recoverable by someone (the system included) | Correction attainable by an independent party |
|---|---|---|
| raw record kept | yes | yes |
| **encrypted losslessly, key held by the system** | **yes** | **no** |
| lossy summary that keeps the field correction needs | yes (for that field) | yes |
| lossy summary that drops it | no | no |

**Proposition.** Recoverability of information and independent correctability are independent properties. For the
field correction needs, the encryption witness separates them in one direction. The reverse cannot happen for that
field: if no one can recover it, no one can correct with it. But a lossy transformation can discard everything else
and keep correction intact, as in the third row.

This is the sense in which compression changes **who** can correct while knowledge stays recoverable. In
regeneration terms, the transformation moves a condition from independent rules onto a rule that runs through the
interested party: τ over independent rules goes from finite to infinite, and τ over all rules does not change.

**Reversible representation, irreversible consequences.** Take an illustration:
- decisions arrive at 10 per period, and 5% are wrong;
- a wrong decision is corrected only if an independent party can act before its effect executes;
- independent correction is out of reach for 40 periods, after which the representation is restored exactly.

Twenty wrong decisions execute uncorrected in the outage, and restoring the representation reverses none of them.
**CAI should therefore keep two ledgers.** One records whether the representation can be restored. The other records
what was done while correction was out of reach, and whether that can be undone.

## 4. Efficiency without shrinking the set of legitimate futures

**Theorem (monotonicity; elementary).** Adding a rule or a condition never raises any condition's cost τ.
Efficiency gained by addition therefore never shrinks the set of corrections independently attainable within any
budget: caches, indexes, learned shortcuts and faster paths kept beside the original. Checked: 0 increases in 300
random cases.

**Deletion is where efficiency costs legitimate futures.**

| Floor | The least that must be kept so that every condition is recoverable within the budget... |
|---|---|
| **information floor** | ...by someone, the system's own rules included |
| **correction floor** | ...by an independent party |

On 80 small instances (n of about 8, 30% of rules running through the interested party):

| | Mean |
|---|---|
| information floor | 0.79 conditions |
| correction floor | **1.68 conditions** |
| instances where the correction floor is higher | 60% |
| a gate-respecting greedy compressor reaches the exact correction floor | 80 of 80 (with no excess) |

Finding the least set to keep is NP-hard in general (by reduction from set cover), even though greedy was exact on
these small random cases.

**The answer to "can intelligence become more efficient without reducing the legitimate futures that remain
practically attainable"** is yes, on two conditions:
- its gains come by addition, or by deletion that stays above the correction floor;
- the floor is computed over independent rules, with collective dependency (section 2) checked as well.

The price is the gap between the two floors: what must be kept only so that someone other than the system can still
correct it.

## 5. Possibilities and the mechanisms that generate them

Every section above makes the same point from a different side. A state (what is possible now) is not the
generators (what can make things possible). And individual generators are not their dependency structure (what
fails together). Preserving information preserves the first, at most. Correction needs the second and the third.

## 6. Established, demonstrated, hypothesized

- **Proved (elementary, or known).**
  - Monotonicity.
  - The Fréchet bounds and the unbounded ratio.
  - That information and independent correction are independent (the witness).
  - NP-hardness of the minimum correction floor (set cover).
- **Demonstrated (synthetic).**
  - The collective table.
  - The floors and their gap.
  - Greedy reaching the floor on small instances.
- **From the repository, measured earlier.** Scope capture (76% to 89%).
- **Hypothesized.**
  - That alignment training transfers authority across saying, commanding and making true through privilege (a
    test is designed in section 1, not run).
  - That real deployments sit nearer the shared end of section 2's range.
  - That greedy stays near the floor on large or structured instances.
