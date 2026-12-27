# Recipient capability under truthful state transformation

Date: 2026-12-27. Public. Offline and exact. No model calls or paid calls were made, and no feature was built. The mechanism gate stays closed. Every PASS line below comes from:

    python3 -I research/recipient-capability/capability_checks.py   # -> results/capability_checks.txt

Independent verification, and the corrections it produced, are in `VERIFICATION.md`.

## The question, and the answer

Can two transformations preserve the same semantic information, authority, truthfulness and immediate task performance, yet leave the recipient with different trajectories of independent capability after the transforming intelligence is withdrawn?

**Not for a well-specified Bayesian recipient in a stationary environment. Yes for recipients that are resource-bounded, misspecified or facing a changing environment, and for memory-bounded recipients the separation is exponential and unconditional.** Established theory settles both halves, so this is a negative originality result, like the last two. Section 5 gives the narrowest open problem that remains.

1. **Bayesian closure (classical; section 2).** It applies to a recipient that is:
   - Bayes-optimal with a correct prior;
   - unbounded in memory and computation, and does not forget;
   - in a stationary environment, with future data conditionally independent given the state.

   For that recipient, the post-withdrawal loss trajectory, in distribution, is a function of its posterior. Truthful information never raises the *expected* future loss, averaged over states under that prior (Blackwell 1953). It can raise the loss for a particular realized state, and it can raise it outright under a misspecified prior. Items 3 and 4 of the request therefore concern bounded, misspecified or non-stationary recipients.
2. **Recipients outside that scope can separate.** Each row below holds truthfulness and immediate performance fixed and changes the form of the transformation:

| Recipient | Transformation A | Transformation B | After withdrawal | Standing |
|---|---|---|---|---|
| Learns only from its own wrong attempts | gives the answer | lets it attempt, corrects before acting | A 0.500, B 1.000 (R2, parities, n = 5) | true by definition of the learner; a passive Bayesian learns fully from A (R2). The gap is the learning rule's. Related: testing and generation effects (Roediger and Karpicke 2006) |
| Applies what it learned in the coordinates it was given | presents cases in the transformer's invertible encoding (same information) | presents raw evidence | A: exactly 1/2 unless the encoding fixes the concept; mean 0.531 against a theoretical 8/15 (R3) | requires a recipient that does not know the encoding |
| Memory between about n + log n and n²/25 bits | answers on random cases | adds, for one case, its n radius-1 counterfactual labels | A: cannot learn the parity except with probability 2^−Ω(n) unless it sees exponentially many examples (Raz); B: done after one case with n bits (R4) | unconditional; section 3 |
| Polynomial time | answers on random cases | adds O(log n)-local counterfactual labels | B learns poly-size decision trees in polynomial time under product distributions (Awasthi, Feldman and Kanade 2013) | **no separation known**: whether A suffices is open; section 5 |

3. **Compressor-benefit versus recipient-benefit.**
   - A transformer minimizing its own cost, subject to present performance, sends the answer. Calling this the rate-distortion optimum is heuristic and not proved here.
   - A recipient-benefiting transformation adds content whose value lies only after withdrawal: an attempt protocol, local explanations, a basis.
   - The two coincide for the Bayesian of item 1, for which answers are already data. They separate for the recipients of item 2. What tells them apart is what persists after withdrawal, never present performance.
4. **Repeated truthful transformation can increase dependence** without removing information, restricting options or changing permissions, for recipients outside item 1's scope. There are two exact witnesses:
   - practice displacement (R2, and the decay models in `../deliberation-capacity/`, section 5);
   - representational co-adaptation (R3).
5. **Capability is not present performance.** Two states can predict identically on every input and still differ in what they can learn after a change of task (R6). R6 does *not* bear on semantic invariance, because its states hold different information. Its effect also needs a change of target and a learner that cannot recover once its hypotheses run out.

   Item 2's rows are the witnesses that semantic content does not determine capability.
6. **Correction: a per-decision certificate is not necessary for compression to raise independent agency.** The earlier note (`../deliberation-capacity/`, section 4) assumed the recipient's knowledge was fixed.

   Teaching changes the recipient. A taught structure (which k of n bits matter) lets each later case be decided by reading k ≤ B < n bits, with no per-decision certificate. Verification is not abolished. It becomes **amortized, after-the-fact testing of the one taught claim** against observed outcomes.

   With independent, uniformly random cases, a false teaching survives t outcomes with probability exactly 2⁻ᵗ, because any two distinct parities disagree on exactly half the cases (R5; 930 pairs, n = 5). In general the survival probability is (agreement rate)ᵗ. That is near 1 for a nearly correct false teaching, and it never falls if cases stay in the region where teaching and truth agree. Interactive proofs can also verify learned models (Goldwasser, Rothblum, Shafer and Yehudayoff 2021).

## 1. Prior art

DOIs were resolved through Crossref, and none of these papers was read in full.

