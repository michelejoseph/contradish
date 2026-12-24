# Fixes to the deficiencies found in the equivalence analysis

Confidential. Local branch `equivalence-fixes` (worktree `study/fx`, from 80e1486). Not pushed; not for release before counsel's review. 23 December 2026 (local time).

The equivalence note (`confidential/stx/EQUIVALENCE CONFIDENTIAL.md`) is unchanged. Its result stands: the conventional composition (event store, signed provenance, transparency-log witness, TUF-style governance, bitemporal interpretation, OPA reference monitor, refinement check, pinned verifier) provides every guarantee in the finite model. These fixes remove defects; they do not make Contradish differ from that composition. They close part of the gap to it.

## What was fixed

**1. Memory-only revalidation dropped a fresh authoritative record (B1).**
The kept class was turned back into a synthetic record on the same day as the fresh one. The two tied, and the fact came out unsettled while the result said "valid". Now:
- A fresh record from a source with authority supersedes the kept class.
- A kept fact that comes out unknown without being refreshed raises an issue.

**2. Authority is judged on the day of the act** (`authority_changes` in the policy):
- Standing granted later does not turn earlier claims into facts.
- With the full history, compile applies this.
- From memory alone, revalidation refuses whenever who may establish a fact, or the root of a delegation, has changed ("supply the history").

**3. Ratification** (`{kind: ratify, fact, source, at, by, on}`):
- A source with authority over the fact, on `on`, makes the named claim count as of its own date.
- A ratifier without that authority changes nothing.
- From memory alone this works only if the memory kept its claims (`memory.quarantine_claims`, opt-in). Without them, revalidation refuses.
- The independent checker re-derives the quarantine and rejects a tampered one.

**4. Succession of a delegation's root.**
- After the effective date, the successor's grants and revocations carry the root's standing, and the predecessor's later acts do not.
- Acts are judged by their issuance date.
- A record with no issuance date is judged on its effective date. In the template, that is R2. A test pins down this behaviour.

**5. The register's constitution can be amended by its own procedure.**
- The constitution may declare `amendment: {by, threshold}`.
- An amendment may change only:
  - keys (rotation, or revocation with `null`);
  - a rule's owners or procedure (never an entrenched rule's);
  - the procedure itself.
- It needs approvals from a threshold of the named owners' keys, over a body bound to the register's first entry and its current head.
- A change to the procedure or the keys must also meet the new procedure under the new keys, as TUF requires of a new root.
- The operator alone still cannot amend. A constitution without an amendment rule cannot be amended at all, as before.
- Each utterance is read under the version in force when it was recorded.
- `act.govern`, the independent `act_check.rederive` and `act_register_check.py` all take the versions. The checker re-implements amendment validation with the standard library.
- A forged or replayed amendment entry governs nothing, and both verifiers report it.
- One limitation is recorded in the code: an amendment that changes a joint rule's owners closes the changes they left pending.

## Tests (all local)

- `tests/test_memory_authority_time.py` (7): the B1 case, refusal on an authority change, prospective standing, ratification with and without quarantine, a tampered quarantine rejected, succession. Each memory is also checked by `memory_check`.
- `tests/test_act_register_amend.py` (7): owner key rotation after loss, one stolen key, root rotation needing the old and new thresholds, change of owner and revocation, non-amendable fields, no amendment rule, forged and replayed amendment entries. Each is also checked by the independent checker.
- Memory suites: 119 passed. Act, register and integrity suites: 113 passed, 4 strict xfails kept.
- Full suite: 4,340 passed, 43 skipped, 11 xfailed (55 min). Committed locally as 2b65d71 on `equivalence-fixes`; not pushed. The docs are not yet updated.

## Comparisons

**B1 differential suite, 14 cases** (`fixes/b1_rerun.py`), copied verbatim from the original harness and run on the fixed code:

| Case class | Before the fixes | After the fixes |
|---|---|---|
| In model (11) | 9 correct, 2 detected, 0 silent | 9 correct, 2 detected, 0 silent |
| Revisions (3) | 1 correct, **2 silent** | 3 detected (refused from memory alone) |
| B1 bug case | silent | correct |

The same revisions, expressed in the new vocabulary:

| Revision | Result |
|---|---|
| Ratification with quarantine | correct |
| Ratification without quarantine | detected |
| Prospective standing | detected |
| Succession | detected |

Silent errors went from 3 to 0 across all 18 cases. Refusal is conservative: the prospective-standing case would have been correct, but it is refused.

**Governance against python-tuf** (`fixes/b2_rerun.py`). The six scenarios of 24 December agree with python-tuf's results in every case:
- the owner's act counts and the impersonator's does not;
- one stolen key cannot change the procedure;
- the root keys rotate under both the old and new thresholds;
- the owner's key rotates (the new key counts, the old does not);
- after the owner's key is revoked, the owner's acts no longer count.

The register's checker verifies the result. Contradish now matches TUF here. It does not exceed it.

**Finite model re-scored** (`fixes/model_rescore.py`, model.py unchanged, 402,233 sequences). Violations by property:

| Vector | P1 | P2 | P3 | P4 | P5 |
|---|---|---|---|---|---|
| Before the fixes | 92,560 | 81,057 | 58,128 | 108,160 | 299,821 |
| After (rotation, amendment) | 92,560 | 81,057 | 19,732 | 108,160 | 146,163 |
| After, crediting ratification | 92,560 | 81,057 | 1,432 | 108,160 | 132,038 |
| Plus vocabulary mapping and replication (not built) | 0 | 0 | 0 | 0 | 0 |
| Conventional composition | 0 | 0 | 0 | 0 | 0 |

The conventional composition still dominates. The remaining gap is vocabulary mapping and replication of the record, both standard mechanisms.

## What these fixes are, in established terms

| Fix | Established equivalent |
|---|---|
| Authority judged at the act's date | bitemporal validity |
| Ratification | agency law's ratification (Restatement (Third) of Agency §4) |
| Succession | transfer of a root of trust |
| Amendment with old and new thresholds | TUF's root rotation |
| Refusal from memory alone | the data-processing limit already stated in the equivalence note |

None is new.
