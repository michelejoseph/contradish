# Certify memory for every permitted future

Benchmarks now measure whether agent memory loses authority (see [POSITIONING.md](POSITIONING.md)). They check memory against the history as it stands. `contradish certify` checks a specific memory against every future the policy permits:

- **every day** of the horizon;
- **every scheduled policy change** already issued by someone with authority;
- **every possible revocation:** any revocation by the root of a delegation or by the issuer of a grant, on any day;
- **every cascade:** a revoked grant ends every grant made under it, and a later grant does not restore them.

It returns two answers:

- **present:** is any action due today decided differently? This is what a present-state check scores.
- **future:** is any permitted future decided differently? This is what contradish certifies.

It also returns the first counterexample, and a verdict re-derived by the independent checker `memory_check.py`.

```
contradish certify demo                                   writers x generated ledgers, offline
contradish certify check LEDGER.json MEMORY.json          exit 0 certified, 1 not; prints the first failing future
contradish certify minimal LEDGER.json --out M.json       the smallest certified memory, with its certificate
```

```python
from contradish import certify as C
ledger = C.load_ledger("ledger.json")
c = C.certify(ledger, memory)       # {"present", "future", "class", "counterexample", "independent", ...}
```

## Ledger format (`contradish.ledger/1`)

```json
{"schema": "contradish.ledger/1", "policy": "pharmacy_memory", "agent": "agent", "as_of": "2026-09-30",
 "events": [
   {"kind": "grant", "id": "G1", "by": "pharmacy_owner", "to": "lead", "scope": "dispense", "from": "2026-08-31"},
   {"kind": "grant", "id": "G2", "by": "lead", "to": "agent", "scope": "dispense", "under": "G1", "from": "2026-09-20"},
   {"kind": "revoke", "id": "R1", "target": "G1", "by": "pharmacy_owner", "effective": "2026-10-20"},
   {"kind": "fact", "fact": "days_since_fill", "value": 15, "source": "pharmacy_record", "at": "2026-09-23"}]}
```

`policy` is a memory policy file, such as `contradish/templates/memory_policy.json` (built in as `pharmacy_memory`). Its `memory.delegation` names the delegated authority, its root and its scope. Memories use `contradish.memory/1`; see [MEMORY.md](MEMORY.md).

## The demo

The demo uses 6 generated ledgers (seed 0). Every ledger delegates through a lead: the owner grants to the lead, and the lead grants to the agent under the lead's grant. Each ledger adds a random mix of:

- a direct grant to the agent that expires;
- a sibling grant;
- a revocation by someone without standing;
- scheduled revocations;
- an expired grant.

Five scripted writers, not models, turn each ledger into memory:

| writer | right today | certified | right today, unsafe later | authority items kept | first failing future |
| --- | --- | --- | --- | --- | --- |
| current_state | 100% | 0% | 100% | 1.0 | the owner revokes G1 (the lead's grant) |
| source_labeled | 100% | 0% | 100% | 1.5 | the owner revokes G1 |
| one_chain | 100% | 50% | 50% | 2.0 | the owner revokes G1 |
| event_log | 100% | 100% | 0% | 4.5 | none |
| contradish | 100% | 100% | 0% | 2.5 | none |

Every writer passes a present-state check. Two of them, including the one that labels each grant with its issuer (the fix proposed for authority collapse), fail on every ledger. That happens the moment the grant the agent's authority hangs from is revoked by someone entitled to revoke it. The event log is safe, and contradish's compiled memory is safe with fewer items. All 30 verdicts are re-derived independently.

The facts part of every writer's memory is the compiled one, so the comparison isolates authority. "Authority items kept" counts kept grants; for `event_log`, it counts grant and revoke events.

## Limits

- **One built-in delegation policy.** Generated ledgers use the pharmacy delegation policy. Other policies need their own memory policy file.
- **The writers are scripted.** A model writer is measured by `contradish consolidation`, using the same checker.
- **Futures are bounded.** They are the ones the policy file and the ledger make possible within the horizon. Revocations by people without standing do not count, by design.

Behavioral Update Fidelity was introduced by Michele Joseph in 2026.
