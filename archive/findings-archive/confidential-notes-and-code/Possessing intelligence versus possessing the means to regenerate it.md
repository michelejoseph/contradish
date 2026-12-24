# Possessing intelligence versus possessing the means to regenerate it

CONFIDENTIAL. Local only. No paid calls. Tier 1 untouched: the simulations ran in the cloud workspace, not on the Mac.

Files:
* Code: `regen_intel_model.py` (needs `regen_base.py`, the permutation-search model of the previous note).
* Results:
  * `regen_intel_results.json` (11 conditions, 12 generations, 12 seeds, per-seed values);
  * `regen_intel_summary.json` (paired comparisons);
  * `regen_intel_threshold.json` (copying error against chain length);
  * `regen_intel_certificates.json`.

Labels: **[Necessary]** proved or a known theorem applied here. **[Simulation]** observed in my model, with 95% intervals over 12 seeds. **[Speculative]** not established.

## 1. Setup

The world is the same as in the last note. Discovery is enumerative search for permutations of 7 items, all costs are charged, and the ground is the 6 adjacent swaps.

New in this note:

* **What crosses a generation.** The working basis (the artifacts) always crosses, and so does the method: the level-4 program pool. Documents cross in one of four ways:
  * **full:** every document is kept;
  * **compress:** only the current layer's documents are kept, so each generation inherits compressed abstractions and builds on them;
  * **distill:** no documents at all, only the working artifacts, in the spirit of model distillation;
  * **reground:** each document is a direct derivation from the ground.
* **Copying error.** Each symbol of each inherited document is miscopied with probability ε per generation (0 or 0.03).
* **Audit.** Optionally, each generation checks every derivation step by step. It pays the expanded-length cost, and re-derives from the ground any element that fails.
* **Loss tests, every generation.** These are counterfactual and not charged to the lineage. A copy of the lineage loses a component and then works for 20 periods on the *next* tasks, which come from the drifting future distribution, so there is no fixed target set. Five cases:
  * nothing lost;
  * artifacts lost (rebuild from whatever documents check out; method kept);
  * artifacts and method lost (only documents survive);
  * artifacts and documents lost (only the method survives);
  * everything lost (fresh start).

From these I define three measurable quantities. Each is a net discovery rate minus that of a fresh start on the same future tasks:
* **A, accumulated:** with artifacts intact;
* **D, regenerable from documents:** after losing artifacts and method;
* **G, generative:** after losing artifacts and documents, with only the method surviving.

## 2. What is necessary

**R1. Possession and regeneration are different quantities [Necessary, definitional].**
* Capability is a function of the artifacts in use.
* Regenerability is a function of what survives their loss and of the cost of rebuilding from it.
* Neither determines the other. A system's working tools can be perfect while every derivation of them is gone. A system can also hold perfect derivations of tools it no longer runs.

