# Regeneration debt: when externalised knowledge has costs

CONFIDENTIAL. Local only. No paid calls; tier 1 untouched (simulations ran in the cloud workspace, not on the Mac).

Files:
- Code: `regen_debt_model.py`.
- Results: `regen_debt_results.json` (all conditions, every 20 periods, 8 seeds) and `regen_debt_tail_means.json` (means over the last 100 periods, which smooths the lumpy toolchain transitions).

Labels: **[Formal]** proved, or a known theorem, applied to the stated model. **[Synthetic]** observed in my simulation. **[Hypothesis]** not established.

## 1. What changed from the previous model

Externalised knowledge is no longer free or permanent:

* **Documents** cost upkeep. They decay unless maintained, and each is written in a vocabulary of concepts.
* **Concepts** are living vocabulary. They fade unless used: building, maintaining, teaching or drilling with a document uses its concepts. A document whose concepts have died cannot be read.
* **Capabilities** break through obsolescence, at fast or slow rates. A broken one must be rebuilt from a readable recipe whose inputs are working; otherwise it is lost.
* **The toolchain** is upgraded every 25 periods. Each new tool is built with the previous one, and upgrades are rebuilt with the current tool, so a tool can come to be built with itself (self-hosting).
* **Abstractions** compress a family: one shared document in a new concept replaces per-member documents and re-bases the family on the abstraction. The abstraction's own document is written in the *old* concepts.
* **Methods** compress the generating process. They raise either the rate of discovering abstractions (`meta`) or the rate of creation (`process`). They are themselves documented, decaying, fast-obsolescing capabilities.

There is a fixed budget of 40 units per period. Rebuilding comes first; then maintenance (at most 45% of the budget), teaching, translation and drills; creation gets what is left. So the burden of knowledge slows the frontier endogenously.

Policies compared:
* **baseline:** keeps only the latest recipe of each capability. It checks only that each recipe's inputs work now.
* **bootstrap:** keeps and maintains the original recipe beside the latest, and creates a capability only if its inputs are reproducible from ground.
* **drills:** rebuilds a few bootstrap paths from ground every 10 periods, which exercises their vocabulary.
* **translate:** re-expresses documents into living vocabulary before their concepts die.
* **teach:** spends on fading concepts that maintained documents need.
* **full:** all four together.

Nothing here is free: storage, reproduction and interpretation all cost budget, and foundations and vocabulary can both disappear.

## 2. Formal results

**Definitions.** Recipes are Horn rules x ← inputs, each valid only while its document is readable.
* **Locally reproducible:** a working capability with some recipe whose inputs are all working now. This is what an ordinary "can we rebuild it?" check verifies.
* **Reproducible from ground:** the capability lies in the least fixpoint of the recipes started from nothing: the set computed by Theorem A's algorithm under the cost algebra.
* **Hidden regeneration debt:** the number of working capabilities that are locally reproducible but not reproducible from ground.