| Area | Work |
|---|---|
| Algorithmic teaching | Goldman and Kearns 1995, [doi:10.1006/jcss.1995.1003](https://doi.org/10.1006/jcss.1995.1003) (not read in full); recursive teaching dimension (Zilles, Lange, Holte and Zinkevich, JMLR 2011; DOI not checked); Zhu, Liu and Lopes 2017, [doi:10.24963/ijcai.2017/502](https://doi.org/10.24963/ijcai.2017/502) (not read in full) |
| Pedagogical inference | Shafto, Goodman and Griffiths 2014, [doi:10.1016/j.cogpsych.2013.12.004](https://doi.org/10.1016/j.cogpsych.2013.12.004) (not read in full) |
| Benefit that persists after the teacher leaves | Vapnik and Vashist 2009, [doi:10.1016/j.neunet.2009.06.042](https://doi.org/10.1016/j.neunet.2009.06.042) (not read in full); Vapnik and Izmailov 2015, [doi:10.1007/978-3-319-17091-6_1](https://doi.org/10.1007/978-3-319-17091-6_1) (not read in full); Hinton, Vinyals and Dean 2015, distillation (arXiv:1503.02531, not checked) |
| Learning to learn | Baxter 2000, [doi:10.1613/jair.731](https://doi.org/10.1613/jair.731) (not read in full) |
| Bounded learners | Raz, FOCS 2016 / JACM 2018, [doi:10.1145/3186563](https://doi.org/10.1145/3186563) (not read in full); Kearns 1998, [doi:10.1145/293347.293351](https://doi.org/10.1145/293347.293351) (not read in full); Blum, Kalai and Wasserman 2003, [doi:10.1145/792538.792543](https://doi.org/10.1145/792538.792543) (not read in full); Xu et al. 2020, V-information (arXiv:2002.10689, not read in full) |
| Explanations as a learning primitive | Milli, Schmidt, Dragan and Hardt 2019, [doi:10.1145/3287560.3287562](https://doi.org/10.1145/3287560.3287562) (not read in full); Awasthi, Feldman and Kanade 2013, COLT, PMLR 30:398–431 (not read in full); Bary-Weisberg, Daniely and Shalev-Shwartz, arXiv:1603.03714 (not read in full) |
| Explanation and compression | Mitchell, Keller and Kedar-Cabelli 1986, [doi:10.1007/BF00116250](https://doi.org/10.1007/BF00116250) (not read in full); Chater and Vitányi 2003, [doi:10.1016/S1364-6613(02)00005-0](https://doi.org/10.1016/S1364-6613%2802%2900005-0) (not read in full); Lombrozo 2006, [doi:10.1016/j.tics.2006.08.004](https://doi.org/10.1016/j.tics.2006.08.004) (not read in full) |
| Learning sciences | Chi et al. 1989, [doi:10.1207/s15516709cog1302_1](https://doi.org/10.1207/s15516709cog1302_1) (not read in full); Roediger and Karpicke 2006, [doi:10.1111/j.1467-9280.2006.01693.x](https://doi.org/10.1111/j.1467-9280.2006.01693.x) (not read in full); Kalyuga et al. 2003, [doi:10.1207/S15326985EP3801_4](https://doi.org/10.1207/S15326985EP3801_4) (not read in full); Bastani et al. 2025 (see `../agency-preservation/`) |
| Comparison of experiments; testing | Blackwell 1953, [doi:10.1214/aoms/1177729032](https://doi.org/10.1214/aoms/1177729032) (not read in full); Goldreich, Goldwasser and Ron 1998, [doi:10.1145/285055.285060](https://doi.org/10.1145/285055.285060) (not read in full); Goldwasser, Rothblum, Shafer and Yehudayoff, ITCS 2021 (DOI not checked) |
| Empowerment | Klyubin et al. 2005; Du et al. 2020 (both in `../agency-preservation/`) |

## 2. Bayesian closure

**Proposition (classical).** Assume the recipient:
- holds a correct prior;
- has unbounded memory and computation and does not forget;
- acts Bayes-optimally for a fixed loss;
- faces future data that are conditionally independent given the state, in a stationary environment.

Then its expected loss at each future round after withdrawal is a function of its posterior at withdrawal. Equal posteriors give equal trajectories, in distribution. Truthful information, meaning a message produced from the true state by a known channel, never raises the expected future loss averaged over states (Blackwell).

**Limits of the guarantee.**
- It is ex ante: a particular realized state can be made worse off.
- It fails under a misspecified prior. The verifier found a truthful message raising the true expected loss in 156 of 2,000 random misspecified cases, and some fixed state worse off in 601 of 2,000 correctly specified ones.
- R1 checks the guaranteed part on 300 random environments: relabelled messages give identical trajectories, and informative messages never do worse than a constant one.

## 3. Memory-bounded recipients: an unconditional separation from Raz

**Claim.** Let the recipient be a streaming learner whose memory lies between about n + log n bits and n²/25 bits, and let tasks be parities on {0,1}ⁿ.

- **Transformation A** truthfully answers each task (x, a·x) on random x. By Raz's theorem, the recipient cannot learn a, except with probability 2^−Ω(n), before it has seen exponentially many examples. This holds during assistance and after withdrawal.
- **Transformation B** answers equally truthfully, and for one case adds the n counterfactual labels f(x ⊕ eᵢ). Since f(x) ⊕ f(x ⊕ eᵢ) = aᵢ, the recipient obtains a after one case. It needs to store only f(x), the index i and n accumulator bits (R4).
- With O(n²) memory the separation disappears: Gaussian elimination needs O(n) examples.

**Accounting.**
- B's extra labels are local membership queries, outside Raz's random-example model, and that difference is what the separation consists of.
- A and B carry the same Shannon information about a only cumulatively, once A has answered on n linearly independent x. Per round, B discloses n + 1 labels where A discloses one.
- The constants above are as recalled from Raz's paper and were not re-checked.
- R4 illustrates the gap with one simple small-memory learner: a mean of 1,108 labelled examples at n = 10 over 20 trials, an illustration of roughly 2ⁿ. Raz's theorem is what covers every learner.

This corollary of Raz is immediate. I have not found it stated, which is not evidence that it is unstated.

## 4. What preserving capability requires beyond semantic invariance

**A sufficient invariant.** A transformation preserves a recipient's capability trajectory on every future data stream if it maps the recipient's state to an observationally equivalent one under the recipient's own learning rule. This is the analogue, for learner states, of Nerode-style indistinguishability. That condition is necessary only for identical trajectories on every stream; preserving capability in expectation needs less.

For a Bayes recipient, equal posteriors imply observational equivalence, and different posteriors can also be equivalent. For other recipients, semantic content does not determine the class (item 2's rows).

**Who sets the constraint.** The binding constraint depends on the recipient's learning rule and resources, which the transformer may not know. Teaching several learners at once has known complexity results (Zhu, Liu and Lopes 2017). The expertise reversal effect is the empirical counterpart: a presentation that helps one learner can hinder another.

## 5. The precise unresolved problem

Local counterfactual explanations of individual decisions let the recipient query the concept near real cases. That is the local membership query model of Awasthi, Feldman and Kanade (2013). Their reported results:
- poly-size decision trees are learnable in polynomial time under product distributions with O(log n)-local queries;
- poly-size DNF is learnable under the uniform distribution in time n^{O(log log n)}.

Both classes are open from random examples alone; the best known algorithms there are quasi-polynomial.

Two further points bound the problem:
- **Artificial classes are easy to separate.** Under a one-way function, one can pair the labels at x and x ⊕ eₙ so that their XOR encodes key bits while single examples look pseudorandom. The question therefore has content only for *natural* classes.
- **A natural candidate.** Juntas on log n variables are learnable in polynomial time from 1-local queries under the uniform distribution: flip each bit, and a relevant variable is sensitive with probability at least 1/n. Learning them from random examples in polynomial time is a famous open problem (the junta problem). Jackson's Harmonic Sieve, which learns DNF under the uniform distribution in polynomial time with *non-local* queries, marks the other boundary.

For polynomial-time recipients and local explanations, the question of this note therefore contains the following problem as an instance:

> **Open problem.** Under the uniform distribution on {0,1}ⁿ, is there a natural concept class that is polynomial-time learnable from O(log n)-local membership queries but not from random labelled examples, under a standard assumption? An unconditional separation would need complexity lower bounds currently out of reach. The most natural candidates are log n-juntas and poly-size decision trees, both conditional on the hardness of the junta problem. A related open question is whether poly-size DNF is polynomial-time learnable from O(log n)-local queries under the uniform distribution; Awasthi, Feldman and Kanade report n^{O(log log n)}.

The details of the Awasthi, Feldman and Kanade results above come from their abstract and from search results, and the junta remarks are standard. Whether either part of the problem has moved since the 2016 follow-up was not checked beyond a web search.

## 6. Limits

- The recipients in R2–R6 are idealized, each chosen to isolate one mechanism. Whether AI assistance moves people along these trajectories is empirical and is not answered here (see Bastani et al. 2025).
- "Truthful" means every statement is true. It says nothing about selection, meaning which true statements are given, and selection is the lever in R2–R4.
- No originality is claimed. Section 3 rests entirely on Raz's theorem, which was not re-proved.

## Corrections (2026-12-27, after `../transformation-dependence/`)

1. **Section 3 and the memory row of item 2's table.** These called A and B transformations that preserve the same content and differ only in form. They are not.
   - Round for round, B is **information enrichment**: one case with its n counterfactual labels gives n bits, where a random labelled example gives at most 1.
   - At matched information (A given n random examples, conditioned on linear independence), the separation survives, with Raz's bound divided by the conditioning probability, which is at least 0.2888 for every n. It is then a **selection** effect: which true facts are chosen. This is a statement for large n; Raz's memory window is empty for n ≤ about 29.
   - Neither comparison is a pure re-encoding. In this note, R3 is the only witness of representation alone.
2. **Section 5 (clarification).** Log n-juntas, and decision trees, are candidate separations only for worst-case distributions such as the uniform; Kalai, Samorodnitsky and Teng (FOCS 2009) learn decision trees from random examples under smoothed product distributions. Chandrasekaran and Klivans (NeurIPS 2025) learn O(log n)-juntas in polynomial time from random examples under smoothed Markov random fields, generalizing Kalai and Teng's result for smoothed product distributions. Contradish does not pursue the junta problem.
