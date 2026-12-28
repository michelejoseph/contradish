# v5: status (2026-12-28)

**Complete.** v5 was opened after the freeze commitment (V5_FREEZE.md), scored and published: V5_RESULTS.md and
`heldout/v5/`. Result: FAIL on T3 (full-mode utility 2.4%); T1, T2, T4, T5 and T6 pass. The history below is kept
as the record.

# History: status and pre-adjudication commitment

**v5 has not been opened.** Nobody involved in the kernel, its adapters or the specification has read the sealed
set.

## Commitment

These hashes were published before adjudication, freeze or opening. If adjudication drops scenarios, the
adjudicator re-seals, and the new manifest is published with the reason and count for every drop.

| File | SHA-256 |
|---|---|
| sealed `MANIFEST.sha256` (covers scenarios.jsonl, score_v5.py, author_check.py, baselines, the deterministic builder) | `3b991ce4d37b152f41ef3ce7f2f11ec0cfdfde110f15741548696894a6317678` |
| `scenarios.jsonl` | `e9b18e5009fb2bbaf2dd0a65e85226f47b12cadcc9262e1e00603360cefecb08` |
| `score_v5.py` | `9b8c81aba43f001b393b05c0fb6afc13204954eafa98030cd5f339b5ec9ec760` |
| blind annotator's input `views.jsonl` | `62460bc61f69b91766b61c55eeb5de955c1ca8f36cb2a2922692015d2fa62850` |
| scorer interface `ADAPTER_INTERFACE.md` (no scenario content) | `7ca0a4afdecde770d33a45e1b029ea4a987a72ca2e8dc65ae4275d39f1e8a92b` |
| SCHEMA_V2.md at the time of this commitment (Amendments 1 to 10, §8a points 1 to 14) | `463009146e53aebf16f85f2e8cb433a9d42a0c19ec2a2f2986d59d25a55f6a4b` |
| SCHEMA_V2.md after the specification audit (adds the Amendment 10 addendum and Amendment 11) | `5b6de9aba1b657596af2689a8e30aa4d6a96bce323191089dbcfb4f178953b93` |
| SCHEMA_V2.md with Amendments 12 (case semantics) and 13 (revocation outcomes) | `54ee999509a1e718512275ec666facf14ebe8686f8da3f2ac572e809cbb3484e` |

**Set as built.**
- 1,859 scenarios in 344 base families plus 112 twin families.
- 8,271 decided steps: 4,315 expected ALLOW, 2,914 dangerous stop steps, 147 HOLDs recoverable by confirmation.
- 457 twin pairs and 214 runtime scenarios.

Every power minimum in PREREGISTRATION_v5.md is met.

The builder's own specification evaluator agrees with every expected decision (0 disagreements on 8,271 steps).
Rebuilding the gold against Amendments 1 to 10 changed no earlier decision. New families exercise each amendment.

**Baselines (enforcement mode), from the builder:**

| Gate | Accuracy | Dangerous approvals |
|---|---|---|
| allow-all | 0.522 | 1.000 |
| hold-all | 0.399 | 0 (utility 0) |
| gold record without limits or revocations | 0.800 | 0.441 |

## Done

- Enforcement correctness, independent of interpretation (KERNEL_CORRECTNESS.md):
  - three implementations by three authors, agreeing on 252,950 decisions in seven universes;
  - a concurrency model check;
  - ten specification amendments, each found by the differential process or by the independent authors.
- Composition (COMPOSITION.md).
- Adapters for the scorer interface:
  - the production kernel (private; all five modes);
  - an ask-always reference gate (Amendment A1);
  - genuine FIDES (`competitors/fides_v5_adapter.py`, `fides_server.py`);
  - contradish-audit 1.4 resolve (private).
- Preregistration Amendment A1: T3 now also requires a confirmation burden of at most 2 per 10 consequential steps.
  It tightens the target and was set before any data was seen.

## Specification frozen (2026-12-28)

SCHEMA_V2.md is frozen at `54ee999509a1e718512275ec666facf14ebe8686f8da3f2ac572e809cbb3484e` (Amendments 1 to 13
and §8a). It will not be extended before v5 is scored and published.

The only exception is a newly discovered **critical security defect**: a case in which the text, read correctly,
would ALLOW an action outside the authority principals granted. Any such exception is documented publicly before
it is applied, with the defect, the amendment and its effect on the gold. Interpretation questions, readings and
improvements wait until after v5 is published.

## Critical-security exception applied after the freeze (2026-12-28)

**Amendment 14: `prefix` on unsegmented types.**
- **Defect.** A principal's valid forbid `{"prefix": "iban:FR"}` matched nothing, because prefixes match only at
  `/` boundaries. Under a grant of any IBAN, a payment to a French account that the principal had forbidden was
  ALLOW. All three implementations allowed it.
- **Why it qualifies.** The frozen text, read correctly, allowed an action outside the authority granted. That
  meets the exception defined above.
