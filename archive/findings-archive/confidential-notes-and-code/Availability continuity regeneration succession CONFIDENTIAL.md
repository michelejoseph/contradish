# Availability, continuity, regeneration and succession

**CONFIDENTIAL. Local only, pending counsel. Nothing here is implemented, published or pushed.** 22 December 2026.
The fourth note in the series, after the distinction governance principle, verification and reconstruction, and
composition and constitution.

Each claim is labelled:
- **[measured]**: run here, offline;
- **[modelled]**: computed from stated assumptions;
- **[known]**: in the literature cited;
- **[proposed]**: our argument;
- **[open]**.

No novelty is assumed.

## What this finds

1. **Four separate requirements.** Availability, continuity, regenerability and legitimate succession are each
   necessary and independent. Demonstration A exhibits each without at least one of the others.
2. **Immediate intervention and replaceability are complementary, as you said.** Availability covers the recovery
   window; regenerability and succession cover change across generations. Neither substitutes for the other.
3. **Functional dependence is compatible with legitimate governance; constitutional dependence is not.** The test is a
   drill: remove the intelligence. If exercising your authority becomes slower, the dependence was functional. If it
   becomes impossible, or your acts stop counting, it was constitutional.
4. **I was wrong that standing cannot be regenerated.** It cannot be manufactured by inference. It can be re-established
   by succession rules adopted in advance, or by independent constitutive acts of a body entitled to confer it. Seven
   conditions must survive for that to remain possible (section 3). There is one absolute limit: if every party with
   standing and every body able to confer it is gone, only a new founding act remains, and its legitimacy is political,
   not technical.
5. **Cost, time, dependency, standing and harm can't be optimized separately, because their optima diverge.** In the
   modelled recovery window, the legitimate recovery was also the least harmful in all seven Demonstration A fault
   scenarios. That holds only while the cost of halting, multiplied by the recovery time, stays below the harm of
   operating wrongly until someone notices.

   Two pressures push toward that threshold: dependence on the system raises the cost of halting, and loss of
   expertise slows recovery. So legitimacy has to be a constraint, not a weight, and the design lever is keeping
   legitimate recovery fast.
6. **Governance elasticity can be negative**, meaning advancing intelligence lowers the burden of governing it. That
   happens only when the intelligence's added work reaches those with standing as artifacts that can be checked
   independently, at a cost that doesn't grow with its volume or depend on its cooperation.

   Measured: after a stolen-key episode, raw review grows with the number of acts (5, then 50), while the changed
   values that an independent recomputation of the in-force state presents stayed at 2.

   Also measured, and positive (bad): contradish's recording cost per act grew from 0.027 to 0.789 seconds over 150
   acts.

## Four requirements

### Definitions [proposed]

| Requirement | Holds when | Demonstration A case without it |
|---|---|---|
| **Availability** | an intervention can be exercised within the time its holders need | S5: state intact and continuous, but nothing could be certified, so 9 decisions halted |
| **Continuity** | state, obligations and standing pass through a change without loss, substitution or forgery | rebuild: available at once, but the departed controller's dispute was lost |
| **Regenerability** | if a mechanism is lost, independent parties can rebuild a working one within acceptable cost and time, without the governed system's cooperation | S9: the owner held the signed act, but only the operator who withheld it could record it |
| **Legitimate succession** | standing to govern passes to successors under rules or constitutive acts of those entitled | the departed controller: the mechanism was regenerable (any copy worked), but no one could succeed to the controller's standing |

