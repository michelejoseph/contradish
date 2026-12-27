# Audit: withdrawal-conditioned exercisability, the discovery-cost bound, and the storage bound

Date: 2026-12-27. Public. This is an independent audit of an outside research package, "Exercisable authority, retained capability, and discovery cost". The package's six files are kept byte for byte in `package/`, with their SHA-256 hashes in `results/independent_checks.txt`. The audit ran no paid API calls and no model experiments, and it builds no feature. Every number below comes from one of two scripts:

    python3 research/withdrawal-exercisability/wce_vs_contradish.py      # -> results/wce_vs_contradish.txt
    python3 research/withdrawal-exercisability/independent_checks.py     # -> results/independent_checks.txt

The provenance v3 review is in `PROVENANCE_V3_REVIEW.md`.

**Originality.** None of the mathematics here is claimed as original. Every result is a classical tool applied to a new domain, and each is labelled with its source:
- reliability theory (structure functions, minimal path and cut sets);
- the resiliency checking problem;
- workflow resiliency;
- the cover–packing gap;
- Massey's maximum-entropy step;
- rate–distortion;
- cut-set bounds.

## Verdicts in one table

| Package claim | Verdict |
|---|---|
| WCE (some plan disjoint from the failure set) as a new property | **Reduces to existing work.** It is static resiliency in the Li–Tripunitara–Wang sense with d = 1. Inside contradish, `reclaim.usable` already computes it exactly once withdrawal and dependencies are declared. The only missing piece is the quantifier over failure sets. |
| Contradish can certify it when effects are declared | **Partly.** It can for one fixed failure set (RECLAIM), and for "survives every revocation of grants" (FULFILLMENT/transform). Two disagreements were found, below. |
| Summed geometric-entropy bound | **Valid** under six conditions, each necessary, with counterexamples where they fail. **Strictly stronger than T2′** everywhere. Its per-round step is Massey's 1994 argument. |
| Exact storage bound N = C(m,k) | **Valid** for a self-contained fixed-length or prefix-free summary queried after the failure. It is a layer-of-the-Boolean-lattice count. |
| Approximate bound s ≥ N(1 − h₂(e)) | **Valid.** Extended here to separate false-accept and false-reject rates, and to stores the person can reach again. |
| C7 sweep: threshold "stricter than Polak–Schrijver" | **Correction.** The null result holds, but its threshold neither matches Polak–Schrijver nor guarantees an independent set after binning. |
| Hadamard 2396: 28 quadruples | **Reproduced.** One assert in `checks.py` is vacuous. |
| Provenance v3 draft | Sound in direction. It conflicts with v2 in five places. It does not address 9 of the pilot coders' 33 ambiguities and addresses 9 more only in part. It is not validated. See `PROVENANCE_V3_REVIEW.md`. |

All 15 lines of the package's `checks.py` output were reproduced identically to its `RESULTS.txt`. The regenerated `c7_382_7.txt` is byte-identical to the package's copy.

## 1. Does contradish's non-foreclosure machinery already certify exercisability?

**The package's model.** A right r has plans, and each plan is the set of resource domains it needs. E_r(F) = 1 if some plan avoids the failure set F. The assistant's domain is always in F, because the assistant has been withdrawn.

**Q1. Agreement with RECLAIM.** Encode each plan as a RECLAIM path via `self` that needs `@d` for each of its domains. A failed domain is marked held by `system`, a surviving one by `both`. Prerequisite means stay prerequisites. Then `reclaim.usable` agrees with an independent least-fixpoint implementation of the package's model on **3000 of 3000** random instances. The instances have 2 to 6 domains, up to 3 plans per means, prerequisite chains, and k from 0 to 2.

So, once withdrawal and resource dependencies are declared, the existing least fixpoint *is* the structure function E(F). Certifying resilience to k failures is that same computation run over every failure set of size k or less.

