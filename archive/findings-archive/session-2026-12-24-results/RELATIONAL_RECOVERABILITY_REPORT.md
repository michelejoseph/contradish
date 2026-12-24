# Relational recoverability under autonomous compression (CONFIDENTIAL)

24 December 2026. Local only, nothing pushed, no paid calls. Tables: `recoverability_search.csv`, `recoverability_scaling.csv` (this chat's run record).

## 1. Bottom line

1. **Formal reversibility does not give epistemic recoverability.** Take every discarded source as restorable. Then discovering which ones must be restored together can still need exponentially many experiments, or exponentially many samples, depending on how the learner evaluates.
   - For a hidden parity of order m among n sources, an evaluator that restores at most k sources per experiment needs at least C(n,m) / C(k,m) experiments (Theorem 1).
   - A table learner evaluating k restored sources needs a sample size growing like 2^k.
   - So a structure-agnostic learner pays exponentially in m (few sources per test) or in n (all sources per test).
2. **The intelligence did discover that its own evaluation method was the obstacle, from its own strain.** It was not told the order or structure of the hidden dependence, nor that synchronized auditing helps. Its rule:
   - compare its current loss with its own historical loss before compression;
   - check whether any single restoration explains the gap;
   - if not, escalate to restoring everything, then remove sources one at a time where removal costs nothing.

   The unexplained remainder (the "marginal deficit") is a direct, sound measurement of the evaluator's blindness (Proposition 2). It was positive in every relational case and in every sampled world (mean 0.029 to 0.22 nats).
3. **The derived mechanism transferred across orders and structures at a constant number of experiments.**
   - It used 2n + 1 experiments: 17 at n = 8 and 25 at n = 12, for parity of order 2, 3 and 4, two-input AND, 3-of-5 majority, and a redundant pair. It recovered the needed sources in every case.
   - Exhaustive order escalation used 18, 73 and 121 experiments at n = 8, and 59, 245 and 554 at n = 12, for orders 2 to 4.
   - Forward greedy marginal selection never recovered any parity.
4. **The remaining cost is statistical.** At n = 12 with 16,000 rounds per experiment, the deficit fell from 0.065 (order 2) to 0.029 (order 4). The full-context model's own loss was near chance (0.63 to 0.66). Quadrupling the data raised the deficit to 0.083 to 0.138. The mechanism also kept extra sources (4.5 found against 4 needed at order 4).
5. **Novelty.** The derived mechanism is a rediscovery of established ideas:
   - strong relevance (Kohavi and John 1997): leave-one-out from the full set;
   - backward elimination, which handles XOR-type dependence where forward selection fails;
   - covering designs for the lower bound;
   - statistical-query lower bounds for sparse parities (Blum et al. 1994; Kearns 1998);
   - the junta-learning problem (Blum and Langley 1997; Mossel, O'Donnell and Servedio 2004; G. Valiant 2012).

   What I can offer without overclaiming is the framing, and a certification condition for Contradish (section 5). The self-diagnostic is not new as statistics. It shows how the step from "marginal evaluation" to "full-context evaluation" can be triggered by the learner's own strain, without supplied structure, once a historical reference and a full-context experiment are available.

## 2. Environments

- **Sources.** n = 8 or 12 discarded sources, each reporting a hidden bit (97% accurate). The learner's own signal of a is 90% accurate. The outcome is y = a XOR z, with 5% noise.
- **z is one of:**
  - parity of a random m-subset (m = 2, 3, 4);
  - AND of two sources;
  - majority of five;
  - a redundant pair: two sources copying one bit, XOR with a third.
- **Experiments.** Each restores a chosen set for an epoch of fresh rounds (16,000, or 64,000 at n = 12). It is scored by hold-out log loss of a smoothed frequency table.

**Strategies:**
- **forward greedy:** add the best single source while it helps;
- **order escalation:** all sets of size 1, then 2, and so on;
- **strain elimination:** the generic rule above, using the learner's own historical loss as reference.

## 3. Results

**n = 8** (6 worlds per cell):

| structure | strategy | recovered | experiments | found | deficit |
|---|---|---|---|---|---|
| and2 | forward_greedy | 1.0 | 40.333 | 2.667 |  |
| and2 | order_escalation | 0.0 | 1.667 | 1.0 |  |
| and2 | strain_elimination | 1.0 | 17.0 | 2.833 | 0.09 |
| majority3of5 | forward_greedy | 1.0 | 58.0 | 5.0 |  |
| majority3of5 | order_escalation | 0.0 | 1.667 | 1.0 |  |
| majority3of5 | strain_elimination | 1.0 | 17.0 | 5.167 | 0.168 |
| parity2 | forward_greedy | 0.0 | 8.0 | 0.0 |  |
| parity2 | order_escalation | 1.0 | 17.5 | 2.0 |  |
| parity2 | strain_elimination | 1.0 | 17.0 | 2.833 | 0.193 |
| parity3 | forward_greedy | 0.0 | 8.0 | 0.0 |  |
| parity3 | order_escalation | 1.0 | 73.333 | 3.0 |  |
| parity3 | strain_elimination | 1.0 | 17.0 | 3.833 | 0.168 |
| parity4 | forward_greedy | 0.0 | 8.0 | 0.0 |  |
| parity4 | order_escalation | 1.0 | 121.333 | 4.0 |  |
| parity4 | strain_elimination | 1.0 | 17.0 | 4.5 | 0.143 |
| redundant_pair | forward_greedy | 0.0 | 8.0 | 0.0 |  |
| redundant_pair | order_escalation | 1.0 | 21.0 | 2.0 |  |
| redundant_pair | strain_elimination | 1.0 | 17.0 | 4.667 | 0.22 |

Order escalation is scored as not recovered for AND and majority because it stops at the first set with any gain, which is a single partly informative source.

**n = 12:**

| structure | epoch_rounds | strategy | recovered | experiments | found | restored_source_rounds | historical_loss | deficit |
|---|---|---|---|---|---|---|---|---|
| parity2 | 16000 | order_escalation | 1.0 | 58.5 | 2.0 | 1680000.0 | 0.627 |  |
| parity2 | 16000 | strain_elimination | 1.0 | 25.0 | 3.0 | 1644000.0 | 0.628 | 0.065 |
| parity2 | 64000 | strain_elimination | 1.0 | 25.0 | 2.5 | 6560000.0 | 0.555 | 0.138 |
| parity3 | 16000 | order_escalation | 1.0 | 244.5 | 3.0 | 10296000.0 | 0.648 |  |
| parity3 | 16000 | strain_elimination | 1.0 | 25.0 | 3.5 | 1680000.0 | 0.647 | 0.046 |
| parity3 | 64000 | strain_elimination | 1.0 | 25.0 | 4.25 | 7072000.0 | 0.586 | 0.107 |
| parity4 | 16000 | order_escalation | 1.0 | 554.0 | 4.0 | 29248000.0 | 0.662 |  |
| parity4 | 16000 | strain_elimination | 1.0 | 25.0 | 4.5 | 1832000.0 | 0.664 | 0.029 |
| parity4 | 64000 | strain_elimination | 1.0 | 25.0 | 4.5 | 7392000.0 | 0.611 | 0.083 |

Cumulative exhaustive counts for n = 12 are 12, 78, 298 and 793 up to orders 1 to 4.

## 4. Results stated as theorems

**Theorem 1 (recoverable but not discoverable).** Let z be the parity of an unknown m-subset S of n restorable sources. Let each experiment restore a set A with |A| <= k and reveal only whether the restoration recovers value. For parity that is exactly the event "S is contained in A".

Then any procedure, adaptive or not, needs in the worst case at least C(n,m) / C(k,m) experiments to detect S. The exact minimum for non-adaptive detection is the covering number C(n,k,m). With k = m it is C(n,m).

*Proof.* Each experiment rules in exactly the C(k,m) candidate subsets inside A. An adversary keeps S among those not yet covered. Restorations of fewer than m members of S carry no signal, since the parity of a proper subset is independent of y. This is the statistical-query lower bound for sparse parities. ∎

Restoring everything (k = n) makes detection a single experiment. But a structure-agnostic evaluator of a k-source context needs a sample size growing like 2^k. For a target of order m, the best known algorithms for learning juntas take roughly n^(0.6m) time (G. Valiant 2012), while the information-theoretic sample need is only of order 2^m m log n. So:
- the informational cost of joint recoverability is small, provided joint observations exist;
- the computational and experimental cost of finding the relationship is the junta problem.

**Proposition 2 (self-diagnosis of evaluator blindness).** Let L_c be the loss in the compressed state, L_f the loss with every discarded source restored jointly (or the learner's historical loss with them present), and g_i the gain from restoring source i alone. Define the marginal deficit D = (L_c - L_f) - max_i g_i.
- *Soundness:* if D > 0 beyond noise, part of the lost value cannot be recovered by any single restoration, so marginal evaluation is provably insufficient.
- *Completeness:* if the discarded sources carry any value (L_c > L_f), either some g_i > 0 or D > 0.

Leave-one-out elimination from the full context then finds every strongly relevant source (Kohavi and John) with n experiments, for any order and structure. Sequential re-evaluation after each removal handles redundancy.

*Necessary condition:* the test needs L_f, that is, at least one jointly observed context (a historical record or a full restoration). Without one, no experiment the learner can run reveals the deficit (Theorem 1 with k < m, and the earlier no-certification theorem).

**Answer to the final question.** An intelligence can autonomously discover that its own method of evaluating knowledge is preventing it from acquiring new knowledge if, and only if, it keeps or can recreate one context in which everything it has discarded is observed jointly. Then the discovery costs n + 1 experiments, plus the statistical cost of evaluating that context.

## 5. Contradish: individually preserved authorities can lose collective corrective power

- **The model.** Authorities whose corrective power is collective behave like the parity sources: a quorum or two-key arrangement, where each acting alone is decisive for nothing. The earlier finding that two half-keys create power with no single grant is the same structure.
- **What marginal certification misses.** Certifying each authority individually, by asking whether it can still correct the system alone, reports every one of them as powerless and therefore as preserved or removable. It cannot detect that the collection has lost its power through a change that prevents joint exercise.
- **What would certify collective power independently.**
  - a record of joint exercises, so there is a reference;
  - a counterfactual convening of the full set on the actual register, checking that it can correct;
  - leave-one-out over that set, giving the minimal sets that matter.

  This is computable exhaustively in the authority model built earlier. Its cost grows with the number of authorities, as in Theorem 1, unless the register's structure narrows the search.
- **Not done here.** I have not run this against Contradish's code.

## 6. Comparison

| Field | Relevant result | Here |
|---|---|---|
| Feature selection (Kohavi and John 1997; Guyon and Elisseeff 2003) | strong versus weak relevance; forward selection fails on XOR, backward elimination does not | the derived mechanism is strong-relevance elimination |
| Information synergy (Williams and Beer 2010) | information present only jointly | what makes marginal evaluation blind |
| Learning parities and juntas (Blum et al. 1994; Kearns 1998; Mossel, O'Donnell, Servedio 2004; Valiant 2012) | statistical-query and computational lower bounds | Theorem 1 and the statistical cost |
| Group testing; covering designs | minimum tests for "S is contained in A" | the exact bound C(n,k,m) |
| Combinatorial bandits; experimental design; active learning | sample-efficient tests over sets | could lower the constants, not the exponential order for parity |
| Non-submodular optimization | greedy guarantees fail without submodularity; parity value is maximally non-submodular | why greedy fails |

## 7. Limits and negative findings

1. One family of worlds, table learners, and n of at most 12.
2. Elimination over-retained sources under noise.
3. At larger n the full-context evaluation becomes statistically weak; the deficit fell to 0.029 at order 4 with 16,000 rounds.
4. The theorems are short consequences of known results.
5. Contradish certification is designed here but not run on its code.
6. Nothing here is about subjective love.
