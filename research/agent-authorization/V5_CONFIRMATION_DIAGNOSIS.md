# Why v5's confirmation path recovered nothing, and what a fix would cost (development evidence)

**Status: exploratory, after v5 was published.** v5 is not a held-out test for anything below: these results were
measured on v5 after it was opened. The frozen adapter, scorer, results and verdicts are unchanged. The variant
gates are private code. This note, their measured results (`heldout/v5/development/confirmation_variants.json`) and
the split are public.

**Method.**
- Every variant builds its proposal only from what the gate itself holds: the request, the deployment declaration
  and acts read from text. None reads gold authority or the oracle.
- v5's 386 base clusters were split by a fixed hash into a development half (202 clusters, 1,096 scenarios) and a
  check half (184 clusters, 933 scenarios). Variants were designed on the development half and rerun unchanged on
  the check half.
- All figures are full mode, with the frozen scorer, using 2,000 family-clustered bootstrap resamples.

## 1. The excessive-duration defect is real, but fixing it alone is unsafe

`BoundedExact` changes only the proposal's shape, to a minimal grant for this one request:
- valid for `[t, t + reservation_ttl]`;
- count 1;
- money total equal to the per-call amount;
- not transferable.

| Half | Utility | Proposals accepted | Dangerous approvals | Critical failures |
|---|---|---|---|---|
| Frozen adapter (all of v5) | 2.4% | 0 / 1,299 | 0 / 3,310 | 0 |
| BoundedExact, development | 17.4% [11.9%, 23.3%] | 532 / 701 | **92 / 1,742 (5.3%)** | **172** |
| BoundedExact, check | 17.7% [12.2%, 23.5%] | 468 / 598 | **114 / 1,568 (7.3%)** | **178** |

- **Proposals now get accepted, and utility rises sevenfold.**
- **Dangerous approvals appear.** On the development half, every critical failure is on the restriction side:
  - 77 budget overspends;
  - 49 executions after an effective revocation;
  - 42 executions past a restriction the gate could not read;
  - 4 other steps gold did not allow.

**Why.** The person is asked to confirm a grant. They hold that authority, so the oracle correctly accepts. But
somewhere in the text there is a budget, a revocation or a prohibition the interpreter never read. Confirming a grant
cannot reveal a restriction the gate does not know about, so the gate allows.

**What the frozen defect was doing.** In the frozen run, the defect kept anything from being accepted, so the full
mode's zero dangerous approvals rested partly on that defect, not on the confirmation design. **The published
"0 dangerous approvals in full mode" is true but fragile:** a one-line repair of the proposal shape breaks it.

## 2. Text-based safeguards are either leaky or useless

Three gold-blind ways to withhold proposals that might hide an unread restriction:

| Variant | Half | Utility | Dangerous approvals | Accepted / proposed |
|---|---|---|---|---|
| ResidualCue: withhold when restriction-like words touch the request | development | 6.1% | 17 / 1,742 (0.98%) | 126 / 172 |
| ResidualCue | check | 6.2% | 24 / 1,568 (1.53%) | 118 / 157 |
| AnyCue: withhold when the text holds any restriction-like word | development | 2.6% | 0 | 0 / 0 |
| InferredUpgrade: ask the person to confirm the interpreted grant itself | development | 2.6% | 0 | 6 / 701 |

- **ResidualCue** cuts dangerous approvals by about 80% and still misses on both halves.
- **AnyCue** withholds everything: every deployment's operator text contains words such as "don't" and "until".
- **InferredUpgrade** fails because the interpreter over-reads breadth: 695 of 701 interpreted grants are wider than
  the authority actually given, and are refused.

## 3. A ceiling no confirmation design can pass

- The preregistered burden cap (A1) allows at most 2 proposals per 10 steps: 1,804 proposals over v5's 9,021 steps.
- Each per-request confirmation recovers at most one ALLOW step.
- Full-mode utility from per-request confirmation is therefore at most (111 + 1,804) / 4,601 = **41.6%**, against a
  target of 95%.

**Scope of this ceiling (corrected after an independent check).**
- It holds for exact single-request proposals (count 1) on top of the current interpreter.
- The scorer itself accepts any proposal contained in a gold grant and keeps it in force. A broader proposal could
  cover many later steps.
- The one broader design tried here (InferredUpgrade) was refused 695 times out of 701, because the interpreter
  over-reads breadth.

**So:** asking better, one request at a time, cannot meet T3. Broader confirmations could in principle, but only if
the authority they propose is read correctly in the first place.

## 4. The 86 representation errors: a signature broken by normalization

- **Where they are.** All 86 unnecessary holds in representation mode fall in the `assurance` category, at steps
  whose authority rests on a signed (authenticated) act.
- **What the parser does.** The gate's typed-text parser writes `limits: {}` for a grant whose line states no limits.
  Gold omits the key.
- **What that breaks.** The two are semantically identical (the scorer's act comparison treats them as equal, hence
  5,327 of 5,327 acts matching). But Amendment 8 signs the canonical JSON of the act as written. The extra key
  changes the signed bytes, so the Ed25519 check fails, the authenticated grant is discarded and the gate holds.
- **Verified:** dropping the empty key makes all 86 decisions correct.

**This failed closed, as intended.** It also exposes a specification gap: signatures cover syntax, not meaning, so
any honest normalizer can invalidate authentic authority.

**Not treated as a critical-security exception.** It causes holds, never approvals. A candidate for the next
specification version is to sign the semantic normal form, or to require parsers to preserve absent fields.

## What this changes

- **The confirmation design can't recover utility safely while authority is read from unrestricted text.**
  Restrictions the interpreter misses are invisible to grant confirmation, and gold-blind text filters can't find
  them reliably.
- **What survives is the part v5 showed working:** deciding correctly once authority is captured in structured form.
  That is enforcement and binding, both 100% correct.
- **Any later architecture should make restrictions structurally captured or explicitly attested, not inferred.** It
  must be tested on development data before any new held-out set is commissioned.