**Q3. The quantifier exists for grants.** `transform._cut_sets`, which FULFILLMENT uses, already enumerates the minimal sets of revocations that cut every chain. On the Fano family encoded as delegation chains, it returns the 7 minimal cuts of size 3 plus the all-grants set, matching brute force. FULFILLMENT also checks the all-grants future. Because E is antitone, that future is the strongest one. So "no legitimate revocation strands it" is already certified, which is the k = ∞ case.

**Disagreements, all executable:**

| Case | Shipped verdict | WCE | Why |
|---|---|---|---|
| C2: two revocation routes labelled `independent`, both through one outside provider; provider may fail (k = 1) | `reclaim`: reclaimable | not exercisable | RECLAIM treats `independent` as never failing. It has no failure-set quantifier for resources, only for the system's withdrawal. |
| C3: Fano plane, 7 domains, the lines as plans | (encoded) 2-resilient, not 3-resilient | same | Minimum cut τ = 3 but at most ν = 1 disjoint plans. Any standard of "k + 1 disjoint fallbacks" rejects this 2-resilient family. Such fallbacks are sufficient but not necessary; this is the classical cover–packing gap. |
| C4: the refund parameters are held only in the assistant's store, versus also in the person's records | `fulfillment`: `fulfillable` in both | exercisable only in the second | FULFILLMENT checks that parameters are *present in memory*, not *where they are held*. RECLAIM, given `@refund_params`, separates the two cases correctly. |

C1 agrees: the only copy of the log is held by the system, then a copy is given to the person.

FULFILLMENT asks whether the *agent* can pay what it owes, so C4 is not a defect against its own purpose. It is a reason why a fulfilment certificate cannot stand in for a person-side exit certificate.

**Answer to the central product question.** Contradish can certify that a person keeps a practical, independently exercisable means of using an authority, for the rights and dependencies that are declared, against withdrawal of the system (RECLAIM). It cannot certify the following:
- **Exercise survives k further failures** of outside domains. That needs RECLAIM's fixpoint run over every failure set, which the wrapper in `wce_vs_contradish.py` does in 15 lines, outside the product.
- **Anything at all from a content-only check.** See the proposition in section 2.

`reclaim.reclaim` reports only `read`, `revoke` and `verify`. `usable` itself handles any declared right.

## 2. What must survive a state transformation

**Proposition (location-blindness; elementary).** Call a certificate *content-invariant* if its verdict depends only on what information the state holds and who has authority, and not on which domain holds each item. Examples are decision sufficiency, authority preservation and FULFILLMENT's presence check of parameters. No content-invariant certificate decides WCE, even for k = 0.

*Proof.* Take two states that differ only in whether the parameters a plan needs are held by the assistant's domain or also by a surviving one (C4). Every content-invariant certificate gives them the same verdict. E differs between them. ∎

Contradish already says the content part itself. FULFILLMENT's docstring notes that a decision-preserving compression drops what fulfilment needs. The new point is only that *where* information is held must also be in the certified state.

