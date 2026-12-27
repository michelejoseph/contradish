# Static profile versus operational acquisition: audit of ChatGPT's certificate and characterization, and an exact transformation-gap theorem

Status labels: **verified** (exact or certified computation, script in section 7), **proved** (proof written here and
checked), **valid with a qualification**, **refuted**, **plausible** (standard argument, not re-derived in full),
**open**. Earlier notes (INVARIANT.md, PRIVATE_ACQUISITION.md and the rest) are unchanged.

## 0. Summary

1. ChatGPT's exact certificate for the Z/24 pair is **verified** in every part. It replaces INVARIANT.md
   Proposition 6's floating-point bounds with exact rational ones: floors at least 7/12 and at most 11/20.
2. The uniform-law Körner entropies of the pair coincide (2 bits for G, log2 6 for the complement). Under
   nonuniform laws they **differ**: certified at 6 random laws. ChatGPT's caveat is correct and can be strengthened.
3. The prior-aware characterization g_{P0}(h) is **valid with a qualification**. It holds for the observer of
   INVARIANT.md, who holds M and the other blocks X_{-i}. It is **refuted** for an observer who holds M only: a
   cross-block XOR encoder beats the claimed converse (3 against at most 2.044 per block). This is the same phenomenon
   Schieler and Cuff identified for secrecy without disclosure.
4. The K4 interface obstruction is **verified** and elementary. PRIVATE_ACQUISITION.md section 5 reached the same
   conclusion another way.
5. Chlebík and Chlebíková (with Gargano, Körner and Vaccaro, and Greco) use the same function f but a different
   problem: maximize the minimum over edges, with no support constraint. No result there implies ours, and none of ours
   is implied. The closest structural precedents for the operational side are rate-distortion secrecy (Yamamoto;
   Schieler and Cuff) and convex-corner entropy coding (Csiszár, Körner, Lovász, Marton, Simonyi).
6. **New theorem (proved, exact for the circuit).** Under the parity-query interface, leakage is governed by a
   different invariant from the static profile: the protected degree inside affine flats. For the circuit storage
   problem, the operational frontier is exactly 25/28, 22/28, 18/28, 12/28, 0 for k = 0..4 private queries. The static
   frontier is 21/28, 14/28, 7/28, 0. So the static optimum is never attainable through parity operations at any budget
   below 4, and zero leakage costs 4 private queries against 3 private bits. A hypercube control shows no gap at k = 0.

## 1. Audit of the exact separation certificate (verified)

`verify_z24_certificate.py`, all exact unless stated.

- Exhaustive over all 42,504 five-sets: G1 = Cay(Z24, ±{1,3,10,11}) induces at most 8 edges; the extremal 5-sets are
  192 of shape K5 minus two incident edges and 24 of shape K5 minus two disjoint edges. G2 = Cay(Z24, ±{1,2,3,11})
  induces at most 9 edges (24 copies of K5 minus an edge).
- Any 5-vertex graph with at most 8 edges misses at least two edges of K5, which are either incident or disjoint, so it
  is a subgraph of one of the two shapes. F_G is monotone under adding edges (f >= 0).
