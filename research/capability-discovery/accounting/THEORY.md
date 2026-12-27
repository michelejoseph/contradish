# Can a discovery system lower both its discovery cost and its dependence on outside information?

Part of the offline accounting study. Public. Exploratory theory, not empirical confirmation.

Every result carries a label:
- **known**, with a citation;
- **composition**, known inequalities combined in an elementary way;
- **not found in search**;
- **conditional**, true only under a stated assumption.

No universal law, originality or empirical support is claimed. Checks are in `theory_checks.py`, with output in `theory_checks_output.txt`, and the independent verification is recorded in `VERIFICATION.md`.

## 1. Definitions

**Rounds and targets.** In round k = 1, 2, … the system must find a verified principle R_k, a value in a finite set 𝒳_k. The targets form a random sequence with joint law μ, the **task stream**. In the basic model μ is fixed before the system starts and does not react to it; section 6 treats streams that do react.

**What the system holds.** Before round k it holds a state L_k (a library, prior, model or code). L_k may depend on:
- earlier targets, since the system learns each R_j once it has found it;
- earlier verifier answers;
- earlier outside information;
- the system's own randomness Z, which is independent of μ.

*Corrected after verification:* L_k is **everything** the system holds at the start of round k, including any random bits it will use in round k. Alternatively, the randomness used within a round must be fresh, meaning independent of R_k given L_k and the advice. Without this, a system that keeps information outside L_k can break T1.

**Two channels from outside.** In round k:
- **Verifier.** The system submits candidates to a verifier, which answers only whether a candidate equals R_k. A round ends with a "yes".
- **Advice.** An informed party, which may know R_k, the whole stream and the system's state, sends a string A_k from a prefix-free set. Any human hint, curated example, edit, selection or intervention that carries content is modelled as advice. *Corrected after verification:* A_k is a single string delivered before the round's first query. Its timing carries no information beyond its content; otherwise the arrival time of even a 1-bit message could name the target.

**(A) Marginal discovery cost.** C_k is the number of verifier queries in round k. Computation is treated separately in section 5. Checking a candidate is the unit of cost; the accounting framework in `ACCOUNTING.md` turns this into compute.

**(B) Marginal external dependence.** I_k = E|A_k| is the expected length, in bits, of the advice received in round k. It is a count of bits supplied from outside, not an autonomy score. Because A_k is prefix-free, I_k ≥ H(A_k) ≥ I(R_k ; A_k | L_k). Cumulative dependence up to round k is Σ_{j≤k} I_j.

**Representation size.** S_k is the length in bits of the state L_k.

## 2. Counterexamples first

| Case | What happens | What it shows |
|---|---|---|
| **CE1** Deterministic, known stream (R_k is the k-th prime; μ known; computation unlimited) | cost 1 and no advice from round 1 | lowering (A) and (B) together can be trivial when the stream has no uncertainty; the stream's designer supplied all the information |
| **CE2** Independent uniform targets over 2^n values | no state helps (no free lunch); only advice lowers cost, at about one bit per halving | (A) and (B) can be in strict tradeoff |
| **CE3** R_k = f⁻¹(R_{k−1}) for a one-way permutation f | H(R_k \| R_{<k}) = 0, yet a polynomial-time system needs superpolynomial work, if one-way **permutations** exist (an assumption stronger than one-way functions; corrected) | information-theoretic bounds say nothing about computation; (A) and (B) separate once computation is counted (**conditional**) |
| **CE4** A curriculum whose designer picks each next task after seeing the system's state | measured advice can be zero while the designer supplies information through the choice of task | external dependence is ill-defined unless reactive task choice is counted as advice (section 6) |
| **CE5** Unverified answers allowed with error ε | queries and advice can both fall at the price of correctness (Fano-type tradeoff) | correctness has to be fixed before (A) and (B) are compared |

## 3. Results

**T1, one round (composition: Massey 1994 plus standard entropy inequalities).** For any system and any round k,

log₂ E[C_k] + I_k ≥ H(R_k | L_k) − 2.

