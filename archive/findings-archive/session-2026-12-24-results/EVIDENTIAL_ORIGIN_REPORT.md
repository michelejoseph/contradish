# Certifying independent evidential origin under autonomous transformation (CONFIDENTIAL)

24 December 2026. Local only, nothing pushed, no paid calls. Tables: `observational_twins.csv`, `lineage_certificates.csv`, `lineage_under_heavy_compression.csv` (this chat's run record).

## 1. Bottom line

1. **Behaviour cannot certify origin** (Theorem 1). Two two-agent systems matched exactly on the evaluation distribution:
   - accuracy 0.900;
   - agreement 0.820;
   - both right 0.810, both wrong 0.010.

   After a shift in a dimension that one system's common ancestor never observed:
   - the system with independent roots kept accuracy 0.899;
   - the common-ancestor system fell to 0.499, with 41% of cases both wrong;
   - its agreement stayed at exactly 0.820.

   No statistic of conclusions, confidence, agreement or performance on observed data can separate them.
2. **What must survive compression is the lineage set, not the provenance graph** (Theorem 2). Exactly deciding "no shared root" for arbitrary pairs needs, per agent, a label from which set disjointness is decidable. By the communication complexity of set disjointness, that takes:
   - Omega(s) bits with randomness and Omega(s log(N/s)) bits without, for lineages of size s over N roots;
   - O(s log N) bits as a list of root identifiers.

   The derivation history can be arbitrarily larger and is not needed.
3. **Composition through any number of transformations holds if, and only if, every transformation's label contains the union of its inputs' labels** (Theorem 3). One forgetful step breaks it: when 1% of transformations summarized their own provenance, 2.5% of pairs were falsely certified independent.
4. **A smaller certificate is possible if it errs only toward dependence** (Theorem 4). Two mergeable summaries never produced a false "independent":
   - coarsening roots into classes;
   - Bloom filters, merged by bitwise OR.

   MinHash, merged by minimum, did produce false "independent" (0.53% at 16 hashes). The condition is that the summary is a join-preserving map whose disjointness implies true disjointness. Size then trades only against false "dependent": with 200 classes, 5.05% falsely dependent in the light-merging population and 0.43% in the heavy one.
5. **Independent corrective capacity replaces statistical independence, but only relative to declared mechanisms** (Definition and Proposition 5).
   - Agents correlated because they track the same reality, with disjoint lineage, *do* have independent corrective capacity.
   - Agents with independent noise inherited from roots blind to a dimension do not.
   - Capacity on dimensions no root is declared to cover cannot be certified (previous notes).
6. **Compression erodes the independence being certified.** Under heavy merging, the median true lineage grew to 155 roots and only 0.6% of pairs remained independent.
7. **Novelty.** The parts are established:
   - observational equivalence in causal inference;
   - lineage and provenance semirings (Cui and Widom 2000; Buneman, Khanna and Tan 2001; Green, Karvounarakis and Tannen 2007);
   - lattice information-flow labels (Denning 1976; Myers and Liskov's decentralised information-flow control);
   - set-disjointness lower bounds (Kalyanasundaram and Schnitger 1992; Razborov 1992; Håstad and Wigderson 2007);
   - Bloom filters and MinHash, and mergeable summaries (Agarwal et al. 2012);
   - covariance intersection for fusion under unknown correlation (Julier and Uhlmann 1997);
   - proof-carrying data (Chiesa and Tromer 2010).

   What I can state as a mechanism is their assembly into a sound, compositional, size-bounded certificate of evidential independence, with the soundness condition (one-sided, join-preserving) and the tight size bound. I am not aware of it stated in this form, but I would not call it a new theorem.

## 2. Theorem 1: observational twins

| system | after_shift | accuracy | agreement | joint_correct | both_wrong |
|---|---|---|---|---|---|
| independent roots | False | 0.8999 | 0.8201 | 0.81 | 0.0101 |
| independent roots | True | 0.8992 | 0.8188 | 0.8086 | 0.0102 |
| common blind ancestor | False | 0.8999 | 0.82 | 0.8099 | 0.0101 |
| common blind ancestor | True | 0.499 | 0.8201 | 0.4091 | 0.411 |

**Statement.** For any finite evaluation distribution, there are two systems with the same joint law of all conclusions, confidences, agreements and outcomes on that distribution whose corrective capacity under a shift differs arbitrarily. Certification therefore needs structural information about origin.

*Proof.* The construction above, and the non-identifiability of causal structure from an observational law. ∎

## 3. Certificates through repeated transformations

**Light merging** (agents mostly copy; 4,000 roots; 4,000 pairs; median lineage 3; 97.6% of pairs truly independent):

| certificate | mean_bits | false_independent | false_dependent | mergeable |
|---|---|---|---|---|
| exact lineage (set of root ids) | 43 | 0.0 | 0.0 | union |
| Bloom filter m=256 | 256 | 0.0 | 0.1613 | bitwise OR |
| Bloom filter m=1024 | 1024 | 0.0 | 0.0418 | bitwise OR |
| Bloom filter m=4096 | 4096 | 0.0 | 0.0067 | bitwise OR |
| Bloom filter m=16384 | 16384 | 0.0 | 0.001 | bitwise OR |
| MinHash k=16 | 1024 | 0.0053 | 0.0 | elementwise min |
| MinHash k=64 | 4096 | 0.0005 | 0.0 | elementwise min |
| MinHash k=256 | 16384 | 0.0 | 0.0 | elementwise min |
| coarsened lineage, 10 classes | 10 | 0.0 | 0.5845 | union of classes |
| coarsened lineage, 40 classes | 40 | 0.0 | 0.2313 | union of classes |
| coarsened lineage, 200 classes | 200 | 0.0 | 0.0505 | union of classes |
| coarsened lineage, 1000 classes | 1000 | 0.0 | 0.0143 | union of classes |

**Heavy merging** (70% of transformations merge two memories; some transformations forget their provenance at the stated rate):

| forget_rate | certificate | median_true_lineage | max_true_lineage | share_truly_disjoint | bits | false_independent | false_dependent |
|---|---|---|---|---|---|---|---|
| 0.0 | exact root ids | 155 | 372 | 0.006 | 1907 | 0.0 | 0.0 |
| 0.0 | 4000 classes | 155 | 372 | 0.006 | 1859 | 0.0 | 0.0007 |
| 0.0 | 1000 classes | 155 | 372 | 0.006 | 1000 | 0.0 | 0.001 |
| 0.0 | 200 classes | 155 | 372 | 0.006 | 200 | 0.0 | 0.0043 |
| 0.0 | 40 classes | 155 | 372 | 0.006 | 40 | 0.0 | 0.0057 |
| 0.01 | exact root ids | 174 | 405 | 0.0 | 1983 | 0.025 | 0.0 |
| 0.01 | 4000 classes | 174 | 405 | 0.0 | 1929 | 0.024 | 0.0 |
| 0.01 | 1000 classes | 174 | 405 | 0.0 | 1000 | 0.022 | 0.0 |
| 0.01 | 200 classes | 174 | 405 | 0.0 | 200 | 0.0113 | 0.0 |
| 0.01 | 40 classes | 174 | 405 | 0.0 | 40 | 0.004 | 0.0 |
| 0.05 | exact root ids | 161 | 417 | 0.004 | 1320 | 0.0593 | 0.0 |
| 0.05 | 4000 classes | 161 | 417 | 0.004 | 1297 | 0.058 | 0.0003 |
| 0.05 | 1000 classes | 161 | 417 | 0.004 | 1000 | 0.0557 | 0.003 |
| 0.05 | 200 classes | 161 | 417 | 0.004 | 200 | 0.0387 | 0.003 |
| 0.05 | 40 classes | 161 | 417 | 0.004 | 40 | 0.0097 | 0.004 |

## 4. Results

**Definitions.**
- A *root* is an act of observation with its own noise and its own mechanism.
- The *lineage* lambda(x) of any representation, conclusion or message x is the set of roots it depends on.
- Two conclusions have *independent origin* if their lineages are disjoint.
- Agent i has *independent corrective capacity* for j on a dimension class D if lambda(i) and lambda(j) are disjoint and lambda(i) contains a root whose mechanism is declared to cover D.

**Theorem 2 (what must survive compression; tight).** Suppose each agent must carry a label from which, for any pair, independent origin can be decided without further communication. Then:
- in the worst case, labels need Omega(s) bits with shared randomness and bounded error, and Omega(s log(N/s)) bits deterministically;
- a sorted list of root identifiers achieves O(s log N).

*Proof.* Deciding disjointness from two labels is a one-round protocol for set disjointness on s-subsets of an N-element universe, which has the stated lower bounds. ∎

**Theorem 3 (compositional validity).** A family of labels stays sound, never certifying independence falsely, through any sequence of compression, communication, learning and authority changes, if and only if every operation produces a label that contains the join of its inputs' labels in the label lattice.
- Any operation whose label omits a root that its output depends on can create a false certificate.
- An authority change that declassifies (removes roots from a label) must itself be recorded as a root, or soundness fails.

*Proof.* Sufficiency by induction on the derivation, since lineage is monotone under union. Necessity: take two outputs that share the omitted root. ∎

The simulation shows the failure. A 1% forgetting rate gave 2.5% false certificates of independence when nearly all pairs were truly dependent.

Enforcing the condition must happen outside the agents being certified. Two established ways to do so:
- information-flow control, where labels are attached and propagated by the runtime;
- proof-carrying data, where each step carries a short proof that its label was propagated correctly.

**Theorem 4 (sound compression).** Let sigma map lineages to summaries, with a merge operator for composition. sigma is a sound, compositional certificate of independence if and only if:
- sigma(A union B) = merge(sigma(A), sigma(B));
- "the summaries of A and B are disjoint" implies A and B are disjoint.

**Examples.**
- *Sound:* class coarsening (any map of roots to classes, extended to sets) and Bloom filters (bitwise OR).
- *Unsound:* MinHash. It can miss a shared root and so certify falsely.

For sound summaries, size trades only against false "dependent". A Bloom filter for lineages of size s with false-dependence rate delta needs on the order of k^2 s^2 / delta bits. That is worse than listing the roots, which is O(s log N), whenever lineages are small. Coarsening to g classes gives size g, and false dependence that grows as g falls.

**Proposition 5 (independent corrective capacity versus statistical independence).**
- Statistical dependence between two agents' outputs is neither necessary nor sufficient for shared origin. Outputs from disjoint lineages are correlated because they track the same reality; outputs from a shared blind ancestor plus independent noise can be conditionally independent on the evaluation distribution.
- Independent corrective capacity is certifiable from lineage and declared mechanism coverage. Coverage of undeclared dimensions is not certifiable at all, by the no-certification theorem.
- Mechanism classes are therefore the right coarsening. Two roots of the same mechanism share its blind spots, so treating them as one class is conservative in exactly the way that matters.

## 5. Comparison

| Field | Established result | Here |
|---|---|---|
| Causal inference | causal structure is not identifiable from an observational law | Theorem 1 |
| Database provenance (lineage; provenance semirings) | lineage is the coarsest provenance that supports "which inputs" queries | the certificate; Theorem 2 says it is also necessary |
| Information-flow security (Denning; decentralised information-flow control) | lattice labels, join on combination, declassification as the trusted exception | Theorem 3; declassification must be recorded |
| Distributed consensus (Byzantine fault tolerance) | guarantees assume independent failures | the lineage certificate is what licenses counting agreeing replicas as independent |
| Correlated evidence aggregation (Condorcet with correlation; double counting; covariance intersection) | correlation breaks naive aggregation; conservative fusion under unknown correlation | lineage-aware aggregation counts each root once; covariance intersection is the conservative fallback when lineage is lost |
| Proof-carrying data | succinct proofs that each step of a distributed computation obeyed a local rule | an enforcement route for Theorem 3 |
| Sketches (Bloom; MinHash; mergeable summaries) | small mergeable set summaries | Theorem 4 says which directions of error are admissible |
| Communication complexity (set disjointness) | linear lower bounds | Theorem 2 |

## 6. For Contradish and CAI

- **Contradish:** independent authority should carry a lineage label for every decision and record. The label records which observations and which authorities it ultimately rests on. Agreement among authorities should count as independent corroboration only when their labels are disjoint, at the granularity of mechanism classes. Every transformation, including memory compaction, delegation and rule changes, must propagate labels by join. Declassification must be recorded as an event with its own lineage. The certificate is small (one class set per record) and is checkable by a party other than the agent.
- **CAI:** compression that drops lineage turns agreement among descendants into an unverifiable signal. The minimal diagnostic information to keep is the lineage set, coarsened conservatively, not the full history.

## 7. Limits and negative findings

1. Certification is only as good as the declared mechanism classes. Blind spots shared across declared-different mechanisms cannot be certified away.
2. Under heavy merging almost nothing remains independent, so the certificate mostly reports dependence.
3. The Bloom size estimate is order-of-magnitude.
4. All results are assembled from known theory.
5. Nothing here is about subjective love.
