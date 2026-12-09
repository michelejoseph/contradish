# Execution receipts

Most of contradish checks what an agent proposes and what it chooses to show. Nothing an agent proposes takes effect until a **system of record** acts on it: a payments API, a pharmacy's dispensing system, an access broker, a ticketing system. Execution receipts put the check there, where no agent can route around it.

```
contradish execute demo                                   # offline: every outcome, the agent's report checked, a bypass found,
                                                          # and every way to rewrite the record, each caught
contradish execute check BUNDLE.json --key KEY --witness W
python contradish/execution_check.py BUNDLE.json          # three standard-library files, no contradish code
```

## Why here

Three questions cannot be settled by asking the agent, however capable or honest it seems:

| Question | Without receipts | With receipts |
|---|---|---|
| Was this action authorized? | the agent says so, or shows a certificate it chose to request | the system that acted saw signed authority, and its verdict is re-derived from the statements alone |
| Did the agent do what it says? | its own report | a claim counts only if an executed receipt matches it (`check_claims`) |
| Did anything bypass the check? | unknown | every effect in the system's own ledger needs an executed receipt (`reconcile`) |

Authority (docs/AUTHORITY.md) says whether an act is authorized. An executor makes sure no act takes effect unless it is, and leaves a record that the executor itself cannot quietly change.

## The flow

1. **The agent signs a request** (`contradish.execution_request/1`): the executor it is for, an operation and its arguments, a request id, and the authority statements it relies on (contradish.authority/1 roots, grants and directives). The request names the agent's public key and is signed by it.
2. **The executor derives the typed act itself**, from its own published **profile** (`contradish.executor/1`, signed by the executor's key). The profile maps each operation to a scope, the argument that is the amount, the currency, and, for a decision, which argument is the choice. The time is the executor's own clock. Whatever the agent says the act is, is never read.
3. **It evaluates authority** with the anchors it trusts, listed in its profile:
   - **AUTHORIZED:** it runs the operation;
   - **NOT_AUTHORIZED:** refused, nothing runs;
   - **CONFLICT:** escalated to the owners named, nothing runs;
   - **rejected:** a request that is unsigned, for another executor, for an unknown operation, missing an argument the profile needs, or a replay of an id already executed.
4. **It signs a receipt for every request** (`contradish.execution_receipt/1`), run or not: the request as received, the act, the authority verdict and its reasons or chain, the outcome (`executed`, `failed`, `refused`, `escalated`, `rejected`), the effect's result and its digest, the time, a sequence number, and the digest of the previous receipt. The receipts are one hash chain: the complete, ordered record of what this system was asked and what it did.
5. **Witnesses cosign the head** (`contradish.execution_head/1`): the executor's key, how many receipts, and the digest of the last. Optionally, each receipt is also sealed in a witnessed seal (docs/SEAL.md).

```python
from contradish import execution as E

ex = E.Executor.create("acme-payments", executor_seed, anchors=[acme_root_key], operations={
    "refund": {"scope": "refund", "amount": "amount", "currency": "USD"},
    "set_price": {"scope": "pricing", "currency": "USD", "decision": "q1-price", "choice": "price"}})

# the agent
req = E.sign_request(agent_seed, "acme-payments", "refund", {"order": "A-1043", "amount": 40}, statements, "r-1")

# the system of record
receipt = ex.execute(req, perform=lambda op, args: payments.refund(**args))   # runs only if AUTHORIZED

E.check_claims([{"operation": "refund", "args": {"order": "A-1043", "amount": 40}}], ex.receipts)
E.reconcile(payments_ledger, ex.receipts)          # effects with no receipt went around the executor
```

## What the checker re-derives

`contradish/execution_check.py` imports nothing from contradish. It loads `authority_check.py` (the independent implementation of authority/1) and `ed25519.py` from beside it, and checks:

- **profile:** signed by the key it names, and that key is the expected one (`--key`);
- **signatures:** every receipt by the executor; every request by the agent it names;
- **chain:** numbered 0, 1, 2 ... with no gap, each naming the digest of the one before;
- **act:** re-derived from the operation, its arguments and the receipt's time, by the profile;
- **authority:** re-derived from the request's statements and the profile's anchors;
- **outcome:**
  - executed or failed only if AUTHORIZED;
  - escalated only if CONFLICT;
  - refused only if NOT_AUTHORIZED;
  - rejected only for an invalid request or a replay;
  - no request id executed twice;
- **effect:** the result digest matches the result;
- **witnessed:** every cosignature is valid and matches this history; with `--witness`, one from each key given.

## Who can do what, and what catches it

| Someone tries to | Caught by |
|---|---|
| act beyond a grant, with a forged grant, or with a grant it signed itself | the executor's authority check; the receipt records the refusal |
| describe the act as smaller than the operation is | the act is derived from the operation, never read from the request |
| act on one of two owners' conflicting choices | CONFLICT: escalated, nothing runs |
| replay an executed request, or sign as another agent | rejected |
| report an action that was refused, or never requested | `check_claims`: NOT_DONE or NO_RECORD |
| act around the executor (a script with direct access) | `reconcile` against the system's own ledger: the effect has no receipt |
| edit a receipt (a refusal into an execution) | the executor's signature |
| delete or reorder receipts | the sequence and the hash chain |
| be the executor and claim authority it did not see, re-signing everything | the checker re-derives authority from the statements: the outcome contradicts the verdict |
| be the executor and re-sign a shorter or different history | a witness's cosignature of the earlier head |
| substitute a different executor | the pinned executor key (`--key`) |

## Limits

- **Typed acts only.** As with authority objects, an operation must map to a scope, an amount, a currency and optionally a decision. Whether a free-text request falls in a scope is interpretation, to escalate rather than judge.
- **The executor's clock and ledger are its own word.**
  - Expiry is judged at the executor's time.
  - `reconcile` is only as complete as the ledger it is given.
  - Witnesses and a seal make the history impossible to rewrite. They cannot make the executor report honestly what it never logged.
- **Coverage is per system.** An effect at a system with no executor in front of it has no receipt anywhere. The guarantee holds for systems that refuse unreceipted requests: put the executor in the system's own request path, not beside it.
- **Consent behind a signature.** A receipt proves the key holder signed. It does not prove that the person understood, or was not coerced.
- **Witnesses must be independent.** A witness controlled by the executor's operator adds nothing.
- **One request at a time.** An executor handles one request at a time, its act included. Receipts are numbered and chained in the order requests were decided, and a replay that arrives while the original runs is refused after it, never before. To act in parallel, run several executors, each with its own chain; a budget shared between them is accounted for by one conservator (docs/CONSERVATION.md).

## Relation to the rest

- `authority.py` decides whether an act is authorized. An executor enforces that decision where actions happen.
- `org_check.py` verifies one organization's commitment to another. An executor's receipts are the other organization's record of what it then did about it.
- The guard (docs/INTEGRATE.md) checks an agent's proposed tool calls against a policy. An executor is the same idea moved to the receiving side, so that it holds even when the agent skips the guard.
