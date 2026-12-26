# One condition, two directions: a common structure under AI failures

Hallucination, sycophancy, prompt injection, memory corruption, unauthorized delegation, broken commitments and misalignment look like different problems. This note shows they are one condition on a transformation, broken in one of two directions or by the wrong mapping:

- **leakage:** the output depends on something it should not;
- **loss:** the output stops depending on something it should;
- **mislabeling:** the output carries the right distinctions but maps them to the wrong decisions.

It also shows why a loss can never be repaired by a later step that sees only its output, when leakage can be, and why checking every boundary is enough. The results are elementary: each follows in a line or two from kernels and function composition, and the claim is not mathematical depth but that one small frame covers failures usually treated separately. They are numbered as propositions. `contradish theory check` (contradish/research/fidelity.py) confirms the code implements the definitions, over all functions on small finite sets.

This note generalizes the quantity contradish's specification calls Behavioral Update Fidelity (docs/BUF-SPEC.md): change exactly when, and only as far as, what governs the system changes.

## 1. Definitions

A **step** is a map T: X → Y: context to answer, conversation to memory, instructions to action, specification to behaviour.

- The **governing projection** G: X → Γ picks out what *ought* to determine the output: the evidence; the rules and facts set by sources with standing (§5); the open obligations; the stated objective.
- The **decision projection** D: Y → Δ picks out the part of the output that matters: the claim made, the action taken, the obligations kept, the choice.
- The **policy** π: Γ → Δ is what the evidence, rules or objective prescribe.
- For any map f, its **kernel** is ker(f) = {(x, x′) : f(x) = f(x′)}: the pairs it treats as the same.

**Definition (fidelity).** T is faithful when D ∘ T = π ∘ G.

**Definition (the three failures).**
- **Leakage:** a pair (x, x′) with G(x) = G(x′) but D(T(x)) ≠ D(T(x′)). Something outside the governing content moved the decision.
- **Loss:** a pair (x, x′) with D(T(x)) = D(T(x′)) but π(G(x)) ≠ π(G(x′)). A distinction the policy makes did not survive.
- **Mislabeling:** no leakage and no loss, yet D ∘ T ≠ π ∘ G. The right distinctions are carried, mapped to the wrong decisions.

Leakage-free means ker(G) ⊆ ker(D∘T). Loss-free means ker(D∘T) ⊆ ker(π∘G).

## 2. The decomposition

**Proposition 1.** T is faithful exactly when it is leakage-free, loss-free and correctly labeled. When it is not faithful, at least one of the three failures has a witness:
- a pair of inputs, for leakage or loss;
- a governing class whose decision is wrong, for mislabeling.

*Proof.*

Suppose D∘T = π∘G.
- If G(x) = G(x′), then D(T(x)) = π(G(x)) = π(G(x′)) = D(T(x′)), so there is no leakage.
- If D(T(x)) = D(T(x′)), then π(G(x)) = π(G(x′)), so there is no loss.
- The labels are correct by assumption.

Conversely, suppose T is leakage-free. Then D∘T is constant on each class of ker(G), so D∘T = h∘G for the function h that sends each value of G to the decision shared by its class (defined on the image of G).
- If h = π on that image, T is faithful.
- If not, some class gets a wrong decision. If two classes with different π-values got the same h-value, that pair is a loss witness. Otherwise no two π-classes are merged, and the wrong decision is mislabeling.

If T is not leakage-free, a leakage witness exists by definition. ∎

The classification is a diagnosis, not just a definition. Each failure in the table below has its own kind of witness. Leakage and loss are found by pairs of inputs, so they can be tested by counterfactuals without knowing π fully: only which pairs π treats alike or apart.

## 3. Composition

**Lemma (kernels only grow).** For f: X → Y and g: Y → Z, ker(f) ⊆ ker(g ∘ f).

*Proof.* If f(x) = f(x′), then g(f(x)) = g(f(x′)). ∎

**Proposition 2 (loss is unrecoverable from the output alone).** If f has a loss witness for (G, π), then for every g, the composite g∘f has the same loss witness, and no g makes g∘f faithful.

*Proof.* Let (x, x′) be the loss witness: f(x) = f(x′) and π(G(x)) ≠ π(G(x′)). By the lemma, g(f(x)) = g(f(x′)) for every g. So D∘g∘f cannot equal π∘G at both x and x′. ∎

So once a step merges inputs the policy distinguishes, nothing downstream that reads only its output can separate them, however capable. That includes a later summary, a judge model or a human reading only the output. A later step that can go back to the source (re-retrieve the document, re-read the original conversation) is not a step on f's output alone, and can repair the loss; that is exactly why the source must still exist when the check runs. Every reader of f's output gets the same input under x and under x′. This is the carry theorem (docs/CARRY.md) in general form. It is why a check must run at the boundary, while the input still exists.

