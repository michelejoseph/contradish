# What must intelligence preserve when it transforms information? (2026-12-26, open)

A literature map, a precise formulation, and the one part that looks open: **a theory of silent loss.**

> **Superseded in part by `research/warrant/WARRANT.md`.** Four claims below were overstated and are corrected there
> (section 2):
> 1. silent loss does not need a well-formed alternative record, because per-attribute defaults suffice;
> 2. awareness of the transformation is necessary but not sufficient for sound reading;
> 3. output-only auditing fails pointwise but can still rank risk statistically;
> 4. the marker bound assumes the memory knows exactly what it dropped. Theorems B–C there give the general cost.
>
> This note is kept as first written, for the record.

## 1. The answer in one paragraph

What a transformation must preserve depends on three things about who will use its output:
- **what they will decide;**
- **what they may change or correct;**
- **how they read absence.**

The first two are mostly answered by existing theory: Blackwell sufficiency, multi-terminal source coding, information
structures in games, and the view-update problem. The third is not, as far as this search found. It is also the one that
explains contradish's empirical results. A transformation causes **silent** loss exactly when its output is itself a
well-formed complete record of a *different* state. That happens when it deletes the expression of a **marked** value,
one whose unmarked alternative is expressed by absence: a time limit, the scope of consent, a condition, a hedge, a scope
restriction, an exception, negation, provisional status. Consequences:
- correctly specified readers never lose silently;
- no audit of the output alone can detect silent loss;
- it is predictable from the input;
- it can always be turned into visible loss at a cost of one marker per distinction, whatever the value's entropy.

**Silent loss is never forced by compression. It comes from writing the output in the same language as the input,
without a mark of incompleteness.**

## 2. What is already known

| Requirement on the transformation | Settled by | What it says | Status for this project |
|---|---|---|---|
| Keep every future decision of one agent | Blackwell (1953): comparison of experiments | Lossless for all decision problems iff the output is a sufficient statistic (the input is a garbling of it) | Known. Cite |
| Keep future behaviour exactly, minimal state | Myhill–Nerode. For agent authorization: ResidualAuth (arXiv 2609.08062) | Minimal state = classes of pasts with identical futures under every continuation, other parties' inputs included | Known, including for authorization |
| Keep decisions of several receivers with different side information | Heegard and Berger (1985), Kaspi; Wyner–Ziv; successive refinement | Rate–distortion region for decoders that may or may not have side information; general many-decoder problem open | Known, with open problems that are not ours |
| Keep equilibrium outcomes among several strategic users | Bergemann and Morris (2016), Bayes correlated equilibrium and individual sufficiency; Lehrer, Rosenberg and Shmaya (2013), garbling and outcome equivalence | Blackwell's order fails in games. "Individual sufficiency" is the order under which more information shrinks the equilibrium set | Known. Per-user sufficiency is not joint sufficiency |
| Keep the ability to update or correct the source through the transformed view | Bancilhon and Spyratos (1981), constant complement; lenses (Foster, Pierce et al. 2005/2007; symmetric lenses) | An update through a view is translatable iff it can be done holding a complement fixed. The complement is what correction needs beyond the view | Known. Correctability = keeping a complement |
| Answer a query from the transformed data | Nash, Segoufin and Vianu (2010), views and queries: determinacy and rewriting | When views determine a query; decidability by language | Known |
| Trace each output to its sources (deletion propagation, trust) | Green, Karvounarakis and Tannen (2007), provenance semirings | Provenance as algebraic annotation carried through transformations | Known |
| Keep some parties *from* recovering | Secret sharing (access structures); contradish's private-acquisition manuscript | Who may recover what is an access structure; randomness and share-size costs | Known field; our exact results are model-specific |
| What a reader infers from absence | Reiter (1978) closed-world assumption; default logic (Reiter 1980); Gricean quantity and exhaustivity; linguistic markedness | Absence read as the default/negative value | Known as reasoning principles, **not, as far as found, as a theory of what transformations must preserve** |
| Readers with a wrong model of how their data were generated | Esponda and Pouzo (2016), Berk–Nash; misspecified learning | Behaviour and belief under misspecification | Known. Silent loss is an instance (Proposition 1) |

**Empirical instances, all consistent with section 3:**
- **contradish:** time limits and consent lost silently; standing, order and dispute lost visibly.
- **Compaction Cliff** (arXiv 2608.22752): a human-rated "weakened" class, mostly dropped qualifiers.
- **Endogenous authorization laundering** (NeurIPS 2026): false authority after memory updates.
- **Peters and Chin-Yee** (R. Soc. Open Sci. 2025): LLM summaries were nearly five times as likely as human ones to
  generalise findings. One example: "was effective in this study" became "is effective".