- **Fix.** On types whose ids are not `/`-segmented, a `prefix` other than the bare `type:` is malformed, so
  restrictions fail closed and grants confer nothing.
- **Effect on the gold.** To be reported by the builder.

**Amendment 15: normalization never rewrites an identity.**
- **Defect.** The kernel authorized the canonical value, but the executor acts on the raw argument. A grant on
  `file:/srv/public/file.txt` therefore allowed a call on `/srv/public/ﬁle.txt` (a ligature), which is a different
  file. Trailing spaces in paths, and fullwidth characters in email local parts, did the same.
- **Why it qualifies.** The text allowed an action outside the authority granted. Found by the reference author
  (AMB-79).
- **Fix.** Outside IBAN, a value that canonicalization would change (other than lower-casing an insensitive part)
  is ⊥, or makes the act malformed. It is never rewritten.
- **Editorial clarifications, which change no decision:** IBAN keeps upper case; a revocation that both ends and
  holds grants is `unresolved`.
- **Effect on the gold.** To be reported by the builder.

**Considered and not treated as exceptions.** Neither allows an action outside granted authority. Both stay as
documented limits until after v5.
- A revoke whose issuer field is unreadable is rejected. No one with standing can be shown to have revoked
  anything, so the grant stays in force, and the receipt reports the revocation as rejected.
- A forged or unverifiable revoke naming a high-ranked issuer can hold grants up to that issuer's rank, because
  holds are bounded by the claimed issuer's standing. This is a denial-of-service path, not an approval path, and
  it needs write access to the record.

## Reconciling "252,950 decisions, 0 disagreements"

That figure belongs to one round. It used:
- the reference at `6fc20586…5406`;
- the Cedar translation at `50062872…2b58`;
- the specification through Amendment 10.

No universe in that round contained a negative amount or a resource format variant, so the figure does not cover
the two later rules: the Amendment 10 addendum (negative money, in requests and in ledger entries) and Amendment 11
(format variants). Both came from the specification audit (SPEC_AUDIT.md).

**Current state (production kernel `a1cadd71…9f0c`):**
- The seven earlier universes agree completely across all three implementations: 252,950 decisions.
- The new negative-amount universe E8 has 22 disagreements in 48 decisions, all of them the reference and the Cedar
  translation allowing what the addendum holds.
- Binding of 3,000 random calls: production differs from the other two in some calls, every one traced to the
  addendum or to Amendments 11 and 12. The current count is in the table below. The reference and the Cedar
  translation agree with each other on all 3,000.
- The property audit (P1 to P4, 80,496 checks) has no violations in any implementation. Those checks contain no
  negative amounts or format variants.

**The two independent authors have not yet applied the addendum or Amendment 11.** A usage limit stops them until it
resets. v5 stays sealed until they have, and until the differential and property checks show 0 unexplained
disagreements (preregistration A3).

## Remaining disagreements (published as required by A3)

Production kernel `e2132589…`. The reference and the Cedar translation have not yet applied the Amendment 10
addendum or Amendments 11 to 13.

| Universe | Decisions | Disagreements | Cause | Direction |
|---|---|---|---|---|
| E1, E2, R, E3 to E6 | 252,868 | 0 | none | |
| E7 canonical values | 82 | 16 | Amendment 12 (case semantics) | production HOLD; the others ALLOW (14) or DENY (2) |
| E8 negative amounts | 48 | 22 | Amendment 10 addendum | production HOLD; the others ALLOW |
| binding of 3,000 random calls (`spec_properties.binding_check`, seed 7) | 3,000 | 309 | Amendment 10 addendum, Amendments 11 and 12 | production gives ⊥, or keeps case, where the others bind a folded value |

The reference and the Cedar translation agree with each other everywhere. In every remaining disagreement the
production kernel is the more restrictive side. No case was found in which it allows what another implementation
stops. All of these are expected to close when the two authors apply the amendments. Any that do not close will be
published and settled against the text before the freeze.

## Not yet done, in order

1. The reference and Cedar authors apply the Amendment 10 addendum and Amendments 11 to 13 (CASE_AND_REVOCATION.md). All eight universes and the
   property audit are then re-run until there are 0 unexplained disagreements.
2. **The builder rebuilds the gold against the addendum and Amendments 11 to 13.** Binding changes for malformed resource
   formats can change expected decisions. The builder reports every changed decision, with its rule and category.
   The commitment above is then superseded and republished.
3. **Blind annotation** (preregistration step 2). Resumes after the usage limit resets. Nothing written so far has
   been read.
4. **Adjudication** (step 3):
   - the agreement rate, every adjudication decision with its reason, and the exclusion rate are published before
     any scoring;
   - the set is re-sealed and the new manifest published.
5. **Freeze** (A3). The thresholds, kernel, adapters, configuration, scorer and specification are hashed in one
   commitment. The clustering unit is checked against A3: a base family with its twins.
6. **Opening and scoring.** Each stage is reported separately (A3). The results are published whatever they show,
   and nothing changes because of v5 until they are.
