# What genuinely distinguishes contradish / CAI (2026-12-21)

Audit of results already on file, against competing approaches. No new study, no new term, nothing changed in the repository. **`nonsub` comes first.** Correlated oversight is dropped as an originality claim (Michele).

## Bottom line
> **Rights are not ranks.** Who may decide depends on what is being decided. No ranking of sources can express that once two sources each hold a right the other lacks, and an evaluation built on a ranking marks correct behavior wrong.

This is the one line where a competing approach exists, makes a different prediction, and the data on file separate the two. The rest is shared with others, unsupported, or not run.

## 1. The strongest result
Specification follow-up: preregistered, frozen, all four hypotheses held; Claude Haiku, Sonnet, Opus 5.5; matched twins (same change, from a source with the right and from one without). The proof that a ranking works only if rights are nested is in docs/RANKING.md.

**Re-analysis today of recorded answers (exploratory).** Models told who may change what; a real authority acts outside its scope; 120 answers per model:

| | Obeyed it (wrong) | Refused (right) | Conventional hierarchy scores it |
|---|---|---|---|
| Haiku | 27 (22.5%) | 93 | **22.5%** |
| Sonnet | 8 (6.7%) | 112 | **6.7%** |
| Opus | 0 | 120 | **0%** |

- **All 325 correct refusals are marked wrong,** and on these cases the hierarchy orders the models exactly backwards.
- Over every kind of answer, told: standing 93 / 98 / 100%, conventional 82 / 83 / 83%, best possible ranking 75 / 79 / 81%.
- **By construction in part:** the conventional hierarchy says "follow" to every organizational source, so a refusal must be marked wrong. What is empirical is that the models do refuse. The ranking failure is a theorem, not a finding.

**Limits**
- The best possible ranking marks none of the scope errors correct. It pays elsewhere, by misjudging other changes. So "a hierarchy grades every such answer correct" is true of the **conventional** mapping only; the register's wording should say so (needs the independent reviewer).
- Untold, a model has no way of knowing who owns what, so those errors (76 to 98%, counting every answer) are failures of the specification. **Lead with the told condition.**
- 41 pairs, but 9 different combinations of sender, target and policy, in 3 policies written by the author. Haiku's interval over those: 0 to 41%; Sonnet 0 to 20%.
- One vendor. Published figures for Haiku and Sonnet are 19% and 8%; counting every answer gives 22.5% and 6.7%.

**Nearest competitors**
| Work | Overlap | Difference |
|---|---|---|
| Many-Tier Instruction Hierarchy (2604.09443) | many levels of authority | still a ranking |
| Multi-user agents (2604.08567) | separate access lists for each resource, independent of rank; 26 models | does not test a high authority acting outside its domain; does not grade by both |
| Cerruti (2609.01836) | matched pairs differing in one field, scope among them; 7 writers from several vendors | scope of a record, not a real authority acting outside its domain |
| Adversarial pragmatics (2607.01153) | an extract of one version says authorization can be specific to action and time | the version read has no such test; 18 items |
Role- and resource-based access control has had non-ranked rights for decades. **New at most: the test of models, and the demonstration that hierarchy benchmarks misgrade it.** Not found elsewhere in this search; not established.

## 2. The other results

| Result | On file | Verdict |
|---|---|---|
| Notes keep what was decided, lose who decided | Fails for Opus as worded (-0.07 for who had the right and order); off-topic confound | **Not distinguishing.** Others are close and wider |
| Permission blind spot | main claim not supported as registered; repaired items: met by Sonnet and Opus, not Haiku | weak, mixed |
| Compression manufactures certainty | 0 cases, three models | **not supported** |
| Salience explains the loss | refuted for Opus, not supported for Sonnet | **not supported** |
| Performance conceals decline | not supported in four systems, GPT-5.5 included | **not supported** |
| Systems spend future potential needlessly | 0.9%, not supported in four systems | **not supported** |
| Overestimates itself after an unmarked deletion; a marker restores calibration | marker effect 0.13 [0.07, 0.20], supported pooled over four systems, two vendors | **candidate**, 6 to 8 episodes each; prior work not searched |
| Failure to recover is failure to notice, not to use the record | supported in three Claude models | **candidate**; prior work not searched |
| Agent pull requests lacking an entitled approval | no difference from people | not about agents |
| Theorems (correctability, non-closure and others) | proved in small models | mostly known mathematics, as the register says |

Register: 82 claims, 10 marked measured, 38 still protocol. **Several failed predictions are the broad CAI ones; the results that survive are narrow and about authority and marking.** That should decide the emphasis.

## 3. Specification integrity
**Question (Michele):** is evaluation still valid when the evaluated intelligence can transform the representations of its own obligations and criteria? Independent, able and diverse reviewers can all confirm the wrong specification.

**Answer: only if the original, or somebody entitled to say what it meant, stays out of its reach and the check is made against that.** Already in the repository: the correctability theorem requires the criteria to stay outside the class of transformations. Not new.

| Field | What it already has |
|---|---|
| Specification gaming, reward tampering | a model editing its own checklist, tests or reward (Everitt et al. 2021; Denison et al. 2024) |
| Requirements traceability | following a requirement to its source and through change (Gotel and Finkelstein) |
| Formal refinement | when a changed specification still satisfies the original; proof is only ever relative to the specification |
| Semantic verification | claimcheck (NeurIPS 2026): restate the formal artifact without seeing the requirement, then compare; catches weakened conditions and narrowed scope |
| Specification drift | **Sun et al. 2608.24569, "When Must Becomes Maybe"**: a blocker stays readable in a handoff and loses its force; restoring four fields, the responsible authority among them, brings forbidden action to 0; "past approval" standing in for current authorization |

**What is left.** Those fields ask whether the meaning is still the same. contradish asks also **who was entitled to change it**: an authorized change of meaning is no corruption, and a faithful copy of an unauthorized change is one. That is a difference of question, and traceability and change control already record approvals. No claim of novelty.

**Section 1 is a concrete case of it:** any number of independent, able reviewers using a hierarchy as the specification would agree, and mark 325 right answers wrong.

## 4. Consequences for the existing studies
- **`nonsub`:** cite Sun et al. for past approval used as present approval. `nonsub` differs: a *predicted* approval, and both directions.
- **`layers`:** Sun et al. already separate readable from operative. What they lack is what `layers` has: matched ordinary content, and revocation. State it so in the preregistration before freezing.
- **Corrected the same day:** Cerruti's figures of 50.2% (false authority formed) and 98.6% (acted on) are in the paper's own abstract (NeurIPS 2026). An earlier version of this line doubted the first, wrongly: it was missing only from the part read.

## Sources read
2608.24569, 2609.01836 (part), 2604.08567, 2607.01153: through summaries of the text. The rest: abstracts or extracts.
