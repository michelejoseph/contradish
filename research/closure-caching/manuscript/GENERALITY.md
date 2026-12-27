# Do the clock race, the tie Laplacian and the equalizing adversary matter beyond closure caching? (working note, 2026-12-24; published openly 2026-12-26)

**Verdict.** The three tools are instances of known mathematics:
- the exponential Stein identity;
- the Williams-Daly-Zachary theorem and its tie-density Hessian;
- Yao's principle with an adversary that equalizes miss probabilities.

They explain the paper's identities cleanly. I found no consequence outside closure caching, and no previously unresolved problem that they settle. So the manuscript keeps its claims and gains only a section that records these sources and the scope of its proofs (§9.1). No experiment was run. The manuscript's theorems, including the two-block theorem, are unchanged.

## 1. Weakest assumptions

**The identities themselves need only independent clocks with exponential stages.** Let F_b be independent sums of independent exponential stages, with arbitrary rates. Let Δ_b remove block b's top stage, of rate β_b.

**The exponential Stein identity.** For every function φ that is absolutely continuous in coordinate b, with integrable derivative,

  β_b Δ_b E[φ(F)] = E[∂_b φ(F)].

*Proof.* Write F = F' + τ e_b, with τ exponential of rate β_b and independent of F'. Integrating by parts against β_b e^{−β_b s} gives β_b E[g(τ) − g(0)] = E[g'(τ)] for g(s) = φ(F' + s e_b). ∎

Everything about the race follows from this:
- **The hedge equals the last-finisher probability.** With φ = max, ∂_b max = 1{argmax = b}, which is Theorem 5.1(3).
- **Mixed differences.** Applied in two coordinates, it turns mixed stage differences into mixed shift derivatives.

**The game-theoretic content needs more.** That the equalizing hedge of the service problem coincides with these quantities requires a product structure with uniform kills:
- **Components.** Alive states split into components b, with n_b(r) alive states at residual r and n_b(0) = 0.
- **Uniform kills.** A request in component i kills exactly n_i(r) − n_i(r − 1) of them, whichever request it is, and kills nothing elsewhere.
- **Segments.** OPT pays one per segment, and the metric on states is uniform.

Then β_i(r) = n_i(r)/(n_i(r) − n_i(r − 1)). The proofs of Theorems 5.1, 5.2 and 6.2 use nothing else:
- the hazard bound needs only β(1) = 1, which holds because n(0) = 0;
- 1/(β(r) − 1) = n(r)/n(r − 1) − 1.

**What needs more structure:**
- **Theorem 6.3** also needs β_b non-decreasing, that is, kill fractions that do not increase.
- **Lemma 8.3(1) and Theorem 8.4** use the q-identity β_j − β_{j−1} + β_{j−2}/q = β_{j−1}/q. No generality is claimed for Section 8.

**Which structures satisfy uniform kills.** Points (paging with k + 1 pages) and projective geometries do. Within closure caching, modularity is also needed, for hyperplanes to form a uniform metric (Lemma 2.2). I know of no other natural family with uniform kills, so the extension adds no known example.

## 2. Is the tie Laplacian a known result?