**Proposition 1 (local does not imply global) [Formal, known].** Local reproducibility of every capability means the working set W is a *supported* model of the recipes. Global reproducibility means W lies in the *least* model. These differ by the unfounded sets of W (Van Gelder, Ross and Schlipf 1991; it is the gap between Clark's completion and the least model). Hidden debt is exactly the greatest unfounded subset of W. The minimal example is a self-hosted tool, x ← {x}: always locally reproducible, never reproducible from ground. This is Thompson's trusting-trust situation stated as a fixpoint fact. The logic-programming result is standard and not mine. Applying it as the definition of regeneration debt may be new.

**Proposition 2 (debt arises only from deletions) [Formal].** The least fixpoint is monotone in the rules. Adding capabilities, recipes or documents can never remove anything from it. Therefore if every capability is reproducible from ground when created, the system can become irreproducible later only through deletions:
* a recipe replaced on upgrade;
* a document decaying;
* a concept dying;
* an input lost to obsolescence.

Preventing debt then reduces to the repaired closure theorem from the earlier audit. Every deletion must be gated by recomputing the fixpoint on the state that excludes what can lapse on its own. Every uncontrolled lapse must be covered by maintenance at least as fast as its hazard. Question 2's answer is therefore yes, and its cause is identified: individually reproducible creation plus ungated deletions.

**Proposition 3 (burden and compression) [Formal, elementary].** With budget B and an effective upkeep of m per independently reproducible capability, the sustainable reproducible stock is at most B/m.
* An abstraction covering k capabilities, kept alive across vocabulary turnover at an extra interpretation cost r per period, lowers total burden only if k·m > m + r.
* Its compression must outrun the reinterpretation it creates.

**Proposition 4 (knowledge vs process) [Formal, known].** Compressing knowledge shortens the stored description: Kolmogorov complexity. Compressing the generating process shortens the computation that produces it: Levin's Kt, or Bennett's logical depth.
* A short description of a deep object costs a long computation to regenerate, so storage-minimal can be regeneration-expensive. This is Theorem C's cost inflation in information-theoretic form.
* Process compression with no knowledge compression raises the creation rate without lowering upkeep per capability. Burden then grows with the stock, while the budget is fixed.

These are standard. The link to regeneration cost is the contribution, if any.

## 3. Simulation results [Synthetic]

Means over periods 300 to 400, 8 seeds.

| Condition | Working | Reproducible from ground | Hidden debt | Running but not even locally reproducible | Lost (total) | Creation per period |
|---|---|---|---|---|---|---|
| baseline | 1093 | 0.3 | 808 | 284 | 294 | 2.9 |
| baseline, no abstractions | 940 | 0.9 | 437 | 502 | 570 | 3.9 |
| bootstrap | 932 | 678 | 59 | 194 | 185 | 2.2 |
| bootstrap, no abstractions | 234 | 77 | 54 | 104 | 160 | 0 |
| full | 902 | 656 | 70 | 176 | 163 | 2.1 |
| full, budget doubled | 1123 | 983 | 7.7 | 132 | 103 | 3.0 |
| baseline, budget doubled | 1327 | 1.4 | 1062 | 264 | 285 | 3.9 |
| baseline + process methods | 1344 | 0.9 | 564 | 780 | 917 | 6.2 |
| full + process methods, no abstractions | 243 | 77 | 52 | 115 | 193 | 0 |
| full + both kinds of method | 1122 | 701 | 160 | 261 | 248 | 2.8 |
| full + meta methods | 919 | 687 | 47 | 185 | 174 | 2.2 |

**Q1. Hidden regeneration debt accumulates.**
* Under baseline, reproducibility from ground fell from 100% at period 40 to 0 by period 400, while the system grew to about 1,100 working capabilities, 69% of them still locally reproducible.
* Doubling the budget did not help (1,062 debt): the loss is structural, not a matter of resources.
* Debt is lumpy. Whole toolchain generations leave the reproducible set together when their bootstrap documents lapse.

**Q2. Every capability reproducible when created, the system later not.**
* Under bootstrap, nothing was created that wasn't reproducible from ground at that moment. Yet 59 capabilities later carried hidden debt, and 194 were running without even local reproducibility.
* So 73% of the working system was reproducible from ground, not 100%. This matches Proposition 2: deletions did it.

**Q3. Abstractions reduce total burden, including their own costs, but move part of it into interpretation.**
* With discipline and no abstractions, the system collapsed: creation stopped by period 180, working capabilities shrank from 358 to 212, and upkeep per capability ran at 0.1 against 0.04 with abstractions.
* So abstractions were a net reduction, their own documents and vocabulary included. They were not merely a transfer.
* The burden they moved is interpretive. Under faster vocabulary decay (rate 0.08), baseline lost 13 capabilities because their documents had become unreadable. Of 171 attempts to revive a dead concept from documents that also used living ones, 10 succeeded.

**Q4. Compounding capability vs compounding its rate.**
* Methods that raised the creation rate made the rate itself grow (4.3 to about 6.2 per period) under baseline. That is genuine rate compounding. But the system lost 917 capabilities and none was reproducible from ground.
* Under discipline, the same methods with no knowledge compression collapsed the system.
* Methods that only made abstractions easier to find did not raise the creation rate (2.2, against 2.1 without), and modestly lowered debt (47 against 70).
* Combining both under discipline raised the creation rate by a third (2.8 against 2.1) and more than doubled debt (160 against 70).
* **In no condition did the creation rate compound while the system stayed reproducible from ground.** Under the fixed budget, the disciplined creation rate drifted down (2.9 to 2.0), which is Jones's burden of knowledge, reproduced endogenously.

**Q5. Compressing knowledge vs compressing the process.** The simulation agrees with Proposition 4.
* Knowledge compression was necessary for sustainability.
* Process compression alone produced the fastest growth and the largest losses (917).
* They are not substitutes: process compression consumes upkeep budget that only knowledge compression frees.

**Q6. Specialisation when foundations obsolesce at different rates** (full policy):

| Foundation obsolescence | Working | Hidden debt | Lost |
|---|---|---|---|
| very slow (0.0005) | 941 | 47 | 141 |
| default (0.002) | 902 | 70 | 163 |
| same as the frontier (0.02) | 592 | 23 | 220 |

* Uniform fast obsolescence kept the system honest (lowest debt), because everything was rebuilt often, but it halved the system's size.
* The highest debt came from the mixed case: foundations broke rarely enough that their recipes drifted out of use, and often enough that they needed rebuilding.
* [Hypothesis] Specialisation is most fragile when the slowest-obsolescing layer is rebuilt on a timescale comparable to the lifetime of its vocabulary.

**Q7. Reinterpretation after the vocabulary disappears.**

| Condition (faster vocabulary decay, 0.08) | Lost through unreadable documents | Revivals succeeded / attempted | Lost (total) |
|---|---|---|---|
| baseline | 13.4 | 10 / 171 | 311 |
| translate | 0.5 | 0 / 1.5 | 363 |
| bootstrap | 0.75 | 2 / 23 | 187 |
| bootstrap + translate | 0 | 0.25 / 0.25 | 175 |

* **After** a vocabulary disappeared, reconstruction mostly failed (about 6% of revival attempts succeeded under baseline).
* **Before** it disappeared, re-expressing documents into living concepts nearly eliminated those losses. But it diverted budget, so total losses rose (363 against 311) when translation was used without bootstrap discipline.
* Under bootstrap, maintenance kept old vocabulary in use and translation became cheap (0 lost through vocabulary).
* So an inherited abstraction survived vocabulary loss only if it was re-expressed in time. I found no regime where it was *reconstructed* from its traces at useful rates. My revival mechanism is crude, so this is weak evidence.

**Q8. The correction floor.** I measured it as the cost of rebuilding a frontier capability from ground: the size of its grounded ancestry times build cost.
* Under bootstrap with drills, it rose to 88 by period 140 (435 working), then fell to between 36 and 57 while working capabilities grew to 927.
* With a doubled budget, it peaked at 151 (period 140) and fell to 62 while the system grew to 1,172.
* Under baseline it became undefined (infinite) by period 160.
* **So the floor can fall while the frontier expands**, because abstractions re-base families onto fewer prerequisites. But it fell only where deletions were gated, and it stays finite only for the 70 to 100% of the frontier that remains grounded.

## 4. Conditions for indefinite independent compounding, and counterexamples

**Strongest conditions found.** In the model, all five were needed together for the reproducible stock to keep growing (the rate did not compound):
1. **Knowledge compression whose coverage keeps pace with creation.** Abstractions must re-base families, so upkeep per capability falls at least as fast as the frontier grows (Proposition 3).
2. **Gated deletions.** Keep a grounded recipe until its replacement is itself grounded, and recompute reproducibility from ground before any recipe or tool is retired (Propositions 1 and 2). This is the bootstrappable-builds discipline.
3. **Re-expression faster than vocabulary turnover.** Every abstraction's defining document must be translated into living concepts before its own words die.
4. **Regeneration budget that does not shrink as a share** (doubling it took hidden debt from 70 to 7.7).
5. **Rebuilds of slow layers on a timescale shorter than their vocabulary's lifetime,** through drills or ordinary rebuilding.

**Strongest counterexamples.**
* **Local checking alone:** reproducibility from ground fell to 0 while the system grew and 69% passed local checks, at any budget.
* **Creation-time grounding without gated deletion:** 27% of the working system ended up ungrounded.
* **Process compression without knowledge compression:** the fastest growth, with 917 capabilities lost and nothing grounded. Under discipline, it collapsed.
* **Discipline without compression:** collapse.
* **Rate compounding with reproducibility:** I found no case.

[Hypothesis] Indefinite *rate* compounding with independent reproducibility requires methods whose own upkeep falls as they improve, meaning process compression that is also knowledge compression: a method that makes itself cheaper to keep. The model had none, and I do not know that one exists.

## 5. Prior art

Read via a fetch tool's account of the full text:
* Wheeler, *Countering trusting trust through diverse double-compiling*.
* Lamb and Zacchiroli 2021, *Reproducible builds*.
* Sculley et al. 2015, *Hidden technical debt in machine learning systems*.
* Jones (previous note).

Matched in OpenAlex but not read:
* Thompson 1984
* Lehman 1980
* Argote, Beckman and Epple 1990
* Darr, Argote and Epple 1995
* Arthur 1989
* David 1985
* Bennett 1988
* Bloom et al. 2020 (its site refused automated access)
* Cunningham 1992
* Van Gelder, Ross and Schlipf 1991
* Clark 1978
* Levin 1973
* Schmidhuber 2004

Not matched in OpenAlex: Parnas 1994.

How each relates:
* **Bootstrappable and reproducible builds.**
  * Lamb and Zacchiroli say reproducibility (identical outputs from identical inputs) does not settle whether the compilers can be trusted. They point to the separate Bootstrappable Builds effort, which aims to start from a binary of about 6 KB, and they call even that too much untrusted code.
  * That is exactly my local-vs-global distinction, recognised in practice.
  * Wheeler's diverse double-compiling checks that a binary corresponds to its source using a second, independent compiler. It assumes that compiler is trusted and that builds are deterministic, and it covers only the binary tested.
  * In my terms, it is an independent route that tests one node, not a grounding of the system.
* **Technical debt.** Sculley et al. locate ML debt at the system level, in entanglement, undeclared consumers, unstable data dependencies, feedback loops and changes in the external world. My hidden regeneration debt is a narrower, measurable member of that family: the unfounded set.
* **Software aging and laws of evolution (Lehman, Parnas; not read).** These give the general claim that maintained systems degrade unless work is spent against it. My budget results reproduce it but do not add to it.
* **Knowledge depreciation (Argote et al.; not read).** These document that organisational knowledge decays measurably without practice. That matches my concept-decay mechanism. I have not checked their rates.
* **Lock-in (Arthur, David; not read).** These explain how early choices persist through increasing returns. My model has no increasing returns and says nothing about lock-in beyond self-hosting.
* **Algorithmic information theory (Bennett, Levin, Schmidhuber; not read).** Logical depth and Kt are the precise forms of Proposition 4. Schmidhuber's OOPS is the closest formal example of a searcher that reuses earlier solutions to speed later search, meaning process compression. Whether it also lowers its own upkeep is the open question in section 4.
* **Burden of knowledge (Jones; Bloom et al.).** Bloom et al. is unread: I cannot fetch it. As far as I know, they document falling research productivity. My fixed-budget runs reproduce a falling creation rate endogenously.

**Novelty, cautiously.** The logic-programming and information-theory results are standard. What may be new:
* (a) defining regeneration debt as the unfounded set and tying its growth to ungated deletions;
* (b) the finding that creation-time grounding is insufficient;
* (c) the five conditions together, with the counterexamples.

## 6. Falsifiable predictions

1. In software distributions, the share of packages that are reproducible bit for bit should far exceed the share that can be bootstrapped from a minimal seed. The gap should grow with the number of self-hosted toolchains.
2. Organisations that delete old procedures once new ones work, without regenerating from scratch, should show capabilities that run but cannot be rebuilt after staff turnover. They should be concentrated in slow-obsolescing layers.
3. Abstractions whose defining texts are not re-expressed should become unreadable roughly one vocabulary lifetime after their introduction. Revival from traces should succeed rarely.
4. Tools that raise creation speed without reducing upkeep should raise both output and the rate of irrecoverable loss.

## 7. Limits

* The model is mine.
* Revival, translation and drills are crude.
* Abstractions always succeed in covering a family.
* There are no increasing returns, strategic actors or incorrect documents.
* The numbers come from 8 seeds and 400 periods, and the toolchain transitions make them lumpy.
* Everything here shows what is possible under these assumptions. It is not an estimate.
