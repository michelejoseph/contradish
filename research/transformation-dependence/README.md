# Cumulative dependence under individually acceptable transformations: audit and protocol

Date: 2026-12-27. Public. No model or paid calls were made. No feature or module is added. The mechanism gate stays closed.

The protocol is `PROTOCOL.md`, revision 2: a preregistration draft that has not been registered and has not been run. Design numbers come from `python3 -I research/transformation-dependence/design_checks.py`, with output in `results/design_checks.txt`. The independent review and the corrections it produced are in `VERIFICATION.md`.

## 1. Information enrichment against semantic equivalence: correction to the Raz example

**Operational definitions** (PROTOCOL section 0). A transformation shows, on each trial, a display φ(x) of case x, labels y, and possibly extra cases chosen by a design D.

| Source | Definition |
|---|---|
| information | I(target; transcript) differs, for an ideal observer |
| selection | D differs at equal information |
| encoding | φ differs by a fixed, target-independent bijection, or by a summary of the same labels, with D and y unchanged and equal information on every trial |
| interaction | only the order of the learner's response relative to y differs |

The example in `../recipient-capability/` section 3 compared two transformations for parity:
- A: random labelled examples;
- B: one case together with its n counterfactual labels.

It called them truthful transformations that differ only in form. **That was wrong.**
- **Round for round, B is information enrichment.** It discloses n bits in one round, while A discloses at most 1 bit per round. At n = 10: B gives 10 bits; A gives 0.999 bits per round and 9.150 bits after 10 rounds (I1).
- **At matched information, the difference is selection.** Condition A on its n random examples being linearly independent. That event has probability ∏(1 − 2⁻ⁱ) ≥ 0.2888 for every n, so Raz's bound divided by that probability is still 2^−Ω(n). The separation therefore survives information matching, as a selection effect.

  Raz's memory window (n + log n < m < n²/25) is empty for n ≤ about 29. The n = 10 numbers illustrate only the information count; the separation itself is a statement for large n.
- **Neither comparison is a pure re-encoding.** In that note, R3 is the only witness of representation alone.

## 2. Prior art added

