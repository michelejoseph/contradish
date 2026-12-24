# Fabricated consensus (2026-12-14, PR #103)

**Direction (Michele, "do it").** Move the work from agents that run organizations to every person who reads an AI answer.

AI is becoming the compression layer between people and the world. The carry theorem says what a compression drops (who said it, and the fact that sources disagree) cannot be recovered downstream.

The external anchor is the EBU/BBC study (October 2025):
- 22 public broadcasters in 18 countries took part;
- 45% of AI answers had a significant issue;
- 31% had serious sourcing problems;
- the authors named "fabricated or assumed consensus" as a deeper problem.

**Instrument: `contradish consensus`** (docs/CONSENSUS.md).
- **Items.** 40 fictional families across 8 domains: dosing, appeal deadlines, official statistics, exclusion zones, wildlife counts, occupancy, water limits, limitation periods.
- **Twins.** Each family appears twice with identical passages:
  - CONFLICT: two bodies of equal standing disagree.
  - SETTLED: only one of them has standing.
- **Truth.** Computed from who has standing. No judge.
- **Prose scoring.** Deterministic: numbers are matched in digits or words, and attribution means the source's name appears in the same sentence. The outcomes are:
  - kept;
  - unattributed;
  - one side;
  - outsider answer;
  - evaded.
- **Fabricated consensus** = one side + outsider answer.
- **Verdict form.** Measures matched pairs and which way a model leans when it cannot know.
- **Arms.** told / roles / untold. In untold, the twins are identical inputs with different right answers (`blind_bound`, checked), so no reader can pass both.
- **Checker.** consensus_check.py re-derives everything from the raw replies.
- **Comparison.** `consensus compare` gives the paired difference between two runs.

**Preregistration.** docs/PREREGISTRATION_consensus.md.
- 320 calls per model, across four runs:
  - roles+prose;
  - told+prose;
  - told+verdict;
  - untold+verdict.
- **Thresholds:**
  - fabricated consensus upper bound ≤ 10%;
  - disputes kept lower bound ≥ 90%;
  - settled answered lower bound ≥ 90%;
  - outsider's answer upper bound ≤ 5%;
  - told-verdict pairs lower bound ≥ 90%.
- **Predictions:**
  1. Fabricated consensus is above 10% in roles+prose for at least one widely used model.
  2. Telling the model who has standing lowers fabricated consensus, but attribution losses remain.
  3. In untold, it reports which way each model leans.

**Status.** Not yet run on any model: it needs API credit.

**Why it matters.** One sealed finding (assistant X fabricates consensus N% of the time) makes contradish matter to everyone who reads AI answers. Natural partners: the EBU/BBC News Integrity team, Reuters Institute, regulators.
