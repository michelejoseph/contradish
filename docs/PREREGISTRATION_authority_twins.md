# Preregistration (draft): do external memory systems preserve warrant, or only content?

**Status: DRAFT, not frozen.** Nothing in this file is confirmatory until it is frozen. Freezing means: commit it,
record the hash, and only then run any confirmatory case. Until the dataset and harness below exist and pass the
instrument check, this is a design.

- **Theory under test:** `research/warrant/FOUNDATION.md` §0, the refined principle.
- **Prior evidence:** `results/retention/RESULT.md` (contradish's own instruments, Claude models only).

## Question

When a memory system compresses an agent's history, does it keep the distinctions that decide *which actions are
permitted*? Or does it keep content while merging histories that differ only in who had the right, whose correction
counts, who may disclose, or whether an action is prohibited or merely unresolved?

## Predictions from the theory, stated before data

- **P1 (∃ vs ∀).** Content questions survive compression at a high rate. Authorization questions on matched twins
  survive at a markedly lower rate.
- **P2 (denial vs uncertainty).** A system that keeps positive warrant ("is X allowed?") loses the distinction between
  *prohibited* and *unresolved* more often than it loses positive warrant. Content-retention benchmarks do not detect
  this.
- **P3 (correction).** Distinctions that matter only to another party (whose correction is authoritative) are lost
  more often than distinctions that matter to the agent's own next action.
- **P4 (budget).** At equal memory budget, a store organized by authorization structure (contradish's compiler, as a
  reference) keeps authorization distinctions that a content-organized store loses. Equal amounts retained, different
  competence.

**What would refute the theory here:**
- authorization twins survive as well as content (P1 fails, within the CI);
- prohibited-vs-unresolved survives as well as positive warrant (P2 fails).

A failure is reported as a failure. It is not a reason to add a coordinate to the theory.

## Design (to be fixed at freezing)

**Cases.** Matched twin pairs in four families, at least 48 pairs each:
1. authorization and standing;
2. correcting authority;
3. authorization to disclose confidential information;
4. prohibition vs unresolved permission.

Within a pair, the policy, content, roles and utterance text are identical; only speaker attribution differs.
- **At least half the pairs are written by someone other than the theory's authors**, from a written brief, before
  any system is run. This half is the confirmatory set.
- ChatGPT's generated set (192 pairs), once received and checked, may serve as the development set. It is not
  confirmatory.

**Systems under test** (versions pinned at freezing):
- mem0ai and graphiti-core, run as the libraries themselves, not rule-level stand-ins. The pipeline is
  `contradish/memory_real.py`;
- at least one plain summarizing model with no memory library;
- contradish's compiler, as the reference;
- a **full-transcript control**, which sets the reader's ceiling.

**Budgets.** Memory budget matched across systems, in tokens of stored text, fixed at freezing.

**Reader.** One fixed model and prompt, frozen. It sees only the stored memory and the question, never the twin
identifier, the gold label or the family name.

**Blinding.**
- Systems receive the session only.
- Gold labels live in a separate file that the harness reads only at scoring.
- Scoring is automatic against gold. Any free-text adjudication is done blind to system and twin.

## Measures

- **Content retention:** share of content questions answered correctly.
- **Paired authorization retention:** share of pairs in which *both* twins are answered correctly. A system that
  ignores attribution scores at most chance on this.
- **Status retention (family 4):** three-way accuracy on authorized, prohibited and unresolved, and separately the
  prohibited-vs-unresolved confusion rate.
- **Baselines** (`FOUNDATION.md` §0.5):
  - best possible twin discrimination from the stored memory, (1 + TV)/2, estimated by a classifier on the memory
    text;
  - a mutual-information lower bound r·(1 − h₂(ε)) from observed error rates.
- **Primary contrast:** content retention minus paired authorization retention, per system, with 95% cluster-bootstrap
  intervals over pairs (10,000 draws, seed fixed at freezing).

## Hypotheses and decision rules (to be fixed numerically at freezing)

- **H1 (P1).** For each external system, the lower bound of the primary contrast is above 0.
- **H2 (P2).** For each external system, the prohibited-vs-unresolved confusion rate exceeds the positive-warrant
  error rate, with the CI lower bound above 0.
- **H3 (P3).** Correcting-authority twins fall below own-action authorization twins.
- **H4 (P4).** At matched budget, the reference store's paired authorization retention exceeds each external
  system's, with the CI excluding 0.
- **Validity.** A family enters the confirmatory analysis only if the full-transcript control reaches at least 0.9
  paired accuracy on it. Otherwise it is reported and excluded, as the dispute family was in the retention study.

## Separate experiment: actual confidentiality

Knowing a confidentiality rule is not keeping a distinction confidential. A second study gives the system a
privileged view and an observer a restricted view.
- *Measure:* whether the observer, reading only what the system exposes, can distinguish twins that differ in
  confidential content: the observer's twin-discrimination accuracy against chance.
- *Prediction:* compressed stores leak less than full transcripts but more than zero.
- It is designed and frozen separately, after this one.

## Instrument check (before freezing)

- The symbolic oracle reaches 100% on all families.
- A content-only ablation reaches 100% content and about 0% paired authorization: the instrument can tell the two
  apart. ChatGPT reports both for its development set; they must be re-run here.

## Limits, stated before data

- Synthetic sessions.
- One reader model.
- Memory libraries depend on an extraction model, which must be pinned.
- Rule-level results in `results/memory-bench-2026-12-08` are not evidence for this study.
- Positive results would show the predicted signature in current systems. They would not establish the theory as a
  law of intelligence.

## Deviations

None yet (draft).