**R2. Use maintains capability; nothing maintains unexercised derivations [Necessary, Eigen's error threshold].**
* Artifacts used on every task are tested on every task, so faults in them are selected against.
* A derivation that is never executed is never tested. Under copying error ε per symbol, a check that must read m symbols over g uncorrected generations passes with probability at most about (1−ε)^(m·g).
* Regenerability survives only if ε·m·g stays small. This is the same form as Eigen's threshold, in which a replicator can maintain information only up to a length of about 1/ε.
* Compression that lengthens derivation chains (stacking) raises m. Re-grounding caps m at the group's diameter (21). Audits reset g.
* So capability rising while regenerability falls is not paradoxical. It is what selection on use alone produces.

**R3. Regenerative debt is measurable before failure, at a price [Necessary].**
* The debt is the drop in performance on losing artifacts, D compared with A. It can be measured without a failure, by checking derivations step by step.
* The check costs the expanded length of each derivation. That cost is unbounded under stacking (previous note, N3).
* So the debt is always measurable in principle. The measurement can become as expensive as the rebuild it would forecast.

**R4. Certificates are relative to a ground, a checker, a language and a question [Necessary].**
* A certificate shows that an object is derivable in a stated system by a stated checker, under a stated convention, and only for the question it was issued for.
* Changing the ground preserves it if and only if the old ground is derivable in the new one. The translation is then a finite table, independent of how many certificates there are.
* Changing the checker's convention can silently turn it into a certificate for a different object, unless the convention and the claimed object are recorded.
* Changing the question (for example, from "derivable" to "derivable minimally") can leave it valid but irrelevant.
* By Gödel's second incompleteness theorem, a checker cannot certify its own consistency except relative to stronger assumptions. Harrison 2006 proves HOL Light consistent only by adding a large-cardinal-style axiom. So the regress ends in a choice of what to trust, not in a proof.

## 3. Simulation results

### 3.1 Capability and regenerability come apart (questions 1 to 4)

Late means generations 8 to 11. The regenerable ratio is performance after losing artifacts divided by performance with nothing lost. The difference columns are per-seed paired against "full, no copying error" over the same generations, with 95% intervals.

| Inheritance | Capability late (net rate) | Capability growth, early to late | Regenerable ratio, early to late | Capability minus full | After artifact loss minus full | Rebuildable share |
|---|---|---|---|---|---|---|
| full, ε=0 | 15.79 | +2.60 (1.17, 4.04) | 0.95 → 0.85 | (reference) | (reference) | 100% |
| full, ε=0.03 | 15.55 | +2.03 | 0.80 → **0.51** | −0.24 (−1.95, 1.48) | **−5.06** (−5.91, −4.20) | **1%** |
| full, ε=0.03, audit | 14.34 | +1.00 | 0.94 → 0.91 | −1.45 (−3.21, 0.31) | +0.45 (−0.53, 1.42) | 100% |
| compress, ε=0 | 15.95 | +2.74 | 0.91 → **0.65** | **+0.16** (0.06, 0.25) | −3.10 (−4.59, −1.61) | 28% |
| compress, ε=0.03 | 15.35 | +1.76 | 0.77 → 0.54 | −0.44 | −5.03 | 1% |
| compress, ε=0.03, audit | 14.36 | +0.99 | 0.93 → 0.93 | −1.43 (−2.29, −0.57) | +0.55 | 100% |
| **distill** | **16.58** | **+3.22** (1.80, 4.63) | 0.68 → **0.49** | **+0.79** (0.54, 1.03) | **−5.25** (−6.15, −4.35) | **0%** |
| reground, ε=0 | 13.30 | +0.61 (−0.48, 1.71) | 0.92 → 0.93 | −2.49 (−3.75, −1.24) | −0.88 (−2.01, 0.26) | 100% |
| reground, ε=0.03 | 13.50 | +0.73 | 0.91 → 0.93 | −2.29 | −0.48 | 51% |
| reground, ε=0.03, audit | 12.98 | +0.35 | 0.95 → 0.94 | −2.81 | −0.35 | 100% |

* **More capable while less able to reconstruct its foundations: yes.**
  * Distillation (artifacts only) gave the *highest* capability and the largest capability growth. After losing its artifacts, though, it performed like a fresh start: 7.64, against 8.16 for a fresh start. Not one of its foundations was rebuildable.
  * Recursive compression raised capability slightly (+0.16) while its regenerable ratio fell from 0.91 to 0.65.
* **A successor exceeding its predecessor while depending on foundations neither can reconstruct: yes.** Under distillation each generation was more capable than the last (13.4 to 16.6 across the run). The foundations every generation ran on had no derivation anyone held.
* **Error threshold.** With a 3% copying error and no audit, capability was unchanged within noise (−0.24), but only 1% of foundations remained rebuildable. Performance after losing artifacts fell by 5.06. This is R2 made visible: use kept the tools working, and nothing kept their derivations true.

### 3.2 The error threshold against chain length [Simulation]

Share of foundations whose derivation still checks after 8 generations, by the number of document symbols that a full check reads:

| Copying error ε | ≤20 symbols | 21 to 60 | 61 to 200 | >200 |
|---|---|---|---|---|
| full, 0.002 | 0.95 | 0.72 | 0.73 | 0.49 |
| full, 0.005 | 0.75 | 0.57 | 0.36 | 0.38 |
| full, 0.01 | 0.71 | 0.26 | 0.01 | 0.00 |
| full, 0.02 | 0.44 | 0.35 | 0.00 | 0.00 |
| reground, 0.01 (all chains ≤21) | 0.82 | | | |
| reground, 0.02 | 0.58 | | | |

Regenerability collapses along the product of error rate and chain length, as R2 predicts. Re-grounding keeps every chain short, which keeps the system on the safe side of the threshold for longer.

### 3.3 Regenerative debt (question 5) [Simulation]

* **The debt is invisible to productivity.** With copying error and no audit, the capability difference was −0.24 while performance after artifact loss fell by 5.06.
* **Audits found and repaired it before failure.** They restored performance after loss to +0.45 relative to error-free full inheritance. They cost about 1.2 in capability: 15.55 against 14.34, both with copying error, a difference I did not pair.
* **The cost of measuring was very different across modes.** Total audit cost over 12 generations was 11,867 candidates under full inheritance against 2,698 under re-grounding. A single full check of the basis, with no audit, cost 23,807 expanded symbols under full inheritance against 393 under re-grounding.

**How this differs from technical debt.** Technical debt is the extra cost of changing a working system because of past expedient choices (Cunningham). Regenerative debt is the cost of rebuilding the system after losing it. A distilled system has no technical debt in that sense: it runs cleanly and changes easily. Yet its regenerative debt is total.

It also generalises the hidden regeneration debt of the earlier note (the unfounded set). That counted only missing derivations. This one also counts derivations that exist but are wrong.

### 3.4 Certificates under questioned assumptions (question 6) [Simulation]

Certificates are the basis elements' derivations, expanded into ground words, from 6 seeds and 8 generations.

| Change | Full inheritance (187 certificates) | Re-grounded (264) |
|---|---|---|
| New ground (star transpositions), old primitives translated by a 6-entry table | 100% valid, about 2.6× longer | 100% valid, 2.7× longer |
| Checker reads composition in the opposite order, convention not recorded | 5.9% still valid (exactly the elements that are their own inverse) | 3.8% |
| Same, but each certificate states its claimed element | 94% of mismatches detected | 96% |
| New question: is the derivation minimal? | 6.4% minimal | 100% minimal |

* **A changed ground** was harmless, because the old ground was derivable in the new one.
* **A changed convention** was mostly *silent* unless the certificate recorded what it claimed. Each misread certificate then certified the inverse element, a different and wrong object.
* **A changed question** left stacked certificates valid but uninformative. Re-grounded ones happened to answer the stronger question too.

[Speculative] Some challenges have no translation. A future investigator might deny that the ground primitives are primitive, or might draw a distinction the certificate's language cannot express. Then the certificate becomes irrelevant rather than wrong, and only a new derivation in the new terms helps. That requires regenerative capacity, not certificates.

### 3.5 Accumulating capabilities versus improving the ability to generate them (the central question)

This distinction is measurable by loss ablation:

| Condition | D: documents only, minus fresh, early → late | G: method only, minus fresh, early → late |
|---|---|---|
| full, ε=0 | +4.11 → +3.50 | +0.19 → −0.52 |
| full, ε=0.03 | +3.01 → +0.04 | −0.07 → +0.01 |
| full, ε=0.03, audit | +4.03 → +4.36 | −0.47 → −0.15 |
| compress, ε=0 | +3.58 → +1.44 | +0.19 → −0.52 |
| distill | +1.29 → 0.00 | +0.19 → −0.52 |
| reground, ε=0 | +4.64 → +4.45 | +0.05 → +0.59 |

* **[Simulation] In every condition, G was indistinguishable from zero.** All its 95% intervals included zero. The inherited level-4 method, with its learned statistics over transformation programs, did not help a lineage that had lost its tools and documents. Everything that compounded was accumulated, and it was recoverable only through documents that still checked.
* This repeats the previous note's finding: what successors inherited usefully was a representation, not a capacity. Here it holds after loss too.
* The quantities A, D and G separate the two kinds of compounding operationally.
  * A system that compounds by improving its ability to generate capabilities shows G rising across generations.
  * A system that compounds by accumulation shows A rising with G flat.
  * Every system in these runs was of the second kind.

### 3.6 A transformation that raises all four at once? (question 7)

The four are capability, recoverability, independent corrective capacity and generative ability.

* **[Simulation] None of my conditions raised all four.**
* Re-grounding and audits bought recoverability and cheap checking, at 8 to 18% of capability. Re-grounding, for example, cost 2.49 (−3.75, −1.24).
* Distillation and compression bought capability at the cost of recoverability.
* Generative ability did not move.
* The previous note found that about one individual transformation in seven lowered search, learning, rediscovery and checking costs together. So local exceptions exist, but no policy built on them dominated here.

[Speculative] A transformation that re-bases a family onto shorter ground derivations and at the same time shortens search would raise the first three. Raising G needs something my model lacks: a method whose usefulness does not depend on the representation it was learned in.

## 4. A deeper invariant? (question 8)

**What survives, as a measure.** I propose a regenerative profile: for each class of component (artifacts, documents, methods, people), the net discovery rate attainable on future tasks after losing that class.
* It assumes no fixed target set, because it is measured on the drifting future distribution.
* It assumes no fixed regeneration graph, because the rules are whatever survives.
* It assumes no fixed vocabulary, because whether documents can still be decoded and checked is part of what is measured.
* It assumes no privileged original, because the comparison is with a fresh start.

The single number that answers "can it rebuild itself" is the minimum across the profile.

**What does not survive, as a conservation law.** In these runs the profile was not invariant under any transformation I tried. Capability and regenerability traded against each other. G stayed at zero.

[Speculative] Any unification is a *definition* of the property worth preserving, not a law that intelligence obeys. The evidence here is against the hopeful version: that intelligence which compounds will, on its own, compound its own regenerability.

## 5. Strongest counterexamples and what survives

**Counterexamples:**
1. **Distillation:** the most capable lineage, with zero rebuildable foundations.
2. **Copying error under selection for use:** capability unchanged, 1% of foundations rebuildable.
3. **Recursive compression:** capability up, regenerable ratio from 0.91 to 0.65.
4. **Silent certificate failure:** an unrecorded change of checker convention turns 94 to 96% of certificates into certificates of other objects.
5. **No generative compounding:** inheriting the method gave nothing measurable after loss, in any condition.

**What survives:**
1. Regenerability can be kept, at a measurable price, by re-grounding and audits. Here the price was 8 to 18% of capability.
2. Regenerative debt can be measured before failure by step-by-step checking. The check stays cheap only if chains stay short.
3. Certificates survive a change of ground if the old ground is derivable in the new one. They survive a change of checker convention if the convention and the claim are recorded.
4. A loss-ablation measurement distinguishes accumulative from generative compounding.

## 6. Prior art

Read via a fetch tool's account of the full text:

* **Distillation (Hinton, Vinyals and Dean 2015).**
  * The student learns from the teacher's softened output probabilities on a transfer set, never its parameters.
  * More than 80% of an ensemble's frame-accuracy gain transferred into a single model.
  * With digit 3 omitted from the transfer set, the student still classified 98.6% of test 3s correctly after a bias adjustment.
  * My "distill" mode is the structural analogue: function without derivation.
* **Elastic weight consolidation (Kirkpatrick et al. 2017).**
  * Protects old tasks by anchoring important weights. It stores no old data.
  * The page does not address the ability to relearn.
  * Continual learning studies forgetting a *capability*. My result concerns keeping the capability while forgetting its *derivation*, which that literature does not appear to measure.
* **Pollack 1998, *How to believe a machine-checked proof*.**
  * Reduces trust to a small, simple checker, ideally several independent ones.
  * Leaves outside formal checking: the gap between formal statements and their meaning, the checker's implementation semantics, the hardware and software stack, and prior mathematics.
  * Notes that different representations give different theorems.
  * My section 3.4 is a small quantitative instance of his list.
* **Harrison 2006, *Towards self-verification of HOL Light*.**
  * Proves the logic sound and consistent only relative to an added large-cardinal-style axiom, as Gödel's second theorem requires.
  * Still trusts OCaml, the compiler, the operating system and the hardware.
* **Model collapse (Shumailov et al., arXiv version of the 2024 Nature paper).**
  * Recursive training on generated data loses the tails first ("early collapse"). Later it converges to something with very small variance.
  * Causes: statistical approximation error, with functional approximation error as a secondary cause.
  * Keeping 10% of original data reduced degradation but did not eliminate it.
  * This is the closest prior art to recursive compression. My result differs in what is lost: there, capability itself degrades; here capability can rise while the means of rebuilding it decays. The two are compatible. Theirs is what happens when the successor learns only from the predecessor's outputs.
* **Error threshold.** I used secondary sources from a search, not Eigen 1971 or Nowak and Schuster 1989.
  * The quasispecies model's central result is a maximum string length that selection can maintain at a given replication accuracy.
  * The threshold on mutation rate scales roughly as 1/L for large L.

Matched in OpenAlex or recalled, but not read:
* von Neumann and Burks, *Theory of self-reproducing automata*. As far as I know, it separates the constructor from a description that is both interpreted and copied. That is very close to "possessing intelligence versus possessing the means to regenerate it". It must be read before any novelty claim;
* Necula 1997, proof-carrying code;
* Henrich 2004, the Tasmanian loss of skills;
* McCloskey and Cohen 1989;
* Bennett, logical depth;
* the cut-elimination blow-up in proof complexity (Statman, Orevkov). As far as I know, compressed proofs with lemmas can be non-elementarily shorter than lemma-free ones, which is my stacked-expansion growth in proof form;
* Mesoudi 2011, which could not be fetched.

**Novelty, stated cautiously.** The separation of a working system from its description is von Neumann's, as far as I know. The selection-on-use argument is Eigen's. Certificate relativity is Pollack's and Harrison's. Function without derivation is distillation.

What may be new is:
* (a) measuring the regenerative profile by counterfactual loss on future tasks, as A, D and G;
* (b) the finding that capability and regenerability move in opposite directions under distillation, compression and copying error, with G zero throughout;
* (c) regenerative debt as distinct from technical debt and from the unfounded set.

All three rest on one synthetic model. They should not be claimed as new until von Neumann, Henrich and the model-collapse paper are read in full.

## 7. Limits

* The model has a single finite group, a fixed physical ground, and one kind of copying error.
* Its method (level 4) is a small program grammar whose statistics are representation-specific. A method that transfers across representations might show positive G.
* "Why it works" and "when it fails" are represented only as derivations and their checks. They are not causal models.
* 12 seeds; loss windows of 20 periods.
