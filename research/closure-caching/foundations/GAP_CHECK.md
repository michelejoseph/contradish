# Is there a precise mathematical gap on computation that survives a change of framework?

**Working note, 2026-12-24; published openly 2026-12-26.** Michele Joseph (contradish research).

**The instruction.** Establish a precise mathematical gap in existing literature before any further experiment, and stop if there is none.

**Verdict.** I could not establish a precise gap. No experiment was run. Each distinction asked about has an existing formal treatment, listed below. What remains is a family of quantitative questions that I could not show to be open without reading the literature in full, so none is claimed. The synthetic matroid-learning line is stopped, as asked.

## The distinctions and their existing formal treatments

**1. Evidence that survives a change of framework.**
Observations, or oracle answers, are statements about the world, not about the hypothesis class. They survive any change of class by definition.
- **Belief revision:** AGM theory characterizes what a rational agent keeps when it contracts a belief ([Alchourrón, Gärdenfors and Makinson 1985](https://doi.org/10.2307/2274239) (not read in full)).
- **This project:** `FOUNDATIONS.md` T5 is an instance of this.

**2. Computational work that survives a change of framework.**
- **Assumption-based truth maintenance** ([de Kleer 1986](https://doi.org/10.1016/0004-3702%2886%2990080-9) (not read in full)) labels every derived datum with the minimal sets of assumptions it depends on. Rejecting an assumption removes exactly the derivations that depend on it. Every other derivation survives unchanged and is never recomputed. This is the precise notion of "computational work that survives the rejection of part of a framework".
- **Justification-based truth maintenance** ([Doyle 1979](https://doi.org/10.1016/0004-3702%2879%2990008-0) (not read in full)) does the same for a single context.

**3. Failed computations that reveal constraints surviving the rejection of their framework.**
- **Conflicts and nogoods.** In assumption-based truth maintenance, a nogood (a minimal inconsistent set of assumptions) is found by a failed computation. It remains valid whatever assumptions are later adopted. In diagnosis, conflict sets do the same work: every diagnosis must hit every conflict ([Reiter 1987](https://doi.org/10.1016/0004-3702%2887%2990062-2) (not read in full)).
- **Craig interpolation** ([Craig 1957](https://doi.org/10.2307/2963594) (not read in full)) extracts, from a refutation, a formula in the *shared* vocabulary that is entailed by one side and inconsistent with the other. It survives a change to the side-specific vocabulary.
- **Interpolation in model checking** ([McMillan 2003](https://doi.org/10.1007/978-3-540-45069-6_1) (not read in full)) uses this to carry the content of failed bounded proofs across refinements of the abstraction.
- **Clause learning** ([Marques-Silva and Sakallah 1999](https://doi.org/10.1109/12.769433) (not read in full)) keeps conflict clauses across restarts.

**4. Inference mechanisms that survive a change of framework.**
- **Institutions** ([Goguen and Burstall 1992](https://doi.org/10.1145/147508.147524) (not read in full)) formalize logics and the maps between them. Theorems and inference transfer along a map exactly when its satisfaction condition holds.
- **Exactly what survives:** entailments preserved by the translation survive; those that depend on the source logic's own axioms do not. In closure-caching terms, chaining over found circuits is sound in every matroid and survives; span composition is sound only under the linear prior and does not.

**5. Discoveries that make further discovery cheaper.**
- **Precedents:** learned clauses and lemma libraries.
- **Their cost:** Minton's utility problem ([Minton 1990](https://doi.org/10.1016/0004-3702%2890%2990059-9) (not read in full)) is the known cost side.
- **Order cannot help the total:** under a fixed hypothesis class, the information-theoretic total cannot be reduced by ordering (`FOUNDATIONS.md` T7). That result is standard.

**6. Unrestricted speculation with contained consequences.**
- **Conditionalization.** This is the deduction theorem: whatever is derived under an assumption A is recorded as "A implies φ", which is sound unconditionally.
- **Mechanized:** assumption-based truth maintenance mechanizes conditionalization across all contexts at once. Reasoning in any context is unrestricted; consequences are contained by their labels, and refuting an assumption invalidates nothing else.
- **Why random auditing is not this:** random auditing (`FOUNDATIONS.md` T8; `LEARNING_GEOMETRY.md` L7) acts on unlabeled conclusions. Labeled conclusions make containment exact rather than probabilistic. That is a correction to my earlier framing, not a new result.

## What might still be open

These are conjectural; I could not verify any of them as open without full reading.
- **Quantitative transfer bounds:** a lower bound on the fraction of compiled computation that must be redone when the hypothesis *language* changes, not merely when assumptions are retracted, in a cost model with explicit compilation. Knowledge compilation and institution comorphisms each address part of this.
- **The cost of keeping labels:** assumption-based truth maintenance labels can grow exponentially. Whether containment can be exact at polynomial cost for natural structured hypothesis spaces, such as quotient chains of matroids, is a concrete question. It may already be answered in the truth-maintenance complexity literature, which I did not read.

Neither of these is established as a gap. Per the instruction, I stopped here.
