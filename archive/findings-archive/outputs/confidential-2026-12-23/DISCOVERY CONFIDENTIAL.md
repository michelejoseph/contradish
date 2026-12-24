# Discovering preservation requirements nobody specified

Confidential. Offline, with no model calls and no paid calls. 23 December 2026. Code: `discover/disc.py`. Results: `discover/results/runs.csv` (30,240 runs) and `summary.json`.

**The result.** The CAI twin method discovers missing distinctions, says why each matters with a witness pair, writes them as a preservation requirement, and checks later transformations against it. It reduces to established methods:
- counterexample-guided abstraction refinement (CEGAR) with interventional counterexamples;
- delta debugging to localise;
- repeated queries to confirm.

Conjecture-and-refute matches it without noise. With noise, a confirmation step does the same. Its advantage over the other methods under noise comes from that confirmation, not from anything specific to CAI. **This also reduces to established methods.**

The one part that is not a matter of method is the limit. When a distinction is neither recorded nor open to intervention, no method discovers it at any budget. Methods that can intervene then report false distinctions on what they can observe.

## 1. Design

**The world.**
- Nine ternary attributes.
- The outcome is a known part (attributes 0 and 1, which the system already preserves) XOR a hidden part, of one of three kinds:
  - single: x₆ = 2;
  - and: x₆ = 2 and x₇ = 2;
  - xor: (x₆ = 2) XOR (x₇ = 2).
- The hidden part lies outside the system's representation (which keeps only attributes 0 and 1) and outside its verification criteria.

**What every method gets, equally:**
- the same observational log of 400 records of raw attributes as recorded;
- the same budget B of outcome queries at states it chooses (0, 60 or 300);
- no knowledge of where the hidden part is, of future questions, or of dependencies.

Queries draw states uniformly, because an intervention breaks the log's correlations. Budgets were respected in every run.

**Conditions.**
- How the hidden attributes behave in the log:
  - varied (uniform);
  - rare (value 2 with probability 0.02);
  - constant;
  - unrecorded (missing from the log, and set by the world when queried).
- With or without a spurious correlate: attribute 5 copies attribute 6 in the log 90% of the time.
- Outcome noise of 0 or 0.05.

That makes 144 conditions, with 30 seeds each.

**Truth.**
- A distinction (j, a, b) is required when swapping values a and b of attribute j, with everything else equal, changes the outcome somewhere. This is computed exactly over all 3⁹ states.
- A later transformation merges value pairs or drops attributes; 200 were drawn for each seed. It is unsafe exactly when it merges a required pair. This is exact, because the outcome is then a function of each attribute's value classes.
- A later question y₂ was asked of nobody: y₂ = [x₀ ≥ 1] XOR [x₆ ∈ {1, 2}]. It uses the same hidden attribute but a different distinction on it.

**Methods.**

| Method | What it does |
|---|---|
| Provenance | flags every distinction the planned transformation erases |
| Functional-dependency mining (TANE-like, approximate) | finds the smallest attribute set beyond S₀ on which the outcome depends |
| Likely invariants (Daikon-like) | tests single-attribute value effects on the residual |
| CEGAR | finds counterexample pairs the abstraction identifies, refines by the most frequent separating pair, and reports every distinction the final abstraction enforces |
| Conjecture-and-refute (theorem-discovery style) | refutes "invariant under swapping a and b of j" by matched pairs in the log or by query pairs |
| Intervention (group testing per value pair) | three repeats, majority |
| CAI twin method | builds twins identical in what the current requirement keeps; confirms an outcome difference by majority re-query; localises by delta debugging; keeps the witness pair |

Methods without a use for queries spend the budget on random states added to the log.

## 2. Results

**Recall of the hidden distinctions, without noise or a spurious correlate.** Each cell gives recall at budgets B = 0 / 60 / 300. False discoveries at B = 300 are in brackets.

| Method | Varied | Rare | Constant | Unrecorded |
|---|---|---|---|---|
| provenance | 1 / 1 / 1 (17.7) | 1 / 1 / 1 (17.7) | 1 / 1 / 1 (17.7) | 1 / 1 / 1 (17.7) |
| FD mining | .98 / .98 / .99 (1.6) | 0 / .17 / .67 (1.0) | 0 / 0 / .67 (1.0) | 0 / 0 / 0 (0) |
| likely invariants | .83 / .89 / .94 (0.04) | .23 / 1 / 1 (0.66) | 0 / .76 / .99 (1.4) | 0 / 0 / 0 (0.01) |
| CEGAR | 1 / 1 / 1 (1.8) | .65 / .84 / .87 (1.6) | 0 / .71 / .73 (1.2) | 0 / .32 / .62 (**12.4**) |
| conjecture-and-refute | .83 / .94 / 1 (0) | .19 / .82 / .99 (0) | 0 / .83 / .99 (0) | 0 / .55 / 1 (**17.7**) |
| intervention | 0 / .32 / .86 (0) | 0 / .37 / .88 (0) | 0 / .37 / .88 (0) | 0 / .17 / .74 (**12.7**) |
| CAI twin | 0 / .66 / 1 (0) | 0 / .68 / 1 (0) | 0 / .66 / 1 (0) | 0 / .02 / .25 (**5.7**) |

**The limit, exactly as Prop. 1(e) of the developing-correction note says.**
- With the hidden attribute constant in the log and no queries, every method except provenance has recall 0. Provenance flags everything, so its recall of 1 carries no information.
- When the attribute is unrecorded and cannot be set, no method discovers it at any budget.
- The active methods attribute its effect to attributes they can see, giving 5.7 to 17.7 false distinctions. The twin method's independent re-check of its own witnesses confirmed only 539 of 1,340 in that condition, against 967 of 967 when the attribute varied.

