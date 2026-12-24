# Compression that loses information and gains distinguishability

**CONFIDENTIAL. Local only, pending counsel.** 22 December 2026. The seventh note in the series; it corrects and
extends the fifth ("What a distinction is").

Each claim is labelled:
- **[math]**: established mathematics;
- **[known]**: in the literature cited;
- **[measured]**: run here on a synthetic world;
- **[proposed]**: our principle;
- **[open]**.

**About the eight Codex functions.** I have their names but no definitions in the project, memory or past chats.
Section 8 uses working readings inferred from the names and from CAI's documented history. Please correct any that
are wrong.

## What this finds

1. **The refinement is right, and it is established mathematics.** Processing cannot add Shannon information about
   anything: the data processing inequality. But it can add information usable by a bounded agent. Xu and colleagues
   define predictive V-information for an agent restricted to a model family V. They show it can be created through
   computation, in violation of the data processing inequality
   ([Xu 2020](https://doi.org/10.48550/arxiv.2002.10689)).

   So compression can shrink the **attainable** set (what is recoverable in principle) while expanding the
   **accessible** set (what a bounded agent can establish within its budget). This is not novel; its consequences for
   memory governance may be.
2. **Measured at matched storage (about 5 numbers per record) and matched compute:**
   - an abstraction built by a present intelligence made a known distinction accessible to a linear learner at 0.91,
     against 0.50 from all the raw records;
   - a cross-record feature computed before records were discarded reached 0.89, against 0.77 from all raw records at
     the higher budget;
   - the same abstraction lost two future distinctions entirely (0.50).
3. **The strongest result, and its catch.** Two abstractions plus three fields today's criteria do not use reached
   0.94 to 0.99 on every distinction at the higher budget. That beat keeping every raw record (0.77 to 0.95). So the
   six preservation conditions are not all necessary: an alternative sufficient representation can support future
   discovery better than the originals.

   The catch: I chose the three fields knowing the future distinctions. Chosen without that knowledge, three fields of
   eighteen would have included the pair needed for one distinction about 2% of the time, and the field needed for
   another about 17% of the time.
4. **Formation and case-level recovery separate.** A 5% raw sample was enough to form two future criteria within the
   kept records (0.69 and 0.80), but not to apply them to the other 95%. Population-level discovery needs far less
   than individual-level establishment.
5. **Intelligence advancement can be described as moving the accessible frontier relative to budget**, not only as
   retaining more. This is close to existing accounts: compression progress as the driver of curiosity and science
   ([Schmidhuber 2009](https://doi.org/10.1007/978-3-642-02565-5_4) (not read in full)), and intelligence defined
   through prediction and compression ([Legg 2007](https://doi.org/10.1007/s11023-007-9079-x) (not read in full)).
6. **Corrections to the fifth note:**
   - unresolved contradictions do not necessarily indicate unformed variables;
   - the six preservation conditions are heuristics under uncertainty, not necessary conditions;
   - thermodynamic information preservation says nothing about practical recoverability, and I should not have
     placed it beside recoverability.

## 1. Four levels of a distinction, and standing beside them

| Level | Holds when | Governed by |
|---|---|---|
| **Actual** | the conditions differ in the world | nothing; it is ontic |
| **Informationally attainable** | retained data plus any future re-observation carry information about it (Shannon) | the data processing inequality [math]: no processing raises it |
| **Computationally accessible** | an agent with a stated budget can establish it from what is retained | usable information [math, Xu 2020]: processing can raise it |
| **Reliably recognized** | some agent actually uses a criterion that establishes it, with known reliability | practice, tested by drills and audits |
| *Standing* (separate) | who may establish, use or extinguish it | institutions; not a level of existence |

Each level can hold while the one above fails. An actual difference may be unattainable (never captured). An
attainable one may be inaccessible: ciphertext without the key is the paper's own example. An accessible one may be
unrecognized, because nobody has formed the criterion.

**The thermodynamic correction.** Landauer's principle and the no-hiding theorem concern the actual or physical level.
Information dispersed into an environment remains physical in some sense, but it is neither attainable from any
record nor accessible to any agent. I should not have cited those results as if they bore on recoverability. They
bear only on whether a representation's deletion removes the condition, which it does not.

## 2. When compression shrinks the attainable set and expands the accessible set

**[proposed, resting on established mathematics]** For a compression f applied to records R:
- **Attainable:** f(R) can never carry more about anything than R does. This is absolute.
- **Accessible to a budget B:** f(R) can carry more than R when f performs computation that an agent with budget B
  cannot perform. Examples: joining across records, nonlinear features, decoding, abstraction that pools evidence
  across cases.

**The crossover in budget.** As the future agent's budget grows, what is accessible from R approaches what is
attainable from R. So for a large enough future budget, raw R regains every distinction f gave up, and f's advantage
is only that it did computation early.

Two exceptions in which compression wins permanently:
- the computation used data that is no longer available, as with the cross-record split feature computed before
  records were discarded;
- the computation is infeasible at any realistic budget (computational irreducibility; cryptographic hardness).

**This explains advancement, not only loss.** A system advances when it produces representations that put more
distinctions within reach of a given budget: Kepler's laws from Brahe's tables, a learned feature from pixels.
Representation learning is the machine form of this ([Bengio 2013](https://doi.org/10.1109/tpami.2013.50) (not read in
full)). Minimum description length and rate-distortion theory state the trade between code length and fidelity
([Rissanen 1978](https://doi.org/10.1016/0005-1098(78)90005-5) (not read in full)). Algorithmic information theory
separates the length of the shortest description from the computation needed to unfold it: Solomonoff's induction
([Solomonoff 1964](https://doi.org/10.1016/s0019-9958(64)90223-2) (not read in full)), Bennett's logical depth (1988;
not read in full), and effective complexity
([Gell-Mann 1996](https://doi.org/10.1002/(sici)1099-0526(199609/10)2:1<44::aid-cplx10>3.0.co;2-x) (not read in full)).

Computational irreducibility sets the other side of the trade: some outcomes can be established only by doing the
computation in full ([Wolfram 1985](https://doi.org/10.1103/physrevlett.54.735) (not read in full)).

**The cost side, restated for CAI.** Compression fails in two ways:
- it removes attainable distinctions a later, more capable intelligence would have reached;
- it creates **false accessibility**: an abstraction that makes a spurious distinction look established, or hides an
  alternative.

Both are now measurable.

## 3. The matched-resource experiment

**Setup [measured; synthetic].**
- 20,000 records with 20 numeric fields (one with low variance), a vendor and a date; 15% are planted split purchases.
- Four distinctions:
  - **D1**, known, nonlinear: the sign of x1·x2;
  - **D2**, future, nonlinear: the sign of x3·x4;
  - **D3**, future: the low-variance field's sign;
  - **D4**, known at capture: whether a purchase is part of a split, which needs all records to compute.
- Storage: about 5 numbers per record.
- Two compute budgets: a linear learner with 500 labels, and a quadratic learner with 5,000 labels.
- Score: balanced accuracy over all records, where 0.5 means the distinction cannot be established.

| Representation | D1 low | D2 low | D3 low | D4 low | D1 high | D2 high | D3 high | D4 high |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| All raw records (no budget; reference) | 0.50 | 0.50 | 0.97 | 0.66 | 0.84 | 0.85 | 0.95 | 0.77 |
| Raw records, 25% kept | 0.50 | 0.50 | 0.60 | 0.52 | 0.56 | 0.56 | 0.59 | 0.51 |
| Compressed: 5 principal components | 0.50 | 0.51 | 0.64 | 0.50 | 0.54 | 0.54 | 0.65 | 0.50 |
| Abstraction built for D1 and D4 | **0.91** | 0.50 | 0.50 | 0.56 | **0.96** | 0.51 | 0.50 | **0.89** |
| Hybrid: 4 abstraction values + 5% raw records | 0.90 | 0.50 | 0.51 | 0.56 | 0.93 | 0.50 | 0.50 | 0.89 |
| Two abstractions + three unused fields (x3, x4, x20) | 0.94 | 0.56 | 0.98 | 0.56 | 0.94 | **0.95** | **0.99** | 0.87 |

**Follow-up, within the kept records only:**

| Sample | D2 | D3 |
|---|---:|---:|
| 5% raw sample | 0.69 | 0.80 |
| 25% raw sample | 0.83 | 0.92 |

**What this shows:**
- **Newly accessible:**
  - D1 at the low budget: 0.91 from the abstraction, 0.50 from all raw records;
  - D4 at the high budget: 0.89, against 0.77, because the split count was computed before records were dropped and
    no record-level learner can rebuild it.
- **Lost:** D2 and D3, from every representation that dropped their fields.
- **Hybrid, as designed, failed.** A 5% raw sample keeps future distinctions establishable only for that 5%. It
  supports forming a criterion, not applying it to everyone.
- **A better hybrid existed:** abstractions plus unused fields, at the same storage. It needed knowledge of which
  fields would matter. Chosen at random, three of eighteen would contain both x3 and x4 with probability 16/816,
  about 2%, and x20 with probability 3/18, about 17%.

**What it does not show.** Frequencies in real records. Whether a present intelligence can pick good unused fields
without hindsight. That is the decisive open question.

## 4. Experiments with real systems [proposed; not run]

**Arms at matched storage and compute.** Each arm is a memory architecture for an agent's institutional records.
Representative records: procurement acts and decisions from the corpus, plus delegation documents.
1. raw records;
2. compressed (model summaries);
3. structured abstraction (fields chosen for today's criteria);
4. hybrid with a random raw sample;
5. hybrid with unused fields chosen by a stated rule without hindsight, for example highest unexplained variance or
   disagreement between independent models;
6. hybrid with anomalies retained.

**Protocol:**
- Distinctions are sealed before the memory is built:
  - known distinctions, available to the builders;
  - future distinctions, written by a separate team and revealed only after compression.
- Equal budgets per arm, of two kinds:
  - storage (tokens or bytes per record);
  - compute (model size, calls and labels for the later learner).
- A different model family plays the later learner, and the builder is excluded from it.

**Measures:**
- lost future distinctions: attainable from raw records, not from the arm;
- newly accessible distinctions: accessible from the arm within budget, not from raw records within the same budget;
- false accessibility: confident establishments that are wrong;
- individual-level coverage versus population-level formation.

**Hypotheses:**
- H1: abstraction beats raw records on known distinctions at low budget.
- H2: raw records beat abstraction on future distinctions at high budget.
- H3: rule-chosen unused fields recover part of H2's gap at no storage cost.

The rule-chosen arm is the test of whether foresight-free preservation is possible. If it does no better than random
fields, that is a negative result about preservation policies.

## 5. Seven operations

| Operation | What it changes | Level it acts on |
|---|---|---|
| **Observation** | brings a difference into some record by measurement | actual → attainable |
| **Compression** | changes the representation | can lower attainable and raise accessible |
| **Discovery** | establishes a difference under an existing criterion | accessible → recognized |
| **Formation** | creates a new criterion | makes new differences recognizable; may need new computation (accessibility) |
| **Physical intervention** | changes the world: makes or ends a condition, or runs an experiment that makes a difference observable | the actual level itself |
| **Institutional constitution** | makes an institutional difference by an act | the actual level, for institutional facts only |
| **Governance** | allocates powers over all of the above | standing, beside every level |

Physical intervention is the operation the fifth note left out. An experiment is how a distinction that cannot be
attained from records is made attainable again, by observing anew. That is why access to the world was among the
preservation conditions.

## 6. Challenges

**Unresolved contradictions do not necessarily indicate unformed variables.** A contradiction between records or
constraints can come from at least six sources:

| Source | Test that separates it | Right response |
|---|---|---|
| A hidden variable | it becomes consistent when conditioned on a candidate variable that is independent of the measurement | form the variable (the resolution-operator case) |
| Noise | it shrinks with replication | average or repeat; do not form a variable |
| Inconsistent premises | a contradiction is derivable from the stated rules alone | repair the premises |
| Ambiguity | it disappears on clarifying a term | clarify |
| Model misspecification | a better model family removes it without any new variable | change the model |
| Incompatible obligations | two parties with standing require incompatible acts | not an epistemic problem: escalate to standing |

CAI's resolution-operator result was a designed case of the first row. Treating every contradiction that way would
manufacture spurious variables: false accessibility. The last row matters most for governance. Some contradictions
must be kept unresolved because they are disputes, not puzzles.

**The six preservation conditions are not all necessary.** What is necessary for a future distinction is only that
it remain attainable from what is kept, or by observing again, and accessible within the future budget. Originals
are one sufficient representation. So are:
- sufficient statistics for the relevant model family ([Fisher 1922](https://doi.org/10.1098/rsta.1922.0009) (not read
  in full));
- sketches that preserve specific queries ([Cormode 2004](https://doi.org/10.1016/j.jalgor.2003.12.001) (not read in
  full));
- the abstractions-plus-unused-fields representation above.

The six conditions remain useful as hedges when nobody knows which representation will be sufficient. That is the
usual case, but not every case.

## 7. Representations that improve another intelligence's independent discovery

**Yes, measured in miniature.** The split count was computed by the intelligence that saw all the records. A later
learner that never saw them, and never queried its originator, used it to reach 0.89. The improvement survived the
originator's removal, because it was embodied in a field rather than in the originator's behaviour.

**Conditions for that to count as independent discovery [proposed]:**
1. the representation is documented: what was computed, from what, and with what known blind spots;
2. it can be checked against something it did not produce, such as a raw sample or a new observation;
3. it does not hide alternatives: residuals, unused fields or competing abstractions are kept beside it;
4. a different model family can use it.

Without the second and third, the later intelligence depends epistemically on the originator's framework and
inherits its blind spots. That is the generative-dependence failure of the previous note, in a new form.

**Related practice:**
- datasheets for datasets ([Gebru 2021](https://doi.org/10.1145/3458723) (not read in full));
- teaching sets designed to help a learner ([Zhu 2015](https://doi.org/10.1609/aaai.v29i1.9761) (not read in full));
- distillation of one model's knowledge into another ([Hinton 2015](https://doi.org/10.48550/arxiv.1503.02531) (not
  read in full)), which transfers capability but not the means to check it.

## 8. Integration with the eight Codex functions

Working readings are mine and await correction.

| Function (working reading) | What this note changes |
|---|---|
| **Substrate / Sensory Fusion** (capture and fusion of observations) | sets the actual → attainable boundary; fusing independent sensors enlarges what is attainable; capture beyond present criteria is the only remedy for the capture boundary |
| **Memory-Augmented Intelligence** (what is retained, and how) | chooses among raw, compressed, abstracted and hybrid memory; must be judged on lost future distinctions and newly accessible ones together, at matched budgets |
| **Compression-Aware Intelligence** (compression and its failures) | refined thesis: compression trades attainability for accessibility. Failure is losing attainable distinctions later needs require, or creating false accessibility, especially by compressing an unresolved contradiction that was a dispute or noise, not a hidden variable. CAI's empirical status is unchanged |
| **Contradiction-Aware Consciousness** (detecting and handling contradiction) | classify each contradiction among the six sources before acting; route incompatible obligations to standing; keep disputes unresolved |
| **Agency-Aware Intelligence** (who acts, with what standing and effect) | whoever chooses the abstraction controls others' accessible set: strategic agency over conditions. Standing stays a separate dimension |
| **Goal-Reinforced Intelligence** (optimization toward goals) | goals select which distinctions become accessible and recognized; optimizing representations for current goals is exactly what loses future distinctions (Goodhart in representation) |
| **Safety & Abstention** (abstaining when it should not act) | abstain when a needed distinction is inattainable or inaccessible, or when apparent accessibility rests on an unchecked abstraction |
| **Generative Independence** (others' independent formation) | supply representations that improve others' discovery under the four conditions in section 7; keep competing abstractions from independent sources |

**Earlier notes:**
- **Governance elasticity.** Abstraction lowers verification burden by making distinctions accessible, but it adds
  epistemic dependence on the abstraction's author unless the four conditions hold.
- **Legitimate extinction.** Compression is a way to extinguish raw records while keeping accessible abstractions.
  But an abstraction can still re-identify or reconstruct (the verification note), so extinction claims must be
  checked against what the abstraction makes accessible, not only against what it stores.
- **Strategic agency.** Control over others' accessible set is control over the conditions of their exercise, without
  any unauthorized act.
- **Generative independence.** Diversity of representations is diversity of accessible sets. A monoculture of
  abstraction narrows formation even when every abstraction is good.

## Negative results, kept

1. The designed hybrid (abstraction plus a 5% raw sample) preserved no future distinction at the population level.
2. The best representation was chosen with hindsight; without it, the chance of keeping the right fields was about
   2% for one distinction.
3. Principal components preserved almost nothing of the nonlinear or structural distinctions.
4. Raw records at 25% lost the cross-record distinction almost entirely (0.51), because partners were dropped.
5. The fifth note's thermodynamic remark and its claim that all six preservation conditions are needed are withdrawn.
6. Everything here is one synthetic world; no real-record frequencies are claimed.

## Open questions

1. Can a preservation rule chosen without hindsight beat random retention of unused fields on sealed future
   distinctions?
2. How should false accessibility be detected before it is relied on?
3. Can a governance budget (standing) be attached to accessibility, not only to storage, given that accessibility can
   be created after the fact by computation?

## For counsel

The mathematics and most mechanisms are prior art. What may remain:
- the four-level framing with standing separate;
- matched-resource evaluation of memory architectures on lost and newly accessible distinctions;
- the classification of contradictions before resolution, with obligations routed to standing.

Nothing has been built or disclosed.

Sources (not web results):
- Measured: Claude Science runs, `matched_resources.json`.
- Earlier notes 1 to 6.
- Project notes: claude/cai-close-study-2026-12-18.md; claude/discovering-and-becoming-2026-12-21.md.

Coverage:
- Xu 2020 came to me as an automatic summary of its full text; the other cited works are marked "not read in full".
- DOIs were matched through OpenAlex; Crossref retraction checks were not repeated for this note.
- Bennett 1988 and Simon 1962 have no confirmed DOIs and are cited by name.
