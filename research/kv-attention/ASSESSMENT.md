# Can a different computational operation beat attention's memory limits? Assessment of four papers (working note, 2026-12-24; published openly 2026-12-26)

**Verdict: abandon the candidate.** The impossibility results that matter here are information-theoretic: they bound the number of bits of any memory that supports the required answers. So they bind every architecture, whether attention, retrieval, recurrent memory, a state-space model or a "dynamic basis of reusable computations", that must answer unforeseen queries able to sharply retrieve individual past items. Every proven escape uses one of three things:
- knowledge of the future-query distribution;
- structure in the data (bounded norms, low dimension, clusterability);
- a weaker task.

Each has already been worked out, close to tight, by the authors below. The open technical problems they state are real, but we have no credible approach that these groups have not already exhausted. Closure caching is not a candidate either: its guarantees rest on exact linear span, while softmax retrieval is a nonlinear, temperature-dependent kernel.

**Reading.** All four papers were obtained in full text from arXiv. I read the abstracts, introductions, model definitions, every theorem statement with its assumptions, and the open-problems, limitations and conclusion sections. I did not check proofs line by line.

## 1. The precise assumptions behind each result

**1. Haris and Onak, "Compression Barriers in Autoregressive Transformers"** ([arXiv 2502.15955](https://arxiv.org/abs/2502.15955)).
- **The model.** The input is a stream of triples (q_i, k_i, v_i) in ℝ^d. After each triple the algorithm must output Attn(q_i, K_i, V_i).
- **Theorem 1.** For any η ∈ (0, 1) and d ≥ 2, outputting a (1 ± η) coordinate-wise multiplicative approximation at every step, with probability 9/10, needs Ω(d · min{n, e^d}) bits. So it needs Θ(nd) when d ≥ C log n.
- **Assumptions:**
  - **arbitrary keys and values:** the worst case over inputs;
  - **arbitrary queries:** these may be chosen to equal a nearly orthogonal key, through a Johnson-Lindenstrauss construction, so that the softmax becomes a near-Dirac spike on one stored token;
  - **multiplicative per-coordinate accuracy;**
  - **memory counted in bits of any algorithm:** the proof is a reduction from one-way INDEX.
- **Sparsity does not help.** The hard instance is extremely sparse (Corollary 16).
- **The low-dimensional regime.** For d = o(log n), Θ̃(d e^d) suffices and is necessary (SubGen with clusterability).
- **Time.** The time lower bound Ω(nd) holds only for non-adaptive algorithms, those that fix their access pattern in advance (Theorems 2 and 19).

**2. Chen, Feng, Indyk, Kapralov, Kochetkova and Prokhorov, "Towards Tight Bounds for Streaming Attention"** ([arXiv 2606.07205](https://arxiv.org/abs/2606.07205)).
- **The task.** Output ẑ with ‖ẑ − Attn(K, q, V)‖₂ ≤ ε ‖softmax(K, q)‖₂ ‖V‖_F, for every query q.
- **The assumptions:**
  - ‖k‖, ‖q‖ ≤ r, where r is the inverse temperature;
  - log n ≤ d ≤ log^a n;
  - n^{−100} ≤ ε ≤ 1/2.
- **Result for d = log^a n:** space is (1/ε)^{1 − 1/a + o(1)} up to polylogarithmic factors, and this is tight for a > 2.
- **Result in r:** space is e^{r²(1 + o(1))}/ε, and this is tight when n^{Ω(1)} ≤ e^{r²} ≤ √n.
- **Methods:**
  - the upper bounds combine discrepancy coresets, the polynomial method and space partitioning;
  - the lower bounds are a new INDEX-with-side-information technique, valid for any data structure.
- **Open problems they state:**
  - adversarially robust (adaptive) streaming attention, where tokens are produced by feedback from earlier outputs;
  - Gaussian kernel density estimation with 1/ε dependence beyond smooth kernels.

**3. Haverbeck, Amo Alonso, Posada-Moreno, Trimpe and Pavone, "The risk of KV cache compression"** ([arXiv 2607.01520](https://arxiv.org/abs/2607.01520); NeurIPS 2026).
- **The compressor class.** A compressor maps the context measure to a K-atomic measure: K reweighted key-value pairs, consumed by the same softmax attention (Definition 3.5). Risk is the mean squared error under a future-query distribution ν (Definition 3.7).
- **Sharpness assumption (Assumption 4.1).** The key and query balls must have radius at least about d^{1/4} √(log K), so that attention can single out one token among K. Also d_k, d_v ≥ 10 log K.
- **The results:**
  - with ν known, the risk is about tail_{K/3}(Σ_{P,ν})/K;
  - without ν, the risk is about tr(Σ_{P,ν})/K, which is the rate of plain random sampling;
  - both are tight (Theorems 4.6 and 4.7), with a sharp separation between the two.
- **The scope of the lower bounds.** They hold within atomic (token-reweighting) compressors.

**4. Devoto, Jeblick and Jégou, "Expected Attention"** ([arXiv 2510.00636](https://arxiv.org/abs/2510.00636)).
- **No impossibility result.** It is a training-free method.
- **The method.** It assumes Gaussian hidden states, hence Gaussian queries, and averages the RoPE matrix over the next T positions. It then computes the expected softmax weight of each cached pair in closed form and prunes the lowest.
- **Stated limitations:** it does not match trainable methods; compression ratios are set by hand; and the implementation is not optimized.

## 2. Can changing the operation itself escape these limits?

**For the hard case, no.** The Haris-Onak and Chen et al. lower bounds count bits in any memory state from which the required answers can be produced, so the operation that reads the memory is irrelevant.
- **Any architecture** whose memory must support adversarial, sharp, unforeseen queries over n stored items needs Ω(nd) bits. That covers recurrent, state-space, retrieval-augmented, hybrid architectures, and a dynamically maintained basis of reusable computations.
- **What the hard instance is.** It is an associative-recall task: the query picks out one stored item.
- **It is a limit on the task, not on attention.** The same counting argument is why fixed-state recurrent models fail at copying and recall, a gap cited in Expected Attention (Jelassi et al. 2024; Merrill et al. 2024).

**Every known escape changes an assumption:**

| Escape | Who exploited it | What it costs |
|---|---|---|
| Bounded temperature (r) or polylogarithmic dimension | Chen et al., with nearly tight bounds | Space e^{r²}/ε or (1/ε)^{1−1/a}. It cannot retrieve sharply. |
| Low dimension or clusterable keys | SubGen; Haris-Onak (tight) | Fails once d ≳ log n, where expressivity needs it |
| Knowledge of the future-query distribution | Haverbeck et al. (minimax-tight); Expected Attention (heuristic) | Fails on queries outside the assumed distribution, which are exactly the "unforeseen" ones |
| Non-atomic summaries (polynomial features, sketches) | Chen et al., through the polynomial method | Already inside their tight bounds |
| A weaker task (sliding window, sparsity patterns) | Haris-Onak (tight for sliding windows) | Loses access to the past outside the pattern |

**The cost accounting the request asked for:**
- **Approximation error:** the bounds are stated for each error model, multiplicative and additive.
- **Storage:** bits, against any representation.
- **Nonlinearity:** softmax sharpness is what drives the lower bounds.
- **Reconstruction and latency:** additional to these bounds. The Ω(nd) time bound covers only non-adaptive access.
- **Training:** irrelevant to the information bound. A learned basis is still a memory state.

**The conclusion.** For unforeseen queries capable of sharp retrieval, no architecture can be asymptotically more memory-efficient than storing the information those queries can extract. A "basis of reusable computations" helps only when the queries live in a low-dimensional family, which is an assumption already exploited, near-optimally, above.

## 3. The open technical problems these papers state, and whether we can attack them

**1. Adversarially robust streaming attention** (Chen et al.).
- **The problem.** Tokens are generated by feedback from the model's own outputs, so the stream adapts to the data structure's randomness.
- **Standard tools.** Robustification frameworks (sketch switching, differential-privacy-based robustness, adaptive-query KDE) are well known to these authors, who cite the relevant work.
- **Our approach: none.** Closure caching treats an oblivious adversary in an exact linear model and offers nothing specific.

**2. Gaussian kernel density estimation with 1/ε dependence beyond smooth kernels** (Chen et al.).
- **Our approach: none.** This is a discrepancy and space-partitioning question far from our tools.

**3. Time complexity of attention for adaptive algorithms.** Haris-Onak prove the Ω(nd) bound only for non-adaptive access.
- **Our approach: none.** We have none, and we did not verify whether this is open beyond their paper.

**4. Learning the future-query distribution online with guarantees.** This would connect Haverbeck's query-aware minimax rate to practice.
- **Not shown to be open.** We did not find it stated as an open problem.
- **It is also empirical.** It is largely an estimation and engineering question, already pursued by query-aware compression methods.

## 4. Decision

**The candidate is abandoned.** The claim that a dynamically evolving basis supports unforeseen queries more efficiently than attention is ruled out in the worst case by bounds that hold for any memory representation. In the structured regimes it is already covered by near-tight results.

**No open problem in this area is selected.** None comes with a credible approach of ours that the leading groups have not already exhausted.

**The follow-up survey.** The instruction to then investigate a different established open problem was answered by `OPEN_PROBLEMS_2026-12.md`. It examined five, and no problem there qualified either.

**What would change this decision:** a specific technical insight into problem 1 or 2 above. Analogy with our earlier mathematics would not.
