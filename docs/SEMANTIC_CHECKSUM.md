# The semantic checksum

A byte checksum changes when a comma moves, and it cannot tell a reworded policy from a changed one. contradish's semantic checksum fingerprints what a policy **does**:

- It is the **same** for two policies exactly when they make the same decision in every situation.
- It is **different** as soon as one situation is decided differently.

```
contradish checksum returns.policy.md
contradish checksum returns.policy.md --compare returns-v2.policy.md
```

## What it is for

- **Proving a rewrite changed nothing.** Renamed steps, reordered clauses, a parameter written inline, or "under 30 days" written as "29 days or less" for a whole number of days: the same checksum is a proof that nobody will be decided differently, not a test that happened to pass. The comparison exits 0 when the checksums match.
- **Catching a change that pretends to be a rewrite.** A different checksum means someone, somewhere, will be decided differently. `--compare` names which steps change, and in how many regions of the situation space.
- **Knowing what an agent is permitted to be.** The state engine (docs/ENGINE.md) reports `rules_checksum` for its permitted rules. It moves only when a source with standing changes a rule, and only when that change affects some decision. Two agents with the same checksum act the same way in every situation.

## How it is computed

It is exact, with no sampling, within contradish's decidable fragment (`contradish/symbolic.py`).

1. **Decompose.** Split the situation space into cells where every step's decision is constant.
2. **Describe each cell's behavior.** In each cell, the behavior is the set of calls required or permitted: tool, modality, and each argument as a constant or an exact linear function of the facts. Step names and clause ids are dropped.
3. **Make the partition canonical.** For each assignment of the yes/no and named-value facts, merge each numeric fact's neighboring intervals whenever behavior is the same for every value of the other facts. The coarsest such partition depends only on the behavior. Whole-number and stepped facts become closed ranges of the values they can take.
4. **Hash.** Take SHA-256 of the facts' domains, the partitions and the behavior table, in canonical JSON.

A policy outside the fragment raises an error: no checksum is better than a wrong one.

## Evidence

`tests/test_semantic.py` checks three things:

- **Rewrites keep it.** Five rewrites that change nothing keep the checksum.
- **Real changes break it.** Four changes that someone would experience change it.
- **Unreachable changes don't.** Raising a window past the fact's own maximum changes nothing, so the checksum stays the same.

On 120 random parameter edits across the three built-in policies, the checksum changed exactly when contradish's exact diff (`symbolic.diff_versions`) found a changed decision: 102 times it did, 18 times it did not.

## Limits

- It covers what the policy decides, not its prose. Two policies with the same checksum can still read differently to a person.
- It does not cover who may change what. That is the declaration's job (docs/SCAN.md, docs/FLOOR.md).