- Tangent bound: F is concave and 1-homogeneous, so F(p) <= F(w) + grad F(w).(p - w) = grad F(w).p <= max_i grad_i F(w)
  (Euler's identity, p a probability vector), with grad_i = log2 prod_{j~i} (1 + w_j/w_i). Products: for weights
  (17,17,14,14,8) on the incident shape, 48050/4913 (twice), 961/98 (twice), 625/64; for (4,3,3,3,3) on the disjoint
  shape, 2401/256 and 28/3 (four times). Every a/b satisfies a^3 <= 2^10 b^3 in integers, so M_5(G1) <= 10/3. As a
  sanity check, 20,000 random laws gave no violation of the tangent inequality.
- K5 minus an edge at the uniform law: 9 edges times f(1/5,1/5) = 2/5 gives 18/5 exactly, so M_5(G2) >= 18/5.
- With Delta = 8 and INVARIANT.md Theorem 2: floor(G1) >= 1 - (10/3)/8 = 7/12, floor(G2) <= 1 - (18/5)/8 = 11/20.
  These are consistent with, and slightly weaker than, Proposition 6's numerical values (0.588607 and 0.545965).
- Identical characteristic polynomials (exact Faddeev–LeVerrier). Clique number 4 and independence number 6
  (exhaustive). Both have partitions into six 4-cliques, listed in the JSON. So theta = 6 by alpha <= theta <= clique
  cover number.
- Körner graph entropy (Frank–Wolfe over maximal independent sets, with duality gaps): under the uniform law both
  graphs give 2 bits and both complements give log2 6 = 2.585, as expected for vertex-transitive graphs (log2 of the
  fractional chromatic number). Under 6 random nonuniform laws the two graphs' entropies differ, and the
  upper and lower bounds separate in every case (`operational_audit.json`, part e; largest difference about 0.1 bit).
  INVARIANT.md stated equality only for the uniform law, which is correct; the nonuniform functions are not equal.

## 2. Audit of the prior-aware operational characterization

Claim: for prior P0, g_{P0}(h) = max E F_G(p) subject to E p = P0 and E R(p) <= h; for m iid blocks and arbitrary
cross-block encoders the remaining protected uncertainty is at most g_{P0}(h)/Delta; attainable under an
I(X;K|M) budget for every m; asymptotically attainable under an H(K|M) budget.

**The converse depends on what the observer holds.**

- *Observer holds M and X_{-i}* (INVARIANT.md's leakage definition): **valid**. The proof is INVARIANT.md Theorem 1's,
  with one addition: P(X_i | M, X_{<i}) has mean P0 because X_i is independent of X_{<i}. That is exactly the
  posterior-mean constraint, so each block's posteriors are feasible for g_{P0}. Concavity of g_{P0} in h (mixing
  feasible posterior distributions) and the chain rule sum_i I(X_i; K | M, X_{<i}) = I(X^m; K | M) finish it.
- *Observer holds M only* (per-block marginal confusion): **refuted** for cross-block encoders. Counterexample
  (`operational_audit.py`, part c), with V = F_2^2 uniform, G = K4 and recovery lists of size at most 2. Blocks
  X1, X2 are encoded as M = X1 + X2 and K = the coset of <e> that contains X1.
  - Costs: I(X^2; K | M) = H(K | M) = 1 bit in total, so 1/2 bit per block.
  - Recovery: both blocks recover lists of size 2.
  - Confusion: given M alone, each block's posterior is uniform, so the remaining confusion is 3 per block (the maximum).
  - The single-letter value g_U(1/2) lies in [2.0317, 2.0438]: the lower bound is an LP over a grid of posteriors, and
    the upper bound is a linear certificate F <= 1.0113 + 2.065 R, checked on the grid and on 200,000 random laws
    (`operational_certificate.py`).

  So no single-letter bound of this form holds for the marginal observer. With X_{-i} in hand the same encoder leaves
  confusion 0, as the valid converse requires. This is the phenomenon of Schieler and Cuff's Proposition 1 (no causal
  disclosure: a vanishing key rate already holds the eavesdropper at maximum distortion, but one disclosed source
  symbol can expose everything). ChatGPT's statement must name the observer. With X_{-i}, or causal disclosure X_{<i},
  which is all the proof uses, it is correct.

**Attainment under the I(X;K|M) budget for every finite m: valid.** Independent blocks; M_i drawn by the splitting
lemma so that the posterior has the optimal distribution with mean P0; K_i drawn from the optimal list channel for that
posterior (R is a minimum of I(X;B), attained). Then I(X^m;K|M) = sum E R(p_i), and P(X_i|M,X_{-i}) = P(X_i|M_i).
Sanity instance (part b): the explicit scheme at h = 1/2 (with probability 1/2 reveal nothing and use a pair list,
otherwise reveal a random pair) gives remaining confusion exactly 2. That is feasible but below the optimum 2.0317, as
expected for a hand-picked scheme.

**The mean constraint is essential (verified, part d).** One edge, P0 = (0.9, 0.1), F = singletons: F_G(p) = h2(p_a)
= R(p), so g_{P0}(h) = min(h, H(P0)), which is 0.469 at h = 1. The profile without the mean constraint gives 1 there.
INVARIANT.md's theorems assume the uniform prior and are unaffected.

**Asymptotic attainment under H(K|M): plausible.** The standard route is conditional covering of the list channel
(zero-distortion covering for the "X in B" criterion) plus a zero-error fallback of vanishing probability. This is
Körner's coding argument for graph entropy applied conditionally on M. It was not re-derived in full here.

## 3. The interface obstruction (verified, elementary)

Four uniform histories, G = K4, lists of size at most 2. Interface A (balanced binary queries) reaches a list in one
query; interface B (singleton equality queries) needs two, since a "no" leaves three candidates. The static data
(G, F, P0) are identical, so the static profile cannot determine acquisition depth. PRIVATE_ACQUISITION.md section 5
reached the same conclusion with a sharper example: one instance, two acquisition frontiers depending only on coin
visibility. Both are elementary. Section 5 below gives the positive counterpart: an exact theorem for one interface.

## 4. Prior art

