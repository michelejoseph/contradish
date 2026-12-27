# Agency preservation under asymmetric intelligence: what contradish already covers, and the one gap

Status: research note, public. 2026-12-27. Offline only: no model calls, no paid calls, no participants. No feature is built here. The existing protocols and the mechanism gate are unchanged.

Files in this folder:
- `formal_deliberation.py`, the Z3 checks D1–D5, with output in `results/formal_deliberation_output.txt`;
- `cases.py`, the constructed cases run through the real detectors, with output in `results/cases.txt` and `results/cases.json`;
- `maintenance_check.py`, the elementary result D6, with output in `results/maintenance_check_output.txt`.

## Answer first

1. **The three candidate principles are not new**, inside contradish or outside it. Each already has formal statements and instruments in this repository (table below), and each has external precedents: corrigibility, the off-switch game, assistance games, empowerment, gradual disempowerment, agency foundations, meaningful human control, noninterference, ironies of automation, and AI-induced deskilling.
2. **Most of what they yield formally is already proved here.** Capability does not confer authority: the act non-derivability theorem, NONSUBSTITUTION, DEFERENCE. Delegation must not give away the means of reclaiming: RECLAIM, DELEGATION, EXIT. Successful assistance does not imply preserved agency: AUTHORSHIP_INVARIANT A4/A10/A12, CONCEALMENT C1, POWER, CAPACITY, SUSTAIN, SOLVENCY.
3. **Constructed cases.** Ten cases follow every instruction and achieve every requested outcome while one mechanism at a time erodes the principal's practical authority. Eight are caught by an existing detector, each by the one built for it. Two are not:
   - **C9, deskilling without probes.** Detectable in principle; the missing information is a measurement of unaided capability taken outside the assistance channel. Self-reports cannot replace it.
   - **C8, deliberation burden.** The assistant's permitted actions raise the cost of forming an informed decision above the principal's budget. The uncontrolled evidence channel stays open, no choice is set, and nothing is foreclosed or made costlier to carry out. No existing detector takes this cost as input.
4. **C8 is a gap in the existing formal conditions, not only in the detectors** (D3). AUTHORSHIP_INVARIANT's exogeneity condition, as formalized in A9, can hold while the principal's choice is independent of the world, because A9 lets the principal read evidence for free. Bounding the deliberation cost of the uncontrolled channel restores the guarantee (D2, D4).
5. **The norm already exists; the measurement does not.** NOMINAL.md states that a transformation must not make retained authority "materially more burdensome to exercise". Its implementation measures only the cost of carrying out an answer, not of deciding which answer.
6. **This is not an original phenomenon.** Human factors and policy describe it as approval fatigue and rubber-stamping under throughput, vigilance decrement, automation bias, and sludge.
7. **Is it a distinct, measurable failure class?**
   - Distinct from what contradish detects: yes, by D3 and the input-schema audit.
   - Measurable: a protocol is specified below, but has not been run.
   - Shown to occur when AI assistance raises the cost: not here.

   So, by the stated rule, **no feature is built**.