*Proof.* Massey's guessing inequality ([Massey 1994](https://doi.org/10.1109/ISIT.1994.394764) (not read in full)) gives E[G] ≥ 2^{H−2} + 1 for H ≥ 2. Hence E[G] ≥ 2^{H−2} for every H, because E[G] ≥ 1 > 2^{H−2} when H < 2. Apply this conditionally on L_k = l and A_k = a. Since 2^x is convex, Jensen's inequality gives E[C_k] ≥ 2^{H(R_k | L_k, A_k) − 2}. Finally, H(R_k | L_k, A_k) ≥ H(R_k | L_k) − H(A_k | L_k) ≥ H(R_k | L_k) − E|A_k|, the last step because a prefix-free code's expected length is at least its entropy. ∎

**Reading** (corrected after verification). Each bit of advice lowers the **lower bound** on log₂ cost by at most one. It does **not** follow that each bit can at most halve the actual cost. The verifier gave a counterexample: a target that is 0 with probability 0.99 and otherwise uniform over 2^40 values. There, advice averaging 1.40 bits cuts expected cost by a factor of about 5.5 × 10^9, because Shannon entropy can sit far below the guessing cost of a skewed distribution. A state lowers the bound only by lowering H(R_k | L_k). The bound is within 2 bits of tight **for uniform targets** (checked). For skewed targets it can be loose by much more.

**T2, where the state's information comes from (composition: data processing).** Because L_k is a function of the earlier targets, the earlier advice and Z, with Z independent of μ,

H(R_k | L_k) ≥ H(R_k | R_{<k}) − Σ_{j<k} I_j,

and so

log₂ E[C_k] + Σ_{j≤k} I_j ≥ H(R_k | R_{<k}) − 2.

*Proof.* Conditioning on more cannot raise entropy, so H(R_k | L_k) ≥ H(R_k | R_{<k}, A_{<k}, Z). Then H(R_k | R_{<k}, A_{<k}, Z) ≥ H(R_k | R_{<k}, Z) − H(A_{<k} | R_{<k}, Z) ≥ H(R_k | R_{<k}) − Σ_{j<k} E|A_j|, using that Z is independent of the stream and that each A_j is prefix-free. Combine with T1. ∎

**Reading** (corrected after verification). The first version said that lowering (A) and (B) to arbitrarily small levels requires H(R_k | R_{<k}) → 0. That does not follow from T2:
- T2 charges **cumulative** advice, so a finite amount sent early, which could describe much of the future stream, satisfies it in every later round;
- because of the −2, cost 1 with no advice forces only H(R_k | R_{<k}) ≤ 2 + Σ_{j<k} I_j, not → 0.

The statement that does follow is the summed form below. Levin's conservation inequalities are the algorithmic counterpart of the data-processing step: computation cannot create information about an external sequence ([Levin 1984](https://doi.org/10.1016/S0019-9958(84)80060-1) (not read in full)).

**T2′, summed over rounds (composition; added after verification).** For any K,

Σ_{k≤K} (log₂ E[C_k] + I_k) ≥ H(R_1, …, R_K) − 2K.

*Proof.* By T1's argument, log₂ E[C_k] ≥ H(R_k | L_k, A_k) − 2. Since L_k is a function of (R_{<k}, A_{<k}, Z), H(R_k | L_k, A_k) ≥ H(R_k | R_{<k}, A_{≤k}, Z) ≥ H(R_k | R_{<k}, A_{≤K}, Z), because conditioning on more cannot raise entropy. Summing and applying the chain rule gives Σ_k H(R_k | R_{<k}, A_{≤K}, Z) = H(R_{1..K} | A_{≤K}, Z) ≥ H(R_{1..K} | Z) − H(A_{≤K}) ≥ H(R_{1..K}) − Σ_k E|A_k|. The last step uses that Z is independent of the stream and that the advice strings are prefix-free; the concatenation of prefix-free strings is uniquely decodable, so its entropy is at most its expected length. ∎