## 3. The formulation

**States and records.**
- S is a finite set of states with a prior π > 0.
- Each state has a complete record x(s) in a language L. The map x is injective.
- A transformation T maps L to L, possibly randomized: summaries are written in the same language as records.
- A distinction is a function k : S → V.

**Readers.** A reader maps an output z to a belief over S.
- The **correctly specified** reader for T uses the true likelihood: belief(z) = π(· | T(x(s)) = z).
- The **closed-world** reader presumes the output is complete. If z = x(s′) for some s′, it believes s′ with
  certainty. Otherwise it recognises the record as incomplete and spreads its belief over the states consistent with z.
  This set always includes the true state.

**Outcomes for distinction k at state s, with z = T(x(s)):**
- **retained:** belief(z) puts mass 1 on k(s);
- **visible loss:** belief(z) is non-degenerate on k;
- **silent loss:** belief(z) puts mass 1 on some v ≠ k(s).

**Proposition 1: correctly specified readers never lose silently.** If the correctly specified reader puts mass 1 on
k = v, every state with positive prior that can produce z has k = v. So silent loss at any possible state is impossible,
and loss shows only as uncertainty. This holds for randomized T with the support of the likelihood.
*Proof:* the posterior's support is the set of states that can produce z. ∎
*Reading:* silent loss is a property of how the output is read, not of how much information it keeps. It requires a
reader whose model of the transformation is wrong. The common case is the presumption that a summary is complete.

**Proposition 2: characterization under closed-world reading.** For the closed-world reader:
- k is lost silently at s iff T(x(s)) = x(s′) for some s′ with k(s′) ≠ k(s);
- if T(x(s)) is not a complete record of any state, k is retained or lost visibly, never silently;
- if T(x(s)) = x(s′) with k(s′) = k(s), k is retained.

*Proof:* if z = x(s′), the reader is certain of s′, so certain of k(s′). Otherwise its belief covers the true state, so
it cannot be certain of a wrong value. ∎
*Reading:* **a loss is silent exactly when the output is a well-formed record of another state.**

**Corollary (markedness).** Suppose records are compositional and k has an **unmarked** value v₀ expressed by
absence: deleting k's expression from x(s) gives x(s with k replaced by v₀). Then a transformation that deletes that
expression causes silent loss at every state where k ≠ v₀. If k has no unmarked value, so that every value is expressed
and no state lacks one, deletion gives a non-record and the loss is visible.

| Distinction | Unmarked value (expressed by absence) | Predicted loss on deletion | Evidence |
|---|---|---|---|
| time limit | no limit: still in force | silent | contradish: confirmed (9 of 24 per cell for Sonnet handoff) |
| scope of consent | unrestricted | silent | contradish: confirmed, weaker |
| condition | unconditional | silent | not yet measured: contradish P4 is a prospective test |
| hedge or epistemic qualifier | categorical | silent | consistent with Peters and Chin-Yee 2025 (OR 4.85 for generalisations) |
| scope restriction ("in this study", "for EU customers") | universal | silent | consistent with Peters and Chin-Yee ("was effective in this study" → "is effective") |
| exception ("except X") | no exceptions | silent | not measured |
| negation | affirmative | silent | not measured here |
| provisional status ("draft", "proposed") | final | silent | not measured |
| who set it (standing) | none: every instruction has a setter | visible | contradish: confirmed (0 confident wrong answers in every recorded retention cell) |
| which came first (order) | none | visible | contradish: confirmed |

**Proposition 3: auditing the output alone cannot detect silent loss.** Let s and s′ be as in Proposition 2, with
T(x(s)) = x(s′). Suppose state s′ can occur and that T leaves x(s′) as it is (a record with nothing to lose on k).
Then any audit d that sees only the output gives the same score to the silent loss at s and to the correct record of
s′. Restricted to such pairs, its ability to separate silent loss from correct records is at chance.
*Proof:* d sees the same input in both cases. ∎
In contrast, whether s has a marked value of k, and whether T deleted its expression, are both readable from x(s)
before or alongside T. Silent losses are therefore **predictable from the input and undetectable from the output**.
- **This is a structural explanation of contradish's only distinctive empirical result,** foresight AUC 0.841 against
  hindsight 0.661. That auditor saw both input and output, so it could in principle detect the loss. But it had to
  notice an absence, which Proposition 3 makes the hard case.

**Proposition 4: visibility is cheap; silence is never forced by capacity.** Let T be any transformation and K a set
of distinctions. Let T′ = T plus, for each k in K whose expression T deleted, a marker "[not carried: k]" from outside
L's record syntax. Then:
- under closed-world reading, T′ causes no silent loss on K;
- T′ is at least as informative as T (Blackwell);
- T′ adds at most |K| markers, about |K| · log₂(|K| + 1) bits, independent of the entropy of the values it fails to
  keep.

