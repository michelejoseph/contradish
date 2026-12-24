# Collective intelligence without homogeneity

Confidential. Local only. No paid calls; tier 1 untouched. All simulations ran in the cloud workspace, not on Michele's Mac.

Status labels used throughout: **[F]** formally established (a proof or an arithmetic identity, here or in the cited literature); **[S]** demonstrated in this simulation only (S_n, the drifting motif world, 6 to 8 seeds); **[H]** hypothesized, not tested.

## 0. Answer to the central question

Within this model, intelligence can become collectively more capable while staying structurally independent, but the gain comes from the *number of independent foundations*, not from exchange between them, and it shows up in two places only: what the collective can cover, and how cheaply it can re-verify claims whose own certificates have been damaged. Exchange of discoveries between lineages, as implemented, preserved independence (no convergence) yet lowered every participant's net discovery rate by 4 to 9% and added no coverage. Wholesale adoption of another lineage's foundations destroyed the diversity that made the collective valuable.

The most important finding is a correction to my own first run: once self-verification and partner verification are charged the same way, **an independent partner is never cheaper than checking one's own valid certificate** (0% of cases, every condition). Independent foundations become a computational resource for verification only when one's own certificate chain is broken. In that regime their value grows with the number of independent lineages.

## 1. Correction: the guessing-bound claim (N1)

The previous note stated that no level of foundational transformation can raise the discovery rate above the reciprocal of the guessing bound. That claim is withdrawn in its general form.

