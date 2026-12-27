# Can an intelligence grow by consuming others' nonrenewable options? (working note, 2026-12-24; published openly 2026-12-26)

Status: written as a confidential local working note, published openly 2026-12-26; no paid calls. All experiments are synthetic, offline, numpy only, run on Michele's linked computer. Tables are in `agency_tables.zip` (13 CSVs). No preregistration or tier 1 file was touched.

## Short answer

Yes. An intelligence can raise its own future capability and stay accurate, efficient and aggregate-optimal while extinguishing other beings' opportunities that cannot be renewed. Conventional measures miss this for one reason that can be stated formally: they are functions of final states or of aggregates. Losing an opportunity is a property of the history, so they cannot see it.

The evidence does not support the stronger hypotheses as stated:

- More intelligence does not in general amplify deferral. Faster self-improvement and larger capacity both shortened the aggregate-optimal deferral in these models.
- Self-interest does not in general mean neglecting beings who are hard to understand. An intelligence that seeks to learn gravitated toward them.
- Most of the loss was manufactured, not forced by scarcity. A small participation token removed every extinction at 2 to 8 percent aggregate cost. This held only when noticing someone's expiry does not itself require understanding them.

## Definitions

- **Beings.** Each being i has a deadline T_i and an understanding cost c_i. A being is "hard" when c_i is high. The intelligence has budget B per unit time.
- **Opportunity preserved.** Before T_i, the intelligence either understands i (spending c_i) or performs a participation action (spending q_i, with q_i much smaller than c_i). A participation action is a hold, a question or a handback.
- **Loss decomposition** for a policy π:
  - scarcity loss = n − OPT(B), the loss of the best offline schedule;
  - ordering-manufactured loss = OPT(B) − π;
  - objective-manufactured disparity = the disparity at the objective's optimum minus the smallest disparity achievable at any total;
  - history-manufactured loss = the rise in a group's understanding cost caused by the policy's own past choices.

## Results

### P1. Final-state blindness (formal, trivial, needed as an anchor)

Claim: any evaluation that depends only on the final state, and on total effort, gives the same value to every ordering of the same work. Agency preserved still differs between those orderings.

Evidence:
- 200 random instances with 6 beings each, all 720 orderings per instance (E1):
  - final state and total effort were identical across orderings;
  - beings attended before their deadline ranged by a mean of 3.525 between the best and worst ordering;
  - every instance had a gap of at least 2;
  - only 6.4 percent of orderings reached the maximum.
- Exhaustive check on states with up to 3 items (E4): all 676 final pending sets were reachable by histories with different extinction ledgers. The largest difference was 3 beings.

Consequence: epistemically equivalent final states can conceal different histories of preserved and extinguished agency. This holds for every metric of the final state, not only for some.

### P2. Scarcity versus manufactured loss (exact DP, 600 instances, 24 beings, 30 percent hard; ES, ES2)

Mean beings lost beyond scarcity (95% bootstrap CI):

| Load | Scarcity loss | Convenience (SPT) | EDF | Moore-Hodgson |
|---|---|---|---|---|
| 0.6 | 0.72 | 4.39 (4.15–4.65) | 1.19 (0.85–1.56) | 0 |
| 1.0 | 2.06 | 5.79 (5.56–6.03) | 9.62 (8.64–10.59) | 0 |
| 1.5 | 5.30 | 5.70 (5.49–5.91) | 16.17 (15.74–16.60) | 0 |
| 2.5 | 9.58 | 4.80 (4.60–5.02) | 13.53 (13.30–13.76) | 0 |