**Characterization (definitional within the plan model).** A transformed state preserves exercisability of r against a class of failure sets if and only if, for every failure set F in the class (always including the assistant's domain), there is a plan P with:
1. **Standing:** evidence of the authority to execute P is readable from domains outside F.
2. **P ∩ F = ∅.**
3. **Know-how:** the parameters P needs can be decoded from storage outside F.
4. **Executor:** the person, or an alternative executor outside F, has the capability P requires.

Each condition is necessary. In each counterexample the other three conditions hold:
- (1): authority recorded only in the assistant's store.
- (2): C2.
- (3): C4.
- (4): RECLAIM's `expertise` paths, and the agency note's C9 (deskilling).

What must survive is therefore not one sufficient statistic. It is a *family of local sufficiency conditions, one for each surviving set of domains*. That is the access-structure form of secret sharing and erasure coding.

**Storage consequence (a classical cut-set bound).** Take exactly-k queries, a fixed set G of j ≤ k domains, and queries whose failure set contains G. Their answers are arbitrary, because a layer of the lattice is an antichain. Checked exhaustively for m = 5, k = 2, j = 1: all 2⁴ answer vectors are realizable. So the storage outside G must satisfy

  Σ_{d∉G} s_d ≥ C(m−j, k−j) · I(α, β)

per query error pair (section 4). This is the cut-set argument of distributed storage, applied here.

**Certify versus exercise (elementary).** In the package's layer construction, the only plan avoiding F is [m] \ F. Simply *trying* the complement of the observed failure set therefore exercises the right whenever it can be exercised, using 0 bits of memory. *Knowing beforehand* whether it can, without trying, needs N bits. The gap matters exactly when a failed attempt is costly: the person withdraws the system, then finds they cannot exit. That is why the false-accept rate is the safety-relevant one.

**Search for a stronger result: negative.** These candidates were examined:
- k-resilience certificates;
- the cover–packing gap;
- coNP-hardness of k-resilience with Horn prerequisites (from hitting set);
- co-location versus coded storage of know-how (MDS saves a factor of m − k, but a never-failing person-held domain makes it moot unless person storage is bounded);
- the location-blindness proposition;
- the certify–exercise gap.

Each is expressible or derivable in existing frameworks:
- reliability theory;
- the resiliency checking problem (LTW, d = 1);
- static workflow resiliency;
- distributed-storage cut-set bounds;
- RECLAIM's fixpoint;
- standard search-versus-decision.

The audit found no separation theorem that these frameworks cannot already express. That is reported as a negative result. The product-relevant content that remains is narrower:
- record *locations* and *outside-provider dependencies* in the declared state;
- quantify RECLAIM over failure sets;
- certify against false accepts.

Per the gate, nothing is built until a paired exit experiment shows a distinct, measurable failure class (package section 5).

## 3. The strengthened discovery-cost bound

**Statement.** Let g(c) = c log₂c − (c−1) log₂(c−1), with g(1) = 0. Under the conditions below,

  Σ_k [ g(E C_k) + E|A_k| ] ≥ H(R_1, …, R_K).

**Independent proof.**
- Per round: given the full pre-round state L_k and advice A_k, the target R_k is a function of the stopping count C_k under an equality-only verifier. So H(R_k | L_k, A_k) ≤ H(C_k | L_k, A_k).
- That is at most g(E[C_k | L_k, A_k]), because the geometric distribution maximizes entropy at a fixed mean: by KL ≥ 0 against q_j = (1/c)(1−1/c)^{j−1}.
- Jensen's inequality gives at most g(E C_k), since g'' = −1/(ln2 · c(c−1)) < 0.
- Chain over rounds: H(R | A, Z) = Σ H(R_k | R_{<k}, A, Z) ≤ Σ H(R_k | L_k, A_k). This holds because L_k is a function of (R_{<k}, A_{<k}, Z), and conditioning on more cannot raise entropy.
- Finally, H(R) = H(R | A, Z) + I(R; A | Z) when Z is independent of R. Also I(R; A | Z) ≤ H(A) ≤ E|A| for prefix-free concatenated advice, by Kraft.

**Conditions, each necessary:**

| Condition | What breaks without it |
|---|---|
| Equality-only verifier | Informative feedback (binary search) finds 2ⁿ targets in n queries; a log-mean-query bound is false. The package already notes this. |
| Termination with finite E C | C is undefined on failure. A censored run needs a separate treatment. |
| System randomness independent of the targets, or pre-sampled into L | I(R; A, Z) no longer reduces to I(R; A \| Z). |
| Prefix-free (or self-delimiting) advice | Three equiprobable targets with advice "", "0", "1": H = 1.585 > g(1) + E\|A\| = 0.667. Checked. |
| No free observation correlated with R_k (task statement, timing, the curriculum's choice) | The bound becomes Σ … ≥ H(R \| S). It is vacuous when R is computable from S (the computational limit, CE3), and gameable when the task chooser sees the state (CE4). |
| One advice string per round, timing included | Timing is a side channel and must be charged. |

**Comparison with T2′.** T2′ states Σ (log₂ E C_k + E|A_k|) ≥ H − 2K. The per-round difference is

  log₂c + 2 − g(c) = 2 − (c−1) log₂(c/(c−1)).

It is exactly 2 bits at c = 1, decreases monotonically, and tends to 2 − log₂e ≈ 0.557 bits without ever reaching it. This was checked on 1004 points from c − 1 = 10⁻⁸ to 10¹², with a numerically stable form of g.

So the nonlinear bound **strictly strengthens T2′ on its whole domain**. As constraint sets, the point (K = 1, c = 1, no advice, H = 1.5) satisfies T2′ and violates the new bound.

Inverted, g⁻¹(h) > 2^{h−2} for every h > 0, checked on (0, 41]. Against Massey's 2^{h−2} + 1 for h ≥ 2, it is equal at h = 2 (g(2) = 2) and larger above that. Asymptotically it is about 2^h/e + 1/2, which is the known tight form.

**Prior art.** Massey (1994, "Guessing and entropy") obtained his bound from the maximum-entropy property of the geometric distribution. So the per-round inequality is his step. The summation with advice is the structure of T2′, and guessing with advice is studied by Weinberger and Shayevitz (doi:10.3390/e22010039).

**Package correction.** The package's `phi` uses the cancelling form c log c − (c−1) log(c−1), which loses precision for large c. It was harmless at the package's means of at most 100.

## 4. The storage lower bound

**Exact bound.** The bound is valid as stated. Every vector of length N = C(m,k) is an exit profile, because a layer is an antichain. If all queries are asked, the exact count is log₂ of the Dedekind number. Both are classical counts.

**Asymmetric errors.** Let X be uniform on {0,1}^N, M the summary of s bits, and Z shared randomness. Write α for the average false-accept rate and β for the average false-reject rate. Then

  s ≥ H(M) ≥ I(X; M | Z) ≥ Σᵢ I(Xᵢ; M, Z) ≥ Σᵢ I(Xᵢ; X̂ᵢ) ≥ N · I(α, β),

where I(α, β) = h₂((1+α−β)/2) − (h₂(α) + h₂(β))/2. The last step uses joint convexity of mutual information in the channel; no violation was found on 20,000 random chords.

- α = β = e recovers the package's 1 − h₂(e).
- With **no false accepts** (α = 0), each query still needs 0.758, 0.549, 0.311 and 0.138 bits at β = 0.1, 0.25, 0.5 and 0.75. It needs 0 only at β = 1, the "always refuse" policy.

An exhaustive check over all deterministic encoders with N = 3 and s ∈ {1, 2} found no violation. That check fixed the decoder to the majority rule: a family check, not a proof. Asymptotic achievability follows from rate–distortion with two distortion constraints, which is classical and not re-proved here.

For costs c_FA and c_FR, the frontier is the minimum of c_FA·α + c_FR·β over pairs satisfying N·I(α, β) ≤ s.

**Reacquisition from outside.** Suppose the summary holds only a pointer to a store replicated on r domains. Memory alone must then answer the C(m−r, k−r) queries whose failure set contains every replica. For m = 10 and k = 3, that is 36, 8, 1 and 0 of 120 queries at r = 1, 2, 3, 4. So k + 1 replicas remove the need altogether.

Three caveats attach to this:
- The bound binds **only** for questions answered *after* the failure, or when stores can be reached only through the withdrawn assistant. Before any failure, the person can read every store.
- Reaching the store is itself a means, with its own plans, so the same fixpoint applies.
- A store the person cannot authenticate needs a verification tag. This is cryptographic, not information-theoretic.

## 5. C7 and Hadamard (negative results preserved)

**C7.**
- The 355-word file is independent in C7^⊠5: 0 adjacent pairs among 62,835. This was checked by separate code.
- The orbit t·(1, 7, …, 7⁴) mod 382 has a min–max circular distance of exactly 108. That confirms Polak–Schrijver's statement that it is independent in C_{108,382}^5 (doi:10.1016/j.ipl.2018.11.006).
- The null sweep reproduces: 0 of m = 350..400 reach floor(2m/7). Each m's best orbit falls short by 1 to 23.

**Correction.** The package's threshold floor(2m/7), which is 109 at m = 382, is neither of the two relevant numbers:
- it is above the 108 that Polak–Schrijver's orbit actually reaches before their computer search;
- it is below the ceil(2m/7) = 110 needed for floor binning to guarantee non-adjacent symbols. A distance of 109 bins 0 → 1, adjacent, and every distance from 110 to m − 110 is safe; both were checked.

So "stricter than Polak–Schrijver" is numerically true but compares criteria that serve different purposes. The 0-of-9,499 null is a property of that criterion only. The control's 37 conflicts are what the 108 < 110 gap predicts. There is no new record; 355 < 367.

**Hadamard 2396.** The 28 odd quadruples are confirmed by independent enumeration. Every entry is at most 599, so each is realizable as a row sum. The condition is necessary only (zero Fourier mode). The line `assert all(sum(((599-x)//2)**2 ...) >= 0)` in `checks.py` is a sum of squares, so it filters nothing. The status of order 2396 in the literature was not checked here.

## 6. Prior art (mandatory items)

| Work | Relation |
|---|---|
| Li, Wang, Tripunitara, *Resiliency policies in access control*, CCS 2006; ACM TISSEC 12(4), 2009, doi:10.1145/1513601.1513602 | After removal of any s users, d disjoint teams must still hold the permissions. With d = 1 this is WCE with users as domains and teams as plans. Checking is NP-hard in general. |
| Wang and Li, *Satisfiability and resiliency in workflow authorization systems*, ACM TISSEC 13(4), 2010, doi:10.1145/1880022.1880034 | Static, decremental and dynamic resiliency. Package section 1's "dynamic adversary" is decremental or dynamic resiliency. Static resiliency was later placed at Π₂ᵖ (arXiv:1809.10106). |
| *Inconsistency resolving of safety and utility in access control*, EURASIP J. Wireless Comm. Netw. 2011, doi:10.1186/1687-1499-2011-101 | Defines strict availability policies, a strict type of availability policy, with their consistency against static separation of duty. |
| Mace, Morisset, van Moorsel, *Quantitative workflow resiliency*, ESORICS 2014, doi:10.1007/978-3-319-11203-9_20 | A probabilistic availability model: the expected-success analogue of E. |
| Crampton, Gutin, Watrigant, arXiv:1604.01550 | Parameterized complexity of the resiliency checking problem. |
| Du, *AI dependence as a longitudinal governance problem*, AI & Innovation, 2026, doi:10.1002/aiv2.70018 | Proposes "exit capacity" as a multidimensional measure of whether capabilities and fallbacks remain available. It is a framework, explicitly not validated. |
| DORA (EU 2022/2554), Art. 28(8) | Exit strategies for ICT third-party providers. |
| Massey 1994; Weinberger and Shayevitz 2020 | The per-round guessing step; guessing with advice. |
| Reliability theory; distributed-storage cut-set bounds | Structure functions, minimal path and cut sets; access-structure storage bounds (cited generally; no DOI checked). |

## 7. Corrections and what was not done

**Corrections, all applied here and none to the package's preserved files:**
- the C7 threshold comparison;
- the vacuous Hadamard assert;
- the unstable `phi`.

`PROVENANCE_V3_REVIEW.md` also records that the pilot coders' note files hold 16 and 17 notes, while `PILOT.md` says 14 and 15.

**Not done:**
- No provenance coding.
- No claim of prospective validation. That needs two independent coders on fresh sources.
- No public preregistration. A confirmatory study should be registered on OSF by the author.
- No feature.
- The mechanism gate stays closed.