| Work | What it does | Relation |
|---|---|---|
| Gargano, Körner, Vaccaro, Capacities: from information theory to extremal set theory, JCTA 68 (1994), doi:10.1016/0097-3165(94)90108-2 | Graph capacities for families; the conjunctive capacity, max over P of the min over edges of (P(x)+P(y)) h(P(x)/(P(x)+P(y))), is the exponent of clique numbers in AND-powers | Same f; objective is a min over edges, no support constraint, operational meaning in extremal set theory |
| Greco, A splitting lemma, arXiv:math/0312086 | Structure of optimal (G-balanced) laws for the conjunctive capacity; perfect 2-matchings | Same f, min objective |
| Chlebík, Chlebíková, COCOON 2013, doi:10.1007/978-3-642-38768-5_26; TCS 554 (2014), doi:10.1016/j.tcs.2014.04.035 | Uniqueness of the optimal law; 1/C_AND as a minimum capacitary vertex cover; binding number; crown decompositions | Same f, min objective. Implies only the trivial F_G(p) >= |E| min_e f; nothing about support-constrained sums. Their tools (fractional covers) differ from the supergradient certificate |
| Csiszár, Körner, Lovász, Marton, Simonyi, Combinatorica 10 (1990), doi:10.1007/BF02122693 | Entropy of antiblocking convex corners | R_F is the convex-corner entropy of F's corner; the retention floor (INVARIANT T3) is in this framework |
| Alon, Orlitsky, IEEE TIT 42 (1996), doi:10.1109/18.532875; Orlitsky, Roche, IEEE TIT 47 (2001), doi:10.1109/18.915643 | Zero-error source coding and coding for computing via graph entropies | Recovery "up to an F-set" is a functional-compression requirement; the H(K\|M) asymptotics belong here |
| Yamamoto, IEEE TIT 43 (1997), doi:10.1109/18.568694; Schieler, Cuff, IEEE TIT 60 (2014), doi:10.1109/TIT.2014.2365175 | Rate-distortion secrecy: key rate versus eavesdropper payoff; causal disclosure is pivotal; without it vanishing key suffices | Closest precedent for section 2: public M, private resource, payoff on the eavesdropper's posterior, and the same observer dichotomy. Resource accounting differs (secret key independent of the source versus private memory). Whether g_{P0} is a special case of their theorem was not checked |
| Haupt, Hitzig, arXiv:2112.10812 | Contextual privacy of protocols | General principle for section 5's interface view, as in PRIVATE_ACQUISITION.md |

All DOIs above resolved on 2026-12-25; none is marked retracted. Two DOIs typed from memory were wrong and were
corrected by lookup before use.

## 5. An exact theorem connecting the static profile to operational acquisition

### 5.1 Setting

V = F_2^n with the uniform law; G a Delta-regular protected graph; F a hereditary recovery family. Optionally, an output
partition Pi that the observer also sees (trivial if none). The interface is parity queries, each public or private.
Depth is arbitrary, queries adaptive, coins public or hidden, and at most k private queries are allowed on every path.
Zero error means every leaf (an affine flat) lies in an F-set. Let t be the largest dimension of an affine flat
contained in an F-set.

### 5.2 Theorem D (operational converse, proved)

ℓ >= 1 - min{ ĝ_{G,F}(k), M^op_{t+k} } / Delta, where M^op_j = max F_G(q) over laws q supported on (a j-flat)
intersected with (a class of Pi).

Proof. Static part: the public transcript T (with the output, if visible) is a public memory, and the private answers
K satisfy H(K | T) <= k (given T, the private answer strings form a prefix-free set of length at most k). Apply
INVARIANT.md Theorem 1. Operational part: every leaf is a flat inside an F-set, so it has dimension at most t. So every
path's functionals have rank at least n - t, and the public ones rank at least n - t - k. Under hidden coins too,
every y with P(T | y) > 0 lies in the flat cut out by T's public functionals, of dimension at most t + k. So the
observer's posterior is supported on that flat (and on a Pi class). QED.

This contains PRIVATE_ACQUISITION.md Theorem B: tile computation, t = 1, Pi = tiles, circuit independence gives at most
k + 2 points in a (k+1)-flat.

### 5.3 Theorem E (exactness for Cayley protected graphs, proved)

Let G = Cay(F_2^n, D) and Pi be trivial, and put M_j = max over j-dimensional subspaces W of |D cap W|. Then
M^op_j = M_j: for q on a coset of W, F_G(q) <= sum_x q_x deg_W(x) = |D cap W|, with equality at the uniform law.
Suppose some maximizing (t+k)-subspace W* contains a t-subspace whose cosets lie in F. Then

  ℓ_op(k) = 1 - M_{t+k} / Delta,

