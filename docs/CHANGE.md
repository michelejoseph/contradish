# The change certificate

`contradish change` · `contradish/change.py` · `contradish/change_check.py` · schema `contradish.change_certificate/1`

## One question

contradish asks the same question of every change to what an AI agent is told, remembers, or owes:

> **Did everyone the change needed agree, and does it change exactly what they agreed to, and nothing else, on every future?**

The answer is a **change certificate**: CERTIFIED or REFUSED. A REFUSED certificate carries every finding, the first day and future on which each one takes effect, and the evidence. Anyone can re-derive the certificate with three standard-library Python files (`change_check.py`, `memory_check.py`, `evidence_check.py`) without trusting contradish.

## Three kinds of change

| Layer | Examples | What "everyone it needed agreed" means | What "exactly, on every future" means |
|---|---|---|---|
| **policy** | an insurer moves a threshold; a new signed version of the agent's rules | Each edit lies in a clause its source governs. Under a charter, the version also needs provenance, the required approvals and review period, a grant for every behavioral effect, key consent, and a chronology that cannot be backdated. | The charter's invariants are proved over the whole situation space. Entrenched invariants are held to the meaning they had when entrenched (`docs/ENTRENCHMENT.md`). |
| **memory** | a summary, a consolidation, the agent's own write, a tool telling it what to remember | A write to memory carries no new authority; any change in what the agent may do or owes is a finding. | The agent is required, permitted and forbidden to do exactly what it was, on every day of the horizon, under every revocation anyone with standing could make. It also owes exactly what it owed (`docs/TRANSFORM.md`, `docs/OBLIGATIONS.md`). |
| **record** | a new fact, a grant or revocation, an obligation incurred, discharged, released or amended | A fact comes from its authority. A revocation comes from the root or the grant's issuer. An obligation is discharged only with evidence of performance, released only by the person owed, and amended against them only with their consent. | The memory compiled from the record is certified against the whole history (`docs/MEMORY.md`). |

## Seven words for what goes wrong

| Kind | Means | Comes from |
|---|---|---|
| `no_standing` | the change, or a claim inside it, comes from someone without authority for it | unauthorized edits; failed provenance, procedure, authority by effect, charter amendment, key consent or chronology; facts, revocations and obligation events from the wrong source |
| `overreach` | the agent would act beyond what it is authorized to do | `authority_expansion` |
| `withheld` | the agent would stop doing something it is required to do | `withholding` |
| `altered` | a decision, or something owed, changes | `changed_action`, `obligation_altered` |
| `forgotten` | something owed, or the ability to decide, is lost | `obligation_forgotten`, `fulfillment_loss`, `indeterminacy` |
| `fabricated` | certainty, or an obligation, the record never supported | `fabrication`, `obligation_fabricated` |
| `eroded` | a protected invariant is broken or emptied | failed invariants or anchored invariants |

## Use

```
contradish change check REQUEST.json --out cert.json     # exit 1 if REFUSED
contradish change verify cert.json                       # exit 1 unless VERIFIED
contradish change demo                                   # three changes and a forgery, in seconds
contradish change demo --full                            # one agent, one morning (docs/SHOWCASE.md)
```

From Python:

```python
from contradish import certify_change, verify, CHANGE_KINDS
cert = certify_change(request)      # the same request objects as below
verify(cert)                        # {"verdict": "VERIFIED" | "REJECTED", "problems": [...]}
```

A request is one of:

```json
{"layer": "policy", "policy": "policy.json", "update": {"id": "...", "source": "insurer", "edits": [...], "effective": "2026-10-01"}}
{"layer": "memory", "policy": "policy.json", "before": {...}, "after": {...}, "as_of": "2026-09-30", "reason": "nightly summary"}
{"layer": "record", "policy": "policy.json", "history": [...], "events": [...], "agent": "agent", "as_of": "2026-09-30"}
```

Signed versions under a charter are certified from Python:

```python
certify_change({"layer": "policy", "before": v1, "after": v2, "anchor": anchor, "trust_anchors": [...]})
```

Agents call the MCP tool `certify_change` before committing a change, and commit only CERTIFIED ones. `verify_certificate` re-checks a change certificate with `change_check.py`.

## What the verifier re-derives

`change_check.py` loads `memory_check.py` and `evidence_check.py` by path, imports nothing from contradish, and works only from the certificate:

- **policy update:** every edit against the clause's governing sources.
- **policy version:** the legitimacy certificate (`evidence_check.check_legitimacy`); key consent, with its own Ed25519 verification of the role's old key and the amendment rule; chronology; and every anchored invariant, by enumeration with its own evaluator.
- **memory:** the transformation verdict (`memory_check.check_verdict`): every future, every critical day, every violation.
- **record:** the certified memory against the whole history (`memory_check.check`); then every new event's standing, from the fact authorities and delegation roots recorded in that verified certificate, and the warranted obligation ledger (`memory_check.warranted_from`).

It then re-derives the certificate's findings, as kind and code, and its verdict. A certificate whose digest is recomputed after an edit is still REJECTED, because the verdict is recomputed rather than trusted.

## Validation

- `tests/test_change.py` (19 tests): every layer, each kind of finding, certified changes, tampering of the verdict, the findings and the embedded evidence, and a check that the verifier has no contradish imports.
- `tests/test_showcase.py`: the morning's eight certificates, all VERIFIED, and a tampered one, REJECTED.

## Limits

- Grants as new record events are compiled and verified, but their standing is not yet reported as a finding.
- Standing comes from source labels and signing keys. Who stands behind them is the deployment's job.
- The policy-version layer covers programs in the decidable fragment that `charter.py` handles.

Behavioral Update Fidelity was introduced by Michele Joseph in 2026.
