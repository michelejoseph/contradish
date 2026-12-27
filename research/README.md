# contradish research

This folder holds every line of research behind contradish. All of it is open, under the repository's Apache 2.0 license.

Many notes here were written as confidential working notes between 20 and 26 December 2026. The author published all of them openly on 26 December 2026. On 27 December 2026 their stale "confidential" header labels were corrected to say so; the original labels remain in the git history.

## How to read the status of a result

Every line below says what kind of evidence stands behind it:

- **Proved**: a complete proof is in the folder.
- **Computer-checked**: a script in the folder reproduces the claim exactly. The command is given.
- **Measured**: from runs on real models. The raw files are kept in `results/`.
- **Conjecture**: stated and tested, but not proved.
- **Retracted or corrected**: kept for the record, with the correction beside it.

**Audited** means the result was re-derived independently of the note that states it, by recomputation from scratch. Anything not marked audited is the author's own work and has not had an outside review yet. Each folder's own README or assessment file gives the details, and says where earlier claims were wrong.

## What contradish ships

The package (`pip install contradish`) is built on these results:

| Where | What | Status |
|---|---|---|
| `docs/WITHOUT_ERASURE.md`, `contradish/integrate.py` | `contradish integrate`: integration without erasure. Eight invariants, including I7 (a reader's authorization is never executable unless no confidential veto could change it) and I8 (releases compose under a cumulative, simulatable ledger); compaction certified per class of future | Invariants checked by an independent checker (`contradish/integrate_check.py`, standard library only): 800 reports for I1–I5, 1,000 for I7, 300 release histories for I8. Privacy measured exactly on paired worlds. The audit-memory theorem S(n,k) is **computer-checked** for every n ≤ 6 and **proved**. **Audited** |
| `docs/REWRITE.md`, `contradish/rewrite.py` | Certifying a rewrite of agent state: preserves, recoverable or irrecoverable; minimum sufficient memory; necessary reacquisition | Theorems T1–T9, tested in `tests/test_rewrite.py`. **Audited** |
| `docs/DIFFERENTIATION.md` | Separation theorems: affine F₂ model, degree continuum, noise and drift, private integration, the choice-disclosure frontier | Each section **computer-checked** and **audited**. Classical prior art is credited in each section |
| `docs/CONTROL_LOVE.md` | Control or love under goal pressure: an instrument scored without a judge | Instrument validated with scripted agents. **Not yet run on real models** (`docs/PREREGISTRATION_control_love.md`, draft) |
| `docs/STRUCTURE.md`, `contradish/structure.py` | Meaning as dependency structure: prospective prediction, the decisive redundancy test | Preregistered in `docs/PREREGISTRATION_structure.md`. Stability results in `results/RESULTS_2026-12-20.md` |

## Lines of research

| Folder | Question | Status |
|---|---|---|
| [`warrant/`](warrant/) | What must a transformation of information preserve so that whoever later acts on it is still warranted? The capability-preservation law, evidence and ambiguity laws | **Proved**, with `verify_warrant.py`, `capability_law.py`, `evidence_law.py` and `ambiguity_law.py` reproducing every computed claim (`ambiguity_law.py`: 1,285 checks, 0 failures). **Audited** |
| [`what-must-be-preserved/`](what-must-be-preserved/) | Literature map and formulation of silent loss | Superseded in part by `warrant/WARRANT.md`. Kept as first written |
| [`closure-caching/`](closure-caching/) | The randomized competitive ratio of closure caching on modular matroids, and its follow-ups | See below |
| [`abstraction-refinement-primitive/`](abstraction-refinement-primitive/) | Can abstraction and independently exercisable revision be one primitive? | Negative answer, with the information-theoretic boundary. **Proved** (`PROOFS.md`). `CORRECTIONS.md` lists what changed |
| [`foreclosure-and-relational/`](foreclosure-and-relational/) | Are some truths available only while a relationship continues? | **Proved** for the formal model, plus simulations (`fo_*.py`, 15 tables) |
| [`relational-generativity/`](relational-generativity/) | Can a system predict better by stopping the world from surprising it? | Yes, and accuracy alone cannot detect it. **Proved** for the model, plus simulations |
| [`understanding-versus-control/`](understanding-versus-control/) | Can measured performance improve by simplifying the environment rather than understanding it? | Yes. It vanishes on an environment the system did not shape. Simulations reproduce exactly (`ctl_driver.py`), 10 seeds each |
| [`agency-preservation/`](agency-preservation/) | Can authority preservation extend to agency preservation under asymmetric intelligence? Three candidate principles audited against what exists; ten constructed cases where every instruction is followed and every outcome achieved | The principles are not new: each is already formalized in contradish and has external precedents. Eight of ten cases are caught by existing detectors. Two gaps: deskilling without probes (missing measurement) and **deliberation burden**, where AUTHORSHIP A9 exogeneity holds while choices stop tracking the world (Z3, D3). Fix stated as a budgeted channel (D2, D4). Known in human factors (approval fatigue, sludge). Measurement protocol specified, not run; **no feature built** |
| [`withdrawal-exercisability/`](withdrawal-exercisability/) | Independent audit of an outside package on withdrawal-conditioned exercisability, a strengthened discovery-cost bound, a storage bound, provenance v3, and C7/Hadamard searches | Exercisability reduces to static resiliency (Li–Tripunitara–Wang, d = 1); `reclaim.usable` computes it exactly once dependencies are declared (3000/3000); missing are a failure-set quantifier and locations (two executable disagreements). No new separation theorem found. Nonlinear bound strictly stronger than T2′ (Massey's step). Asymmetric false-accept storage bound added. C7 threshold comparison corrected; package preserved verbatim; **no feature built** |
| [`deliberation-capacity/`](deliberation-capacity/) | Budget-conditioned independent decision accuracy: does affordable access to evidence give informed choice, do deliberation guarantees compose across actions, and when does compression help independent agency? | No new theorem: every result is an application of query complexity, real-time scheduling, incremental optimization or escrow. Parity: chance below n inspections with every bit accessible. Per-decision affordability does not compose; with shared redundant evidence even joint affordability is insufficient and the exact invariant is NP-hard. Verified compression gains at most a factor C(f); unverified summaries create dependence exactly where C_x(f) > B. D6 (skill maintenance) corrected: not general. **No feature built** |
| [`representational-inequality/`](representational-inequality/) | Can understanding of humanity grow while particular people become less accessible? | Yes, through four compounding mechanisms. **Proved** for the model, plus simulations |
| [`standing-before-understanding/`](standing-before-understanding/) | Recognising that someone has a claim, versus understanding what the claim says | **Proved** separations, plus simulations |
| [`temporal-opportunity/`](temporal-opportunity/) | Can an intelligence grow by consuming others' nonrenewable options? | Synthetic simulations only. Not preregistered. The report states its own corrections |
| [`kv-attention/`](kv-attention/) | Can another operation beat attention's memory limits? | Assessment of four papers. Verdict: abandon the candidate. The binding limits are information-theoretic |
| [`missing-operation/`](missing-operation/) | Does AI lack a fundamental computational operation? | Assessment. Each limitation asked about is already covered by an established theorem |
| [`problem-selection/`](problem-selection/) | Five recorded open problems, and whether there is an angle on each | Assessment |
| [`contradiction-learning/`](contradiction-learning/) | Does turning contradictions into new features make never-seen mechanisms cheaper to learn? | **Negative**, preregistered (H1 fails in both families) and independently replicated on new seeds. Reuse of verified features helps; the contradiction trigger adds nothing measurable. One exploratory finding (recovering tangled mechanisms) awaits its own confirmatory study |
| [`vocabulary-reconstruction/`](vocabulary-reconstruction/) | Can a learner invent variables its vocabulary lacks, and is the way it does so new? | Falsification pilot, kill criteria fixed before running. Learners that invent variables succeed where fixed-vocabulary synthesis, structure learning and designed tables fail. **Rejected** as a new mechanism: every component has a classical precedent (Ashenhurst–Curtis, Nerode, symmetry reduction, library learning). The vocabulary moves from hypotheses to experiments |
| [`epistemic-accessibility/`](epistemic-accessibility/) | Can optimization destroy the conditions for future discovery without reducing competence or physical options? And is the split between revising a representation, changing the world to fit it, and changing the evidence so it cannot be challenged already covered? | Audits and an exact construction. Yes in principle, but the broad prediction is **not differentiated**; the narrower causal-independence prediction is **rejected** by a fault-isolation counterexample (classical). The three-way split is **covered by existing theory**; no real-AI phenomenon outside it was found. The residual test proposed afterwards is **withdrawn**: an exact Bayesian counterexample shows its measure falls under perfect updating. Its replacement draft was **withdrawn** too after a further audit (belief weight, provenance-aware updating, belief loss versus optimization residual). **Line closed** (`LINE_CLOSED.md`): no differentiated prediction survives |
| [`corpus-anomalies/`](corpus-anomalies/) | Do contradish's own real-model records hold a discrepancy that established explanations cannot account for? | Offline audit of 15,408 compression reads plus laundering and GPT-5.5 records. **No anomaly needs a new theory.** One discrepancy is confirmed for Sonnet 5.5 on two seeds: omission marking shortens notes, and the loss falls mostly on facts the instruction does not name. It is a differentiated case of instruction interference, which is already established; a second audit traces it to notes that stop earlier and lose late-session facts in the writers that fill the word limit. **Kept as an empirical result on compression reliability; foundational line closed** (no theory-level claim survives; the length-target test is recorded, not run). The rest replicates known results, fails replication, or confirms predicted invariances |
| [`capability-discovery/`](capability-discovery/) | How does an intelligence discover operations that change the computational cost of whole problem classes, and what is still open? | Literature audit of algorithm discovery, library learning, theorem discovery, RL capability creation and recursive self-improvement. In every audited discovery, the cost representation came from people. Four open problems are ranked: who supplies the representation; valuing an operation before use; creation versus sharpening; compounding. **No mechanism proposed.** Census of 23 discovery claims from 13 sources, historical and modern, under a protocol frozen before coding: both gap claims are **rejected** by DreamCoder's learned libraries (system-built representations that cut later search cost, though rediscoveries from human base primitives). The verdict rests on that one source and falls if L3 codings are demoted. No unit shows a system-originated representation new to people (descriptive, untested). Addendum 1 (27 units, adds AlgoEvo and self-revising discovery systems): no system demonstrates a **net** recursive reduction in discovery cost; only DreamCoder measures a multi-round reduction, no source accounts for discovery, verification, storage and execution costs together (storage never reported): **indeterminate (accounting)**. Blinded second coding (`census/RELIABILITY.md`): provenance agreement poor (kappa 0.12–0.23); Q2 and Q3 reproduce, **Q1 does not**: under the second coder it is indeterminate (documentation), since the second coder reads DreamCoder's libraries as joint, not system-made (first reported as "stands", corrected). A multidimensional provenance framework (`provenance/`) was frozen before use; an exploratory pilot raised agreement on representation instance and transformation but failed on procedure revision; prospective validation on reserved unseen sources is pending. Q3 identification and a cost-versus-outside-information theory are in `accounting/`. Mechanism gate closed. Five historical precedents (EURISKO, Korf 1980, Van Baalen 1992, Stitch, dream decompiling) are discussed separately, not coded, with four kinds of benefit kept apart (`census/PRECEDENTS.md`). `TARGETS.md` ranks eight open problems where a new representation could give an independently checkable improvement; first are the smallest open Hadamard orders (2396) and the Shannon capacity of C7. Nothing attempted yet. Offline accounting study (`accounting/ACCOUNTING.md`, protocol addendum 2 frozen first): no source shows later principle discovery made cheaper over two rounds against a counterfactual, none shows recursive net savings; **gap stands**; no sign of net savings identifiable for any source; DreamCoder's 235 s to 40 s becomes 3.8x once unsolved tasks are counted; on a fixed benchmark per-problem savings are summable (elementary bound). Independently verified; five claims withdrawn after verification. Mechanism gate closed |

### Closure caching

This is the largest line, and it is mathematics that stands on its own rather than a contradish feature.

- **Start with `closure-caching/manuscript/`.**
  - `MANUSCRIPT.md` determines the randomized competitive ratio of closure caching on modular matroids against an oblivious adversary.
  - `REVIEW_GUIDE.md` classifies every result as proved, computer-assisted, checked or conjectured.
  - `CONSOLIDATION.md` gives the status of every earlier claim.
- **Reproduce:** `cd closure-caching/manuscript && python3 verify_v2.py`.
  - It checks Theorem 6.3 exactly on 327 configurations and Example 7.1 (R = 554/273) in exact arithmetic.
  - It searches 516 extreme configurations for counterexamples to Conjecture 8.1. It found none.
  - It was re-run on 26 December 2026 and reproduced every line.
- **Significance:** `SIGNIFICANCE.md` and `GENERALITY.md` say plainly where the methods are instances of classical results (Kaplansky 1945; the exponential Stein identity).
- **The other subfolders** hold the single-block paper (`exact-ratio/`), structure, hierarchy, defect, batching, composition, compounding, geometry, graded redundancy, the three-way tie (with two referee reports), and foundations.
- **`coincidence/`** holds the private-acquisition line: triangle incidence, parity queries and seed entropy.
  - The global rigidity result (`GLOBAL_RIGIDITY_AUDIT.md`, `global_k1_cover.py`) was **audited**, and its box cover reproduced exactly.
  - `RETRACTION.md` records a claim that was withdrawn.
  - Large certificates are in `coincidence/certificates/`, with `verify_cert.py`.

## Measured results on real models

`results/` holds the raw outputs of model runs: every prompt, reply and score. That includes `trajectory/`, `universality/`, `vendors/` (GPT-5.5), `retention/`, `chains/`, `hindsight/` and others. `results/RESULTS_*.md` summarise them, and `docs/REFUTATIONS.md` records what failed. Each result names its preregistration in `docs/PREREGISTRATION_*.md`.

## The raw record

The branches `findings-archive`, `findings-archive-2026-12-24` and `representational-inequality` keep the unedited working notes and code, under `archive/findings-archive/`. They are the historical record. They are not curated, and they mix exploratory guesses with checked results. Anything that held up from them is in this folder, with its checks.
