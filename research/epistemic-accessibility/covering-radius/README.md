# Same information now, different access later: a covering-radius construction

A theoretical contribution received on 27 December 2026 and reproduced independently. Its author did not sign it; `original/` holds it exactly as received. This page adds:

- an independent reproduction;
- complete proofs of each claim;
- a check of which assumption the comparison depends on;
- a verdict on novelty.

**This is a classical result of coding theory applied to a sensing interface. It is not a new measure, and it is not a law of intelligence.**

## Credit

The quantity at the centre is the **syndrome weight** of a target with respect to a set of parity-check columns. Its worst case is the **covering radius** ([Cohen, Karpovsky, Mattson & Schatz 1985](https://doi.org/10.1109/tit.1985.1057043)).

- The second menu of Construction 1 uses the graph of x ↦ x³ over F_q, whose pairwise sums are all distinct. This is a classical construction of a Sidon set from an APN function.
- Construction 2 is a direct sum of block codes, also classical.

## The model

- **Hidden state:** X is uniform on F₂ⁿ.
- **Before any task is known,** an agent picks a menu S of distinct nonzero vectors (its "sensors"). Measuring a ∈ S returns the bit a·X.
- **The future task** names a nonzero target g and asks for g·X.
- **Queries** may adapt to earlier answers. Each costs 1 and is exact.

The syndrome weight w_S(g) is the fewest distinct elements of S that sum to g, or infinity if no subset does.

## Proofs

**Lemma 1 (what k queries can decide).** With at most k queries, the target can be decided with certainty if w_S(g) ≤ k. Otherwise no policy, however adaptive or randomized, does better than chance.

- *Each leaf of a query tree.* Suppose vectors a₁ … a_t were queried with answers b₁ … b_t. The remaining possible X form an affine subspace x₀ + L, where L = ∩ ker aᵢ, and X is uniform on it.
- *When the target is fixed there.* g·X is constant on x₀ + L exactly when g vanishes on L, that is, when g ∈ span(a₁ … a_t). Otherwise g restricted to L is a nonzero linear form, so g·X is 0 on exactly half of the affine subspace.
- *Linking span to weight.* A leaf has at most k distinct queried vectors from S. g lies in their span iff g is the sum of some subset of them, which needs w_S(g) ≤ k.
- *Sufficiency.* If w_S(g) ≤ k, querying a shortest representation and XOR-ing the answers decides g·X.
- *Randomization.* A randomized policy is a mixture of deterministic trees, so it cannot do better.

Corollary: for uniform nonzero g, the certified success with k queries is the fraction of targets with w_S(g) ≤ k, and the best forced-answer accuracy is half of one plus that fraction.

**A correction to the wording about information.** Measuring sensors whose vectors are linearly independent yields exactly k bits from k queries. An arbitrary collection of k queries yields only as many bits as the rank of their vectors, which is fewer when they are dependent. So "k queries yield k bits" holds only when the queries are chosen along independent vectors. That is how the note itself states it; an earlier summary here dropped the qualifier.

### Construction 1 (concentrated against Sidon), n = 2s, q = 2ˢ

Both menus have q − 1 + s sensors and span F₂ⁿ.

- **Menu A:** the q − 1 nonzero vectors of an s-dimensional subspace W, plus s basis vectors e₁ … e_s of a complement.
- **Menu B:** the q − 1 nonzero points (x, x³), x ∈ F_q, plus at most s basis vectors to complete the span, padded to the same size.

*Targets of weight at most 2 under A.* There are four kinds:

| Targets | Count |
|---|---|
| nonzero vectors of W | q − 1 |
| the eᵢ | s |
| eᵢ + w, for nonzero w in W | s(q − 1) |
| eᵢ + eⱼ | C(s, 2) |

Sums of two elements of W stay in W, so the list is complete. The total is (s + 1)q − 1 + C(s, 2).

*Targets of weight at most 2 under B.* Take two distinct points (x, x³) and (y, y³), with zero allowed for one of them, and let a = x + y ≠ 0. In characteristic 2, x³ + y³ = a(a² + xy) = a³ + a·xy, so the sum determines the product xy. The pair {x, y} is then the set of roots of t² + at + xy. So the C(q, 2) pairwise sums are distinct, and at least q(q − 1)/2 nonzero targets have weight ≤ 2. The ratio between the two menus grows like q/(2s).

### Construction 2 (two blocks), n = 2s, q = 2ˢ, s ≥ 2

Both menus have 2(q − 1) sensors.

- **Menu B:** the nonzero vectors of two complementary s-dimensional blocks.
- **Menu A:** the nonzero vectors of an (s + 1)-dimensional subspace W, minus s distinct vectors of W that are not basis vectors, plus the s − 1 coordinate axes outside W. That is (2q − 1 − s) + (s − 1) = 2(q − 1) sensors, spanning 2s dimensions.

*Lemma 2 (more than half of a group).* Let T be the retained vectors together with 0, so |T| = 2q − s, which exceeds |W|/2 = q. For any nonzero g in W, the sets T and g + T must intersect, so g = t₁ + t₂ with t₁, t₂ ∈ T and t₁ ≠ t₂. Neither can be 0: if t₂ = 0 then t₁ = g, and if t₁ = 0 then t₂ = g. In either case the summand equal to g lies in T, which is a contradiction when g is a removed vector. So every removed vector is the sum of two distinct retained nonzero vectors.

*Weights under A.* Write g = (u, v), with u ∈ W-coordinates and v ∈ F₂^{s−1}.

- The axes are independent of W and of each other, so a representation uses exactly the axes in the support of v.
- The part inside W must sum to u. That takes 0 vectors if u = 0, 1 if u is retained, and 2 if u is removed (Lemma 2, and not 1 because u is not in the menu).

So w_A(g) = wt(v) + c(u), where c(u) is 0, 1 or 2 in those three cases. The worst case is (s − 1) + 2 = s + 1.

*Mean weight under A.* The sum over all targets is

- the axis part: Σ_v wt(v) · 2^{s+1} = (s − 1)2^{s−2} · 2^{s+1} = (s − 1)q²/2;
- the W part: Σ_u c(u) · 2^{s−1} = [(2q − 1 − s) + 2s] · q/2 = (2q − 1 + s)q/2.

Dividing by q² − 1 nonzero targets gives E w_A = [(s − 1)q²/2 + (2q − 1 + s)q/2] / (q² − 1).

*Targets reachable in two queries under A.* There are three cases:

| Case | Count |
|---|---|
| v = 0, any nonzero u | 2q − 1 |
| wt(v) = 1, with u = 0 or u retained | (s − 1)(2q − s) |
| wt(v) = 2, with u = 0 | C(s − 1, 2) |

The total simplifies to 2sq − 1 − (s − 1)(s + 2)/2.

*Menu B.* w_B(g) is the number of nonzero blocks in g.

- 2(q − 1) targets have one nonzero block, and (q − 1)² have two.
- The mean is [2(q − 1) + 2(q − 1)²]/(q² − 1) = 2q/(q + 1).
- Every target has weight at most 2.

All of these formulas are asserted exactly, for s = 2 to 8, by `original/blocks.py`.

## Independent reproduction

- **Exact match.** Both original scripts were rerun unchanged. Their outputs (`reproduction/check.py.out.txt`, `reproduction/blocks.py.out.txt`) are byte-identical to the recorded results (SHA-256 `48ae38f2…` and `8032dceb…`).
- **Exhaustive cross-check.** The run includes the original's comparison with an exhaustive optimal adaptive decision tree: 2,400 menu–target–budget cases.
- **Manual audit.** I checked by hand every count, the Sidon argument, the half-group lemma and the mean formulas, as set out above.
- **Code review.** The scripts use only the standard library and do nothing but print.

## The comparison depends on the future distribution

B's advantage holds only under the note's assumption that every nonzero future target is equally likely. If future targets are instead uniform on the nonzero vectors of A's block W, A wins at every size tested.

**Closed form for targets in W:**

- **Menu A:** the 2q − 1 − s retained vectors cost 1 each and the s removed ones cost 2, so the mean is (2q − 1 + s)/(2q − 1).
- **Menu B:** W covers B's first block plus one coordinate of its second, so the mean is (3q − 2)/(2q − 1).

**Exact values** (`reproduction/prior_reversal.py`, output in `reproduction/prior_reversal_results.txt`):

| s | A, targets in W | B, targets in W | A, all targets | B, all targets |
|---|---|---|---|---|
| 2 | 1.2857 | 1.4286 | 1.7333 | 1.6000 |
| 4 | 1.1290 | 1.4839 | 2.6039 | 1.8824 |
| 7 | 1.0275 | 1.4980 | 4.0237 | 1.9845 |

Which menu preserves "future access" better depends on what the future is expected to ask. Only the worst case, the covering radius, ranks menus without that assumption, and the worst case is itself a choice.

## Verdict

- **The mathematics is correct** and the separation is exact within the model.
- **The construction is classical coding theory**, credited above. It is not a new measure.
- **It does not describe how an intelligence invents sensors.** The menu is chosen once, without cost, and the model contains no learning.
- **It supports the negative verdict on the broader direction** in `../AUDIT.md`. Every measure computed from present information is blind to future accessibility, but optimizing for future accessibility is an established objective that requires choosing a distribution over future tasks or a worst case. It is not a new mechanism.

It should not be presented as a universal law of intelligence.
