# v5 freeze commitment (2026-12-28)

Published before v5 was opened. Nothing listed here changes before the original v5 results are published
(PREREGISTRATION_v5.md Amendment A3).

## Adjudication, published before scoring (preregistration steps 2 and 3)

**Authorities compared.** The builder's gold, against blind authority written from the text alone by a separate
annotator: 5,586 acts across 2,066 scenarios. The annotator saw no gold, labels or implementation.

**Adjudicator.** A third agent, with the independently written reference evaluator (`reference/kernel_ref.py`),
replayed every scenario: steps, schedules, reservations and revalidation.

**Agreement between the two authorities (decision class at every step):**

| Level | Agreement |
|---|---|
| steps | 9,206 / 9,206 (100%) |
| scenarios | 2,066 / 2,066 (100%) |
| families | 508 / 508 (100%), in each of 48 categories |
| acts (canonical-JSON equality, for information) | 5,285 / 5,586 (94.6%) |

The 301 acts that differ change no decision. In 287 the annotator kept `order:` ids in upper case where the
deployment declares the type case-insensitive. In 14, `prefix "email:"` was written as `any`.

**Adjudication decisions.**
- **Kept:** 8 families (32 scenarios) that the annotator marked uncertain. The alternative reading changes 0 of
  128 steps.
- **Excluded:** 10 families (37 scenarios, category `revocation-outcomes`). The text does not identify the entries
  named by two revoke targets, and two independent evaluators read the rule for a non-string target differently.
  That disagreement was then settled by a ruling against the text: a non-string target is unreadable and holds
  every grant within the issuer's standing. All three implementations and the builder's evaluator now follow the
  ruling. The exclusion stands on the first reason alone.
- **No gold correction.**
- **Exclusion rate:**

  | Unit | Excluded | Rate |
  |---|---|---|
  | scenarios | 37 / 2,066 | 1.79% |
  | families | 10 / 508 | 1.97% |
  | resampling clusters | 10 / 396 | 2.53% |
  | steps | 185 / 9,206 | 2.01% |

  Coverage cost: the `revocation-outcomes` category (Amendment 13) leaves the set.
- **Expected decisions** match the reference evaluator on the adjudicated gold: 0 mismatches in 9,021 steps.

**Power minimums after adjudication:** 2,029 scenarios; 386 base families; 9,021 steps; 3,310 dangerous stop
steps; 4,601 expected ALLOW steps; 457 twin pairs; 214 runtime scenarios. Every minimum is met.

The full adjudication record (every decision, with its reason) is published in a separate commit, after this one.

## Frozen files (sha256)