attained by a deterministic linear scheme: public queries cut out cosets of W*, private queries refine to cosets of
the t-subspace. In particular M_{t+k} <= ĝ_{G,F}(k) always holds there (Theorem 1 binds every encoder). So neither
randomness nor nonlinearity helps under this interface. Contrast PRIVATE_ACQUISITION.md Theorem C, where Pi is the tile
partition and hidden coins do help.

**When the static optimum is operationally attainable.** Under Theorem E's hypotheses, the gap
ℓ_op(k) - ℓ_static(k) is (ĝ_{G,F}(k) - M_{t+k})/Delta wherever the static converse is exact. It vanishes iff the static
optimum is achieved by uniform laws on flats. An unavoidable transformation gap exists iff the best static supports are
not flats.

### 5.4 The circuit storage problem (verified, `operational_theorem.py`)

G = Cay(F_2^6, D), D = the 28 pair differences of A, Delta = 28; F = the 105-obligation family.

- Every 2-flat is feasible and no 3-flat is, so t = 2 and zero-error acquisition needs depth at least 4.
- M_j for j = 0..6: 0, 1, 3, 6, 10, 16, 28.
- Operational frontier (exact, all parity algorithms): 25/28, 22/28, 18/28, 12/28, 0 for k = 0..4.
- Static frontier (archive tensorization, exact): 21/28, 14/28, 7/28, 0 for k = 0..3.
- Gap: 4/28, 8/28, 11/28, 12/28 for k = 0..3. Zero leakage needs 4 private queries, against 3 private bits statically.
  The 4 matches the linear retention floor R_{F_lin}(U) of INVARIANT.md T3.
- Each linear scheme was rebuilt and its leakage recomputed from the pairwise definition: it matches 1 - M_{2+k}/28
  for every k, and its recovery cosets are feasible.

Reason. The static optimum lives on translates of the circuit A, which carry a K8 of protected edges (F = 7 at the
uniform law) but contain no 2-flat. Parity transcripts can only produce flats, and on flats the protected graph is
sparse (3 edges per point on a 2-flat against 7 on a circuit).

### 5.5 Retention side (proved; verified for the circuit)

For an all-private acquisition of depth at most d followed by any private post-processing, every support
supp(X | K) is a union of leaves and so contains an (n-d)-flat. Hence I(X;K) >= R_{F_d}(U) >= n - log2 s(d), where
F_d is the set of F-sets containing an (n-d)-flat and s(d) its largest size.

Circuit: the largest feasible set containing a 2-flat has 4 points, and the largest containing a line has 8. So:
- depth 4 forces 4 retained bits;
- depth 5 allows 3 (the tiling);
- depth 3 or less is impossible.

No representation is optimal for both retention and acquisition depth.

### 5.6 Control without a gap (verified, k = 0 only)

Hypercube Q_4 (D = unit vectors) with lists of size at most 4 (t = 2): the static confusion capacity over all 1,820
supports of size at most 4 equals M_2 = 2, attained on a subcube. No gap at k = 0. Larger k was not tested.

### 5.7 What is new and what is not

The ingredients are elementary and standard: parity-tree leaves are affine flats (Gavinsky; Besselman et al.); the
degree bound on Cayley flats; INVARIANT.md Theorem 1. What this note adds, as far as the searches found, is the exact
operational frontier for this problem and the criterion "no gap iff static optima are flats". It answers the request
for a theorem connecting the static profile to sequential acquisition cost for one interface; it does not span all
interfaces, and section 3 shows nothing can without naming the interface.

## 6. Open

- Theorem E's exactness for non-Cayley protected graphs and for nontrivial Pi (the tile case at k = 1, 3 remains open,
  PRIVATE_ACQUISITION.md 4.3).
- Interfaces other than parity queries (for example, subspace-membership queries, as in the nested Schubert-cell game).
  Whether Theorem D has an analogue there is the natural bridge to the nested track; it was not attempted.
- Whether g_{P0} with X_{-i} disclosure is literally a special case of Schieler and Cuff's theorem.

## 7. Files

| File | sha256 (first 12) | Output in `results/operational/` |
|---|---|---|
| `verify_z24_certificate.py` | cf3a96d5073b | `verify_z24_certificate.json` |
| `operational_audit.py` | 986e886e481e | `operational_audit.json` |
| `operational_certificate.py` | 26562018dc9b | `operational_certificate.json` |
| `operational_theorem.py` | 9202e62a6581 | `operational_theorem.json` |

Reproduce: `python3 -I <script> results/operational` from this folder. Needs numpy and scipy.