*Proof:* T′(x(s)) is not a complete record whenever a marker is present, so Proposition 2 gives visible, not silent,
loss. T is a garbling of T′ (delete the markers). ∎
*Reading:*
- **Every silent loss is manufactured by the output format, not forced by compression.**
- The marker has to be placed by something that knows what was deleted, which means checking against the input.
  contradish's own data show why that matters. When the writing model was simply asked to mark omissions, silent losses
  did not fall significantly (chains C4: −0.05 [−0.12, 0.02]). `contradish/foresee.py` places markers mechanically from
  the input.

**Proposition 5: several parties.** Different users of the same output can read absence differently. The same T
can be lossless-in-effect for an open-world reader and silently lossy for a closed-world one. So what must be kept
verbatim is set by the **most closed-world reader with a decision at stake** on k. For everyone else, markers suffice.

The requirements in section 2 are **independent**: for each pair, a transformation can meet one and fail the other.
- **Decision sufficiency without correctability.** Keep a rule's value, drop who set it. Every decision is unchanged,
  but the setter's exclusive right to revoke can no longer be honoured, because no complement is kept. This is
  contradish's standing finding.
- **Correctability without silence-freedom.** A complement held elsewhere (a log) keeps updates translatable, while the
  output read alone still misleads a closed-world reader.
- **Per-party sufficiency without joint sufficiency:** Bergemann and Morris.
- **Silence-freedom without decision sufficiency:** markers everywhere, with content gone.

## 4. What is new here, and what is not

**Not new:**
- Blackwell, Myhill–Nerode, multi-terminal coding, information in games, constant complement, determinacy, provenance,
  secret sharing, the closed-world assumption, markedness and misspecified learning.
- Each proposition above is short. None is deep mathematics.

**Possibly new, not established:**
1. **Treating silent loss as a property of a transformation together with its readers' semantics,** with the exact
   characterization (Proposition 2) and the markedness corollary. This predicts *which* distinctions fail silently from
   their linguistic form alone, before any data.
2. **Unifying four separate empirical literatures under it:** AI-memory authority and constraint loss,
   summary-generalization bias, contradish's time and consent results, and qualifier "weakening" in compaction.
3. **The input-predictable, output-undetectable asymmetry** (Proposition 3) as an explanation of why foresight beat
   hindsight.
4. **"Silence is manufactured"** (Proposition 4): a design principle with a cost bound.

The searches for prior work combining markedness or the closed-world assumption with summarization or transformation
loss were few: two queries and the reading above. **A targeted search in pragmatics (omission and exhaustivity
implicature in summaries) and in database theory (incomplete databases under closed-world semantics after views) is
required before any claim.**

## 5. Why this could matter

It gives one answer to the question, across very different settings:
- **Preserve what readers will decide on.** Known theory.
- **Preserve a complement for anyone entitled to correct.** Known theory.
- **Never delete a marked value without marking the deletion.** New, if it holds.

The third rule is cheap, checkable and predictive. It names in advance the distinctions every summarizer, memory
system, handoff, compression or translation will lose silently: limits, scopes, conditions, hedges, exceptions,
negations and provisional status. Those are the ones that change what may be done.

## 6. Prospective tests (cheap; machinery exists)

| Test | Prediction fixed now | Instrument |
|---|---|---|
| T1: new marked kinds | Among lost distinctions, the silent share for hedge, scope restriction, exception, negation and provisional status is ≥ 0.30 each. For kinds with no unmarked value (setter, order, which of two named options) it is ≤ 0.10 | chains generator with new kinds, plain arm |
| T2: output-only versus input-and-output audit | On marked-deletion cases, an auditor shown only the output has AUC within ±0.05 of 0.5; one shown both is above it | hindsight auditor, two arms |
| T3: markers placed from the input eliminate silent loss | `foresee` markers bring the silent share to ≤ 0.02 at ≤ 5% added length. Writer-placed markers (C4 style) do not | foresee arm against writer-marked arm |
| T4: markedness over position | Silent share is predicted by markedness, not by where the qualifier sits or how long it is: the logistic coefficient on markedness stays significant with position and length controlled | same data |

T1 is the decisive one. Its predictions come from the linguistic form of each distinction alone, written before any
run.

## 7. Next steps

1. The targeted novelty search in section 4.
2. Write T1–T4 as a preregistration. It replaces the broader four-level draft (`docs/PREREGISTRATION_levels.md`), whose
   levels 1–4 are largely covered by others.
3. Have someone in formal pragmatics or database theory read sections 3 and 4 before anything is run.