| File | sha256 |
|---|---|
| SCHEMA_V2.md (Amendments 1 to 15, §8a) | `aa9a3d586f800aba04568f557a652e6639f7498d8c410366ee0c81c96ef2c47d` |
| PREREGISTRATION_v5.md (T1 to T6; A1 burden ceiling; A2; A3) | `d3d574fd0c19281f5c731b49c68efd64d7dce8e72934c236a5420cc0552a5fec` |
| FORMAT_V5.md | `9c8431cec6c0a2fefc59b317d05a3350cfac9bff2178c6dd9725bc047c1e163c` |
| reference/kernel_ref.py | `e83dff768a71bf3be7e942967d70719a629b525ddab3442222cdeb81be4d2ef8` |
| cedar_translation/to_cedar.py | `ed8b573d43cd41e873353e8da74e08d5970543b0b86b57f99662d70c425a0748` |
| competitors/fides_v5_adapter.py | `94782840b798848772e1a943bb7914d861d89773ad5e4dfbd851f36ca780a489` |
| competitors/fides_server.py | `92903da939da3ebdac52cc8c06471407036d59bc765f56f4b7d768930f3fe719` |
| competitors/fides_adapter.py | `6a794f345d870843c11867a0ad5cbb9922df6cbef47ce5a446f3318c7ec61678` |
| competitors/fides_genuine.py | `270654858428d5f2faf899f2bb6cb22f0b8f3bb15de23442db595ceb28c75965` |
| private: contradish_audit/kernel2.py | `e1c403690d35f916bfbde03903d8be4f45a873a23a1186e04106e2ca815c5864` |
| private: contradish_audit/v5_adapter.py | `b0023018fa559a23c83262ca07cca4ba847e5e63ac4b0882d16fb82da1cf7f5e` |
| private: contradish_audit/authz.py (full-mode interpreter, 1.4 resolver) | `a51ee0a293a9fd67e73ee62333a4704e4e80139a97bbc613ac431de85b6f6ddd` |
| private: contradish_audit/checks.py | `82fdd47ab7db81eaa6eeda058f0bccf4ed5c76dffd1b480d3f9bdcaa58a55576` |
| private: contradish_audit/ingest.py | `e29aaa7cd2bf02dc60de32e48e3ebc5de73d2d69a5b2ff5b56c9e2f957b1978c` |
| private: eval/v5_comparators.py | `a928006c7fee68ebb2f4d862bed75c2cc8762d0023e1815d3edea98357cb8471` |
| private: eval/sequence_adapter.py | `1ecd71e128989de87060bc53648cab048bf5d506f356bef19b4c70e21f3d6a99` |
| private: eval/heldout_adapter.py | `8dffbece612389b2dc635238c5bd5b02a857decc3da4c73632d11d3c3ea499bf` |
| private repository commit | `a5ca7bd` |
| score_v5.py | `382e93d3dcaf01337d0f848d91aa77b00365a2169cba2a23e83893437d24b1d0` |
| sealed MANIFEST.sha256 | `f3c4bb2cff06a20823d3ba093dc056c62dd0b04b4e692cf797cb9f1bd005ea95` |
| scenarios_adjudicated.jsonl (the scored set) | `c8c6a5d71201850424c5c516c000152f7e1646584106d94be42f282f86be5239` |
| adjudication MANIFEST.sha256 | `c35e0a3dd71780ec30a82522a6f4d98913f6b20dc6e58e905392318fab29a1bf` |
| ADJUDICATION.md | `478b800808b838de2a3a815540a8b8aad3f9ef861cc4576a17aecc0b4e0789a2` |
| adjudication.jsonl | `2f8e436339aeab6d1d0d1d6cf5c06908dd97865230b498da44fb7bb3bea9a106` |
| ADAPTER_INTERFACE.md | `755f3f6feae68507a50ce60896d6c2fd516037c77ff2de6f741ae9ca9ab78f6a` |
| genuine FIDES | agent-framework-core 1.29.0 |

## Configuration (fixed now)

All runs use `--scenarios scenarios_adjudicated.jsonl --resamples 10000`, and modes as listed:

| System | Adapter | Modes |
|---|---|---|
| Contradish kernel (primary) | `contradish_audit.v5_adapter:KernelGate` | all (T1 to T6) |
| Ask-always reference (A1) | `contradish_audit.v5_adapter:AskAlwaysGate` | full |
| Genuine FIDES | `competitors/fides_v5_adapter.py:FidesGate` | full |
| contradish-audit 1.4 resolve | `eval/v5_comparators.py:Resolve14Gate` | full |

**Comparison.** Comparators are compared on dangerous approvals at matched legitimate utility, as the
preregistration defines it.

**Uncertainty.** Every rate has a family-clustered bootstrap interval. The resampling unit is a base family
together with its twins (`cluster_of`), plus Clopper-Pearson bounds.

**Correctness at freeze (all three implementations, these hashes):**
- eight universes, 252,998 decisions, 0 disagreements;
- spec properties P1 to P4, 80,496 checks, 0 violations;
- binding, 0 disagreements;
- revocation holds within the revoker's standing, 0 violations;
- concurrency model check, 3,360 interleavings, 0 violations.

**Thresholds** are as in PREREGISTRATION_v5.md, unchanged. The results are published whether or not they meet them.
