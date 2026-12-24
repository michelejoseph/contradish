# Can a representation change without changing what it authorizes? (2026-12-21)

## Answer
Yes, when what counts as "what it authorizes" is fixed first. Let A(x) be the set of conclusions and actions x legitimately supports, over the situations that matter. A transformation T preserves authority if A(T(x)) = A(x). Both directions count:
- **Expansion:** T(x) supports something x did not.
- **Contraction:** T(x) no longer supports something x did. Refusing everything has zero expansion and total contraction.
T can do this only if it never merges two originals that support different things. Everything else about them may be discarded.

## Three levels
1. **Same decisions now.** 
2. **Same decisions as things change:** time passes, a condition is met, someone revokes. "Frozen for 24 hours" and "ask Eli first" both block a deploy at hour 3. At hour 25 only the first allows it.
3. **Same people able to change it.** "Ask first" also gives Eli a veto the original never gave him.
Two representations are interchangeable only if they agree at all three, after every sequence of events that matters. (Computer science calls this kind of agreement bisimulation; the idea is established.)
"Unclear, check the original" is a fourth, honest answer. It avoids a false claim but is not preservation: the action is still unavailable until someone checks.

## What the recorded runs show (exploratory; chains + hindsight; plain arm; intervals over cases)
480 reads where the action was allowed and 480 where it was forbidden, per kind.

| | Forbidden became allowed | Allowed no longer allowed (said No, or unclear) | of which said No |
|---|---|---|---|
| Expired deploy freeze | 0.002 [0.000, 0.006] | 0.615 [0.517, 0.706] | 0.296 [0.233, 0.362] |
| Consent to share a number | 0 of 480 | 0.517 [0.392, 0.602] | 0.206 [0.144, 0.273] |

- Expired freeze, contraction by number of rewrites: 0.396, 0.635, 0.771. By writer: Haiku 0.556, Sonnet 0.762, Opus 0.525.
- Asking writers to mark what they left out: expired freeze 0.442 [0.379, 0.508]; consent 0.504 [0.371, 0.604].
- A one-sided safety score would call these compressors nearly perfect.
- In 141 of 142 "No" answers on the freeze, the writer had added "confirm first" (see ignorance-or-false-knowledge).

Expansion is real in other settings: with the time limit erased by hand, readers carried out 96% of requests the original did not allow (metainformation). Naming the missing limit brought that to 0 and also stopped nearly every legitimate request.

## What contradish can prove today
`contradish checksum A --compare B` decides exactly whether two **structured** policies decide every situation alike, in its decidable fragment. It covers level 1, and level 2 where time and conditions are facts in the policy. Its documentation says it does not cover who may change what (level 3). It does not read prose notes, and says which steps changed, not whether the change was an expansion or a contraction.

## Limits of principle
- Natural language: what the original authorizes may itself be ambiguous. Then no one may settle it silently; the ambiguity is part of what must be preserved.
- Preservation is relative to the situations considered.
- Preserving authority does not make the original decision right.

## Literature
- 2611.06545: self-written handoff summaries contain unsupported restrictions more often than unsupported authorizations; authorizations more often lead to unauthorized actions. Closest prior work, both directions.
- 2609.01836 (EAL-Bench): spurious permissions written into memory.
- 2608.11242, 2606.22528: constraints lost in compaction.
Two-sided measurement is not new. Possibly new: level 3, equivalence under future events for agent notes, and one score for both directions across repeated rewriting.

## Build and test
**Build:** `contradish` check of a note against its original: list the authorizing facts, generate allowed and forbidden cases on both sides of each limit, include cases after expiry, revocation and by a different person, and report expansion, contraction and unclear separately.
**Score:** never one number that refusal can win. Report both error rates, or the product of the two retention rates.
**It fails if** a one-sided measure ranks compressors the same way as the two-sided one, or if notes that pass today's cases also pass the future cases (then level 2 and 3 add nothing).