**Reading of T2′.** Averaged over rounds, log-cost plus advice is at least H(R_{1..K})/K − 2. For a stationary stream this tends to the entropy rate h minus 2. No system can keep both its per-round log-cost and its per-round advice, on average, below about h − 2, wherever in time the advice is sent. When h ≤ 2 the bound is vacuous. The constant 2 comes from Massey's inequality and is loose.

**T3, cost, advice and representation size (composition).** Here S_k is the length of a fixed-length state, or more generally log₂ of the number of possible states, or the expected length of a **prefix-free** state. *Corrected after verification:* if S_k were the expected length of an arbitrary variable-length state, a one-to-one code could violate T3, by 1.53 bits in the verifier's example. Since H(R_k | L_k) ≥ H(R_k) − H(L_k) ≥ H(R_k) − S_k,

log₂ E[C_k] + I_k + S_k ≥ H(R_k) − 2.

**Reading.** Cheap discovery without advice needs a representation at least as large, in bits, as the uncertainty it removes. In this model, cost, outside dependence and representation complexity trade off against each other, with the target's unconditional entropy as the floor.

**T4, diminishing returns as a property of the stream (known identity, applied).** For a stationary stream with entropy rate h, the conditional entropies h_k = H(R_k | R_{<k}) fall to h, and Σ_k (h_k − h) equals the **excess entropy** E, the total predictable information ([Crutchfield and Feldman 2003](https://doi.org/10.1063/1.1530990) (not read in full); see also predictive information in [Bialek, Nemenman and Tishby 2001](https://doi.org/10.1162/089976601753195969) (not read in full)).

Corrected after verification:
- **Total improvement.** The successive improvements of the conditional entropy, h_k − h_{k+1}, telescope to exactly **H(R_1) − h**, which can be strictly less than E (0.5256 against 0.5403 in the verifier's second-order Markov example). On a finite alphabet this total is at most log₂ |𝒳|, so the improvements must shrink towards zero. **In this information sense, diminishing returns are forced on every stationary stream over a fixed finite alphabet, whether E is finite or not.**
- **What E measures** is the cumulative excess of the bound over its floor, Σ_k (h_k − h): a regret, not whether returns diminish.
- **Withdrawn.** The first version claimed that streams with divergent predictive information avoid diminishing returns. That is wrong for finite alphabets. In the verifier's Laplace-mixture example, E diverges logarithmically while the total improvement is 0.279 bits and the steps fall like 1/k².
- **What can avoid it.** Escaping diminishing returns in this sense requires leaving the stationary fixed-alphabet setting, for example targets whose alphabet and entropy grow with k. That is the information-theoretic counterpart of P4's non-stationarity condition in `MATH.md`.

**Caution.** T4 concerns the lower bound. Actual costs are bounded above, for a Bayes-optimal searcher with unlimited computation, by a Rényi-entropy quantity (Arikan's guessing bounds, [Arikan 1996](https://doi.org/10.1109/18.481781) (not read in full)). The gap between the two can be large for skewed distributions.

**Consistency with the curriculum of `MATH.md`, P3.** If target k is a uniformly random ordered pair of the m = b + k − 1 items held, then H(R_k | R_{<k}) = 2 log₂ m. T2 with no advice gives E[C_k] ≥ m²/4. Pair search attains (m² + 1)/2, within a factor of about 2 (checked). So T2 explains why P3's adaptive cost had to grow polynomially, not shrink.

## 4. Tradeoffs and their assumptions

| Quantity | Enters as | Assumption that makes the result trivial | Assumption that makes it unprovable or meaningless |
|---|---|---|---|
| Correctness | fixed at 1 (verified discovery) | errors allowed: cost and advice can both drop (CE5) | none |
| Task difficulty | H(R_k \| R_{<k}) | a deterministic known stream: both go to zero (CE1) | none |
| Representation complexity | S_k in T3 | unbounded memory together with knowledge of μ | none |
| Computation | not in T1–T4 | computation free | computation counted for unrestricted polynomial-time systems, with efficiently verifiable targets: unconditional superpolynomial lower bounds would separate P from NP (CE3). Unconditional bounds do exist in black-box or restricted models; T1 is itself a query-model bound (corrected) |
| External information | I_k | unbounded advice: cost 1 | reactive task choice not counted as advice (CE4) |

## 5. Computation

T1–T4 count verifier queries and bits. They are silent about computation, as CE3 shows. A computational version would replace entropy by time-bounded description length (Levin's Kt) and would need assumptions such as the existence of one-way functions, or of hard learning problems for streams whose optimal prediction is computationally hard. Without such assumptions, no superpolynomial computational tradeoff for efficiently verifiable targets can currently be proved against unrestricted polynomial-time systems, since one would separate P from NP. In black-box, query or other restricted models, unconditional bounds are possible; T1–T3 are examples. This section is a statement of limits, not a result.

## 6. Reactive streams and curricula

If whoever picks the tasks can see the system's state, the choice of R_k can transmit information. To keep (B) well-defined, such choices must be counted as advice. **A proposal, not a proved result** (labelled after verification): charge, for each round, the bits needed to describe the choice of task given what a non-reactive stream would have chosen. Whether T1 and T2 then hold with I_k including those bits has not been proved here. Otherwise a system could appear self-sufficient while its curriculum designer does the discovering, as CE4 shows.

## 7. Related work and where this sits

- **Guessing with help from an informed party** is the closest prior work to T1, and was missing from the first version (pointed out by the verifier). [Weinberger and Shayevitz 2019](https://doi.org/10.3390/e22010039) (not read in full) study how much one bit from a helper who observes the target through a channel can reduce guessing moments. A follow-up, "Guessing with a Boolean helper", extends this (not read; not cited further). T1 is a coarse, entropy-based relative of that line of work.
- **Advice complexity of online algorithms** studies the same kind of tradeoff, between bits of advice from an oracle that knows the input and achievable performance ([Böckenhauer et al. 2009](https://doi.org/10.1007/978-3-642-10631-6_35) (not read in full); [Emek et al. 2011](https://doi.org/10.1016/j.tcs.2010.08.007) (not read in full); survey [Boyar et al. 2017](https://doi.org/10.1145/3056461) (not read in full)). T1 is an advice-complexity statement for verifier search.
- **Teaching dimension** counts the examples a helpful teacher must supply ([Goldman and Kearns 1995](https://doi.org/10.1006/jcss.1995.1003) (not read in full)). It is another measure of outside information.
- **Learning inductive bias across tasks** bounds how meta-training lowers per-task sample cost ([Baxter 2000](https://doi.org/10.1613/jair.731) (not read in full)). It is a learning-theoretic analogue of lowering (A) without advice.
- **Proof complexity.** Lemmas and stronger axioms can shorten proofs enormously (Gödel's speed-up phenomenon and the cost of cut elimination). That is a reminder that savings in using an acquired principle can be unbounded while the cost of finding it is not counted. Not cited to a specific source here, because it was not checked.
- **Recursive self-improvement.** Gödel machines and OOPS (see `AUDIT.md`) account for costs by construction but do not separate outside information.

**Search for prior statements.** I searched for statements of T1–T3 in this combined form: a guessing bound with advice and a library, a cumulative advice term, and representation size. T1 and T3 follow in a few lines from Massey's inequality and standard entropy facts, and would surprise no information theorist; they are **compositions**, and I found no source that states them in this setting, but their ingredients are textbook. T4 is the known excess-entropy identity applied to a lower bound. Nothing here is claimed as new.

## 8. What this does and does not answer

- **Answered, within the model** (corrected after verification):
  - Averaged over rounds, log-cost plus advice cannot fall below the stream's entropy per round minus 2 (T2′). That is a lower bound, not a characterization: whether a system attains it is not addressed.
  - On a stationary stream over a fixed finite alphabet, the improvement of the per-round bound is summable, so diminishing returns are forced in this information sense (T4). Escaping them needs targets whose entropy grows.
  - Cost, dependence and representation size trade off against each other, with a floor set by the target's entropy (T3).
- **Not answered:** anything about computation (section 5); about how fast real systems approach these bounds; or about real task streams, whose entropies are unknown. The model counts verifier queries, not the compute per query that `ACCOUNTING.md` tracks.
