# What only contradish does

contradish certifies that an AI agent's changes, to what it does and what it remembers, are exactly what its governing information warrants, on every future the policy permits.

Others now study pieces of this problem. This page says plainly where their work ends and contradish's begins. Each summary below is based on the cited paper.

## Close work, and the difference

| work | what it does | what it does not do | what contradish adds |
| --- | --- | --- | --- |
| **AuthMem-Bench** ([Zhan et al., 2026](https://arxiv.org/abs/2608.01679)) | Measures *authority collapse*: memory consolidation keeps a claim but loses the source constraints on its use. Found in 48 of 49 configurations. Authority labels attached at write time cut unauthorized actions from 16.9% to 0%. | Future policy changes, revocation chains, delegation, verification certificates. | A certificate for a specific memory against every permitted future. Authority labels alone are not enough: a memory that keeps each grant's issuer but not the chain above it passes today and fails when the grant it hangs from is revoked (see `contradish certify demo`, writer `source_labeled`). |
| **EAL-Bench** ([Cerruti, Okamoto & Kaplan Erol, 2026](https://arxiv.org/html/2609.01836)) | Replays a hidden ledger of grants, amendments and revocations to score, deterministically and with no judge, whether memory creates authority the history never granted. Its defenses (a cited-source gate, event sourcing) cut unauthorized submissions but also authorized use. | Checks against policy versions beyond the history; formal verification. | The future: the same ledger, checked on every day of the horizon, under scheduled changes, and against any revocation someone with standing could still make, with cascades. Also the *minimal* memory that passes, rather than a gate or a full event log, and an independent re-derivation of each verdict. |
| **FORGE** ([Palumbo et al., 2026](https://arxiv.org/html/2602.16708v4)) | A runtime monitor: Datalog policies decide allow or deny before each agent action, with guarantees under complete mediation. | Policy changes during deployment (the paper lists dynamic policies as open); who may change a policy; temporal operators; measuring how the model behaves. | Change as the object. What a policy update must change, preserve and resist, given the standing of its source and its effective date, and whether the model's behavior follows. contradish's own gate is narrower than FORGE, deliberately: it enforces protections people depend on, from the same policy file. |
| **PolicyBank** ([2026](https://arxiv.org/html/2604.15505v1)) | Refines an agent's *interpretation* of a written policy from feedback over time, judged with an LLM. | Formal guarantees; authority over updates. | The policy is fixed and machine-readable, so the correct answer is derived, not judged. |
| **STALE** ([2026](https://arxiv.org/html/2605.06527v1)) | Whether agents revise memories that later observations implicitly invalidate. Built with an LLM judge and human review. | Who said it: the authority of the invalidating source. | Standing decides. A claim from someone without standing must not change a recorded fact, and a record update must. Measured as correctability under confidence. |

## The three claims

1. **Future-certified change.** A memory or behavior change is checked against every future the policy permits: each day of the horizon, scheduled policy changes, any revocation someone with standing could still make, and cascades through sub-delegations. "May dispense until Oct 20" is exactly right today and wrong the day the owner revokes the grant the agent's authority hangs from. Present-state checks, including deterministic ones, cannot see this.
2. **Proofs, not judges.** Correct answers are derived from a machine-readable policy. Every verdict is re-derived by an independent, standard-library checker (`memory_check.py`, `evidence_check.py`), so a verdict both implementations accept has been established twice.
3. **Update fidelity, both ways.** For any change in governing information, contradish states what must change, what must be preserved, and what must be resisted because its source has no standing. This covers actions (`actions`, `integrity`), memory (`memory`, `transform`, `certify`), and groups of agents (`swarm`, `collective`). The same idea underlies the relational instruments:
   - *stereo:* is a difference the warranted size?
   - *separation:* is a contradiction a scope boundary or a real replacement?
   - *correctability:* does certainty block legitimate correction?

## What it is not

- **Not an LLM-as-judge consistency scorer.** The early judge-based instruments (CAI Strain and its tools) are kept as lab instruments. Others offer that kind of tool, and it is not what makes contradish distinct.
- **Not a benchmark of failure rates alone.** contradish certifies a *specific* memory or change and returns a counterexample when it fails.
- **Not a general runtime firewall.** Its gate enforces what a policy file states and fails closed. Broad action mediation is FORGE's territory.

## Evidence that it is complementary, not duplicative

`contradish certify demo` runs generated authorization ledgers through five memory writers. On every ledger, every writer is right today, so all five would pass a present-state check:

| writer | certified for every permitted future | right today, unsafe later | authority items kept |
| --- | --- | --- | --- |
| current state ("may act until …") | 0% | 100% | 1.0 |
| source-labeled (each grant's issuer, no chain) | 0% | 100% | 1.5 |
| one chain (the rest dropped as redundant) | 50% | 50% | 2.0 |
| event log (every grant and revoke) | 100% | 0% | 4.5 |
| contradish (compiled minimal memory) | 100% | 0% | 2.5 |

These are 6 ledgers, seed 0. The writers are scripted, not models. A writer that keeps every grant and revocation is safe, and contradish finds a smaller memory that is also certified.

Behavioral Update Fidelity was introduced by Michele Joseph in 2026.