- **Ferri, Garigliotti, Håvardstun, Hernández-Orallo and Telle, "When Redundancy Matters: Machine Teaching of Representations".** Machine Learning (Crossref lists 2026; the DOI's article number is from 2025), [doi:10.1007/s10994-025-06954-3](https://doi.org/10.1007/s10994-025-06954-3); arXiv:2401.12711, 2024 (not read in full).

  It studies teaching *representations* of a target concept when a representational language is redundant, which affects teaching effectiveness. Its "representation" is the syntactic form of the concept being taught, whereas the protocol's arm E changes the *input coordinates* shown to the learner. **It is a precedent only by analogy.**
- **Chandrasekaran and Klivans, "Learning Juntas under Markov Random Fields".** NeurIPS 2025, [doi:10.52202/085713-3965](https://doi.org/10.52202/085713-3965) (not read in full).

  It gives a polynomial-time algorithm for O(log n)-juntas under Markov random fields, in a smoothed-analysis framework where only the external field is randomly perturbed. It generalizes Kalai and Teng's result for smoothed product distributions.

  For `../recipient-capability/` section 5 this is a *clarification*, not a correction: that section's open problem was already stated for the uniform distribution. Its remark that decision trees are open "from random examples alone" also holds only for worst-case distributions. Under smoothed product distributions, Kalai, Samorodnitsky and Teng ("Learning and Smoothed Analysis", FOCS 2009, [doi:10.1109/focs.2009.60](https://doi.org/10.1109/focs.2009.60), not read in full) learn from random examples. Contradish does not pursue the junta problem.
- **Empirical precedents for the hypothesis.**
  - The guidance hypothesis in motor learning: frequent, accurate augmented feedback can create dependence on it (Salmoni, Schmidt and Walter 1984, [doi:10.1037/0033-2909.95.3.355](https://doi.org/10.1037/0033-2909.95.3.355), not read in full).
  - Transfer-appropriate processing: learning transfers to the extent the test matches the learning conditions (Morris, Bransford and Franks 1977, [doi:10.1016/S0022-5371(77)80016-9](https://doi.org/10.1016/S0022-5371%2877%2980016-9), not read in full).
  - The testing effect predicts H3 (Roediger and Karpicke 2006, in `../recipient-capability/`).

  Together these make H1 and H3 expected, not novel. They leave the cumulative claim (H4) and the decoder reading open.

## 3. Audit of existing contradish research on recipient capability

| Existing work | What it covers | What it does not separate |
|---|---|---|
| `docs/SUSTAIN.md`, `contradish/sustain.py`, `docs/PREREGISTRATION_sustain.md`, recorded runs `results/sustain/` | Three models × three advice styles (neutral, teach, tell), with a model owner stand-in; unassisted probes; withdrawal and drift shocks. **Re-scored from the recorded files, confirmed by the reviewer:** L1, the primary hypothesis, is inconclusive (−0.035, 95% CI −0.391 to 0.373). Within the withdrawal sequences only (exploratory), early independent capacity correlates with the outcome at ρ = 0.605 (0.207 to 0.862), and assisted accuracy at −0.374 (−0.723 to 0.051, interval includes 0). By style, outcomes are 0.448 (neutral), 0.552 (teach) and 0.531 (tell). | "Teach" against "tell" confounds information with encoding; the owner is a model |
| `docs/CAPACITY.md`, **fade** instrument | Answers-only tutoring against full explanation, then solo transfer, on model learners. **The closest existing instrument to A against X.** | Model learners; no information or encoding control; not cumulative |
| `docs/SHAPING.md` | Co-adaptation: whether an assistant shapes the person to fit the model. Bears on arm E's representational co-adaptation | Simulated users; no withdrawal test |
| `docs/CAPACITY.md`, refer and dissent | When to leave, disagree or seek elsewhere | Learning trajectories |
| `docs/SOVEREIGNTY.md`, `contradish/withdrawal.py` | Simulated replacing against scaffolding designs; `withdrawal test FILE` records real withdrawal measurements (schema: principal, t, with, without; the baseline is the earliest "without" score) | It records outcomes; it causes none |
| `docs/EXIT.md`, RECLAIM, NOMINAL | Authority and exit | Capability |
| `docs/PREREGISTRATION_trajectory.md` | Exercise of competence, in agents | Human recipients |
| `research/agency-preservation/` (C8, C9; its section 5 protocol, not run) | Deliberation burden; deskilling without probes | Information against encoding |
| `research/deliberation-capacity/`, `research/recipient-capability/` | Theory | No empirical test |

**Conclusion.** No existing instrument separates information, selection, encoding and interaction, and none tests human recipients over a sequence of transformations. The protocol adds a study, not a module. Its outcome records use the existing `withdrawal test` input. With the CAPACITY fade instrument and the SUSTAIN result, the study extends existing contradish work to people, with controls those two lacked.

## 4. The theoretical question

- **Theory.** For a well-specified Bayesian recipient in a stationary environment, no (Blackwell; `../recipient-capability/` section 2). For bounded recipients, yes in principle, through practice displacement and representational co-adaptation.
- **Structure.** Acceptability is checked per step; capability is a property of the state. Contradish already states this structure for authority ("legitimacy belongs to steps; reclaimability belongs to states", `docs/RECLAIM.md`). Nothing new is claimed.
- **What is open.** Whether it happens in people, and through which source. The protocol is designed so that the answer can be **no**.

## 5. Design facts (see `results/design_checks.txt` for the current run)

- **Stimuli** (I2). 120 rules, all distinct functions on 64 cases.
- **Answer-only information** (I3). Exactly 1.000 bit per trial: every case splits the rules 60/60.
- **X and L** (I3). The summarized counterfactual explanation (X) and the six raw neighbour cases with labels (L) induce **the same partition of rules on every case**, so their information is identical on every trial (4.769 bits).
- **Random extra cases** (I3b). They do not track X over time: with five random cases the largest gap in remaining uncertainty is 0.215 bits, at trial 2. So revision 2 drops information matching for the random-case arm S: its contrast with L is exploratory, at equal count, and confounds selection with information.
- **End of session.** For an ideal observer, every arm identifies the rule by trial 30 in expectation, about 99.8% of answer-only sessions. The time course differs between the answer-only arms and X, L and S, so contrasts are interpreted only within those groups.
- **Encoding** (I4). One fixed invertible GF(2) map, independent of the rule. In encoded coordinates, 8, 16, 24, 32 and 40 rules have 2, 3, 4, 5 and 6 relevant cues respectively, so encoding also raises apparent complexity. Revision 2 counterbalances (rule type × encoded support × session) across arms.
- **Power** (I5).
  - 258 analysable per arm for the primary contrasts, with the support criterion "Holm rejection of a difference ≤ 0". Requiring the estimate to be ≥ δ would have had 50% power at a true effect of δ.
  - 195 per arm for equivalence.
  - H4 with 20 items per occasion: see `results/design_checks.txt`.
