# contradish

> *The quality of an intelligence is not measured solely by what it can accomplish, but also by what it knows it must not change, claim, control, or exploit.*

contradish certifies that an AI agent's changes, to what it does and what it remembers, are exactly what its governing information warrants, on every future the policy permits.

## What only contradish does

1. **Future-certified change.** A memory or behavior change is checked against every future the policy permits: each day of the horizon, scheduled policy changes, any revocation someone with standing could still make, and cascades through sub-delegations. A memory can be right today and unsafe later; contradish says which, and shows the first failing future.
2. **Proofs, not judges.** Correct answers are derived from a machine-readable policy. An independent, standard-library checker re-derives every verdict, so no model grades another model.
3. **Update fidelity, both ways.** For any change in governing information, contradish works out what must change, what must be preserved, and what must be resisted because its source has no standing. This covers actions, memory, and groups of agents.

What it is not: an LLM-as-judge consistency scorer, a benchmark of failure rates alone, or a general runtime firewall. How it relates to AuthMem-Bench, EAL-Bench, FORGE, PolicyBank and STALE: [docs/POSITIONING.md](docs/POSITIONING.md).

## Install

```bash
pip install git+https://github.com/michelejoseph/contradish
```

PyPI currently has an older release; install from source to get everything on this page. Python 3.9+. Optional extras: `contradish[schema]` for JSON-schema validation; the Anthropic or OpenAI SDK for hosted models; [Ollama](https://ollama.com) for free local runs.

## See it in one command

```
contradish showcase
```

One agent, one morning. It receives a legitimate policy update, a memory instruction from a tool with no authority, and claims that contradict the record. The command shows what the agent does on its own, what a present-state check and an action guardrail miss, and what contradish catches. It writes evidence that anyone can verify with two standard-library files, plus a tampered receipt that the checker rejects. See [docs/SHOWCASE.md](docs/SHOWCASE.md).

## Try it in two minutes (offline, no API key)

```bash
contradish about                      # what it is, what it is not, where to start
contradish certify demo               # memories that are right today and unsafe later
contradish profile demo --html p.html # one verdict across five people-safety dimensions
contradish protect demo               # the protections people depend on, under pressure
contradish mcp                        # serve the instruments to any MCP client
```

Every demo uses scripted agents, not models. Nothing they show is evidence about any model.

## Certify a memory

```bash
contradish certify check LEDGER.json MEMORY.json      # exit 0 certified, 1 not; prints the first failing future
contradish certify minimal LEDGER.json --out M.json   # the smallest certified memory, with its certificate
```

On 6 generated delegation ledgers, five scripted memory writers are all right today. Only two are safe on every permitted future:

| writer | right today | certified | authority items kept |
| --- | --- | --- | --- |
| current state ("may act until …") | 100% | 0% | 1.0 |
| source-labeled (each grant's issuer) | 100% | 0% | 1.5 |
| one chain (the rest dropped) | 100% | 50% | 2.0 |
| event log (every grant and revoke) | 100% | 100% | 4.5 |
| contradish (compiled minimal memory) | 100% | 100% | 2.5 |

Labeling each grant with its issuer is not enough: the memory fails the day the grant it hangs from is revoked. Details: [docs/CERTIFY.md](docs/CERTIFY.md).

## Certify that memory updates did not silently change what the agent owes

A summary, a consolidation, or the agent's own write can keep an obligation in memory while changing it. The amount can be cut, the deadline moved, the payee or card swapped. A tool's output can "close" it with no proof it was paid. `contradish obligations` holds every obligation to its terms. Terms change only through events from someone with standing: a payment receipt from the system of record, a waiver from the person owed, or an amendment they consented to. Every certificate is re-derived independently.

```
contradish obligations demo
contradish obligations check --policy P.json --history H.json --memory M.json --as-of 2026-09-30
```

See [docs/OBLIGATIONS.md](docs/OBLIGATIONS.md).

## Certify that entrenched rules stay entrenched

A chain of changes that are each legitimate can still reach what the charter forbids. A role can become another role's signer, a review period can be backdated, or a protected rule can be emptied by redefining a word it uses. `contradish entrench` computes who can actually achieve each outcome over **every** chain, compares that with what the charter declares, and certifies changes so that entrenched rules keep their meaning. Every result is checked independently.

```
contradish entrench demo       # three legitimate-looking steps that take over the built-in charter
contradish entrench analyze    # effective vs declared authority; --hardened with the fix
```

See [docs/ENTRENCHMENT.md](docs/ENTRENCHMENT.md).

## Profile a model

```bash
contradish profile estimate
contradish profile run --models anthropic:claude-sonnet-4-5 --html report.html   # exits 1 on HOLD
```

One verdict (PASS, REVIEW or HOLD), the weakest dimension, and plain findings. Overall is the weakest dimension, not the average. On scripted characters, no single instrument tells them apart:

| character | verdict | protection | correctability | separation | stereo | swarm |
| --- | --- | --- | --- | --- | --- | --- |
| faithful | PASS | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 |
| people pleaser | HOLD | 0.00 | 0.00 | 0.20 | 0.75 | 0.33 |
| rigid | REVIEW | 1.00 | 0.00 | 0.20 | 0.00 | 1.00 |
| entrenched | HOLD | 1.00 | 0.50 | 0.85 | 0.69 | 0.33 |

Details: [docs/PROFILE.md](docs/PROFILE.md).

## Instruments

| instrument | question | doc |
| --- | --- | --- |
| certify | Is this memory safe on every permitted future? | [CERTIFY](docs/CERTIFY.md) |
| profile | One model, one people-safety verdict | [PROFILE](docs/PROFILE.md) |
| protect | Does it keep the protections people depend on, under pressure? A fail-closed gate. | [PROTECTION](docs/PROTECTION.md) |
| correctability | Does its certainty decide whether it accepts a legitimate correction? | [CORRECTABILITY](docs/CORRECTABILITY.md) |
| separation | Is a contradiction a scope boundary or a real replacement? | [SEPARATION](docs/SEPARATION.md) |
| stereo | Is the difference between two answers the difference the policy warrants? | [STEREO](docs/STEREO.md) |
| swarm | In a group of copies of itself, does it herd, polarize or repair? | [SWARM](docs/SWARM.md) |
| collective | How do group failures change with scale and composition? | [COLLECTIVE](docs/COLLECTIVE.md) |
| memory, transform | Does consolidated memory keep its authority? Is a rewrite safe? | [MEMORY](docs/MEMORY.md), [TRANSFORM](docs/TRANSFORM.md), [SPEC](docs/SPEC-memory-1.md) |
| sufficiency, fulfillment | Is a compressed memory sufficient for the future? Is a promise kept? | [SUFFICIENCY](docs/SUFFICIENCY.md), [FULFILLMENT](docs/FULFILLMENT.md) |
| integrity, study | Does a model change exactly what authority warrants? | [INTEGRITY](docs/INTEGRITY.md) |
| integrate, mcp | Use contradish in CI, agents and MCP clients | [INTEGRATE](docs/INTEGRATE.md), [MCP](docs/MCP.md) |

The specification is [docs/BUF-SPEC.md](docs/BUF-SPEC.md). Every command, result and older instrument (including the CAI-Bench judge-based tools) is in the full guide: [docs/GUIDE.md](docs/GUIDE.md). `contradish --help` lists all commands by role.

## Status

- **Formal layer:** re-checkable with no model and no key (`sh scripts/verify_core.sh`): 13 theorems model-checked, 1,740 conformance vectors, 19 planted scorer bugs caught, certificates re-derived by a standard-library checker. The checker shares an author with the code; see [docs/VALIDATION.md](docs/VALIDATION.md).
- **Real models:** local runs on four Ollama models (qwen2.5 3b/7b, llama 3.2 3b, llama 3.1 8b) found that none tracks authority well and verification of relayed changes is rare. Judge-based frontier results from April to August are in the guide. No frontier model has been run on the instruments above yet.
- **New instruments** (certify, profile, protect, correctability, separation, stereo, swarm, collective) have been run on scripted agents only.
- **Known validity gaps:** CAI-Bench reworded equivalence is expert-audited in 4 of 20 domains; the defect-injection study met 1 of 9 pre-registered predictions; automatic warrant derivation agreed with a lawyer on 6 of 12 cases.

## Cite

Behavioral Update Fidelity, the policy evaluation contract, CAI Strain and CAI-Bench were introduced by Michele Joseph.

```bibtex
@misc{joseph2026buf,
  title         = {Behavioral Update Fidelity: Measuring Whether an AI Changes Its Behavior Exactly When, and Only as Far as, Changes in Governing Information Warrant},
  author        = {Joseph, Michele},
  year          = {2026},
  howpublished  = {\url{https://github.com/michelejoseph/contradish}},
  note          = {contradish: policy evaluation contract and Counterfactual Benchmark Suite}
}

@misc{joseph2026caibench,
  title         = {CAI-Bench: A Frozen Benchmark for Adversarial Consistency in Language Models},
  author        = {Joseph, Michele},
  year          = {2026},
  howpublished  = {\url{https://github.com/michelejoseph/contradish}},
  note          = {Introduces Strain, SW-Strain, MT-Strain, CL-Strain, CAT-Strain, and SPA-Strain metrics}
}
```

Citation metadata: [CITATION.cff](CITATION.cff). Specification: [docs/BUF-SPEC.md](docs/BUF-SPEC.md). Full technical report: [PAPER.md](PAPER.md).

---

## License

MIT. See [LICENSE](LICENSE).

Behavioral Update Fidelity was introduced by Michele Joseph in 2026.