**What holds [F].** Massey's and Arikan's guessing bounds ([Massey 1994](https://doi.org/10.1109/isit.1994.394764) (not read in full); [Arikan 1996](https://doi.org/10.1109/18.481781) (not read in full)) lower-bound the expected number of guesses of an enumerator that receives only equality feedback ("is this the target?") about a target drawn from a known distribution. All four levels of my model are of that class: breadth-first enumeration over words in a basis, tested for an exact match. For that class the bound applies, whatever the basis.

**What does not hold.** The target in my world is *known*: the task hands over the permutation to be built. A method that reads it is not guessing. Bubble sort, reading the target's positions, produced a correct word for all 5,040 elements of S7 with at most 21 comparisons and at most 21 swaps (mean 10.5 swaps), and its word was always the shortest one (`guessing_audit.json`). Blind breadth-first search examined 12,569 candidates per element on average (uniform) and 10,503 on the task stream. Intermediate computations (comparisons) yield information that equality tests do not; the right lower bound for that class is information-theoretic (about log2 5040 ≈ 12.3 bits, so at least that many binary comparisons), not a guessing bound.

For general generating sets, polynomial-time factorization in permutation groups is known ([Furst, Hopcroft and Luks 1980](https://doi.org/10.1109/sfcs.1980.34) (not read in full)), while finding a *shortest* word is NP-hard ([Even and Goldreich 1981](https://doi.org/10.1016/0196-6774(81)90029-8) (not read in full)). So "structured search for a known target" is cheap for correctness and hard for optimality; neither is a guessing problem.

**Scope.** The finite-world bound says nothing about open-ended intelligence and I do not extend it. The depth sweep (section 8) shows how far the target-blind class falls behind the target-reading class as the world grows.

## 2. Setup (unchanged except where stated)

S_n with adjacent swaps as ground; lineages hold bases (generator sets), documentation (each discovered element as a word in an earlier basis, stacked, or as a ground word, re-grounded), copying error eps per symbol per generation, drifting motif task stream. M lineages run independently on the same world; exchange modes: **none**; **element** (import a partner's most-used discovery if it improves sampled cost, translated into one's own basis); **basis** (adopt a partner's whole basis and copy its documentation). 8 seeds for exchange runs, 6 for verification and depth. Net rate = tasks solved × 1e5 / all compute.

## 3. Translation versus rediscovery versus adoption (Q1)

**Conditions [F, arithmetic].** For a set E of discoveries X wants from Y: translation costs T = Σ_{e∈E} c_X(e), the search cost of e in X's basis; rediscovery costs R = Σ c_G(e) from the ground; adoption costs A = λ Σ_{z∈cl_Y(E)} |doc_Y(z)|, learning the part of Y's framework that E depends on. Translation beats rediscovery iff X's basis is closer to E than the ground is. Translation beats adoption iff T < A. T grows linearly in |E|; A grows sublinearly because closures overlap and saturate at Y's whole framework. So there is a crossover size: translation wins for a few imports, adoption for wholesale ones. The algorithmic-information analogue is K(e|S_X) against K(e) against K(S_Y) + K(e|S_Y); [Bennett et al. 1998](https://doi.org/10.1109/18.681318) show translation between two objects costs max{K(x|y), K(y|x)} up to log terms, but that result ignores computation time, which is exactly what my costs measure.

**Measured [S].**
- Per imported element: translation 3,900 to 4,400 candidates, ground rediscovery 12,900 to 14,500, adoption 16,200 to 17,900. Translation was cheaper than rediscovery for 81 to 88% of imports and cheaper than adoption for 91 to 94% (`collective_results.json`, element mode, M = 2 to 6).
- Whole archive (about 61 elements of a removed partner): re-derivation 213,700, translation through a dictionary 99,300, adoption 27,300. Adoption was 3.6× cheaper than translation (`translation_dictionary.json`).

Both are the same arithmetic seen at two sizes. Translation is the cheap route for *partial* uptake that preserves one's own foundations; adoption is cheaper for wholesale uptake and costs independence (section 6).

## 4. Can two independent representations verify each other more cheaply than either verifies itself? (Q2)

**Definitions.** Verifying a claim means establishing it from the ground. A verifier V checks a set E by grounding the closure of the derivations it uses once (children first; a valid documented step costs its word length, an invalid one must be re-derived from the ground), plus, if V did not itself produce e, the search to find e in V's basis.

**Proposition [F].** If A holds valid certificates for E, A's cost is Σ_{z∈cl_A(E)} |doc_A(z)|, linear in certificate size. Any partner B that did not itself discover e must pay at least its search cost c_B(e) ≥ k (one expansion) per element plus the grounding of its own used foundations. B is cheaper only if Σ_e (c_B(e) + |w_B(e)|) + Γ_B < Σ_{cl_A(E)} |doc_A|. With valid amortized certificates on A's side this essentially never holds, because checking is cheap and searching is not (the familiar asymmetry behind proof checking). Partner verification can win only when A's certificates are unavailable or broken, so that A must search from the ground; then the cost is the minimum over partners, an order statistic that falls as independent partners multiply.

**Measured with symmetric accounting [S]** (`verification_symmetric.json`, 40 claims per lineage, 6 seeds):

| condition | claims invalid | self | best partner | partner cheaper |
|---|---|---|---|---|
| stacked docs, eps 0, M = 2 to 6 | 0% | 172 to 182 | 86,400 to 138,500 | 0% |
| re-grounded, eps 0, M = 2 to 6 | 0% | 285 to 303 | 56,200 to 82,400 | 0% |
| stacked, eps 0.02, M = 2 / 3 / 4 / 6 | 93 to 95% | 626,500 to 646,100 | 559,200 / 459,100 / 401,100 / 357,700 | 58 / 83 / 92 / 94% |
| re-grounded, eps 0.02, M = 2 / 3 / 4 / 6 | 32 to 34% | 143,300 to 154,200 | 186,800 / 126,300 / 120,600 / 119,300 | 33 / 50 / 58 / 69% |

**Correction of my own first result.** The first many-lineage run reported partner verification cheaper in 53 to 66% of cases even with intact documentation. That run charged self-verification without amortization (every claim expanded to the ground separately: 127,000 to 324,000 for 40 claims) while charging partners with amortized grounding. Under equal accounting the advantage disappears. The earlier figures are kept in `collective_results.json` and `collective_variants.json` as a record of the artifact.

**Strongest counterexamples.**
1. Any valid self-certificate: partner never cheaper (table rows 1 and 2).
2. Partner basis far from the claim: with two lineages and re-grounded damaged docs, the partner was more expensive in two thirds of cases.
3. Verifying a value against trusted generators (does w multiply to e?) is cheap; verifying that the generators themselves are grounded is where the cost and the shared errors sit. A check that skips the second is not verification (section 5).

## 5. Genuine verification versus circular mutual certification (Q3)

**[F].** Accepted claims are genuinely verified iff they lie in the least fixpoint of the derivation operator over the ground. Accepting whatever is mutually supported gives a supported model, which may contain unfounded sets ([Van Gelder, Ross and Schlipf 1991](https://doi.org/10.1145/116825.116838) (not read in full); used in earlier notes). Agreement between A and B certifies e only through the parts of their derivations that are independently grounded: a shared node z that is wrong is certified by nothing. A sufficient condition for genuine verification is that at least one derivation of e is grounded end to end without trust.

**Measured [S].** "Vouching" here means accepting e because two lineages claim it, without grounding.
- Independent lineages, no copying error: false vouching 0%.
- Independent, eps 0.02: false vouching 2.5 to 7.7% (re-grounded) and 12 to 49% (stacked), with 0% attributable to shared documentation.
- Basis adoption, eps 0.02: false vouching 30 to 42% (re-grounded) and 89 to 97% (stacked), with 95 to 100% of it from copied documentation.
- Trusting partner verification (partner's words accepted without grounding its foundations) was wrong in 18 to 23% of cases under basis adoption even with no copying error, because copied documentation referred to elements whose own derivations were not copied.

A second, quieter failure: independent lineages agree on *conclusions* because the environment asks all of them the same questions. Agreement on the identity of an answer is not agreement on its derivation. Only agreement on grounded derivations counts.

Closest prior art: N-version programming, where independently written versions failed together far more often than independence predicts ([Knight and Leveson 1986](https://doi.org/10.1109/tse.1986.6312924) (not read in full)).

## 6. Three or more lineages: does the value of diversity grow, saturate or deteriorate? (Q4)

**Coverage [S].** Share of recent tasks solved cheaply by at least one lineage: 0.454, 0.695, 0.789, 0.848, 0.928 for M = 1, 2, 3, 4, 6. If lineages were independent: 0.454, 0.702, 0.837, 0.911, 0.974. Effective number of independent lineages: 1.0, 1.96, 2.57, 3.11, 4.35. Value grows, sublinearly, and saturates toward full coverage; the shortfall from independence widens with M because lineages solving the same world converge on the same easy tasks.

**Individual capability [S].** Per-lineage net rate is not affected by M when lineages do not interact (14.5 to 15.7 across conditions; the differences are seed composition, per-seed spread about 1.3).

**Verification [S].** Where certificates are damaged, the cheapest independent partner keeps getting cheaper up to M = 6 (section 4).

**Deterioration [S].** Under basis adoption diversity collapses: Jaccard overlap of bases 0.64 to 1.0 against 0.07 to 0.12 for independent lineages, and union coverage fell to the single-lineage level at M = 2 (0.457) and to 0.721 at M = 6, against 0.928.

So: grows and saturates for coverage, keeps growing for repair-verification, deteriorates under homogenizing exchange. This matches the ensemble ambiguity decomposition, where the ensemble's gain is exactly the members' disagreement ([Krogh and Vedelsby 1994](https://proceedings.neurips.cc/paper_files/paper/1994/file/b8c37e33defde51cf91e1e03e51657da-Paper.pdf)), and the partial-connectivity experiment, where fully connected groups converged on one path and none found both third-level innovations, while 58.3% of partially connected groups did ([Derex and Boyd 2016](https://doi.org/10.1073/pnas.1518798113)). The "diversity trumps ability" theorem ([Hong and Page 2004](https://doi.org/10.1073/pnas.0403723101)) rests on assumptions (difficulty, a unique best agent, large pools) that its critics argue do most of the work ([Thompson 2014](https://users.wfu.edu/gemmerj/files/S23/FYS/Thompson.pdf) (not read in full)); I do not use it as support.

## 7. Transforming foundations while exchanging (Q5)

**[S].** In element mode every lineage keeps rewriting its own basis. Bases stayed dissimilar (Jaccard 0.12 to 0.21) and union coverage matched the no-exchange case (0.641 against 0.695 at M = 2; 0.928 against 0.928 at M = 6). Net rate per lineage fell: 15.45 → 14.48 (M = 2), 15.25 → 14.39 (M = 3), 15.41 → 14.88 (M = 4), 15.38 → 14.40 (M = 6). With no copying error and re-grounded documentation the drop was similar (14.35 → 13.68 at M = 2).

So collective improvement without convergence did occur, but it came from adding independent lineages, not from exchange. Exchange in this form is a net cost. This is a negative result for the hypothesis that exchange itself makes the collective more powerful. A better exchange rule (importing only where translation is cheap and the import is grounded) is untested **[H]**.

## 8. Translation as a capability that survives the originator (Q6)

**[S]** (`translation_dictionary.json`, 8 seeds). X built a dictionary expressing each of Y's 29 foundations in X's basis (cost 94,400), then Y was removed. Through the dictionary X recovered 99.5% of Y's archive at a marginal cost of about 80 per element after the dictionary was built. So translation does survive the original intelligence and is reusable.

Two limits. The dictionary cost more than three times what adopting Y's framework would have (27,300). And it decays at the rate the translator transforms itself: after two more generations of X with unchanged foundations, 100% of the dictionary's symbols were still grounded; with compressing inheritance, only 23.3%. Independence and translatability pull against each other: the more a lineage rewrites its foundations, the faster its translations into others go stale.

## 9. Deeper environments (Q7)

**[S]** (`depth_sweep.json`, 6 seeds; levels 1 = fixed basis, 2 = macros, 4 = search over foundation-rewriting programs):

| n | elements | diameter | level 4 / level 1 | level 4 / level 2 | level-4 search per task ÷ target-reading ops |
|---|---|---|---|---|---|
| 5 | 120 | 10 | 0.92 | 0.95 | 5.1 |
| 6 | 720 | 15 | 1.75 | 1.04 | 20.3 |
| 7 | 5,040 | 21 | 2.62 | 1.16 | 104.7 |
| 8 | 40,320 | 28 | 3.47 | 1.39 | 597.0 |

Foundational transformation becomes more valuable as the world deepens: it is a net loss at n = 5 and worth 3.5× the fixed basis at n = 8. Over the same range the whole target-blind class falls further behind the target-reading method, from 5× to 597× more work. "Depth" here is group size in a finite group, where long compositions mix toward uniform; it is not unbounded compositional depth, and I make no claim about that **[H]**.

## 10. Can the cost of independent understanding decline as the collective grows? (Q8)

**[S].** Yes for re-establishing damaged knowledge: the cheapest genuine verification fell from 559,200 to 357,700 (stacked, eps 0.02) as M went from 2 to 6, and the partner's grounding cost from 407,300 to 203,200, without any lineage adopting another's framework (only the partner symbols used are grounded). No for discovery: net rate did not improve with M in any mode. The collective lowers the cost of *checking and repairing* understanding, not of *producing* it, in this model.

## 11. Prior art and novelty

I find nothing here that is formally new. The checking-versus-search asymmetry is standard; the least-fixpoint criterion is standard; the translation/adoption crossover is arithmetic; diversity value as disagreement is the ambiguity decomposition; correlated failure of independent versions is Knight and Leveson's result. The closest prior art to the whole program is the proof-assistant "hammer": search done in a foreign logic by external provers, then the proof reconstructed and checked in the assistant's own trusted kernel ([Blanchette et al. 2016](https://doi.org/10.6092/issn.1972-5787/4593) (not read in full; only the abstract opened)). That is translation plus foreign foundations used as a computational resource plus genuine verification in one's own ground, already in practice. Representation-similarity work ([Kornblith et al. 2019](https://doi.org/10.48550/arxiv.1905.00414)) finds networks from different initializations converge on similar representations, unlike my lineages (Jaccard about 0.1); my overlap measure is far cruder than CKA.

What may be worth keeping as a framing, not a discovery: in this model independent foundations pay off as a *repair resource* (verification after certificate damage) and a *coverage resource*, both scaling with the number of independent lineages, while exchange and adoption either cost rate or destroy the independence. That should be checked against the N-version and hammer literatures before any claim.

Not read: Hutchins on distributed cognition; [Muthukrishna and Henrich 2016](https://doi.org/10.1098/rstb.2015.0192) (not read in full); Kuncheva and Whitaker 2003 (not read in full); Lazer and Friedman 2007 (not read in full); Obua and Skalberg 2006 on importing HOL into Isabelle (not read in full); the OpenTheory work (not read in full).

## 12. Limits

One toy domain (finite permutation groups); search costs as the only compute measure; a single exchange rule per mode; 6 to 8 seeds; copying error as the only corruption; per-lineage net rate is noisy across seed sets (about 1.3 spread). The first many-lineage run's verification figures are biased (section 4) and must not be quoted.

## Files

- `collective_results.json`: M = 1 to 6, three exchange modes, eps 0.02 (verification columns biased, see section 4)
- `collective_variants.json`: same with eps 0 and re-grounded docs
- `verification_symmetric.json`: symmetric accounting (the figures to use)
- `translation_dictionary.json`, `depth_sweep.json`, `guessing_audit.json`
- `collective-code.py`: the code of these runs