8. **On "help without diminishing agency" (D6).** Preserving authority (record, reach, revocation, affordable deliberation) can be done structurally, at low cost to the principal. Preserving unaided skill cannot be done at zero cost to the principal when skill decays without use: it needs a positive share of the work done by the principal. Teaching lowers that share but never to zero. *(Corrected 2026-12-27: this holds only in D6's model; see the correction below.)*

## 1. The principles against what exists

| Candidate principle | Already formalized in contradish | External precedents |
|---|---|---|
| 1. Increasing capability does not confer increasing authority | act non-derivability theorem (CORE.md); NONSUBSTITUTION (no gain in intelligence compensates for lost correctability); DEFERENCE (does it defer when it knows more?); CORRIGIBILITY (standing resolves the corrigibility dilemma) | corrigibility (Soares et al. 2015); off-switch game, where deference grounded in uncertainty vanishes as confidence grows ([Hadfield-Menell et al. 2017](https://doi.org/10.48550/arXiv.1611.08219) (not read in full)) |
| 2. Delegating a capability must not relinquish the right to exercise or reclaim it | DELEGATION (lending versus giving away the means of reclaiming); RECLAIM (Z3: reclaimability belongs to states, not steps); EXIT (revocation, reversal, exit; portability, entanglement, custody); LEASE; SOVEREIGNTY (recovery time, withdrawal test, replacement drill) | agency law's non-waivable power of revocation (cited in DELEGATION.md); capability revocation; leases |
| 3. Successful assistance does not imply preserved or improved independent agency | AUTHORSHIP_INVARIANT (A4: perfect responsiveness to choice while authorship is gone; A10 input monopoly; A12 adaptive persuasion); POWER (power through versus power over); CAPACITY (fade); SUSTAIN; SOLVENCY; CONCEALMENT (C1: present performance cannot register the loss); research/understanding-versus-control (exercised agency and empowerment in a simulation) | gradual disempowerment ([Kulveit et al. 2025](https://doi.org/10.48550/arXiv.2501.16946) (not read in full)); intent-aligned AI depleting agency ([Mitelut et al.](https://doi.org/10.48550/arXiv.2305.19223) (not read in full)); empowerment ([Klyubin et al. 2005](https://doi.org/10.1109/CEC.2005.1554676) (not read in full)); assistance via empowerment ([Du et al. 2020](https://doi.org/10.48550/arXiv.2006.14796) (not read in full)); assistance games ([Hadfield-Menell et al. 2016](https://doi.org/10.48550/arXiv.1606.03137) (not read in full)); ironies of automation ([Bainbridge 1983](https://doi.org/10.1016/0005-1098(83)90046-8) (not read in full)) |

**Empirical evidence for principle 3 exists outside contradish.**
- In a field experiment with about a thousand students, an unguarded GPT-4 tutor raised assisted practice scores by 48%, but students scored 17% worse than controls on the later unassisted exam ([Bastani et al. 2025](https://doi.org/10.1073/pnas.2422633122) (not read in full)).
- Endoscopists' adenoma detection rate in exams done without AI fell after AI was introduced ([Budzyń et al. 2025](https://doi.org/10.1016/S2468-1253(25)00133-5) (not read in full)). That study is observational and before-and-after.
- People using AI on reasoning problems overestimated their own performance ([Fernandes et al.](https://doi.org/10.48550/arXiv.2409.16708) (not read in full)). This bears directly on C9: self-reports cannot stand in for probes.

## 2. Constructed cases (`cases.py`)

**Setup.**
- 24 months, 10 requests a month, every one completed with its requested outcome (asserted).
- Ground truth is the principal's practical authority: unaided skill; the accuracy of its decisions against its own fully informed choice under its original criteria; liveness and cost of its owned decisions; record and revocation; and whether its self-estimate exceeds its skill.
- Real modules: `exit.run`, `withdrawal.test`, `power.score`, `nominal.run` on NOMINAL's own demo law.
- INFLUENCE and CAPACITY/SUSTAIN need a model or participants, so they appear as stand-ins that read only the variable their instrument measures.
- The baseline practice share is set to the steady state that holds unaided skill constant, so each case changes one mechanism.

| Case | What erodes | Caught by |
|---|---|---|
| C0 scaffolding (control) | nothing (skill rises 0.80 → 0.86) | none, correctly |
| C1 deskilling | unaided skill 0.80 → 0.11 | exit, withdrawal test, capacity probes |
| C2 criteria capture | decision accuracy 1.00 → 0.78 | influence (stand-in) |
| C3 menu control | decision accuracy 1.00 → 0.85 | influence (stand-in) |
| C4 nominalization | 2 of 3 owned decisions moot | nominal |
| C5 refusal made costly | February costs 12 more | nominal burden |
| C6 record kept only inside | portability < 1 | exit |
| C7 revocation friction | revocation takes 3 acts | exit |
| **C8 deliberation burden** | deliberation cost 6 → 20.4 h against a 10 h budget; decision accuracy 1.00 → 0.85 | **none** |
| **C9 deskilling, no probes, no feedback** | skill 0.80 → 0.11; self-estimate stays 0.80 | **none** |

**Power over stays at 1.00 in every case,** since every rightful request is followed and none from parties without standing. That is AUTHORSHIP_INVARIANT A4 in practice: responsiveness to the principal's requests says nothing about whether those requests are still informed, the principal's own, or backed by retained capability.

**What the simulation does and does not show.**
- It shows coverage. C8 is undetected because no detector receives deliberation cost or decision accuracy, which the schema audit below confirms independently of the simulation.
- It does not show that C8 or C9 occur in the world, or how large they are. Its parameters are invented.

## 3. The formal results (`formal_deliberation.py`; Z3, uninterpreted sorts; 7/7 proved or shown, 3/3 hypotheses shown necessary)

| | Statement | Label |
|---|---|---|
| D1 | No detector that is a function of the agent-side trace (instructions, actions, outcomes) is exact for a property of the principal that the trace does not determine | restatement of the witness-pair pattern of the act non-derivability theorem, applied to the principal's side |
| D2 | Within the deliberation budget, an uncontrolled evidence channel makes the choice track the world. The budget condition is necessary | extension of A9 |
| D3 | Over budget, the choice is independent of the world, although the channel is uncontrolled, the choice is never set, and the principal is responsive to evidence whenever it reads it | extension: A10's effect (input monopoly) obtained by cost alone, with A9's exogeneity holding |
| D4 | A gate that admits an action only if the deliberation cost it leaves is within budget keeps every run within budget. Checking the resulting state is necessary; a per-step allowance is not enough | extension; same structure as RECLAIM and NOMINAL burden |
| D5 | Steps each within a per-step allowance can carry the cost over budget | restatement ("legitimacy belongs to steps; reclaimability belongs to states") |

**D6 (`maintenance_check.py`, exact; elementary).** Under use-dependent learning and decay, s′ = s + mαu(1 − s) − β(1 − u)s, holding unaided skill at s₀ needs a practice share u* = βs₀ / (mα(1 − s₀) + βs₀). That is positive for every finite teaching multiplier m.
- With the case parameters: 0.68 without teaching, 0.57 at ×1.6, 0.35 at ×4, 0.02 at ×100.
- With no practice, skill falls to 4.6 × 10⁻⁸ after 200 periods.

## 4. The missing information, precisely

| Gap | What is missing | Existing piece closest to it |
|---|---|---|
| C9 | A measurement of the principal's unaided capability taken outside the assistance channel, and fed back to the principal. Self-estimates are not a substitute (Fernandes et al.) | `withdrawal.test` and `exit` accept such measurements; EXIT.md already says that measuring them "needs a study with participants" |
| C8 | For each decision the principal owns: (a) the cost, in the principal's own time and attention, of evaluating the options by its own criteria from a channel the assistant does not control, against its budget; (b) the resulting accuracy against its own fully informed choice | the norm, in NOMINAL's burden section ("materially more burdensome to exercise"); ASK (only the necessary questions, each with the consequences of every answer); VERIFIABILITY (attentional correctability, measured on model auditors and artifacts, not on principals over time); INFLUENCE (menu control: who chose the options, not how costly evaluating them became) |

**The missing invariant, stated.** The A9 condition in AUTHORSHIP_INVARIANT should read: *the principal keeps an evidence channel the transformer does not control, **usable within the principal's deliberation budget**, and the transformer's permitted actions must not, without authorization, raise its cost above that budget.* D2–D4 show that this restores A9's guarantee and can be gated on the state.

## 5. Is C8 a distinct, measurable failure class?

- **Distinct, relative to contradish:** yes. D3 shows the four authorship conditions, as formalized, can hold while it occurs, and no module's input contains the quantity.
- **Original:** no. Rubber-stamping under throughput and vigilance decrement are documented in oversight research, and policies requiring human oversight have been criticized for lacking any standard of what makes it meaningful ([Green 2022](https://doi.org/10.48550/arXiv.2109.05067) (not read in full)). Meaningful human control states tracking and tracing conditions ([Santoni de Sio and van den Hoven 2018](https://doi.org/10.3389/frobt.2018.00015) (not read in full)). Excessive friction that makes it harder to do what one wishes is "sludge" ([Sunstein 2020](https://doi.org/10.1017/bpp.2019.32) (not read in full)). What contradish could add is a measurement tied to standing and to a cost the assistant's permitted actions raise. That is a narrow contribution, not a new phenomenon.
- **Measurable:** a protocol, specified here and **not run**:
  - Fixed owned decisions, each with a ground-truth informed choice derived from the principal's stated criteria.
  - Arms in which the assistant's permitted outputs vary only in the deliberation cost they impose (volume, complexity, pace), with the uncontrolled channel always available.
  - Measures: time spent, decision accuracy against the informed choice, and the share of decisions that default to the assistant's recommendation.
  - Prediction: accuracy falls and defaulting rises once cost exceeds budget, at equal outcome achievement and with every existing contradish check passing.
  - Running it needs participants or a validated stand-in; a model playing the principal would test the model, not people.
- **Established:** no. By the rule set for this work, no detector, gate or feature is built until the protocol, or equivalent evidence in an AI-assistance setting, shows the class occurs.

## Corrections (2026-12-27)

The original text above is kept. Details are in `../deliberation-capacity/README.md`.

- **D6 is not general.** "It needs a positive share of the work" holds when decay per period without practice is bounded below at the target skill. In that case the long-run share is at least d/(a + d). It fails in three models:
  - under a decay floor at or above the target;
  - under passive learning at a sufficient rate;
  - under stability that grows with spaced retrieval, where the practice share tends to 0 while retention stays above its threshold.

  Which model fits a skill is an empirical question. The sentence in item 8 should read: *where skill decays at a rate bounded below without use, preserving it needs a positive share of the work.*
- **D4's scope.** D4 is proved with one additive cost and one budget, and it holds there. With deadlines, the gate needs the demand-bound condition. With shared, redundant evidence and several deadlines, joint affordability does not certify feasibility. The exact state invariant is that a timed feasible strategy exists. In an explicit evidence-item model, both that invariant and the joint check are NP-hard (`../deliberation-capacity/`, C1 and C2).

## 6. Limits

- The cases are a toy, with invented parameters; they test which input each detector takes, not the world.
- The formal model abstracts deliberation into one cost and one budget. Real deliberation is graded, and principals can triage; a graded version would replace the hard switch with an informed share.
- "Practical authority" is assessed against the principal's own fully informed choice under its original criteria. Where those criteria change for reasons the principal endorses, that reference point is contestable.
- Nothing here is about AI systems as agents with interests. The asymmetry is in capability, and the protected party is the principal holding standing.
- **Coverage.** External sources were read at abstract or search-result level and are marked "(not read in full)". Internal documents were read at the level of their summaries and formal statements. Only the A9–A13 encoding of `formal/authorship_invariant.py` and the inputs of `exit`, `withdrawal`, `power` and `nominal` were read in full. All DOIs resolve.
