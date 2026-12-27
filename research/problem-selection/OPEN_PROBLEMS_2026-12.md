# Five open problems in computational intelligence, and whether we have an angle (working note, 2026-12-24; published openly 2026-12-26)

**The new method.** Start from problems that the current literature explicitly records as unresolved. For each, establish what the leading researchers have done, the precise obstacle, why existing approaches fail, what a genuinely new solution would be, and whether our mathematics (closure caching, and CAI) gives any nontrivial advantage. Select a problem only if it is demonstrably open and we have a concrete, non-forced angle. No synthetic demonstrations.

**The request was cut off.** It ended at "...remains unresolved and we have". I read it as "...and we have a concrete angle of attack".

**How the evidence was gathered.** Status checks were web searches run on 2026-12-24. Recent claimed resolutions are preprints and are labelled as such. None of the works below was read in full for this note, and a statement taken only from a search excerpt is marked as such.

## 0. Problems excluded because they were recently resolved or claimed resolved

| Problem | Status found |
|---|---|
| Matroid secretary conjecture (constant ratio for all matroids) | Resolved in September 2026: Singla, 4-competitive; Chan, Lin and Wang, ≈ 3.1462 ([arXiv 2609.17782](https://arxiv.org/abs/2609.17782)); Huang, e-probability-competitive ([arXiv 2609.30421](https://arxiv.org/abs/2609.30421)) |
| Deterministic k-server conjecture | Claimed proved: the work function algorithm is k-competitive ([arXiv 2609.15979](https://arxiv.org/abs/2609.15979); preprint) |
| Randomized k-server with ratio polylog(k) on every metric | The O(log k) conjecture was refuted by an Ω(log² k) lower bound ([Bubeck, Coester and Rabani 2023](https://doi.org/10.1145/3564246.3585132)). A polylog(k) upper bound is listed as a candidate result under review (search excerpt only). |
| Low-degree conjecture as a hardness criterion | Refuted, in its quasi-polynomial version (Buhai, Hsieh, Jain and Kothari, FOCS 2025) and its polynomial-time version ([arXiv 2607.20318](https://arxiv.org/abs/2607.20318)). The open question that remains is Problem 4 below. |

## Problem 1. The exact randomized competitive ratio of metrical task systems on the uniform metric

- **Accomplished.**
  - Borodin, Linial and Saks proved a lower bound of H_n and an upper bound of about 2H_n ([BLS 1992](https://doi.org/10.1145/146585.146588)).
  - Irani and Seiden improved this to H_n + O(√log n).
  - A regularization approach (Abernethy et al.) reached H_n + O(log log n) (search excerpts).
  - A 2024 paper still describes the ratio as known only to lie between H_n and 2H_n ([arXiv 2403.11267](https://arxiv.org/abs/2403.11267)). We found no claimed resolution of the exact value.
- **Obstacle.** Closing the additive gap above H_n requires an algorithm whose potential tracks the lower-bound adversary exactly at every work function, not only up to lower-order terms.
- **Why existing approaches fail.** Phase (marking) analyses lose a constant factor. Regularized algorithms pay an additive term from the mismatch between the regularizer and the adversary's structure.
- **A genuinely new solution** would be an H_n + o(1)-competitive algorithm, or a lower bound strictly above H_n + c for a constant c > 0.
- **Our advantage: none.** This is the problem closest to our mathematics, since we too work on the uniform metric and our equalizing adversary is of the same type as the H_n lower bound. But our exactness theory needs two things task systems lack:
  - costs that are 0 or ∞;
  - a product structure with uniform kills.

  General task vectors have neither, so the clock race does not apply.

## Problem 2. Randomized weighted k-server on uniform metrics

- **Accomplished.** The best randomized upper bound is exponential, 2^{O(k²)}, against a lower bound of Ω(2^k) ([arXiv 2410.06485](https://arxiv.org/abs/2410.06485); search excerpt).
- **Obstacle.** Server weights break the symmetry that makes unweighted paging tractable. The configuration space is a product with non-uniform movement costs.
- **Why existing approaches fail.** Decomposition and service-pattern methods lose a factor in the exponent.
- **A genuinely new solution** would be a 2^{O(k)} randomized algorithm, or a matching lower bound.
- **Our advantage: none.** Moves between configurations do not all cost the same, and requests do not kill uniformly. Our necessity theorem confirms that the free relaxation is exact only under monotonicity, which weighted costs violate.

## Problem 3. Polynomial-time PAC learning of DNF

- **Accomplished.**
  - The problem was posed by Valiant in 1984.
  - The best distribution-free algorithm, by Klivans and Servedio (2004), runs in time 2^{Õ(n^{1/3})} through polynomial threshold functions ([source](https://arxiv.org/abs/1203.0594)).
  - Under the uniform distribution with membership queries, DNF is learnable (Jackson's harmonic sieve).
- **Obstacle.** Polynomial-threshold representations of DNF need degree about n^{1/3} (Minsky and Papert), so any method built on them is stuck at 2^{n^{1/3}}. Hardness results under average-case assumptions (Daniely and Shalev-Shwartz, COLT 2016; not verified here) suggest that improper polynomial-time learning may be impossible.
- **Why existing approaches fail.**
  - Representation-based learners inherit the degree lower bound.
  - Fourier methods depend on the distribution.
  - Queries are not available in the PAC model.
- **A genuinely new solution** would be a poly(n) or 2^{o(n^{1/3})} algorithm, or a hardness proof from a standard assumption.
- **Our advantage: none.** Closure caching concerns online resource allocation, not representation-complexity lower bounds, and CAI's contradiction and compression measures say nothing about it.

## Problem 4. A correct criterion for computational hardness of statistical inference

- **Accomplished.** The low-degree method predicted computational thresholds for planted problems. It has now been shown to fail in both its quasi-polynomial and polynomial-time forms: efficient algebraic algorithms, such as Gaussian elimination on lifted structure, succeed where low-degree polynomials see nothing ([arXiv 2607.20318](https://arxiv.org/abs/2607.20318); [arXiv 2608.06279](https://arxiv.org/abs/2608.06279)).
- **Obstacle.** No known criterion separates efficiently solvable inference problems from hard ones and survives algebraic counterexamples.
- **Why existing approaches fail.** Low-degree, statistical-query and sum-of-squares frameworks each capture a restricted class of algorithms. The counterexamples exploit algebraic structure outside those classes.
- **A genuinely new solution** would be a hardness criterion that is provably correct for a broad natural class of distributions, or a reduction-based theory that replaces it.
- **Our advantage: none.** The one link is that algebraic structure, linear dependence over a finite field, is exactly what our matroids encode. But nothing in our results bears on average-case inference. Forcing the connection would be the error the method forbids.

## Problem 5. The matrix multiplication exponent: is ω = 2?

- **Accomplished.**
  - Laser-method refinements reached ω < 2.371339 (Alman et al. 2025), then ω < 2.371177 with machine-learning optimization ([arXiv 2608.16884](https://arxiv.org/abs/2608.16884)), and further small improvements in 2026 ([arXiv 2610.10593](https://arxiv.org/abs/2610.10593)).
  - A bound ω ≤ 9/4 by a different, polynomial-packing method is claimed in recent preprints ([arXiv 2610.28627](https://arxiv.org/abs/2610.28627)). It is not verified here.
- **Obstacle.** Known barrier results limit laser-method analyses of Coppersmith-Winograd-type tensors to bounds well above 2. Reaching 2 needs either new tensors or methods outside those barriers.
- **Why existing approaches fail.** Their gains come from ever larger optimization problems over the same tensor families, with diminishing returns.
- **A genuinely new solution** would be ω = 2, or a proof that some natural family of methods cannot reach it.
- **Our advantage: none.** Our techniques are combinatorial-probabilistic and concern online algorithms, not bilinear complexity.

## Selection

**No problem is selected.** All five are open by the literature we found, but our closure-caching and CAI mathematics gives a nontrivial advantage on none of them. Problems 1 and 2 are the nearest, and they fail on the exact structural hypotheses our theory needs.

**What to do instead.**
- **Finish the existing paper.** Its remaining conjecture is a precise, recognized-type open problem that we are positioned to attack.
- **Choose any new direction only once a specific technical insight is in hand,** not by analogy.

**The landscape is moving fast.** In 2026, several decades-old problems in this area were resolved or claimed resolved, several with declared AI assistance. Before any problem is selected, its status should be rechecked against current preprints.