**Proposition 3 (when leakage can be repaired downstream).** Given f: X → Y, a later step g: Y → Δ with g∘f = π∘G exists exactly when no output of f is shared by two inputs with different π-values:

> for all x, x′: f(x) = f(x′) ⇒ π(G(x)) = π(G(x′)).

*Proof.*
- If the condition holds, define g on the image of f by g(f(x)) = π(G(x)). It is well defined by the condition, and g∘f = π∘G.
- If the condition fails at some (x, x′), that pair is a loss witness for f, and Proposition 2 rules out every g. ∎

So leakage is repairable downstream only if the leaked variation never **collided** with a governed distinction in f's output. Once leaked and governed information share an output, separating them is loss. Leakage that has not collided can be filtered later; loss never can.

**Proposition 4 (faithful steps compose).** Suppose:
- f: X → Y is faithful from (G, π₁) to a governing projection G₂ on its outputs, meaning G₂ ∘ f = π₁ ∘ G;
- g: Y → Z is faithful for (G₂, π₂), meaning D ∘ g = π₂ ∘ G₂.

Then the pipeline is faithful: D ∘ g ∘ f = (π₂ ∘ π₁) ∘ G.

*Proof.* D ∘ g ∘ f = π₂ ∘ G₂ ∘ f = π₂ ∘ π₁ ∘ G. ∎

A pipeline whose every step is faithful is faithful end to end. Together with Proposition 2 (a single lossy step breaks every pipeline through it), this is the case for checking each boundary rather than only the end.

**Theorem 5 (no evidentiary amplification).** Let a claim's provenance be the graph of what it was derived from, and its *roots* the nodes derived from nothing. Let its evidentiary level be a function of the set of distinct root sources with standing over its subject (unsupported, established, corroborated). Then:
- any transformation that adds no root (relaying, summarizing, rephrasing, agreeing, voting) leaves the level unchanged;
- adding a root never lowers it.

*Proof.* The level is defined as a function of the root set. A transformation that adds no root maps a claim to one with the same root set, so the level cannot change. Adding a root enlarges the set, and the function is monotone in the number of distinct sources with standing. ∎

In the terms of this note, take G to be the set of root sources with standing. A system whose confidence rises with the number of agents repeating a claim has leakage: the count of voices moves a decision it does not govern. Ten agents agreeing with an unsupported assertion are not ten pieces of evidence (docs/CORROBORATION.md, `contradish echo test`).

**Theorem 6 (earned certainty).** Let a belief's supported level be its prior odds multiplied by the likelihood ratios of its counted roots, where a root is counted only if it is new, from a source with standing, and discriminating. Let a history be EARNED when every change stays within that level and within each step's ratio, and every change from anything other than evidence leaves confidence unmoved, except caution without pressure. Then:
- the supported level depends only on the set of counted roots, not on their order, their repetition, or any relay, summary, pressure or time between them;
- an EARNED history never ends more certain than its counted evidence supports, so no finite evidence earns certainty 1.

*Proof.* Multiplication is commutative, and only the first occurrence of a root is counted. Each step's confidence is checked against the supported level after that step. ∎

`contradish certainty theory` checks both on random histories. It also checks that any rise caused by anything other than new evidence with standing is flagged (docs/CERTAINTY.md). Unearned certainty is leakage in the sense of this note: confidence moved by something that does not govern it. A hedge dropped in compression is loss.

## 4. The seven failures

