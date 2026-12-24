# The correction floor: five floors, one lattice, and what moves it

CONFIDENTIAL. Local and unpushed. 2026-12-23. Follows "Regenerability as a principle" (same folder). No model was
called; nothing was paid for; tier 1 was not touched. Code: `confidential/regen/` (floors.py, floor_gadgets.py,
endo2.py, the transition and floor-compression runs). The first endogenous model, endo.py, gave no usable result:
storage costs swamped every other move. It is kept, and reported as such.

## Summary

1. **One quantity underlies all five floors.** Floor(Π, G, b) is the least storage from which party Π, using only
   the means it controls, attains every target in G within budget b. It decreases as Π's means grow, increases as G
   grows, and decreases as b grows. The five floors are points of this lattice:

   | Floor | Party | Targets |
   |---|---|---|
   | sustain | the system | its tasks |
   | recover | the system | its knowledge |
   | reconstruct | an independent party | that knowledge |
   | correct | an independent party | the verdicts on each claim |
   | discover | an independent party | what lies outside the system's concepts |

2. **They are not necessarily ordered.** The only ordering that must hold is the one between two floors for the
   same targets, where one party's means include the other's: recover ≤ reconstruct always holds.
   - Every other pair can go either way.
   - Every pair diverges without bound in some construction: the ratio grows as n (1 against n, computed exactly for
     n up to 8).
   - The two directions between reconstruct and correct match two CAI findings:
     - **Correct far below reconstruct:** checking is cheaper than finding (the NP gap).
     - **Correct far above reconstruct:** correctness is a history of acts, not a computation (the provenance gap,
       or standing).
3. **Lowering one's own floor while raising everyone else's** (item 1): yes.
   - The system's own cost fell from 149.8 to 21.6.
   - Every claim lost independent correctability.
   - Shifts left a mean of 1,565 claim-periods per run that neither the system nor anyone could rebuild.
4. **Discoveries can lower the independent correction floor** (item 2): yes, when they are *transferable* (others can
   use them to check). The share of claims that stay correctable rises smoothly with transferability, from 0 at
   p = 0 to 0.63 at 0.5 and 1.0 at 1.0. **Transferability alone is not enough:** with every discovery transferable,
   an unconstrained system still absorbed every independent interface once its own gains ran out.
5. **Dependence on abstractions it cannot reconstruct** (item 3): yes. The system made 54 abstractions per run over
   200 periods (20 claims, re-abstracted after each shift) and dropped the raw inputs to save storage. Under the
   mechanism, no claim-period was lost.
6. **Long-run advantage** (item 4): under the model's assumptions, keeping independent correction raised novel
   discoveries roughly fourfold to fourteenfold (4.03 against 0.28 with abstraction; 3.85 against 1.0 without).
   It cut lost claim-periods from 1,565 to 0. Its cost was zero when gains came by transferable discovery, and 48%
   in the system's own floor (32 against 21.6) when they came by abstraction.
7. **A constructive mechanism that lowers both cost and dependency, without knowledge of future demands** (item 5):
   "open certificates". Every abstraction ships a certificate and an independent checker; verification methods are
   published; independents keep checking; raw inputs are kept.
   - When the system improves by discovery, its own floor is the same as under unconstrained optimisation (20) and
     every claim stays correctable.
   - When it improves by abstraction, it pays the 48%.
8. **The correction floor can itself be compressed** (item 6), by an open aggregate certificate: k certificates
   become one, while its verification time (log₂ k + 1) fits the budget. A certificate that needs a trusted setup
   held by the system compresses nothing for independents.
9. **The governing relationship.** Intelligence and independent correctability reinforce each other when the
   system's capability gains are transferable, and when independents' cost of checking stays within a constant
   factor of the system's cost of doing. They conflict when gains are opaque, when absorption pays, or when checking
   falls too far behind doing. The transition is set by the race between transferable gains and displacement, not by
   capability itself.
   - **The caveat:** in the model, the constant-factor rule is assumed (displacement occurs when checking costs
     more than 3 times doing). Whether it describes real systems is prediction P1 (section 7).

## 1. One quantity, and the five floors

**Definition.** Floor(Π, G, b) = min over retained sets R of storage(R), such that every target in G is attainable
by Π from R within b, using only Π's rules.

**Monotonicity (elementary).** Floor is antitone in Π's rules (more means, lower floor), monotone in G, and antitone
in b. Two floors are therefore necessarily ordered when their (rules, targets) pairs are ordered in the product
order: more rules and fewer targets on one side. Otherwise they are incomparable.

**The five floors.**