**A spurious correlate** (varied, B = 300) raised false discoveries for the observational methods. Likely invariants went from 0.04 to 1.61. Every interventional method stayed at 0, except CEGAR (2.0). CEGAR's refinement over-splits, because it separates whole attributes.

**By kind** (varied, B = 300): intervention found 0.59 of "and" distinctions, because the background must also have x₇ = 2. Likely invariants found 0.82 of "xor" distinctions; interactions defeat single-attribute tests. All other methods found 0.97 to 1.

**Noise and later use** (varied, B = 300):

| Method | Noise | Recall | False discoveries | Later transformations: caught / passed | Question y₂: caught / passed | Compute (ms) | Evaluations |
|---|---|---|---|---|---|---|---|
| provenance | 0 | 1.00 | 17.7 | 1.00 / 0.00 | 1.00 / 0.00 | 0.01 | 0 |
| FD mining | 0 | 0.99 | 1.6 | 0.99 / 0.88 | **0.99** / 0.76 | 1.8 | 22 |
| CEGAR | 0 | 1.00 | 1.8 | 1.00 / 0.87 | 1.00 / 0.75 | 37 | 4,488 |
| conjecture-and-refute | 0 | 1.00 | 0 | 1.00 / 1.00 | 0.76 / 0.79 | 6.9 | 21 |
| intervention | 0 | 0.86 | 0 | 0.90 / 1.00 | 0.71 / 0.83 | 2.5 | 50 |
| CAI twin | 0 | 1.00 | 0 | 1.00 / 1.00 | 0.76 / 0.79 | 6.6 | 3 |
| CEGAR | 0.05 | 0.99 | **12.3** | 1.00 / 0.17 | 1.00 / 0.14 | 37 | 5,654 |
| conjecture-and-refute | 0.05 | 1.00 | **16.5** | 1.00 / 0.02 | 0.99 / 0.02 | 5.3 | 21 |
| intervention | 0.05 | 0.90 | 1.3 | 0.95 / 0.81 | 0.78 / 0.66 | 2.0 | 50 |
| CAI twin | 0.05 | 1.00 | 0.16 | 1.00 / 0.97 | 0.76 / 0.77 | 4.8 | 3 |

**Readings.**
- **Without noise,** the twin method and conjecture-and-refute are indistinguishable. Both have recall 1, no false discoveries, and perfect checking of later transformations.
- **With noise,** single-pair refutation and CEGAR's counting break down. The twin method holds, because it confirms by majority re-query before it localises. Intervention, which also repeats, holds too but has lower recall. Its budget is spread over 21 value pairs instead of being spent where a difference has appeared (adaptive against non-adaptive group testing). A conjecture-and-refute with the same confirmation would be expected to match the twin method. Nothing here is specific to CAI.
- **Generalization to the question nobody asked.** The precise, value-level requirements (twin, conjecture, intervention) caught 0.71 to 0.78 of the transformations unsafe for y₂. They miss the newly relevant pair (x₆: 0 against 1). Attribute-level requirements (FD mining, CEGAR) caught 0.99 to 1.00, but passed only 0.75 to 0.76 of the safe ones. A requirement precise enough not to over-protect is, for that reason, blind to a different future question on the same attribute. This is the specificity–generality trade-off. No method escapes it from data about the present question alone; compare Prop. 1(c).
- **Independent verification.** Each twin-method requirement carries witness pairs, and a checker that sees only those pairs re-queried them. All were confirmed when the attribute varied without noise (967 of 967), and 908 of 962 under noise. In the unrecorded condition only 539 of 1,340 held, so the check sorted out most of the false witnesses.

## 3. Identifiability, stated

**Proposition D.** Let worlds W₀ and W₁ differ only in whether the outcome depends on attribute h.
- If, under the method's access, the observational log has the same distribution in both worlds and h cannot be set, then no method decides between them with error below ½, whatever its budget. Variation of h is either absent, or present but unrecorded and unsettable, so the outcome's dependence on h is invisible or appears as noise.
- If h can be set, a single witness pair suffices. Adaptive search finds one in expected 1/p queries, where p is the probability that a random twin differs in outcome. Localising it by delta debugging takes O(log K) further confirmed queries per distinction.

*Proof.* The first part is indistinguishability. The second is a geometric waiting time plus binary search over the differing coordinates. ∎

This is the observational/interventional distinction (Pearl) and the data-processing limit of Prop. 1(e). It is not new.

## 4. Reductions

| Established method | Where the twin method coincides with it |
|---|---|
| CEGAR ([Clarke et al. 2000](https://doi.org/10.1007/10722167_15) (not read in full)) | twins are spurious counterexamples to "the abstraction suffices"; refinement adds the separating distinction |
| Delta debugging (Zeller and Hildebrandt 2002, IEEE TSE; DOI not confirmed: Crossref busy) | localisation of the flipping coordinate |
| Adaptive group testing; active learning | spending queries where differences appear |
| Conjecture-and-refute (HR, Graffiti) | identical results without noise |
| Specification mining and invariant inference | superseded where variation is rare or absent; better where data vary and no queries are possible |
| Causal discovery by intervention | the only way past a correlate or a constant attribute |

**What the experiments add.**
- The comparison under equal budgets.
- The generality trade-off on a question nobody asked.
- The negative finding that interventional methods misattribute an unobservable cause, together with how far independent re-checking of witnesses limits that.

Sources: Clarke et al.'s DOI was checked against Crossref; the other methods named are standard and cited from knowledge. None was read in full in this session, and no novelty claim depends on them.