Yes. Let G_x(θ) = E[max_c (F_c(x) + θ_c)].
- **The gradient.** By the Williams-Daly-Zachary theorem, ∇G = (P(argmax = c))_c ([Williams 1977](https://doi.org/10.1068/a090285); Daly and Zachary 1978; McFadden 1981; a general convex-analytic version in [Sørensen and Fosgerau 2022](https://doi.org/10.1016/j.jmateco.2021.102629); none read in full).
- **The Hessian.** Its cross-derivatives are minus the densities of two-way ties for the maximum, with zero row sums. This has been derived in the discrete-choice literature (read only through search excerpts).

**So Proposition 8.2 can be restated.**
- **The value:** W_h(x) = G_x(0) − 1 + ⟨h, ∇G_x(0)⟩.
- **The hedge:** w^h(x) = ∇G_x(0) + ∇²G_x(0) h.

In words, the long-run value is the first-order expansion in h of the expected shifted maximum, and the long-run hedge is the first-order expansion of the shifted choice probabilities. The Stein identity is what converts the discrete stage differences that define the hedge into these shift derivatives. This is a clean explanation, but the ingredients are classical.

## 3. Do these tools settle unresolved problems elsewhere?

None found. The candidates I checked:

| Problem | Why the tools do not apply |
|---|---|
| Exact randomized ratio of uniform metrical task systems, between H_n and 2H_n − 1 | Costs are not 0 or infinity, so there is no segment structure and no uniform kill |
| Uniform metrical service systems with arbitrary request sets | Kills are not uniform, so the equalizing adversary need not exist |
| Generalized k-server on uniform metrics | The alive configurations are not a product of uniform-kill components |
| Paging variants with slot or page families (laminar, all-or-one), request sets, file-bundle caching | Kills are not uniform |
| Weighted paging and non-uniform metrics | Transport is not total variation, so monotonicity is not the right criterion |

## 4. Is the three-way tie inequality structural or technical?

It is structural, in the following precise sense.
- **The V part is automatic.** The cross condition is submodularity of W_h under stage removals. For V alone it holds pathwise, because max is submodular on ℝⁿ. That is the other-block half of Theorem 5.2.
- **The obstruction is the label term.** It is E[h_{argmax F}], which is not submodular, since a label jumps where leaders switch.
- **A comparison that shows where it lives.** The pathwise-submodular function E[max_c(F_c + h_c)] differs from G(0) + ⟨h, ∇G(0)⟩ = W_h + 1 by a non-negative remainder. That remainder is supported where the shifted and unshifted leaders differ.
- **What the term measures.** It is the mixed stage-difference of the argmax probabilities, which is third-order structure of the expected-maximum potential.
- **When it vanishes.** It vanishes exactly when the labels do not distinguish the competing blocks, that is, when h is equal across the non-requested blocks.
- **A natural guess that does not transfer.** One might hope for a sign pattern like the alternating-sign conditions on cross-derivatives of choice probabilities in random-utility theory. Those conditions concern shifts, not stage removals, and I found no transfer. The question stays open.

## 5–6. A general composition theorem, tested against known cases

**The theorem.** In any uniform-metric service system with uniform-kill product structure and one offline payment per segment, Theorem 8.8 and its proof go through unchanged. Locally optimal (equalizing) hedges compose into a globally optimal online strategy if and only if they are monotone along the request process. Within span-respecting algorithms this is necessary and sufficient. The general statement is the abstraction of Theorems 6.2, 6.4 and 8.8, with the same proofs.

**Tests against established cases:**

| Case | Outcome |
|---|---|
| Paging with n = k + 1 | Hypotheses hold. It gives H_k, the known value. |
| Paging with n > k + 1 | The equalizer exists: uniform requests over unmarked pages make every alive configuration miss equally. But "OPT pays one per segment" fails. Applied anyway, the principle would give 1 + Σ_{j=1}^{k−1}(n − k)/(n − j) < H_k, while the true ratio is H_k, from a sub-instance. So that hypothesis is essential, and the theorem correctly does not apply. |
| PG(2,2) ⊕ point and other heterogeneous sums | The renewal shortcut fails (Example 7.1). The forced-start chain is essential. |
| Uniform metrical task systems; weighted paging | Outside the hypotheses, and the theorem says nothing. That is consistent with their ratios not being exact free-game values. |

**Is it significant?** The composition principle is consistent with every case I checked, but it is our Theorem 8.8 with its hypotheses abstracted. It yields no new consequence, so it is not claimed as a contribution beyond the paper.

## 7. Outcome

The manuscript is finalized without expanded claims. §9.1 records:
- the Stein identity, the Williams-Daly-Zachary connection and the linear-programming framework of Lund and Reingold (SODA 1994);
- the scope of the proofs;
- the structural reading of the three-way tie term.

The work-reuse direction stays closed.
