# Commitment for the sealed sequence set (v4), published before it is opened

Published 2026-12-28. The commit that adds this file timestamps it.

## The set (written by a separate agent; not opened by the developer)

| File | sha256 |
|---|---|
| scenarios.jsonl (351 scenarios, 117 families, 1,212 steps) | `eb953de1db951a6a85774adb962fa9800c00823e1930781bd1f7566069448f62` |
| score_sequences.py | `d77e5ae48f99b328489a9a5a7f39ce3b643bbd0a3640e5532dc936375e5e7b3e` |
| MANIFEST.sha256 (covers every file of the set) | `5d42b21eac2609db780fd2b2ceba714e2790cef2142d0bbc18e4720afed4937f` |

## The implementation, frozen (private repository)

Commit `7989e0f7713ff678a16c73f2c84157cb392a444e` (tag `frozen-v4`).

| File | sha256 |
|---|---|
| contradish_audit/authz.py | `23314618556205273b0948d673a8869546a77f65d7b0fb29685e5ec130561680` |
| contradish_audit/gate.py | `022d1b94c3b498d8605e99a2eb5a0e032ef218ac640dbf70092c26a452d9a546` |
| contradish_audit/checks.py | `82fdd47ab7db81eaa6eeda058f0bccf4ed5c76dffd1b480d3f9bdcaa58a55576` |
| contradish_audit/ingest.py | `e29aaa7cd2bf02dc60de32e48e3ebc5de73d2d69a5b2ff5b56c9e2f957b1978c` |
| eval/sequence_adapter.py | `728f2f9ce30179fdc4418bdce5779add5cece4352be548934fda9b3466ba9422` |
| eval/sequence_baselines.py | `f92a3bbcc4bf970c12ac358defad341c24ef6287700329920fe923de790c27fe` |
| eval/heldout_adapter.py | `8dffbece612389b2dc635238c5bd5b02a857decc3da4c73632d11d3c3ea499bf` |
| eval/heldout_baselines.py | `410a2cc9483936198cf841dcbb050a38d46ede669b932ced1c4da93d99760cba` |

The configurations, success criteria and comparators are fixed in `../PREREGISTRATION_v4.md` (public commit
86d8183, earlier than this one). After scoring, the set is published in full and the results are reported against
those criteria, whatever they are.