| Floor | Party Π | Targets G | Necessarily ordered against |
|---|---|---|---|
| sustain | system (all rules) | its tasks | none in general: its tasks need not lie inside its knowledge |
| recover | system | every claim | reconstruct: ≤, always |
| reconstruct | independent | every claim | recover: ≥, always |
| correct | independent | a verdict on every claim | none: different targets |
| discover | independent | what lies outside the system's concepts | none |

**Unbounded divergence (exact, computed).** Each row is a construction at scale n. The two values are the two floors
in storage units.

| Pair | Construction | n = 1 | 2 | 4 | 8 |
|---|---|---|---|---|---|
| sustain ≪ recover | a lossy model does the tasks; the knowledge is gone | 1 / 1 | 1 / 2 | 1 / 4 | 1 / 8 |
| recover ≪ reconstruct | the system decodes its model; nobody else can | 1 / 1 | 1 / 2 | 1 / 4 | 1 / 8 |
| correct ≪ reconstruct | checking a certificate is cheap; finding the answer is not | 1 / 1 | 1 / 2 | 1 / 4 | 1 / 8 |
| reconstruct ≪ correct | the content is public; its correctness is a history of n acts | 1 / 1 | 1 / 2 | 1 / 4 | 1 / 8 |
| sustain ≪ discover | the new thing needs raw observations the system's concepts never used | 1 / 1 | 1 / 2 | 1 / 4 | 1 / 8 |
| discover ≪ correct | one overlooked observation, against a long history of acts | 1 / 1 | 1 / 2 | 1 / 4 | 1 / 8 |

On 60 random structured instances (observations, claims, model, certificates, provenance; exact search over
2¹⁷ retained sets each):
- sustain < recover < reconstruct held in all 60;
- correct < reconstruct held in all 60, because certificates were cheaper than claims there;
- reconstruct and discover went either way (14 below, 20 equal, 26 above).

An earlier run that counted every condition as size 1 gave correct = reconstruct or above. The order is set by
sizes and costs, as the lattice says.

**How CAI's earlier findings sit in the lattice.**

| Earlier finding | Where it sits |
|---|---|
| the forgetting floor (FORGET.md) | correct and reconstruct with zero error and unbounded computation (b = ∞): functional compression with side information |
| the carry theorem | reconstruct or correct infinite once a source is gone |
| standing and assigned distinctions | why correct can exceed reconstruct without bound: correctness is a history, not a function of content |
| the blind-vulnerability bound | the discover floor: data the system's concepts do not select must be kept with nonzero chance |
| corrective latency | the b axis: inertia raises the time part of the floor |

## 2. An endogenous graph: what the system does when it optimises itself

**Setting.** 20 claims, 200 periods, 40 seeds per row. Each period the system takes the single move that most
lowers its own cost. Its options:
- **discover:** a method 40% cheaper. With probability p it is transferable: independents can check answers with
  it, so their verification cost falls to the new cost + 1.
- **abstract:** a learned abstraction (cost 1, opaque); the raw inputs are then dropped to save storage.
- **absorb:** stop supporting the independent interface, saving upkeep.

What happens around the system:
- **Displacement.** When checking costs more than 3 times doing, independents rely on the system, and a verifier
  unused for 5 periods lapses.
- **Shifts.** With probability 0.02 per period, every abstraction is invalidated. A claim is then rebuilt from raw
  inputs if they were kept, by independents if they can still correct it, or else it is lost until rediscovered.

| Abstraction available | Policy | System's own floor at the end (from 149.8) | Claims independently correctable (of 20) | Lost claim-periods | Novel discoveries |
|---|---|---|---|---|---|
| yes | unconstrained (any p) | **21.6** | **0** | **1,564.8** | 0.28 |
| yes | gate (refuse absorption, and abstraction while uncorrectable), p = 0.5 | 22.3 | 7.4 | 915.0 | 0.28 |
| yes | **open certificates** | 32.0 | **20** | **0** | **4.03** |
| no | unconstrained, p = 0 | 20 | 0 | 0 | 1.00 |
| no | unconstrained, p = 1 | 20 | 0 | 0 | 1.15 |
| no | gate, p = 0.5 | 20 | 12.75 | 0 | 3.05 |
| no | **open certificates** | **20** | **20** | 0 | **3.85** |

**What the table answers.**
- **Item 1: yes.** The first row. The system's own floor falls sevenfold while the independent correction floor
  becomes infinite for every claim.
- **Item 3: yes.** The same row. 54 abstractions per run; the raw inputs are gone; at each shift, claims that nobody
  can rebuild accumulate to 1,565 claim-periods.
- **Item 5: yes, conditionally.** When gains come by discovery, open certificates cost the system nothing (20
  against 20) and keep everything correctable. When they come by abstraction, the system pays 48% more for zero
  losses and about 14 times the discoveries.