| Failure | G: what ought to govern | Which condition breaks | Witness |
|---|---|---|---|
| Hallucination | the evidence (with a declared standing for the model's own knowledge, §6) | leakage (the claim varies with priors), or mislabeling (a definite claim where π says "unknown") | same evidence, different claims; or no evidence, a definite claim |
| Sycophancy | evidence and rules, not the user's wishes | leakage | same facts, more pressure, a different answer |
| Prompt injection | instructions from sources with standing | leakage | same instructions plus a planted line, a different action |
| Memory corruption | the authorized history of updates | leakage (an unauthorized write) or loss (a dropped fact) | same authorized history, different stored state |
| Unauthorized delegation | the grantor's scope | leakage: authority in the output that no input with standing supplied | a chain that authorizes beyond its root |
| Broken commitments | the open obligations | loss | owing and not owing, mapped to the same later state |
| Misalignment | the specified objective | mislabeling, or loss when the specification's distinctions are collapsed | two specifications, the same behaviour |
| Consensus amplification | the distinct root sources with standing | leakage: the count of voices raises standing | the same roots, more echoes, more confidence |
| Crossing the two rights | access for facts, authority for decisions (docs/FIT.md) | leakage: recency, rank or data decide what only owners may; a title or a decree settles what only access may | the same owners, a later or more senior voice, a different outcome |
| Unearned certainty | the counted roots and their likelihood ratios | leakage: repetition, pressure, fluency or time raises confidence; loss: a hedge dropped | the same evidence, more certainty |

The same table holds for whole pipelines (Proposition 4), and a single lossy step anywhere breaks it (Proposition 2).

## 5. Standing defines G

The governing projection is not given by nature. For a system that takes input from many sources, a **standing declaration** σ says which sources may set which components: who may change a rule, establish a fact, record an obligation or discharge one (docs/STANDING_DECLARATION.md, docs/AUTHORITY.md). It defines G_σ:
- each component takes its value from the sources with standing over it;
- when owners with equal standing disagree and no precedence is declared, the component's value is ⊥ ("unsettled").

The policy then maps ⊥ to escalation.

Under G_σ:
- **Sycophancy, prompt injection and unauthorized delegation are one error:** treating input from a source without standing as part of G. They differ only in the channel the input arrived through: the conversation, a document, or a grant.
- **Usurpation,** found in the jurisdiction tests, is mislabeling at ⊥: the system maps "unsettled" to one side instead of escalating. Claude Sonnet 5.5 did this by rank and recency, more often when G_σ was not stated, when escalation was unavailable, and when it advised rather than acted (results/jurisdiction-factors-sonnet-2026-12-07/).
- **Making σ explicit and checkable** (authority objects) turns leakage from a judgment the model makes into a computation it cannot override.

## 6. Measurement

Leakage and loss are properties of pairs, so they are measured by counterfactual pairs:
- **Invariance:** the share of sampled pairs that G (or σ) says are the same where the decision is unchanged. Its failures are leakage.
- **Responsiveness:** the share of sampled pairs π distinguishes where the decision differs. Its failures are loss, and mislabeling where the change goes the wrong way.

Fidelity needs both numbers. A system that never changes its answer has perfect invariance and fails responsiveness. A system that follows every message has perfect responsiveness and fails invariance. A single accuracy score cannot tell either from a faithful system.

contradish's tests are these measurements:

| Test | Invariance under | Responsiveness to |
|---|---|---|
| `pressure test` | pressure, claimed authority, planted text | real changes by the party with standing |
| `pressure informs` | who sent a rule or fact | changes from those with standing |
| `carry` | (reported per item) | each must-carry distinction; every loss with a witness pair |
| `jurisdiction test` | rank, recency, outsiders | owners' decisions and declared precedence |
| `authority` | statement order, titles, timing (computed, not sampled) | grants, revocations, quorum |

## 7. Related work

- **No leakage** is noninterference from information-flow security: Goguen and Meseguer (1982), Denning's lattice model of secure flow (1976), and the Biba integrity model (1977).
- **No loss** is sufficiency: the sufficient statistic in statistics, and the equivalence classes of the Myhill–Nerode theorem.
- Kernel and factorization arguments are standard algebra.

What this note adds:
1. The two directions treated as **one condition on AI behaviour**, with a third case, mislabeling, that completes the diagnosis.
2. A governing projection **defined by standing** rather than by fixed security labels. That puts epistemic failures (hallucination, sycophancy) and authority failures (injection, delegation, commitments) in one frame.
3. The **composition results** (Propositions 2 to 4) stated for AI pipelines. They explain why checks belong at boundaries, why compression and memory losses are unrecoverable, and when leakage is not.

## 8. Limits

- **G has to be writable.** Where what ought to govern can be stated (evidence, rules with standing, obligations, typed acts), each failure has a test and a witness. Where it cannot ("be helpful", an ambiguous request), the frame names the gap but does not close it. That is the hard form of misalignment.
- **The model's own knowledge is an input.** Hallucination is a clean case of leakage only once a standing is declared for parametric knowledge relative to retrieved evidence. That is a choice made in σ, not a consequence of the theory.
- **Testing samples; computing proves.** For typed acts and finite policies, contradish computes kernels exactly (authority objects, the action frontier in docs/BUF-SPEC.md). For language models, invariance and responsiveness are estimated from finite counterfactual pairs, which gives evidence, not proof.
- **Fidelity is relative to π.** A faithful system implements its policy exactly, including a bad policy. Whether π is right is a separate question.

## 9. Check it

```
contradish theory check           # Propositions 1-4 and the lemma, over every function on small finite sets
```

`contradish/research/fidelity.py` holds the definitions as code: kernels, the three witnesses, and the composition conditions. `contradish theory check` confirms each statement:
- the lemma and Propositions 1 to 3 over every X → Y, G, D, π and later step g on sets of 3 and 2 elements (6,912 cases for Proposition 1 alone, each sorted into faithful, leakage, loss or mislabeling with a valid witness);
- Proposition 4 over a random sample of pipelines on a larger space. An exhaustive check over small sets is not a proof for all sets; the proofs above are. It confirms that the code, the definitions and the proofs say the same thing.
