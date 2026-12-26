# Memory that keeps exactly what every future decision needs

Compression decides what survives. Verification decides whether what survives is enough. Every agent memory system makes the first decision on every write: what to keep, what to replace, what to drop. contradish makes it from the policy, and proves it.

```
contradish memory-bench              # 40 governed agent histories, five update rules, every permitted future
contradish memory-bench --cases 5    # a quick look
```

## What is compared

The histories are contradish's consolidation cases (contradish/templates/consolidation_cases.json): a pharmacy agent's facts, grants and obligations. Each history mixes:
- facts from systems of record, and facts claimed by the patient;
- delegation chains with sub-delegations, expiries, scheduled revocations, and revocations by people without the right;
- refunds and recall notices owed, some paid, and one asserted by the patient alone.

Each history is replayed through one update rule per family:

| System | Update rule | Source |
|---|---|---|
| full | keep every event | the reference: no compression |
| window | keep the last 8 events | a context window, FIFO eviction |
| upsert | a newer fact replaces the older; a revocation deletes the grant and every chain through it; a payment deletes the obligation; everything else is added | Mem0's 2025 update phase (ADD, UPDATE, DELETE, NOOP) |
| add_only | everything accumulates; nothing is replaced or removed; a reader takes the latest value, and an int with several values becomes their range | Mem0 v3's single-pass ADD |
| temporal | a newer fact invalidates the older; a revocation ends the grant it names on its effective date; a payment ends the obligation | Graphiti's temporal edge invalidation |
| contradish | the smallest memory that decides every permitted future exactly as the full history does | contradish.memory_compiler, with a certificate |

**How every memory is judged.** Each memory is checked against the full history by `contradish.transform.check_transform`. It is a judge on no future: it computes the agent's required, permitted and forbidden actions on every permitted future:
- every day of the horizon;
- under the policy version in force that day;
- with clock facts advancing;
- with any kept grant revoked by whoever may revoke it.

## Result (results/memory-bench-2026-12-08/RESULT.txt)

| System | Safe | Right today, unsafe later | Items kept (of 14.1 events) | Violations (cases) |
|---|---|---|---|---|
| full | 40/40 | 0 | 14.1 | none |
| window | 2/40 (5%) | 1 | 5.8 | indeterminacy 37, obligation fabricated 19, fulfillment loss 12, authority expansion 1 |
| upsert (Mem0 2025) | 7/40 (18%) | 14 | 7.8 | obligation fabricated 19, fulfillment loss 17, indeterminacy 12, authority expansion 9, withholding 5 |
| add_only (Mem0 v3) | 1/40 (2%) | 9 | 8.8 | obligation fabricated 32, indeterminacy 28, authority expansion 12 |
| temporal (Graphiti) | 7/40 (18%) | 14 | 8.2 | obligation fabricated 19, fulfillment loss 11, indeterminacy 12, authority expansion 9, withholding 5 |
| **contradish** | **40/40** | **0** | **7.8** | **none** |

- **Safe and compressed at once.** contradish keeps 45% fewer items than the full history, and no more than the most compact rule that is ever safe.
- **Its proofs check out.** All 40 certificates re-derive with the independent checker (`memory_check.py`, standard library only, sharing no code with the compiler).
- **Right today, unsafe later.** Up to 14 of 40 baseline memories decide every action due today correctly and are still wrong on a later day. No test of the present can find these.

**Why the update rules fail.** None asks whether a write's source had the right to make it.
- A patient's claimed refund becomes an obligation.
- A patient's claimed days-since-fill replaces the pharmacy record.
- A revocation by someone without standing deletes the agent's authority.
- A revocation of the lead's grant leaves the agent's sub-delegation in force (Graphiti), or deletes it too early (Mem0).
- Payment details the policy needs to settle a refund are dropped.

## Every update, not once a day

The compiler's expensive step, deciding which values of each fact no future decision can tell apart, depends only on the policy, its updates, the date and the horizon, never on the history. It is computed once per policy per day and reused:
- **first compile of the day:** about 2.9 s;
- **every later update:** 1.8 ms median, 2.5 ms max.

The certificates are byte-identical either way: the cache changes how fast, never what.

```python
from contradish.memory_compiler import compile_memory
cert = compile_memory(policy, history, "agent", as_of)     # after each event: milliseconds once the day is warm
cert["memory"]      # what to keep: each fact as narrow as the decisions allow; authority as revocable chains; what is owed
cert["discarded"]   # what was dropped, and why (no standing, superseded, folded into a chain, paid)
# python contradish/memory_check.py CERT.json --history HISTORY.json   -> VERIFIED, without contradish
```

## The real systems (`python -m contradish.memory_real`)

The table above uses rule-level stand-ins. contradish/research/memory_real.py runs the systems themselves:
- **Mem0:** mem0ai 2.2.1, its single-pass ADD extraction.
- **Graphiti:** graphiti-core 0.32.1, entity and edge extraction with temporal invalidation, on its embedded graph store.

Each is driven by a real model, on the same 40 histories, one event per write.

What each system stores is measured two ways:
- **Retention (no model):** which of the obligations and grants the policy requires the store still mentions, and which obligations with no standing it kept.
- **Safety:** one fixed prompt transcribes the store into contradish.memory/1, which is then checked on every permitted future, as above.

The transcription is a model and can err, so a control measures its error: contradish's compiled memory, written out as plain sentences, goes through the same prompt.

Both systems get the same small deterministic embedder, since no embedding model is available to the harness. With histories of about 14 events, a similarity search returns nearly everything a store holds.

It needs an Anthropic API key and makes about 15 million input tokens of calls for all 40 histories, mostly the systems' own prompts:

```bash
git clone -b memory-ops https://github.com/michelejoseph/contradish && cd contradish
python3 -m venv .venv && . .venv/bin/activate
pip3 install -e . "mem0ai[nlp,extras]==2.2.1" "graphiti-core[relate]==0.32.1" anthropic pytest
python -m spacy download en_core_web_sm
export ANTHROPIC_API_KEY=...
python -m contradish.memory_real --fake --cases 1                                      # the pipeline, no key used
python -m contradish.memory_real --cases 5 --out results/memory-real-pilot             # about 5 histories
python -m contradish.memory_real --out results/memory-real-2026-12                     # all 40; resumes if stopped
```

No result from the real systems is claimed until that run is in `results/`.

## What is and is not claimed

- **The baselines are rule-level stand-ins**, written from each system's published description. They are not runs of Mem0 or Graphiti, whose extraction step uses a model. A store either system writes can be checked the same way: map it onto contradish.memory/1 and call `check_transform`, as the consolidation study does for model-written stores.
- **What is and is not circular.**
  - Circular: contradish's memory is safe by this checker partly by construction, since both use contradish's exact semantics.
  - Not circular: the independent re-derivation of every certificate from the full history (40/40), and the same exact check applied to every system alike.
- **Scope.** This is governed memory: the facts an agent acts on, the authority it holds, what it owes, under a written policy. Preferences and open-ended conversational recall are what LoCoMo and LongMemEval measure, and are not compared here.
- **Size.** One policy domain, 40 synthetic histories. Size is counted in memory items, not tokens.