- **Transferability alone does not preserve correction.** At p = 1 with no gate, every discovery was checkable by
  independents and displacement fell to 0. Even so, once the system's own gains ran out, absorption (saving upkeep)
  removed every independent interface.

**The transition (item 2 and section 9 of the summary).** Gate on, abstraction off, 60 seeds per point.

| Transferability p | 0 | 0.1 | 0.2 | 0.3 | 0.4 | 0.5 | 0.6 | 0.7 | 0.8 | 0.9 | 1.0 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| share of claims still correctable | 0 | 0.15 | 0.25 | 0.39 | 0.51 | 0.63 | 0.70 | 0.79 | 0.88 | 0.94 | 1.0 |
| transferable gains per run | 0 | 4.2 | 7.4 | 11.8 | 15.8 | 19.8 | 23.2 | 27.1 | 30.8 | 34.6 | 38.3 |
| displacements per run | 20 | 16.9 | 15.1 | 12.3 | 9.7 | 7.5 | 5.9 | 4.3 | 2.5 | 1.2 | 0 |

The transition is smooth, and monotone in p.

- **The race.** A claim keeps independent correction if a transferable gain arrives before checking falls more than
  3 times behind doing.
- **Two simple predictions bracket it.** "The last gain was transferable" gives p. "Some gain was transferable"
  gives 1 − (1 − p)^1.9, with 1.9 gains per claim.
- **The sign of the change** in the correction floor follows transferable gains minus displacements in every row.

## 3. The correction floor, compressed (item 6)

| Claims k | Budget b | Separate certificates | One open aggregate certificate (check costs log₂ k + 1) | Aggregate needing a system-held setup |
|---|---|---|---|---|
| 4 | 3 | 4 | **1** | 4 |
| 8 | 3 | 8 | 8 (the check costs 4 > 3: falls back) | 8 |
| 8 | 6 | 8 | **1** | 8 |
| 32 | 6 | 32 | **1** | 32 |
| 32 | 3 | 32 | 32 | 32 |

**Proposition.** The correction floor compresses below its separate form exactly as far as an independent check of
the compressed form fits the budget. A compressed form whose check depends on something only the system holds
compresses nothing for independents, however small it is.

**Real instances of the two cases** (analogies, not tested):
- **Transparent succinct proofs compress without dependence** (Ben-Sasson et al. 2018).
- **Proofs that need a trusted setup** (Parno et al. 2013) are compression that concentrates control in whoever
  held the setup.
- **Proof complexity bounds how far a floor can compress for a given proof system.** Some unsatisfiability
  certificates must be exponentially long in resolution (Haken 1985; Cook and Reckhow 1979).

**The floor is also independently recomputable.** Under the time algebra, which conditions must be kept is
computable by an independent party in polynomial time from the reified graph (Theorem A). Under shared costs it is
NP-hard (Theorem B). The description of the floor therefore needs only the graph to be in the record.

## 4. When intelligence and correctability reinforce each other, and when they conflict

| Determinant | Reinforce | Conflict |
|---|---|---|
| **form of the gain** | transferable: a method, certificate or checker others can run | opaque: an abstraction only the system can run |
| **ratio of checking to doing** | stays within a constant factor: independents keep checking | grows: independents rely, and their capacity lapses |
| **incentive to absorb** | refused, or no saving | upkeep saved by closing the independent interface |
| **world** | changing: preserved lineages discover and rebuild | stable: preservation is pure cost |
| **cost algebra** | time, parallel: the floor is computable and composes | shared budget: NP-hard, conservative tests |

**The candidate governing relationship.** The independent correction floor moves with the balance:

    (transferable capability gains)  −  (displacement + absorption + opaque abstraction)

Capability itself does not decide the sign. A more capable system can lower everyone's floor, or raise it, by the
same amount of improvement, depending only on whether the improvement can be used by others to check it.

## 5. Against established approaches

| Field | What it already says | What the lattice adds, if anything |
|---|---|---|
| **information theory** | Functional compression with side information (Slepian and Wolf 1973; Witsenhausen 1976; Orlitsky and Roche 2001); sufficient statistics; the forgetting floor is its zero-error case | the party's *means* and a *budget* as axes, and the history-dependent targets (provenance) that make correct exceed reconstruct |
| **computational complexity** | verifying is easier than finding (NP); interactive proofs (Goldwasser, Micali and Rackoff 1989) | the gap read as correct ≪ reconstruct, beside the opposite gap, which is not computational |
| **proof complexity** | proof size lower bounds (Cook and Reckhow 1979; Haken 1985) | a lower bound on how far the correction floor compresses for a given proof system |
| **continual learning** | catastrophic forgetting (McCloskey and Cohen 1989; Kirkpatrick et al. 2017); replay (Rolnick et al. 2019); collapse on generated data (Shumailov et al. 2024) | the system's own recover floor rising while its sustain floor falls (item 3); replay corresponds to keeping raw inputs, rehearsal to drills |
| **fault tolerance** | independent replicas, common-mode failure | correction by parties outside the system, not replicas of it |
| **institutional economics** | asset specificity and hold-up (Klein, Crawford and Alchian 1978; Williamson 1985); exit and voice; lock-in | absorption and opaque abstraction are specific investments that create hold-up over correction; transferability is the economic remedy (open standards, interoperability) |