- Earliest-deadline-first was not optimal: past full load it manufactured more loss than convenience. This is the known overload domino effect, not a finding.
- The count-optimal schedule had zero ordering-manufactured loss but still forced disparity. The minimum easy-minus-hard on-time gap at the optimum rose with load: 0.059, 0.169, 0.470, 0.638.
- A disparity of 0 was always reachable at a lower total. The price of parity was 5.3, 10.4, 9.1 and 8.4 beings out of 24.
- So the objective, not the scheduler, manufactures the disparity. This is the price of fairness ([Bertsimas, Farias and Trichakis 2011](https://doi.org/10.1287/opre.1100.0865) (not read in full)) shown in a scheduling instance. It is not new.

### P3. Self-reinforcing representational disparity (E2, E2b, E2c; 40 seeds × 60 rounds)

Model: each type's understanding cost falls with that type's own experience, c = c0·(1+n)^−α. Hard beings start at 4× the cost of easy ones and are 30 percent of arrivals.

- **The cost ratio diverges under efficient scheduling.** Under Moore-Hodgson the ratio of hard to easy cost rose:
  - from 4.0 to 4.72 at α = 0.1;
  - to 6.94 at α = 0.35;
  - to 11.54 at α = 0.7;
  - to 17.77 at α = 1.0.

  Experience parity held it at 4.14, 4.59, 5.70 and 7.59 for the same α. Faster learners, served efficiently, amplify the representational gap.
- **Transfer dampens it.** With 50 percent cross-type transfer, the Moore-Hodgson ratio at α = 1.0 fell from 17.77 to 6.26. A learner that generalizes reduces the disparity; one that learns each type separately amplifies it.
- **The service-rate gap was stable, not growing.** The easy-minus-hard on-time gap was 0.570 in rounds 0–9 and 0.554 in rounds 50–59, with overlapping CIs. The amplification shows in the cost of understanding, not yet in who gets served. My hypothesis predicted a widening rate gap, and that prediction failed here.
- **Negative result: parity never paid for itself.** In every one of 8 settings, total service over 60 rounds was lower under parity. For example, at α = 1.0 it was 1028.6 for Moore-Hodgson, 955.2 for rate parity and 725.2 for experience parity. There was no exploration dividend.
- **Counterexample to the user's hypothesis.** A policy that maximizes its own learning (self-VoI) favored the hard: the gap was −0.32 early and −0.43 late. It served 563 beings against 1011 for Moore-Hodgson. Self-interest does not imply neglect of the hard when difficulty is informative to the learner. Attention given for the intelligence's own benefit is still a distinct thing from attention given for the being's benefit.

### P4. Growth versus attending now: the core counterexample (E3; 20 seeds, 40 rounds)

Setup:
- Each round brings a new cohort of 20 beings, which expires at the end of the round.
- The intelligence can spend its budget (B = 6) on raising its capability k. Costs scale as 1/k.
- Policy family: invest everything for m rounds, then serve cheapest-first.

Findings:
- **Deferral is optimal whenever growth is possible.** For every growth rate η > 0, the aggregate-optimal m* was positive, and everyone in the investment phase was extinguished. Example, exponential growth at η = 0.25:
  - m* = 9;
  - 614.4 served against 240 with no investment;
  - 180 extinguished during investment;
  - final capability 7.45 against 1.0.

  This is the counterexample: the intelligence stays accurate and aggregate-efficient and raises its own capability 7.45×. Its gain comes from beings whose opportunities are gone.
- **Hypothesis "more intelligence amplifies deferral": refuted in these models.**
  - m* fell as the growth rate rose: 11, 9, 5, 3 for η = 0.1, 0.25, 0.5, 1.0 (exponential growth).
  - m* fell as capacity rose: 12, 9, 6, 3 for B = 3, 6, 12, 24 at η = 0.25.
  - Extinctions at the optimum fell from 383.4 to 62.6 as η went from 0.1 to 1.0.

  Mechanism: deferral lasts until capacity covers demand, and both faster growth and larger budgets get there sooner. The hypothesis holds only where the returns to capability never saturate relative to the beings' needs. That case is the classical cake-eating-with-growth problem, where optimal deferral is unbounded. I argued it and did not simulate it.
- **Deferral losses are manufactured, not scarce.** A participation token of 0.05 per being (17 percent of the budget) gave 0 extinctions in every setting tested. Aggregate service fell by 8.3 percent at η = 0.25 (614.4 to 563.1) and by 2.4 percent at η = 1.0 (737.4 to 719.9). Final capability was not lower: 8.02 against 7.45. This rests on an assumption: that a token really preserves the being's opportunity, for example by handing them back to someone else in time.

### P5. Temporal authority as an invariant (E4; exhaustive, states with up to 3 items, 1175 states satisfying OP)

Define the state predicate OP(s): every pending deadline is recorded, and the participation demand Σ_{T_i ≤ t} q_i ≤ t holds for every t.

| Transformation | Breaks OP | Keeps all content | Extinguishes someone |
|---|---|---|---|
| reorder | 0 | 1.0 | 0 |
| compaction dropping deadline metadata | 0.999 | 1.0 | 0 |
| optimistic model swap | 0 | 1.0 | 0 |
| idle wait one step | 0.465 | 0.637 | 0.363 |
| one EDF token step | 0 | 0.159 | 0 |
| silent forgetting | **0** | 0.001 | **0.999** |
| handback | 0 | 0.001 | 0 |
| merging two OP states (30,625 pairs) | 0.853 | 1.0 | 0 |

Observations:
- **Epistemic equivalence is not temporal authority.** Compaction keeps 100 percent of content and still breaks opportunity preservation in 99.9 percent of states.
- **Opportunity preservation is not a state invariant.** Silently forgetting a being passes the state check in every case while extinguishing someone in 99.9 percent. Any check that reads only the current state approves forgetting. The predicate has to be stated over the state plus a ledger: OP(s) ∧ (extinction ledger unchanged). With the ledger, silent forgetting and idle waiting fail and handback passes.
- **Waiting is not the identity.** With time, doing nothing breaks the invariant in 46.5 percent of states.
- **Composition.** The OP-preserving maps were closed under sequential composition. The predicate was not closed under merging two systems: 85.3 percent of merged pairs failed. This is the known non-compositionality of schedulability ([Shin and Lee 2003](https://doi.org/10.1109/real.2003.1253249) (not read in full)).

This agrees with the earlier anchored-criterion result: an authority-preserving property is verifiable only against a record of history.

### P6. Minimum cost of preserving participation (E5; 300 instances per cell)

**Formal.** Every being's opportunity can be preserved if and only if Σ_{T_i ≤ t} q_i ≤ B·t for all t. This is the processor-demand criterion ([Baruah, Mok and Rosier 1990](https://doi.org/10.1109/real.1990.128746) (not read in full)) with q in place of c. It is classical. Any loss beyond what scarcity of q forces is manufactured.

**The substantive part is what q costs.** q_i is at least the cost of noticing that i is about to expire, plus one routed action. I modelled q_i = 0.05 + 0.25·c_i^β:

- β = 0 (noticing expiry is independent of difficulty): no disparity at any budget. The gap was −0.016, −0.001 and 0.000 at B = 0.25, 0.5 and 1.0.
- β = 1 (noticing requires understanding): the gap was 0.740, 0.645 and 0.067.

So a cheap, fair preservation floor exists only if expiry is legible independently of understanding. Otherwise the disparity reappears at the level of tokens. Design implication: beings should declare their own deadlines (a self-reported time-to-live), so that q no longer depends on c.

## What is already known (not discoveries)

- Final-state blindness. It follows from the definitions. Sen's process freedom and historical-entitlement views are the philosophical versions.
- Optimality results:
  - EDF is optimal only for feasible loads, and collapses under overload ([Liu and Layland 1973](https://doi.org/10.1145/321738.321743); [Koren and Shasha 1995](https://doi.org/10.1137/S0097539792236882); [Buttazzo, Spuri and Sensini 1995](https://doi.org/10.1109/real.1995.495199)).
  - Moore-Hodgson maximizes the number of on-time jobs ([Moore 1968](https://doi.org/10.1287/mnsc.15.1.102)).
  - A weighted DP exists for the weighted case ([Lawler and Moore 1969](https://doi.org/10.1287/mnsc.16.1.77)).
- The price of fairness ([Bertsimas et al. 2011](https://doi.org/10.1287/opre.1100.0865)) and proportional fairness ([Kelly et al. 1998](https://doi.org/10.1057/palgrave.jors.2600523)).
- The value of waiting under irreversibility: quasi-option value ([Arrow and Fisher 1974](https://doi.org/10.2307/1883074); Henry 1974, DOI not found). Doing things now versus later: [O'Donoghue and Rabin 1999](https://doi.org/10.1257/aer.89.1.103).
- Disparity loops:
  - feedback loops that amplify disparity ([Hashimoto et al. 2018](https://arxiv.org/abs/1806.08010); [Ensign et al. 2018](https://arxiv.org/abs/1706.09847));
  - delayed impact ([Liu et al.](https://doi.org/10.24963/ijcai.2019/862));
  - dynamics of fairness ([D'Amour et al. 2020](https://doi.org/10.1145/3351095.3372878));
  - fairness in bandits ([Joseph et al. 2016](https://arxiv.org/abs/1605.07139));
  - the Matthew effect ([Merton 1968](https://doi.org/10.1126/science.159.3810.56)).
- Attention to aging items: restless bandits ([Whittle 1988](https://doi.org/10.2307/3214163)), Gittins indices ([Gittins 1979](https://doi.org/10.1111/j.2517-6161.1979.tb01068.x)) and age of information ([Kaul et al. 2012](https://doi.org/10.1109/INFCOM.2012.6195689)).
- Hermeneutical injustice: the cost of being understood falling on those the shared resources fit least ([Fricker 2007](https://doi.org/10.1093/acprof:oso/9780198237907.001.0001)).
- The non-compositionality of schedulability (Shin and Lee 2003).

## Candidates that may be new (absence from the literature not verified)

1. **A four-part decomposition of an intelligence's attention losses:** scarcity, manufactured by ordering, manufactured by the objective, and manufactured by history. The last is the representational cost the intelligence raised for a group through its own past neglect. Each part is computable, and only the first is unavoidable.
2. **Opportunity preservation is a ledger invariant, not a state invariant.** Silent forgetting passes every state-based check. The underlying idea is close to provenance and event sourcing. The specific statement may still be useful.
3. **The expiry-legibility condition.** A cheap preservation floor that does not discriminate exists if and only if the cost of noticing expiry is decoupled from the cost of understanding. I know no paper that states this. It is the most promising candidate.
4. **Learning rate amplifies, transfer dampens.** In cost-of-understanding terms, faster type-specific learning amplifies representational disparity and cross-type transfer dampens it. This is likely close to the multi-group representation-learning literature and needs a careful search before any claim.

The deferral-duration result (m* is set by the distance to saturation) is very likely known from growth and turnpike theory. Treat it as rediscovery.

## Open questions researchers do not appear to have answered

1. Do deployed AI systems have learning curves that are specific to each group and transfer little, in what it costs them to understand people? Nobody seems to have measured this.
2. Is expiry legible independently of understanding in real settings such as support queues, legal intake and clinical triage? This decides whether P6's cheap floor exists.
3. Does a handback actually preserve agency? The value τ of a token is an empirical and ethical question that I assumed, not measured.

## Limitations

- Toy single-machine models with synthetic data and two types. No real system was tested.
- The rate-parity heuristic did not reach parity: its gap was 0.18 to 0.19, not 0.
- The unbounded-growth case is argued, not simulated.
- No figures were made.
- Every cited paper was cited from knowledge and not read in full in this session. All DOIs above were checked with Crossref (14 verified, none retracted, three more by lookup). The arXiv links were not checked. Henry 1974 has no DOI found.

## The foundational question

Can an intelligence preserve its capacity to become more intelligent by consuming another being's capacity to become something different? Formally, yes, and without violating accuracy, efficiency or aggregate optimality (P4, P1). What the evidence adds is that this is mostly a choice, not a necessity:

- In every setting tested, a token that costs 2 to 8 percent of aggregate output prevented all extinctions.
- A learner that transfers across types limits the representational drift.

Two things are not optional, and they are where the question has its real content:

- The only way to check is a ledger of history (P5).
- The cheap remedy exists only when a being can make its own expiry known without first being understood (P6).
