# Conceptual foreclosure and relational resources (working note, 2026-12-24; published openly 2026-12-26)

This investigation is offline and uses numpy only. It made no model calls and no paid calls.

- Formal statements and proofs: `PROOFS.md`.
- Code: `fo_law.py`, `fo_foreclosure.py`, `fo_relational.py`.
- Tables: `results/` (15 CSVs).

## Central question

Are there truths whose existence depends on a relationship continuing, rather than merely on information being retained?

**Yes, and the condition can be stated exactly (Theorem R).** A relationship is a necessary resource for a truth T if and only if T depends on a future output Z of another being that has positive conditional entropy given everything that could be transferred now. "Everything" includes that being's full present state, archive and generative program, plus every input the absorber could take over.

The theorem does not restrict the competing intelligence:

- **When the condition fails, absorption loses nothing.** If the future output is computable from transferable state together with inputs the absorber can reach, an unrestricted absorber weakly dominates keeping the relationship. In the simulation:
  - taking over a world-facing access gave post-change accuracy 1.0, the same as keeping the relationship;
  - absorbing knowledge, or a copy of a privately developing generator, gave 0.499 (R3).
- **When it holds, no computation or retained data recovers T.** This follows from Fano's inequality.
- **Interaction is a resource separate from bits and computation even when everything is transferable.** In k-step pointer chasing, with unbounded local computation, k rounds need O(k log n) bits. With k−1 rounds, deterministic protocols need Ω(n − k log n) bits ([Nisan and Wigderson 1993](https://doi.org/10.1137/0222016); state of the art: [Mao, Yang and Zhang 2024](https://arxiv.org/abs/2411.10996)). One-shot absorption of B's input costs n log n bits.

## Answers to the nine questions

**1. Can interaction between two incomplete representations generate concepts neither could generate alone?**
Yes. With z = u ⊕ v, where u is visible only to A and v only to B:
- the best possible accuracy from either side alone, with unlimited computation, was 0.52 and 0.527;
- jointly it was 1.0.

The concept is in neither vocabulary. This is classical synergy; I claim it as an illustration, not a discovery.

**2. Can absorbing everything another intelligence knows eliminate future joint discovery?**
Yes, if and only if Theorem R's condition holds. Absorbing knowledge gave 0.499 after the change; keeping the relationship gave 1.0.

**3. Two systems with identical knowledge, accuracy, compute and archive, but different relational histories?**
Yes, in both directions:
- **Foreclosure twins (F2):** identical posterior, accuracy, compute and policy at t0. Discovery was 20 of 20 against 0 of 20, depending only on whether raw logs had been kept.
- **Relational twins (R3):** 1.0 against 0.499, depending only on whether B continued as an independent process.

In both cases the difference lives in state that present-performance metrics do not read. Within the model, identical complete states would have identical futures. "Relational history" matters only through components outside A that A cannot copy.

**4. Is preserving raw evidence enough?**
No, wherever Theorem R's condition holds. In the temporal scenario of F3, all four independent layers started after the window gave discovery 0.0. Inside a 300-step window they reached at most 0.312. A record cannot contain an interaction that never occurred.

**5. Can opportunities for discovery be preserved without knowing which interactions will produce them?**
Partly. Content-blind interaction floors work:
- 2% random check-ins raised detection of another being's change from 0 to 1.0 when the asker's prior knowledge was n0 = 50 (R7);
- representation-blind observation at 25% raised discovery from 0.062 to 1.0 (F3).

The floor has to be set outside the model. A rate the model computes for itself is zero exactly where the model is blind.

**6. Can new dimensions of relevance be discovered without evaluating them only through existing ones?**
Not through existing ones. In the synergy case, the largest marginal relevance of any single feature was 0.0125, so every within-representation relevance screen assigns the true concept zero.

This matches the closest prior art I read: [Lakkaraju et al. 2017](https://arxiv.org/abs/1610.09064) assume that the available features can characterize unknown unknowns, and note that without them no algorithm beats blind search.

What works is evaluation by a second generative process, or acceptance through independent authority (F3, authority row: 0 without it, 1.0 with it).

**7. Can higher predictive accuracy reduce the production of new evidence?**
Yes. A learner that asks only when its own uncertainty exceeds the cost asked 924 questions with weak priors and none at all with strong priors (n0 = 50 or 200). It never detected the other being's change, and it made 599.5 wrong predictions afterwards (R7).

**8. Is preserving an independent generative process ever strictly more valuable than absorbing its knowledge at equal compute?**
Yes, in two cases:
- under Theorem R's condition, for any computation;
- whenever communication is costly, by the pointer-chasing round separation.

Negative result: with free communication and a transferable generator, absorption is no worse.

**9. Do universally protective actions exist?**
Only when claims are jointly feasible.
- With m claimants on one decision, each needing "act before" or "hold until" with random direction and independent deadlines, a universally protective action exists with probability exactly (m+1)/2^m (R9, matched by Monte Carlo).
- Protection before understanding needs standing, direction (1 bit) and deadline order, and it works exactly in the feasible case.
- Otherwise any rule chooses who loses. Content-blind rules allocate the loss; rules that weigh stakes require understanding.

## Foreclosure (the previous request)

**Theorem F.** If the rate r_t at which informative, retained and interpretable evidence about a concept arrives is summable, discovery after time t has probability at most Σ_{s>t} r_s → 0. Meanwhile, accuracy within the current representation keeps rising to its optimum.

Measured (F1):
- Entropy-based uncertainty sampling, trapped by an irreducible-noise cell, had a concept-region rate of 0.0 after step 100 and discovered in 1 of 16 seeds.
- Random sampling, BALD, count novelty, Thompson sampling and one-step knowledge gradient all discovered in 16 of 16.

**Negative result.** My hypothesis that decision-focused value of information would foreclose most strongly was wrong. One-step knowledge gradient is zero almost everywhere and degenerates into random tie-breaking.

**Layers (F3, by construction).** Observation, interpretation, initiation and authority are each necessary in some world: discovery was 0 without the binding layer and 0.875 to 1.0 with it. No layer recovers an opportunity once its window has closed.

**Compute (F4).** Computation substitutes for interpretation only when raw evidence was kept: discovery rose 0.125, 0.5, 0.875, 0.938 as the search budget rose from 5 to 696. It substitutes for nothing else: 0.0 for observation (projected logs), initiation, authority and the closed window.

## The inverse-population law, challenged

The general law is a curvature index: α = D'²/(D·D''). It equals 1 only for log-linear distortion curves, as with bits.

| Case | α |
|---|---|
| Codeword-limited vector quantization | 2/(d+2) predicted; Lloyd quantizers gave 0.72–0.81 (d = 1), 0.42–0.45 (d = 2), 0.35–0.37 (d = 4) |
| Power-law learning curves | q/(q+1) |
| Objective Σ w_g D_g^s | 1/s |
| Minimax objective | 0 |
| Super-exponential curves | above 1 (1.79 at R = 20) |
| Shared representation at high rate | discontinuous: unchanged for any overlap angle above 0, and 0 at exact containment |

So the earlier claim of an invariant inverse-population law is withdrawn as a general claim. It is the bit-currency special case.

## Corrections to the previous investigation

- **One-bit formula.** 5n/8 + ½ holds for n ≡ 0 (mod 4). For n ≡ 2 (mod 4) the exact value is 5n/8 + ½ + 1/(2n). The finite-n proof, which rests on a linear-assignment structure, is in PROOFS.md Part IV. Consecutive median splits are optimal over all encodings for n ≤ 18 (exhaustive), but this is not proved beyond 18.
- **Protection versus proof.** The ledger is necessary for verifiable protection, not for protection.
- **The invariance guarantee's exact scope** is stated in PROOFS.md Part IV. Outside it the guarantee fails:
  - persuading claimants not to register;
  - Sybil flooding of reserved capacity;
  - accelerating deadlines;
  - capturing the independent structure.
- **Necessity is model-relative,** not universal.

## Failures kept

- Version 1 of the adoption rule used a relative threshold, which drowned rare but real evidence. I replaced it with an absolute rule confirmed on both halves of the data.
- Independent observation at 5% was too weak to produce discovery within 2000 steps. That run measured dose, not structure; the reruns at 25% are the ones reported.
- One-step knowledge gradient did not foreclose (F1).
- The temporal window of 300 steps allowed at most 0.312 discovery even with every layer.
- The vector-quantization exponents deviate from the high-resolution prediction by up to 0.14 at finite codebook sizes.

## Prior art

Read beyond the abstract this session:
- **Lakkaraju et al. 2017**, identifying unknown unknowns: the method assumes the available features can characterize them.
- **The pointer-chasing literature:** Nisan and Wigderson 1993 through Mao, Yang and Zhang 2024.
- **Gersho 1979** ([doi](https://doi.org/10.1109/tit.1979.1056067)): high-resolution point density proportional to p^(d/(d+2)).

The DOI of de Blanc 2011, ontological crises, was not checked; I saw only its abstract, which does not address discovery failure.

Not read in full:
- [Shamir 1992, IP = PSPACE](https://doi.org/10.1145/146585.146609)
- [Wegner 1997, interaction versus algorithms](https://doi.org/10.1145/253769.253801)
- [Hong and Page 2004, diversity of problem solvers](https://doi.org/10.1073/pnas.0403723101)
- [Blackwell 1953](https://doi.org/10.1214/aoms/1177729032)
- [Chaloner and Verdinelli 1995](https://doi.org/10.1214/ss/1177009939)
- [Lehman and Stanley 2011, novelty search](https://doi.org/10.1162/EVCO_a_00025)
- Burda et al. 2018 on the noisy-TV problem in curiosity (arXiv 1810.12894)
- Williams and Beer 2010 on partial information decomposition (arXiv 1004.2515)
- Hutchins 1995, distributed cognition (book)

## What may be new (absence not verified)

1. **Theorem R as a characterization.** Relational value is exactly non-transferable future conditional entropy, and absorption weakly dominates otherwise.
2. **The curvature-index generalization of the inverse-population law,** and the discontinuity in shared directions.
3. **The (m+1)/2^m law for when universal protection exists.**
4. **The finite-n linear-assignment proof** of the one-bit urgency result.
5. **The observation that better models of another being generate less evidence about them** under value-of-information questioning (R7), and that one-step knowledge gradient does not foreclose but degenerates into random tie-breaking.

Rediscovery, not discovery:
- synergy;
- Borel–Cantelli;
- the noisy-TV trap;
- round separations;
- the high-resolution quantization point density.
