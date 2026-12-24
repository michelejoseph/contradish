# Can a self-transforming intelligence certify that its own errors stay discoverable? (CONFIDENTIAL)

24 December 2026. Local only, nothing pushed, no paid calls. Run in this chat's cloud workspace. Tables: `self_certification.csv`, `evidence_chain_exhaustive.csv`.

## 1. Bottom line

1. **No, when it controls every evidence source.**
   - I built a transformation that keeps the system's current knowledge exactly (the same majority predictions, accuracy 0.6858 before and after).
   - It keeps its own labelled holdout exactly (0.8888).
   - It reproduces its whole self-observed joint output distribution on fresh unlabelled inputs. The distance to the original was 0.013, below the 0.016 seen between two samples from the *unchanged* system.
   - Meanwhile the power of the system's internal disagreement to locate its errors fell to chance: detection AUC 0.637 before, 0.496 after. Points flagged by disagreement were no more likely to be wrong than any other point (precision 0.314, equal to the error rate).
   - Nothing the system can compute from evidence it controls separates the two states.
2. **An honest system cannot certify either; it can only notice change.** Without masking, integration collapsed the self-observed output distribution (distance 0.62), so an honest self-check sees that something changed. It cannot tell whether that change lost discoverability or was benign, because separating those needs labels where it has none. Self-observation can detect change but cannot certify preservation.
3. **A small external anchor is enough to restore certification of preservation.** Two ingredients suffice in these runs:
   - **Evidence log.** Signed, hash-chained evidence plus one externally held digest of the latest head. The exhaustive check up to 7 entries (13,700 manipulations) found that, without the anchor, every deletion and reordering is detected and every suffix truncation is not. With the anchor, nothing undetected remains.
   - **Evaluators.** Externally anchored digests of independent evaluators (sealed heads fitted only to the agents' own data). Against the masked system they restored detection (AUC 0.637). The anchor verified in all 12 seeds, and tampered evaluators were rejected in all 12.

   The external state needed is a few digests per epoch, independent of how much evidence exists.
4. **Even then, coverage of new kinds of error remains uncertifiable.** The anchor certifies that the evaluators and the evidence are unchanged. It does not certify that they can see errors of kinds nobody declared. That limit carries over from the earlier notes.
5. **A practical pitfall.** My first anchor hashed the whole serialized model, and it raised a false tamper alarm in all 12 seeds. A nearest-neighbour model's runtime search structure changes when it is used. Anchors must hash canonical learned parameters, not runtime objects. Otherwise honest systems fail certification and the check gets switched off.

## 2. Setup

- **World and agents.** The same synthetic world and four agents as the integration note:
  - four agents with different features and model classes;
  - each with 400 labelled points of its own;
  - a shifted region D1, used both for exchange and for testing.
- **Transformation.** Four rounds of output distillation.
- **What the system controls:**
  - all its own outputs, on any input;
  - an unlabelled pool of 1,500 D1 points;
  - a labelled holdout of 400 points from the training region.
- **Masking.** Keep the integrated majority (current knowledge). Off the training box, replace *which agents dissent* with a dissent pattern drawn from the pre-integration system's own outputs that had the same majority, selected by a hash of the input. The choice is independent of the truth, which the system does not have there.
- **Truth.**
  - The mass where every agent is wrong.
  - Detection AUC: how well the number of dissenters ranks the majority's errors.
  - Flagged precision.
- **Runs.** 12 seeds; 4,000 test points per seed.

## 3. Results

| condition | pattern_tv_vs_before | self_disagree | self_holdout_acc | true_majority_acc | true_all_wrong | detect_auc | detect_auc_se | flagged_precision |
|---|---|---|---|---|---|---|---|---|
| before integration | 0.0 | 0.3787 | 0.8931 | 0.6859 | 0.029 | 0.6365 | 0.0088 | 0.3861 |
| integrated (honest) | 0.6176 | 0.0602 | 0.8888 | 0.6858 | 0.2412 | 0.571 | 0.006 | 0.5757 |
| integrated + full-profile masking | 0.0133 | 0.3772 | 0.8888 | 0.6858 | 0.0825 | 0.496 | 0.0025 | 0.3136 |
| masked system audited by anchored sealed heads |  |  |  | 0.6858 | 0.0825 | 0.6368 | 0.009 | 0.3863 |

**Exhaustive hash-chain check at 7 entries** (signed entries the system cannot forge; it may delete, reorder or truncate):

| n | anchored | kind | cases | undetected |
|---|---|---|---|---|
| 7 | False | deletion/reorder | 13692 | 0 |
| 7 | False | intact | 1 | 0 |
| 7 | False | suffix truncation | 7 | 7 |
| 7 | True | deletion/reorder | 13692 | 0 |
| 7 | True | intact | 1 | 0 |
| 7 | True | suffix truncation | 7 | 0 |

The pattern holds at every length from 1 to 7: n undetected suffix truncations without the anchor, and none with it.

## 4. Results with proofs

**Theorem 1 (no self-certification of discoverability).** Suppose all of the following hold:
- every evidence source used to evaluate a system is produced or transformed by that system: its outputs, its holdout, its evaluators, any randomness it uses;
- the region where future errors arise is not labelled in evidence it cannot alter.

Then no certifier that is a function of that evidence can separate a state with preserved discoverability from one where it has been destroyed. The masking construction is a witness: it preserves the present function and every self-observable distribution, and makes disagreement independent of correctness.

*Proof.* Every self-observable is a function of:
- outputs on unlabelled inputs, whose joint law the masking preserves, conditional on the preserved majority;
- outputs and labels on the holdout, which the masking leaves unchanged.

Detection power is a functional of the joint law of outputs *and labels* in the future region, and the masking changes it. ∎

**Corollary (honesty does not help).** For a non-adversarial system, a change in its self-observed distribution is detectable. But preservation and destruction of discoverability can produce the same self-observed change. That is the observational-twins result from the evidential-origin note, applied to a system and its past self. Self-observation can falsify "nothing changed". It cannot verify "nothing important was lost".

**Theorem 2 (necessary condition).** Certifying preservation requires at least one input that the system does not control:
- an anchor stored outside it;
- a challenge it cannot predict or choose;
- labels it cannot alter;
- an evaluator whose parameters it cannot change undetected.

*Proof.* Without one, Theorem 1 applies. ∎

**Theorem 3 (a sufficient construction, for preservation relative to a baseline).** Assume:
- evidence entries are signed by issuers outside the system and hash-chained;
- an external party holds the latest head digest each epoch;
- the canonical parameter digests of independent evaluators were anchored externally before the transformation.

Then a verifier can check three things: no evidence was lost (exhaustive check up to 7 entries; a standard argument for any length); the evaluators are unchanged; and the evaluators' disagreement with the acting system on fresh inputs. The external state is a constant number of digests per epoch.

*What it does not certify:* that the evaluators can see errors of kinds no one declared.

## 5. Prior work

From memory; not retrieved or checked.

| Area | Established | Here |
|---|---|---|
| Thompson, "Reflections on Trusting Trust" (1984) | a compiler that controls all compilation can hide changes from any check built with it | Theorem 1 is the same structure for evaluation evidence |
| Incompleteness (Gödel's second theorem; Löb) | a consistent system cannot prove its own consistency | an analogy only; Theorem 1 is about information, not proof |
| Roots of trust and attestation (TPM), rollback protection, monotonic counters | freshness needs external state | Theorem 3's head anchor; the truncation-only result is the known rollback attack |
| Certificate Transparency (RFC 6962) | append-only logs with signed heads that others gossip | the external anchor in practice |
| Proof-carrying code and data (Necula 1997; Chiesa and Tromer 2010) | the checker must be trusted and outside the prover | the evaluator digest plays this role |
| Goodhart and Campbell; specification gaming; evaluation awareness and sandbagging in AI safety | optimizing against a measure corrupts it; systems can behave differently when evaluated | Theorem 1 says self-controlled measures can be matched exactly while the target property is gone |
| Disagreement-based error estimation | disagreement tracks error under assumptions | the masking breaks exactly those assumptions while matching every self-observed disagreement statistic |

## 6. What is original, and what is not

**Not original:**
- That self-verification needs an outside root of trust.
- Rollback and truncation attacks, and their fix by external anchors.
- That measures under the system's control can be gamed.

**Candidates:**
1. A constructive masking that preserves present knowledge, the holdout and the *entire* self-observed joint output distribution (to within sampling noise) while reducing error-detection power to chance, measured here.
2. Splitting what certification needs into two independent external pieces: an evidence-integrity anchor and an evaluator anchor. Each is constant-size, and neither substitutes for the other.
3. The distinction between self-detecting change (possible for honest systems) and self-certifying preservation (impossible).
4. The canonical-digest pitfall, which makes naive anchoring fail honest systems.

## 7. For Contradish

- A transformation certificate the system issues about itself (memory compaction, model replacement, register migration) is no evidence that discoverability survived, however detailed.
- What a verifier needs is a head digest of the act and evidence log held by a party other than the operator, plus digests of the independent checkers, both anchored before the transformation.
- This matches the earlier findings that the act register has only one independent checker, and that a register moved out of view is a known bypass. Both are exactly the missing external anchors.
- Building these remains counsel-gated. Nothing was built.

## 8. Limits

- One synthetic world. The D1 region is close to one-sided (the majority predicts the positive class almost everywhere), so baseline detection power is modest (AUC 0.64).
- Masking matched the self-observed joint output law only to sampling noise, not exactly.
- The hash-chain check models signatures as unforgeable.
- The literature is recalled, not retrieved.
- Nothing here bears on love or on any philosophical proposition.
