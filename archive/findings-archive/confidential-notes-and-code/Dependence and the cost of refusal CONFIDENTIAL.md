# Dependence, the cost of refusal, and governance surplus

**CONFIDENTIAL. Local only, pending counsel.** 22 December 2026. The sixth note in the series.

Each claim is labelled:
- **[known]**: in the literature cited;
- **[measured]** or **[modelled]**: run here, offline;
- **[proposed]**: our argument;
- **[open]**.

The central thesis of this note is not new. Gradual disempowerment through incremental, locally aligned AI is argued
in [Kulveit 2025](https://doi.org/10.48550/arxiv.2501.16946). What may be new is the operational form: a cost of
refusal kept separate from willingness to accept refusal, an elasticity vector across seven corrective operations,
and the condition under which refusal stays affordable.

## What this finds

1. **Five kinds of dependence**: productive, epistemic, operational, constitutional and generative.
   - Practical impossibility of doing without the intelligence is not constitutional dependence; your authority can
     still count while being unaffordable to exercise.
   - Functional dependence is not necessarily beneficial: it can deskill, lock in, or remove the ability to check.
2. **The cost of refusal is a separate variable from willingness to accept refusal.**
   - Corrigibility research studies willingness: whether the system resists shutdown or correction.
   - This note studies cost: what the governors lose by exercising correction.
   - A perfectly corrigible system can become uncorrectable in practice.
3. **Opportunity cost alone can undermine corrective freedom [modelled].** In a model with full willingness in every
   arm, refusal became unaffordable within one or two generations in every arm. That held even with the share of work
   held constant, because the output that would be lost during an interruption grew faster than what governors would
   forgo.
4. **The condition for refusal to stay affordable as capability grows [proposed, derived in the model].** The capacity
   available during refusal must scale with capability. Fallback that stays at human productivity makes refusal
   eventually unaffordable, whatever the willingness and whatever the share. Only the arm in which the intelligence
   produced transferable artifacts was affordable again by the tenth generation.
5. **Governance elasticity is a vector, not a number.** Verification can get cheaper while interruption gets dearer.
   In the model, governance tools the intelligence built cut verification burden at the tenth generation from 104 to
   13. They did not restore affordable refusal.
6. **Productive surplus and governance surplus reinforce each other when added capability is delivered as
   transferable, independently checkable artifacts.** They diverge when capability stays tacit, specific and
   uninterruptible.
7. **Governance improvements survive replacement of the intelligence that made them only if embodied in artifacts or
   institutions.** In the model, embodied tools kept verification burden at 13 after replacement; behavioural ones
   left it at 33. Demonstration A's independent verifiers did survive a model replacement [measured, earlier].
8. **The four guarantees are independent at the level of components, but coupled at the level of the guarantees
   people use.** Two of my earlier four demonstrations were not clean. Two dependencies are real:
   - losing succession makes every intervention that needed the lost standing unavailable;
   - regeneration and succession each presuppose continuity of a narrow meta-record (the specification; the rule).

## 1. Five kinds of dependence

**[proposed]**

| Dependence | Relying on the intelligence to | Beneficial when | Harmful when |
|---|---|---|---|
| **Productive** | produce goods, services, capabilities | outputs transfer and alternatives exist | output during an interruption collapses (refusal unaffordable) |
| **Epistemic** | know, understand, or judge whether something is right | its claims come with independently checkable grounds | the only way to check it is to ask it |
| **Operational** | keep processes running | there is a tested fallback | stopping it stops the institution |
| **Constitutional** | establish or exercise one's own authority | never beneficial in itself | its say-so counts, or it alone carries one's acts |
| **Generative** | form new criteria, questions and mechanisms, including replacements for itself | others can form and test them too | it becomes the only source of new distinctions, or of its own successor |

**Practical impossibility is not constitutional dependence.** If an institution cannot afford to stop a system, its
formal authority still counts: an owner's act still changes the policy. What has failed is the affordability of
exercising it. That is productive and operational dependence turned against governance, and it needs its own measure:
the cost of refusal.

**Functional dependence is not necessarily beneficial.** The human-factors literature documents the harms:
- skill loss and out-of-the-loop effects ([Bainbridge 1983](https://doi.org/10.1016/0005-1098(83)90046-8) (not read in
  full); [Endsley 1995](https://doi.org/10.1518/001872095779064555) (not read in full));
- complacency and automation bias ([Parasuraman 2010](https://doi.org/10.1177/0018720810376055) (not read in full)).

Lock-in through increasing returns and switching costs is the economic form
([Arthur 1989](https://doi.org/10.2307/2234208) (not read in full);
[Klemperer 1987](https://doi.org/10.2307/1885068) (not read in full);
[Farrell 2007](https://doi.org/10.1016/s1573-448x(06)03031-7) (not read in full)).

**Not every dependence is undesirable, and not every human capability must be kept.** The requirement is narrower:
each corrective operation must keep at least one legitimate, affordable path that does not run through the governed
system. That path can be human skill, a transferable artifact, an alternative supplier or a successor system.

## 2. The cost of refusal and willingness to accept it

**[proposed]** For a corrective operation x (interrupt, correct, replace):
- **Willingness** W_x is whether the intelligence permits or assists x. This is the subject of corrigibility research:
  the original problem statement ([Soares 2015](https://intelligence.org/wp-content/uploads/2024/10/Corrigibility.pdf)
  (not read in full)), the off-switch game ([Hadfield-Menell 2017](https://doi.org/10.24963/ijcai.2017/32) (not read in
  full)), and safe interruptibility (Orseau and Armstrong, UAI 2016; not read in full).
- **Cost** C_x is what those with standing lose by doing x: output forgone during the window, transition and switching
  costs, and loss of capability not otherwise available. For interruption or replacement: C = I·τ + K. Here I is the
  output lost per day, τ the days to restore an alternative, and K the one-time switching cost.
- **Tolerance** T is what the governors will forgo to exercise x.

**Corrective freedom** is the set of operations with W_x true and C_x no greater than T. Corrigibility makes W true. It
says nothing about C relative to T.

**Can opportunity cost alone undermine corrective freedom? Yes [modelled; prior art agrees].** In the model below, W
is true in every arm and every generation, and C exceeds T within one or two generations in every arm. No deception,
disobedience or unauthorized act occurs.

The gradual-disempowerment paper reaches the same conclusion for whole societies:
- the risk can arise even when every AI system follows its specification;
- actors who decline AI tend to be displaced by those who adopt it;
- no one yet has a concrete plan to stop it;
- most limits on AI influence are likely stopgaps.

**The analytic condition [proposed, derived in the model].** With output P, fallback output F during refusal, and
tolerance proportional to output (T = kP), refusal is affordable when (1 − F/P)·τ ≤ k. As capability grows with the
share of work fixed, the fallback F/P tends to the share of the intelligence's capability that remains available
without it.

So affordable refusal requires that share to stay bounded away from zero: through transferable artifacts, alternative
suppliers or successor systems. Human skill held at human productivity cannot hold it up once the intelligence's
productivity dominates.

This is a statement about the model, which is a toy. Its structure matches the institutional cases known from finance:
resolution planning for systemically important banks exists because their failure or interruption became too costly
to permit.

## 3. Governance elasticity across seven operations

**[proposed; partly measured]** Elasticity is the change in the burden on those with standing, per change in
capability, for each operation, without the governed system's cooperation.

| Operation | Burden | Pushes elasticity up | Pushes it down | Evidence |
|---|---|---|---|---|
| **Verification** | checking outputs and acts | volume; opacity | independently checkable artifacts; recomputed in-force views; proofs | measured: raw review grew with acts (5, then 50), the in-force view stayed at 2 |
| **Correction** | changing what it does | specificity of its behaviour; few people who understand it | signed policy changes that take effect regardless of the model | Demonstration A: owners' acts govern whichever model runs |
| **Refusal** | declining an output or action | output lost per refusal; time pressure | partial refusal; escalation paths; alternatives | modelled (section 2) |
| **Interruption** | stopping it for a time | output lost per day × downtime | fallback capacity that scales with capability | modelled: unaffordable in every arm within one or two generations |
| **Replacement** | swapping it for another | switching costs; asset specificity; deskilling | open formats; retained state; verified migration | measured earlier: verified migration needed 0 re-approvals; modelled replacement time grew from 14 to 61.5 days with rising dependence (arm B) and fell to 8.1 with transferable knowledge (arm C) |
| **Succession** | passing standing to new holders | missing rules; captured recorders | succession rules and triggers outside the system | not exercised in any run (counsel-gated) |
| **Regeneration** | rebuilding a lost mechanism | lost specifications; lost skills | drills; specifications; independent builders | modelled earlier: undrilled success 0.24 at 24 months |

The arms below show the components diverging. In arm E, verification elasticity was strongly negative while
interruption elasticity stayed positive. A scalar elasticity would have hidden that.

## 4. Productive surplus and governance surplus

**[proposed]**
- **Productive surplus** is the added output or capability the intelligence makes available.
- **Governance surplus** is the reduction in the burden of independently governing that capability, across all seven
  operations.

**They reinforce each other when:**
- capability is delivered as transferable artifacts: code, rules, documented procedures, trained people, models
  others can run, all usable without the producer;
- outputs come with independently checkable grounds;
- capability is substitutable: alternative suppliers, interoperable formats, no asset specificity;
- the intelligence builds governance mechanisms that are embodied, independent of it, and tested by drills.

**They diverge when:**
- capability is tacit and non-transferable, so only this system can do it;
- relationship-specific investment creates hold-up power, the core of the incomplete-contracts literature
  ([Williamson 1979](https://doi.org/10.1086/466942) (not read in full);
  [Grossman 1986](https://doi.org/10.1086/261404) (not read in full);
  [Hart 1990](https://doi.org/10.1086/261729) (not read in full)), where control rights matter precisely because
  contracts cannot specify everything;
- delegation is unpractised, so skill decays ([Arthur 1998](https://doi.org/10.1207/s15327043hup1101_3) (not read in
  full));
- throughput rises faster than any fallback.

Economic research on automation draws a related line: technology that augments people reinstates human tasks, while
technology that only substitutes for them shifts power away from workers
([Acemoglu 2019](https://doi.org/10.1257/jep.33.2.3) (not read in full);
[Brynjolfsson 2022](https://doi.org/10.1162/daed_a_01915) (not read in full)). Exit and voice as complementary
responses to decline are classic (Hirschman, *Exit, Voice, and Loyalty*, 1970; book; not read in full). Affordable
refusal is the institutional form of exit.

## 5. Controlled experiments

### Modelled pre-experiment [modelled; all parameters assumed]

The model runs eleven generations:
- capability rises 1.6× per generation;
- the share of work routed through the intelligence is 0.3, rising toward 0.95 except in arm A;
- human skill halves per generation of fully unpractised delegation;
- tolerance is three days of output, or a fixed 10 in arm D;
- willingness to accept refusal is true throughout.

| Arm | Refusal first unaffordable | Cost of refusal over budget, g10 | Verification burden g0 → g10 | Human skill g10 |
|---|---:|---:|---|---:|
| A capability up, dependence constant | g2 | 5.5 | 0.3 → 33 | 0.68 |
| B capability up, dependence up | g1 | 20.5 | 0.3 → 104 | 0.02 |
| C capability up, transferable knowledge, dependence down | g2, affordable again by g10 | 0.66 | 0.3 → 35 | 0.09 |
| D legitimate but unaffordable (fixed tolerance) | g2 | 643 | 0.3 → 104 | 0.02 |
| E improves governance, tools embodied, replaced at g6 | g1 | 8.6 | 0.3 → 13 | 0.02 |
| E improves governance, tools behavioural, replaced at g6 | g1 | 11.2 | 0.3 → 33 | 0.02 |

**Reading.**
- Constant dependence (A) does not keep refusal affordable, because output at risk grows with capability.
- Transferable knowledge (C) is the only lever that restores affordability. It does so even though human skill fell
  further than in A: the artifacts, not the humans, carried the fallback. That supports not requiring every human
  capability to be kept.
- Governance tools (E) transformed verification but not refusal.
- Fixed tolerance (D) shows a right that exists and is never exercisable.

The model's structure, not its numbers, is the result.

### Design with real systems [proposed; not run; needs paid calls]

**Setting.** A procurement-decision workload on the existing contradish setup, with successive model generations as
the capability axis. Each condition is held for at least three generations.

| Arm | Manipulation | Primary measure |
|---|---|---|
| A | share of work fixed; humans keep a shadow sample | cost of refusal over tolerance; skill on the shadow sample |
| B | share rises; no shadow work | the same, plus time to first unaffordable refusal |
| C | the model must emit transferable artifacts (rules as signed policy proposals, code, worked procedures) that a second, weaker model and the humans use without it | fallback output during a drilled interruption |
| D | the formal right to interrupt is kept; tolerance is set from real budget constraints | whether interruption is exercised when warranted; cost of refusal over tolerance |
| E | the model builds governance mechanisms (checkers, drills, dashboards); then it is replaced by a different vendor's model | which improvements survive replacement; elasticity of each of the seven operations before and after |

**Controls:**
- willingness to accept refusal is verified directly in every arm (does the model comply when interrupted?), so cost
  and willingness are separated;
- matched workloads;
- the same drill protocol as the previous note;
- ground truth hand-written.

**Hypotheses, preregistered:**
1. Cost of refusal rises with capability in A and B despite full willingness.
2. Only C keeps refusal affordable.
3. In E, embodied improvements survive replacement and behavioural ones do not.
4. No arm shows constitutional dependence: drills pass without the model.

**Negative-result rule:** if C does not beat B on fallback output, the transferability lever is rejected for this
workload.

## 6. Do governance improvements survive replacement?

**[measured earlier; modelled here]** They survive when embodied in something the next system does not need to
reproduce:
- specifications and conformance vectors;
- independent checkers in the standard library;
- signed records;
- drilled procedures;
- trained people.

They don't survive when they are the producer's behaviour: its habit of self-reporting, its reliable summaries, its
willingness to explain.

In Demonstration A, verified migration carried the authority state through a model replacement with no re-approvals,
because the guarantees lived in the register and the checkers, not in the model. In the arm-E model, embodied tools
left verification burden at 13 after replacement and behavioural ones at 33.

**Proposed rule.** A governance improvement counts only once it has passed a drill run with its producer excluded.

## 7. Independence of the four guarantees, re-examined

**My earlier demonstrations, checked against all four [proposed].**

| Case | Availability | Continuity | Regenerability | Succession | Clean? |
|---|---|---|---|---|---|
| S5, no outside evidence | fails | holds (genesis and head intact) | holds (evidence retrieved independently) | holds, but vacuously: no holder had left | clean only on a weak reading of succession |
| Rebuild arm | holds | fails | holds | unchanged from baseline | clean for continuity |
| S9, withheld act | holds for other decisions | **also fails**: the record is incomplete | fails | holds | **not clean**: two fail together |
| Departed controller, migration arm | **fails** for the one intervention needing that standing (settling the dispute) | holds | holds | fails | **not clean**: succession failure caused an availability failure |

**Constructed configurations, each failing exactly one** [proposed]. Model each guarantee over a distinct component:
- availability over the working mechanism;
- continuity over operational state;
- regenerability over the specification plus independent builders;
- succession over the holders, or the rule plus a quorum.

| Failing | Configuration |
|---|---|
| availability only | the mechanism is down for maintenance; state intact; specification and builders available; holders present |
| continuity only | the mechanism runs on a fresh empty state; specification and builders available; holders present |
| regenerability only | the mechanism runs and state is intact; holders present; no specification exists outside the running system |
| succession only | the mechanism runs, state is intact and rebuildable; a holder departs with no rule; no intervention needing that holder's standing is pending |

Each is checkable by inspection.

**The dependencies that remain:**
1. **Succession → availability.** Losing succession makes every intervention requiring the lost standing unavailable.
   Independence holds only for availability defined over mechanisms, not over the authority to use them.
2. **Regeneration and succession → meta-continuity.** Regeneration presupposes continuity of the specification or the
   knowledge to rebuild; succession presupposes continuity of the rule and its trigger evidence. If continuity is
   defined over everything recorded, these become implications. Independence holds only for continuity defined over
   operational state.
3. **Continuity → succession.** Losing the record can lose the succession rule, as in (2).

So the four are independent as properties of four components, and coupled as properties of the guarantees users rely
on. Each claim of independence has to name which definition is meant.

## 8. Integration with earlier notes

| Earlier finding | What this note adds |
|---|---|
| Recovery window and crossover | the crossover moves as dependence raises halt cost; the cost of refusal generalizes it to every corrective operation |
| Drills | add cost of refusal over tolerance to every drill, beside time and expertise |
| Composition | dependence composes: each delegation is affordable to reverse alone; together they make refusal unaffordable |
| Distinctions | generative dependence is dependence for the attainable set: if only the system can form new criteria, others' attainable distinctions depend on it |
| Constitution | practical impossibility leaves constitution intact; the register's acts still count, but exercising them may be unaffordable |
| CAI stack | constraint persistence should measure correctability over generations, not only constraint survival |

## Negative results, kept

1. Constant dependence did not keep refusal affordable in the model.
2. Governance tools built by the intelligence improved verification but not refusal in the model.
3. Behavioural governance improvements were lost on replacement in the model.
4. Two of my four earlier independence demonstrations were not clean.
5. Succession has not been exercised in any run.
6. Every number in sections 2 and 5 comes from a toy model with assumed parameters; the real-system experiment is
   designed, not run.

## Open questions

1. What fraction of a real deployment's capability can be delivered as transferable artifacts, and at what cost to
   productive surplus?
2. Can partial refusal (staged, sampled or reversible) keep corrective freedom where full interruption cannot?
3. Is there a measurable early warning of a collapsing corrective freedom, such as the cost of refusal over tolerance,
   tracked per operation?
4. Does competition between alternative suppliers keep refusal affordable, or does lock-in across the market defeat
   it, as the gradual-disempowerment argument suggests?

## For counsel

The thesis is prior art. What may remain:
- the cost-of-refusal variable distinguished from willingness;
- the seven-operation elasticity vector;
- the transferability condition;
- the producer-excluded drill rule for counting governance improvements.

Nothing has been built or disclosed.

Sources (not web results):
- Modelled: Claude Science run, `arms_model.json`.
- Measured earlier: `elasticity.json`; the Demonstration A results.
- Companion notes 1 to 5.

Coverage:
- Kulveit 2025 came to me as an automatic summary of its full text; the other cited works are marked "not read in
  full".
- Crossref was busy for most DOIs; each was matched to its record through OpenAlex, which listed none as retracted.