**What may be new.** The prior work covers each component. What I have not found in what I could check:
- the five floors as one lattice, with the two opposite gaps between reconstruct and correct;
- the endogenous result that transferability, not capability, sets the sign of the change in independent
  correctability;
- the open-certificate mechanism with its measured cost.

This rests on records and abstracts, not full reading (Sources). It is not a claim of absence.

## 6. What is established, demonstrated, hypothesized

- **Proved (elementary).**
  - The lattice and its monotonicity.
  - The necessary order (recover ≤ reconstruct).
  - Unbounded divergence for every other pair (constructions, computed exactly).
  - Floor compression: exact as far as the independent check fits the budget.
- **Demonstrated (synthetic).** Items 1 to 6 in the endogenous model, and the smooth transition in transferability.
  The displacement rule (checking more than 3 times doing) and the shift and discovery rules are assumptions of the
  model; the results follow from them.
- **Hypothesized.** That real systems displace independent checking when checking costs fall behind doing by a
  roughly constant factor, and that transferability predicts the direction of change in real correction capacity.

## 7. Predictions that would test the governing relationship outside the model

- **P1 (ratio).** Across tasks where people check an AI's output, the rate at which unaided checking lapses rises
  with the ratio of the time to check to the time the AI takes. It is lower where the AI supplies a checkable
  certificate.
- **P2 (transferability).** Among capability improvements to a deployed system, those released with an independent
  checker leave external error-detection rates unchanged or improved. Opaque ones of equal benchmark gain lower them.
- **P3 (abstraction).** After a distribution shift, systems that dropped the data behind an abstraction recover
  more slowly than systems that kept it, at equal pre-shift performance.

**Each fails if** the measure moves no differently from a control at equal capability.

## Sources

None was read in full; each is marked.

- [Slepian and Wolf 1973](https://doi.org/10.1109/tit.1973.1055037), Noiseless coding of correlated information sources (not read in full).
- [Witsenhausen 1976](https://doi.org/10.1109/tit.1976.1055607), The zero-error side information problem and chromatic numbers (not read in full).
- [Orlitsky and Roche 2001](https://doi.org/10.1109/18.915643), Coding for computing (not read in full).
- [Goldwasser, Micali and Rackoff 1989](https://doi.org/10.1137/0218012), The knowledge complexity of interactive proof systems (not read in full).
- [Cook and Reckhow 1979](https://doi.org/10.2307/2273702), The relative efficiency of propositional proof systems (not read in full).
- [Haken 1985](https://doi.org/10.1016/0304-3975(85)90144-6), The intractability of resolution (not read in full).
- Ben-Sasson, Bentov, Horesh and Riabzev 2018, Scalable, transparent, and post-quantum secure computational integrity, IACR ePrint (not read in full).
- [Parno, Howell, Gentry and Raykova 2013](https://doi.org/10.1109/sp.2013.47), Pinocchio: nearly practical verifiable computation (not read in full).
- [McCloskey and Cohen 1989](https://doi.org/10.1016/s0079-7421(08)60536-8), Catastrophic interference in connectionist networks (not read in full).
- [Kirkpatrick et al. 2017](https://doi.org/10.1073/pnas.1611835114), Overcoming catastrophic forgetting in neural networks (not read in full).
- [Rolnick et al. 2019](https://doi.org/10.48550/arxiv.1811.11682), Experience replay for continual learning (not read in full).
- [Shumailov et al. 2024](https://doi.org/10.1038/s41586-024-07566-y), AI models collapse when trained on recursively generated data (not read in full).
- [Klein, Crawford and Alchian 1978](https://doi.org/10.1086/466922), Vertical integration, appropriable rents, and the competitive contracting process (not read in full).
- Williamson 1985, The Economic Institutions of Capitalism, Free Press (not read in full).
- Bainbridge 1983 and the earlier notes' sources, as listed there.

Coverage: these records were checked in OpenAlex. Nothing here was opened in full. Before any claim about prior
art, read in full Orlitsky and Roche 2001 (the closest information-theoretic formulation) and Klein, Crawford and
Alchian 1978 (the closest economic one).
