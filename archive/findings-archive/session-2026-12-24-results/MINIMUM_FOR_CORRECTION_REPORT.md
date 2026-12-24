# The minimum an evolving intelligence must preserve for its conclusions to stay open to legitimate correction (CONFIDENTIAL)

24 December 2026. Local only, nothing pushed, no paid calls. Tables: `challenge_scope_retention.csv`, `challenge_scope_lower_bounds.csv`.

## 1. Answer

The minimum has two parts, and neither substitutes for the other.

**Information.** The system must keep the coarsest record that still answers every *legitimate future challenge*, given what the challengers themselves will bring. Its size is fixed by the scope of challenges and by who holds the evidence. The size of the conclusion does not determine it.

Formally:
- two histories conflict if some legitimate challenge, together with the evidence the challenger brings, would have to be answered differently for them;
- the minimum retained is log2 of the chromatic number of that conflict graph;
- when challengers bring nothing, this is simply log2 of the number of classes of histories that the challenges can tell apart.

This is zero-error coding with side information at the decoder (Witsenhausen's confusion graph), applied to accountability. The theory is established. Reading accountability this way is the contribution.

**Independent structure.** Information alone is never enough, by the self-certification result. Some of the structure must sit outside the system's control:
1. an external anchor (a digest per epoch) of what is retained, so that it can't be masked or truncated;
2. a challenge channel that the system cannot close, routing to a decider that is not the system;
3. the evidence the challenge scope relies on challengers to bring, held by them and not by the system;
4. for challenges that require judgment on new cases, an independent evaluator with independent targets, or external ground truth;
5. for challenges nobody has declared, the raw roots themselves, held by parties other than the system.

## 2. A worked example: one decision, five scopes of challenge

The decision is a majority vote over n signed ballots, so the conclusion is 1 bit. The table gives the exact minimum the system must retain at n = 12.

| challenge_class | classes | min_bits |
|---|---|---|
| conclusion only | 2 | 1.0 |
| exclude any one voter; challenger brings nothing | 926 | 9.855 |
| exclude any one voter; challenger brings that voter's signed ballot | 13 | 3.7 |
| exclude any set of voters; challenger brings nothing | 4096 | 12.0 |
| exclude any set; challenger brings their signed ballots | 13 | 3.7 |

The first, second and fourth rows are exact minima. The two rows where the challenger brings ballots show the tally (13 states), which is an upper bound; the true minima follow. Exact class counts for n = 1 to 12 are in the table file. Where the challenger brings the ballots, the minimum is a graph-colouring problem:
- **Any set excluded.** A clique of n+1 mutually conflicting histories was found for every n up to 10. The tally, with n+1 states, is therefore exactly minimal: log2(n+1) bits.
- **One voter excluded.** The largest clique found had 3 histories, and a construction with at most 8 states suffices: the outcome, and whether removing a 1 or a 0 would flip it. So the minimum is constant, between log2 3 and 3 bits. The tally over-retains.

| n | challenge | lower_bound_states | tally_states | lower_bits | tally_bits |
|---|---|---|---|---|---|
| 10 | exclude one voter, challenger brings the ballots | 3 | 11 | 1.585 | 3.459 |
| 10 | exclude any set, challenger brings the ballots | 11 | 11 | 3.459 | 3.459 |

**What the example shows:**
- The same one-bit conclusion requires anywhere from a constant to n bits, depending only on which challenges are legitimate and who brings the evidence. That confirms your claim that the cost of accountability depends on the scope of future challenges, not on the size of the conclusion.
- Shifting evidence to challengers can cut the system's retention from n bits to log2(n+1) or less. The price is that challengers, or witnesses for them, must keep their own evidence. The retention moves; it doesn't vanish.
- If every subset of the inputs may be challenged without the challenger bringing evidence, nothing less than the whole record suffices. That is the open-ended case.

## 3. Your three tests, made precise

- **Without you.** If the system disappears, challenges must still be answerable. The retained statistic and its anchor must therefore be held, or escrowed, outside the system, and the challenge channel must route to a successor or vacancy rule, not to the system.
- **Against you.** The system must not be able to defeat a challenge. That requires the external anchor (Theorem 1 of the self-certification note), a channel it cannot close, and evidence held by challengers.
- **Beyond you.** Challenges no one anticipated must remain possible. For an unrestricted challenge class, the minimum is the full record of roots. A system may retain less only by *declaring* a challenge scope, and that declaration must itself be revisable by a legitimate authority other than the system. Otherwise the system decides what may be challenged, which is a form of the entitlement problem.

## 4. Relation to earlier results

- **Evidential origin.** "Which roots does this rest on" is one challenge class. Its minimum is the lineage set, with the corrected bounds.
- **Integration.** "Would an independent party disagree" is a judgment challenge. Information can't satisfy it; it needs independent structure.
- **Self-certification.** That result is why some structure must be outside the system whatever the information retained.
- **Authority.** "Was this permission legitimately acquired" needs the derivation, or a checkable proof of it, anchored externally (proof-carrying data). This retention is strict, because the history of acts cannot be re-observed later.

## 5. Not original, and limits

- **Not original.** The minimum as a chromatic number or quotient is zero-error source coding with side information (Witsenhausen 1976; Orlitsky and later work), and is closely related to Myhill–Nerode quotients and minimal sufficient statistics. These are recalled, not retrieved.
- **The example is one aggregation rule.** Learned models are harder. Exact unlearning of arbitrary training points generally needs the data or a sharded design, which is a known result in the machine-unlearning literature.
- **The single-exclusion minimum** is bracketed, not pinned down exactly. The clique search is a greedy lower bound.
