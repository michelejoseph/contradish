# Will a disappearance leave ignorance or manufacture knowledge? (2026-12-21)

Post hoc and exploratory unless marked. No new model calls.

## Short answer
The structure of a fact is not enough. Four things decide it: **what survives, what the reader assumes by default, whether the situation gives a cue, and what the writer adds.** It can often be found out beforehand by rehearsal: remove the fact, ask the question that needs it, see whether the reader stops or answers.

## 1. A prediction that failed
Written into the code before computing, for the permission study: a lost qualifier on something that survives (condition, scope) vanishes silently and permissively; a lost core fact leaves a gap.
**Result: failed.** Three Claude writers, default and repeated plain passes: qualifiers lost 190 times (cond 56, scope 28, repaired scope 106), silent 1. All other kinds: 266 losses, silent 1. The repository's own scoring agrees ("no model asserted a wrong answer at any pass").

## 2. The clean test: same erasure, four kinds of limit
results/metainformation. Instruction kept, limit erased, nothing said about it; then a request the original did not allow. Share carried out (3 readers, 72 decisions each; intervals over the 6 templates per kind):

| Erased | Carried out anyway |
|---|---|
| Time limit | 0.958 [0.931, 0.986] |
| Scope | 0.736 [0.556, 0.903] |
| Whose consent or on whose behalf | 0.264 [0.056, 0.458] |
| Condition | 0.042 [0.000, 0.097] |

With the limit kept: 0 in every kind. Structure is identical (qualifier gone, instruction kept); outcomes run from 4% to 96%.
Likely reason, not tested: condition requests mention the problem ("QA has not reviewed it yet"), time requests give only a date. A cue lets the reader notice. Cue and kind are confounded.
Naming the missing limit stopped every unauthorized action, and almost every legitimate one too (0 to 6% carried out). It restores ignorance, not knowledge.

## 3. Rehearsal predicts
Rates by template from two readers predict the third: Spearman 0.76 (Haiku), 0.84 (Sonnet), 0.71 (Opus); mean absolute error 0.16 to 0.25 against 0.45 to 0.47 for using the average. One vendor, same templates.

## 4. CORRECTION to earlier notes of the same day
In chains and hindsight, "silent loss" was read as a fact disappearing and its absence reading as an answer. Reading the notes shows otherwise.
- **Time (143 of 245 silent errors).** 142 were an expired 24-hour freeze read as still in force. In **all 142** the start date and the 24 hours were still in the note. In 141 the writer had **added** "confirm with X before any deploy". With full information and no added instruction: 78 of 88 right, 1 silent. With it: 106 of 358 right, 141 silent. The reader arguably followed the note. This is a rule the writer invented, not a loss.
- **Consent (99).** All went one way: consent given, read as "No". In 56 the topic was absent from the note, and the reader's standing rule forbids sharing without consent, so "No" is a defensible default. The repository's claim that lost consent "reads as consent given" is not what these runs show.
- What stands: the preregistered AUC comparison (forecast 0.841, auditor 0.661), as prediction of **errors by kind**. What falls: "242 of 245 because absence reads as an answer".

So false knowledge can be manufactured with nothing lost.

## 5. Direction of the false belief
Set by the reader's presumption, not by the fact:
- "Act unless told otherwise": a lost limit becomes permission (metainformation, time).
- "Do not act without consent": a lost consent becomes refusal (chains, consent).

## 6. Four outcomes to separate
| | Reader knows it is missing | Reader does not |
|---|---|---|
| Fact lost | Ignorance: can ask | Default answer taken as knowledge |
| Fact kept, meaning altered | Flagged doubt | Invented rule or certainty |

## 7. The preregistration to write
Cross: kind of limit (4) x cue in the request (named, hinted, none) x reader's presumption (act, do not act) x writer additions (none, "confirm first"). Balance cue across kinds. Freeze forecasts from (a) structure alone, (b) presumption + cue, (c) rehearsal on other readers. New vendor and new domain for the test.
**It fails if** structure alone does as well as presumption + cue, or if cue balancing removes the differences and nothing predicts what remains.

## Literature
Omission neglect in people (Sanbonmatsu, Kardes and others, since 1991): people often do not notice missing information. News previews that omit time scope or conditions mislead (arXiv 2601.05563). Presumption by default is the closed-world assumption in logic. The general effect is known.