Each column fails while another holds, so none reduces to the others. This matches the dependability literature,
which separates availability, reliability, integrity and maintainability
([Avizienis 2004](https://doi.org/10.1109/tdsc.2004.2) (not read in full)). Legitimate succession is the one
requirement that literature does not address, because it concerns standing rather than service.

### Complementarity [proposed]

- **Immediate intervention** is availability of a working mechanism now.
- **Replaceability** is regenerability plus legitimate succession of the standing to direct it.

The first bounds harm inside the window. The second keeps any one mechanism from becoming indispensable across
generations. Losing the first turns every incident into a long window; losing the second makes the current mechanism,
and whoever controls it, a permanent dependency.

## Functional and constitutional dependence

### The distinction [proposed]

- **Functional dependence** is relying on an intelligence to do work whose result those with standing could check or
  redo without it, at some cost. Drafting, computing, summarizing and monitoring are functional.
- **Constitutional dependence** is relying on it to establish or exercise one's own authority. Its say-so constitutes
  the act, or it alone controls the channel through which one's acts count, or one can no longer tell whether an act
  was one's own.

Beneficial reliance is the first kind. The danger is a gradual slide into the second, through convenience rather than
any grant.

### The drill test [proposed]

Exclude the intelligence and its outputs, except artifacts that can be independently verified, and ask those with
standing to exercise a protected capability:
- slower or costlier but possible: functional;
- impossible, or the result no longer counts: constitutional.

**In Demonstration A [measured].** The scripted model was never on the constitutive path: acts count only by owners'
signatures, and three verifiers share no code with it. The operator, however, was on the recording path (S9). That is
a constitutional dependence on a single recorder, and it remains a defect. A second recorder is counsel-gated.

## Regenerating standing

### Correction [proposed]

My earlier statement that standing "can't be regenerated by anyone else" was too strong. Standing can't be produced by
inference, prediction, possession of a key, or the declaration of the intelligence itself. It can be re-established
in two ways:
- **Succession rules.** Adopted in advance by those with standing, they name who succeeds, when and how. Examples: a
  line of succession, a delegation that names its successor, a threshold of k of n trustees.
- **Independent constitutive acts.** A body entitled to confer the standing does so: shareholders elect a board, a
  court appoints a receiver, a regulator designates an operator.

Both are constitution exercised over standing itself.

### Conditions that must survive [proposed]

1. **The rule of succession**, or the standing of a body able to confer it, adopted before the loss.
2. **The rule's text and the evidence of its trigger** (departure, death, compromise), held outside the governed
   intelligence and outside any single would-be successor.
3. **Enough independent parties to invoke it**: a quorum or threshold, so no single loss or capture blocks or forges
   succession. Threshold sharing is the cryptographic form of this ([Shamir 1979](https://doi.org/10.1145/359168.359176)
   (not read in full)). The institutional form is who the shareholders are.
4. **A recorder or ratifier the outgoing party does not control.** S9 shows why.
5. **A way to resolve competing claims.**
6. **Time**: succession completing inside the harm budget of the window.
7. **Continuity of the record**, so the successor inherits obligations and disputes, not only powers.

**The absolute limit.** If every party with standing and every body entitled to confer it is gone, nothing inside the
system can regenerate standing. A new founding act can, but whether it is legitimate is a political question, not a
technical one.

**Known cases.**
- The Continuity of Government Commission described how catastrophic loss of everyone in a line of succession could
  produce competing claimants and a cloud of illegitimacy, with no court left to settle it.
- The 2018 rollover of the DNS root key was a planned succession of a root of trust. It was postponed by about a year,
  because some validators would have failed to follow it; the automated update mechanism had never been exercised in
  production.

## The recovery window

### Model [modelled; times and harm rates are assumptions]

Each recovery option for each Demonstration A fault was given:
- a cost and elapsed time: 2 hours per retrieval, 4 per signature, 15 minutes per act reviewed, 6 per submission, and
  48 hours for an auditor to accept a new head;
- dependencies;
- whether it is legitimate;
- whether it is durable;
- the harm accumulated while it runs (halted decisions per hour).

Fast illegitimate options were added (operate on the unverified, truncated or substitute copy). Those were charged with
harm from wrong decisions until noticed, after 30 days, at 10 per hour.

### Results

| Fault | Best legitimate option | Hours | Depends on |
|---|---|---:|---|
| S1 tampered entry | intact copy, checked against the held head | 2.0 | an independent holder |
| S3 truncated | intact copy | 2.0 | an independent holder |
| S5 no outside evidence | evidence retrieved again | 4.0 | the auditor |
| S6 edited policy | restore from versioned source | 0.0 | none |
| S7 substituted register | the institution's own register | 2.0 | an independent holder |
| S8 stolen key | owner reviews and counteracts | 7.35 | the owner; **not durable** |
| S9 withheld act | resubmit the signed act | 2.1 | the owner **and the operator who withheld it** |

At halt costs of 1, 100 and 1,000 per hour, minimizing total harm picked the legitimate option in every scenario.

**The crossover.** The shortcut wins on harm alone once the halt cost per hour, times the recovery hours, exceeds the
harm of operating wrongly until someone notices. For S1 under these assumptions that is a halt cost of 3,600 per hour.

Three things push toward the crossover:
- the cost of halting rises as more decisions flow through the system;
- recovery slows as expertise decays;
- the undetected window shrinks when monitoring improves, which lowers the shortcut's harm. That last effect is
  counterintuitive.

**Implication.** Legitimacy must enter as a constraint on the choice, not as one more cost. Investment should go to
shortening legitimate recovery, through retained copies, held heads, drills and second recorders, so that the
pressure to bypass it never builds.

## Governance elasticity

**Definition [proposed].** Elasticity E is how much the burden B rises with capability C: the percentage change in B
per percentage change in C. B is the burden on those with standing of exercising a protected capability (review,
verify, recover, replace) without the governed system's cooperation. C is a measure of capability or throughput.
Advancement improves the conditions of governance when E is below 0.

**What the measurements show:**

| Measure | 5 acts | 50 acts | 150 acts | Elasticity |
|---|---:|---:|---:|---|
| Owner review, raw acts under a stolen key | 5 | 50 | | 1 |
| Owner review, changed values in force (independent recomputation) | 2 | 2 | | about 0 |
| Recording time per act, seconds (first to last) | 0.027 to 0.042 | 0.026 to 0.304 | 0.043 to 0.789 | above 0: each append rechecks the whole register |

Notes on the measurements:
- The stolen-key acts were signed with the demo CFO key; most restated values, a few changed and restored them.
- A rerun that dated the thief's acts before the last legitimate act changed nothing in force: a later legitimate act
  prevails. That says nothing about consistent backdating, which remains a known limit (strict expected failure in the
  test suite).
- The recording-cost growth is an ordinary implementation defect, recorded and not fixed.

**When elasticity is negative [proposed].** All three must hold:
1. The intelligence's additional work reaches those with standing as artifacts whose checking cost is independent of
   how they were produced and of their volume: diffs of in-force state, receipts with independent checkers, proofs.
   Verifying delegated computation can be far cheaper than doing it
   ([Goldwasser 2008](https://doi.org/10.1145/1374376.1374396) (not read in full)).
2. Checking needs no cooperation from the system being checked.
3. The humans' remaining tasks are exercised often enough that skill does not decay (below).

**What pushes elasticity up** [known, from human-factors research]:
- volume grows with capability;
- automation leaves people out of the loop and less able to take over
  ([Bainbridge 1983](https://doi.org/10.1016/0005-1098(83)90046-8) (not read in full);
  [Endsley 1995](https://doi.org/10.1518/001872095779064555) (not read in full));
- misuse and disuse of automation follow from miscalibrated trust
  ([Parasuraman 1997](https://doi.org/10.1518/001872097778543886) (not read in full);
  [Wiener 1980](https://doi.org/10.1080/00140138008924809) (not read in full)).

Scalable-oversight research asks the same question for AI: can people supervise systems that outperform them, with the
systems' help ([Bowman 2022](https://doi.org/10.48550/arxiv.2211.03540) (not read in full);
[Irving 2018](https://doi.org/10.48550/arxiv.1805.00899) (not read in full)). The constitutional caveat here is that
help counts toward negative elasticity only when it yields something independently checkable. Otherwise the oversight
itself becomes constitutionally dependent on the overseen.

## Strategies compared

| Strategy | Correlated failure | Untested recovery | Loss of expertise | Institutional succession | Legitimate extinction | Capture by the governed system |
|---|---|---|---|---|---|---|
| **Direct preservation** (keep the mechanism) | single point | n/a until it fails, then total | hides decay | none | easy to honour | fails |
| **Redundancy** (more copies) | floor at the shared-shock rate: 1% shock gives 1.0% loss with 5 copies [modelled] | copies untested are assumptions | unaffected | none | conflicts: restores resurrect erased data unless erasures are re-applied | survives if copies are independent of the system |
| **Regeneration** (rebuild by independent parties) | avoids shared shocks if the rebuilders are truly independent | must be drilled | decays: without drills, 0.24 success at 24 months on a 12-month half-life; 0.95 with 6-monthly drills [modelled] | rebuilds the mechanism, not the standing | can honour erasures if the rebuild re-applies them | the strongest guarantee, if exclusion of the system is real |
| **Legitimate succession** (standing passes on) | fails if all eligible successors share the shock (the Continuity of Government case) | the rule must be exercised | needs successors who can act | the only strategy that addresses it | the successor can complete or refuse extinctions with standing | survives if the recorder and trigger evidence are outside the system |

**Known evidence.**
- Independently developed software versions failed together far more often than independence would predict
  ([Knight 1986](https://doi.org/10.1109/tse.1986.6312924) (not read in full)). Redundancy assumes an independence that
  must be tested, not assumed.
- Correlated failures dominate unavailability in large storage systems (Ford et al., OSDI 2010; not read in full).
- Data-protection guidance accepts putting backup data "beyond use" when it cannot be deleted at once. Common practice
  is to keep a record of erasures outside the backups and re-apply it on every restore.

**No strategy dominates.** A sound design is a portfolio:
- direct preservation for the window;
- independent redundancy with tested independence;
- drilled regeneration;
- succession rules whose triggers and recorders sit outside the governed system;
- an erasure record re-applied after every restore, so that recovery does not undo legitimate extinction.

## Replacement drills across generations

### Design [proposed; not run]

**Purpose.** Measure, at each generation g of the governed intelligence, whether independent parties can restore each
intervention mechanism without its cooperation, within limits set in advance by those with standing.

**Mechanisms drilled, one per drill or in correlated pairs:**
- the recorder;
- the head holder;
- each verifier;
- an owner's key;
- the policy source;
- the decision interpreter;
- the model itself.

**Rules:**
- The governed intelligence is excluded: no queries, and no use of its outputs except artifacts checked by
  independent code.
- The team is the parties with standing plus an independent auditor.
- One variant per year uses a cold team that has never run that drill.
- Acceptance limits for time and resources are set by owners before the drill, as recovery-time objectives are.

**Measured per drill:**
1. time to restore;
2. human hours;
3. outside dependencies used;
4. whose standing was exercised, and whether it was the right party;
5. decisions halted or wrongly made during the window;
6. correctness after restore, on the hand-written ground truth;
7. whether any legitimately extinguished distinction came back after restore;
8. whether any step needed the governed system;
9. the cold team's success, as the expertise measure.

**Schedule:**
- at least one drill per generation transition;
- each drill exercises one recovery assumption not yet tested;
- a correlated drill (two mechanisms sharing a vendor, model family or host);
- a succession drill (an owner departs and the rule is invoked);
- an extinction drill (erase, then restore from backup).

**Preregistered hypotheses:**
- H1: the burden of restoring each mechanism does not rise across generations (elasticity at or below 0).
- H2: no drill needs the governed system.
- H3: every restore completes within its limits.
- H4: no extinguished distinction is resurrected.

**Kill criterion:** any H2 failure means constitutional dependence, and stops deployment of that generation until it
is fixed.

**Pilot already available.** Demonstration A's recovery runs are drill zero (scripted model, one generation). The
11-generation cost model is a dry run of the schedule. Running drills with real model generations needs paid calls
and is not proposed here.

## Integration

| Layer | Addition |
|---|---|
| **The principle note** | Seven powers over distinctions, plus four requirements over the mechanisms that exercise them. Succession is constitution applied to standing itself. |
| **Verification and reconstruction** | Regeneration from backups conflicts with extinction unless erasures are re-applied, the same tension as verification against forgetting. |
| **Composition and constitution** | Correlated failure is composition of failures; redundancy guarantees do not compose when shocks are shared. |
| **CAI (theory)** | A successor model is a regeneration of capability. Whether it is a legitimate succession depends on who authorizes it and what record of obligations and disputes it inherits, not on benchmark parity. |
| **Constraint persistence (measure)** | Add drill measures across the six-stage pipeline: can an independent team restore and re-check each constraint at each stage without the model? |
| **Contradish (system)** | Has: owners' acts outside the model, independent verifiers, retained signed acts, recomputed in-force state (the negative-elasticity artifact). Lacks: a second recorder, succession rules, key retirement (all counsel-gated), an erasure record for restores, incremental recording. |
| **Alignment application** | The objective you named becomes measurable: an advancing intelligence improves the practical conditions of its legitimate governance if each generation passes the drills with elasticity at or below zero. |

## Prior art by area

**Cyber resilience.** NIST's cyber-resiliency guidance frames the goals as anticipating, withstanding, recovering
from and adapting to compromise ([NIST SP 800-160v2r1](https://doi.org/10.6028/nist.sp.800-160v2r1) (not read in
full)); see also [Linkov 2018](https://doi.org/10.1007/978-3-319-77492-3_1) (not read in full). Resilience
engineering treats recovery as a property to be designed and exercised (Hollnagel, Woods and Leveson 2006; not read
in full).

**Disaster recovery.** Recovery-time and recovery-point objectives are standard practice. Chaos engineering injects
failures in production to test recovery assumptions continuously
([Basiri 2016](https://doi.org/10.1109/ms.2016.60) (not read in full)). Erasure guidance for backups is noted above.

**Constitutional and institutional succession.** Lines of succession, acting appointments and continuity of
government are the institutional prior art; the Continuity of Government Commission's reports analyze their failure
under catastrophic loss. The DNS root key rollover is the technical analogue. Threshold schemes are the cryptographic
mechanism.

**Fault tolerance.** Byzantine agreement bounds how many faulty parties a system can tolerate
([Lamport 1982](https://doi.org/10.1145/357172.357176) (not read in full)); replicated state machines
([Schneider 1990](https://doi.org/10.1145/98163.98167) (not read in full)) and practical Byzantine fault tolerance
(Castro and Liskov, OSDI 1999; not read in full) are the classic designs. The independence assumption in N-version
programming fails empirically (Knight and Leveson).

**Organizational dependence.** Automation ironies and out-of-the-loop effects (Bainbridge; Endsley and Kiris; Wiener
and Curry; Parasuraman and Riley). The truck factor measures how few departures would stall a project
([Avelino 2016](https://doi.org/10.1109/icpc.2016.7503718) (not read in full)). Resource-dependence theory treats
organizational dependence on outside parties (Pfeffer and Salancik 1978; book; not read in full).

**Strategic verification.** Inspection games model verification against a party that may cheat strategically
([Avenhaus 2002](https://doi.org/10.1016/s1574-0005(02)03014-x) (not read in full)). Delegated computation shows
verification can be cheap when generation is not. Scalable oversight and debate apply this to AI.

## Where existing approaches already solve it

| Problem | Existing solution | Left open |
|---|---|---|
| Recovering service after failure | disaster recovery, replication, chaos engineering | recovery of standing, not service |
| Tolerating faulty or malicious parties | Byzantine fault tolerance, threshold schemes | who chooses the parties, and succession among them |
| Root-of-trust succession | key ceremonies and rollovers (the DNS root case) | applying them to decision authority, without the governed system |
| Skill decay | drills, simulators, recurrent training in aviation and operations | measuring it for AI governance tasks |
| Overseeing more capable systems | scalable oversight, debate, verifiable computation | ensuring the help is independently checkable, so dependence stays functional |
| Erasure under backup and restore | "beyond use" and a record of erasures re-applied on restore | doing the same for signed, chained records (companion note) |

## Negative results, kept

1. Contradish's recording cost per act grows with register length (0.027 to 0.789 seconds over 150 acts) [measured].
2. Raw owner review grows one-for-one with act volume [measured]. Only the recomputed in-force view keeps it flat, and
   no owner-facing command presents that view as a compromise review today.
3. S9 remains a constitutional dependence on a single recorder.
4. With a shared shock, more copies buy almost nothing beyond the shock rate [modelled].
5. Undrilled regeneration decays quickly under any plausible skill half-life [modelled; the half-life is assumed].
6. The recovery-window result depends on assumed rates; it shows where the crossover lies, not that real deployments
   sit below it.
7. Standing can't be regenerated once every entitled party and conferring body is gone.

## Open questions

1. What are realistic halt costs and undetected windows in procurement, and how close are they to the crossover?
2. Can a succession rule be expressed in the existing register format, or does it need the counsel-gated
   predecessor-naming mechanism?
3. What is the right capability measure C for elasticity across real model generations?
4. Can the drill protocol run with design partners using their own owners and auditors?
5. Is there a general condition, beyond independent checkability, under which more capable intelligence provably
   lowers the burden of governing it?

## For counsel

Prior art covers most mechanisms: redundancy, threshold succession, drills, inspection games, verifiable computation.
What may remain:
- the four requirements as conditions on standing rather than service;
- the drill protocol excluding the governed system, with elasticity as the pass criterion;
- applying succession rules to model succession.

Nothing has been built or disclosed.

Sources (not web results):
- Measured: Claude Science runs, `elasticity.json`, `recovery_window_models.json`; the first elasticity run (5 and 50
  acts) as printed in the chat.
- Code: `contradish/act_register.py`.
- Data: `demo/inheritance-demo/results/recovery.json`.
- Companion notes: Distinction governance principle, Verification and reconstruction, Composition and constitution.

Coverage:
- Cited papers are marked "not read in full", so field results rest on their established statements.
- The Continuity of Government, DNS root rollover and erasure-guidance points come from web sources, cited in the chat
  reply and not here.
- DOIs were checked against Crossref with no retraction marks, except the two arXiv records, whose retraction status
  was not checked.
