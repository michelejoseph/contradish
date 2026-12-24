# Propagating intelligence without propagating dependence

CONFIDENTIAL. Local only. No paid calls; tier 1 untouched. Code: `confidential/regen/assist.py` (learning model, runs `main`, `sens`, `extra`), `confidential/regen/closure_audit.py`. Outputs: `assist.json`, `assist_sensitivity.json`, `assist_extra.json`.

Status labels used throughout:
**[Formal]** proved or exhaustively checked inside a stated model.
**[Synthetic]** observed in a simulation whose mechanisms I chose; it shows that a regime is possible, not that it is real.
**[Empirical]** reported by a published study I read in full (or marked otherwise).
**[Hypothesis]** not established.

## 1. Short answer

Yes, an intelligence can raise what others can do on their own without raising their dependence on it, but only under conditions that are easy to state and easy to lose. In the model below, three things decide the outcome, and the assistant's own capability is not one of them:

1. **Who performs the generative step.** Assistance that supplies the product (automation, answers) substitutes; assistance that leaves the generation to the recipient and adds feedback, examples or the missing piece can transfer. This is the old distinction between the effects of working *with* a technology and the effects *of* it on what remains afterwards (Salomon, Perkins and Globerson 1991, not read in full), and between process copying and product copying in cumulative culture (Tennie, Call and Tomasello 2009). It is not new, and I make no novelty claim for it.
2. **How the recipient chooses.** A recipient who picks whatever performs best right now chooses substitution as soon as the assistant beats a novice, and then never becomes anything but a novice. That threshold, not how far the assistant exceeds it, is what triggers dependence under myopic choice.
3. **Whether the ground stays independently held.** Recovery after the assistant is withdrawn happened in every run, because the base skills and the discovery process stayed with the population. Where that ground is lost, recovery is not guaranteed (Henrich 2004, not read in full, is the classic case).

The deeper question, whether intelligence can propagate itself without propagating dependence on itself, therefore has a regeneration-theoretic answer: what propagates without dependence is the *generator*, not the *output*. A recipient is independent of the assistant for a capability exactly when the recipient's own floor (in the sense of the floor lattice) contains a regeneration path for it that does not pass through the assistant. Assistance that leaves that path in place, and keeps it exercised, propagates capability; assistance that replaces any step on it propagates dependence, however much it improves output.

## 2. Distinctions

* **Assisted performance**: output while assistance is available.
* **Independent capability**: what the recipient can do with assistance removed, measured immediately.
* **Retained generative capability**: whether the recipient can still *acquire or regenerate* the capability unaided (a lower bar than holding it, a higher bar than having once had it).
* **Dependence gap**: assisted performance minus independent capability. Positive gap is not harm by itself; the harm is a gap that cannot be closed without the assistant.
* **Transfer vs substitution**: transfer raises independent capability per unit of assistance; substitution raises assisted performance while leaving independent capability where it was or lowering it through atrophy.

## 3. The endogenous model [Synthetic]

24 skills in four layers; each skill above the base needs two prerequisites at level ≥ 0.5 before it can be discovered. The assistant represents about 70% of skills plus the base layer (set A); the rest it cannot represent, perform or teach. 8 learners, 1,200 periods, 3 generations (each new generation starts at 0.7 of the old one's levels), 12 seeds.

Each period a learner works on one known skill in one mode:

| Mode | Output | Learning on that skill |
|---|---|---|
| alone | own level s | η(0.25+0.75s)(1−s): problem solving helps experts more |
| automated | assistant's level c | none; frees 45% of the period for exploration |
| example | max(s, c) | η(1−0.8s)(1−s): worked examples help novices more (expertise reversal) |
| scaffold | s + 0.8(c−s) | mix of the two, weighted by how much was supplied |
| review | s plus part of the gap | as alone, times (1+FEEDBACK) |

Unpractised known skills decay by 0.5% a period. Every learner spends a base 15% of time exploring; automation adds to that. A share β of exploration is steered toward skills in A (influence on what to investigate).

Conditions: no assistant (practice); automation; myopic free choice (best immediate output minus effort); far-sighted free choice (adds 5× the expected learning gain); teaching (examples until s ≥ 0.5, then alone); fading scaffold; review of the learner's own work; automation plus 30% drills; withdrawal at mid-run; assistant capability 0.3, 0.9 and growing; β from 0 to 1; a Henrich-style loss rule (a skill nobody holds above 0.05 is forgotten unless the assistant still performs it); assisted discovery (automated prerequisites count as held when exploring).

### What the model builds in (read these before the results)

* **Generation counts as practice by definition.** Any mode in which the learner produces counts as practice; automation never does. So "ordinary productive work maintains independence" is partly an assumption. Whether a given real workflow counts as the learner's own generation is the empirical question.
* **Review's advantage over practice is entirely the assumed FEEDBACK multiplier.** With FEEDBACK = 0, review's independent capability equals practice's exactly (0.409 vs 0.409). Review then still raises output (0.476 vs 0.401): a genuine no-effect regime for independence.
* **Worked-example learning does not depend on the assistant's capability.** Teaching with c = 0.3 gives the same independent capability as with c = 0.9 (0.41). A real weak tutor would likely teach less.
* **The base layer is never lost and discovery is always possible from it.** This is why every withdrawal recovered. The model cannot represent irrecoverable loss except through the loss rule, which rarely binds.
* **A is finite.** So steering exploration into A only delays discoveries outside it; once A's reachable skills are found, exploration moves outside. With an unbounded A, β = 1 would prevent outside discovery by construction. That is not a finding.
* **Independent capability is averaged over known skills**, so conditions that discover more skills are diluted. I report the total over all 24 skills as well.

### Results (12 seeds, 1,200 periods)

| Condition | Assisted output | Independent (known skills) | Independent (all 24) | Skills known | Discovered outside A |
|---|---|---|---|---|---|
| No assistant (practice) | 0.401 | 0.409 | 0.323 | 19.0 | 4.08 |
| Automation | 0.900 | 0.000 | 0.000 | 6.0 | 0 |
| Myopic free choice | 0.900 | 0.000 | 0.000 | 6.0 | 0 |
| Far-sighted free choice | 0.784 | 0.416 | n/r | 21.4 | 5.00 |
| Teaching (fading examples) | 0.703 | 0.410 | 0.376 | 22.1 | 5.08 |
| Fading scaffold | 0.709 | 0.413 | n/r | 20.4 | 4.83 |
| Review, FEEDBACK 0.5 | 0.524 | 0.474 | 0.422 | 21.4 | 5.17 |
| Review, FEEDBACK 0 | 0.476 | 0.409 | n/r | 19.0 | 4.33 |
| Automation + 30% drills | 0.896 | 0.359 | n/r | 6.9 | 0.33 |
| Automation, time freed 90% | 0.900 | 0.000 | n/r | 6.0 | 0 |

n/r: not recorded in that run.

**Strengthens independence:** teaching (more skills held, total 0.376 vs 0.323) and review with feedback (0.422). **No effect:** review without the feedback bonus; teaching with a weak assistant relative to teaching with a strong one. **Weakens:** automation and myopic choice (to zero, the base layer included in decay), whatever the time automation frees (45% or 90%) and whatever β is.

## 4. The seven questions

**1. Transfer vs substitution.** [Synthetic] Assistance transferred capability whenever the learner performed the generative step and the assistance was matched to the learner's level (examples early, solo work or critique later). It substituted whenever it performed the step. The scaffold and teaching conditions show that transfer is compatible with large output gains (0.70 vs 0.40). [Empirical] Bastani et al. 2025 is the closest field evidence: in a randomised trial with about 1,000 Turkish high-school students, an unrestricted GPT-4 interface raised assisted practice scores by 0.137 but lowered the later unaided exam by 0.054 (about 17%); a version prompted by teachers to give hints, with teacher-written solutions and common mistakes, raised practice by 0.361 and left the exam unchanged (−0.004, not significant). Students in the unrestricted arm mostly asked for and copied answers, and did not think they had learned less. The guardrailed arm is evidence for the **no-effect** regime, not the strengthening one.

**2. More capable assistance, less capable recipients.** [Synthetic] Under myopic choice, assistant capability above the novice threshold made no further difference: c = 0.3, 0.9 and a rising c all gave independent capability 0. The harm is triggered by beating a novice, not by being superhuman. Under far-sighted choice the answer reverses into the one you asked about: the stronger assistant (c = 0.9) left learners less independent (0.416) than the weaker one (c = 0.3, 0.467), because a high-performing example is chosen even when, at the learner's level, it teaches less than working alone (expertise reversal; Kalyuga et al. 2003, not read in full). So in this model, yes: more capable assistance can produce more capable-with-assistance but less independently capable recipients, even for recipients who value learning, and this happens through choice, not through any mechanism of harm in the assistance itself. [Empirical] Budzyń et al. 2025 (not read in full; abstract) report that adenoma detection in colonoscopies done without AI fell from 28.4% to 22.4% after AI was introduced at four Polish centres; it is an observational before-and-after study and should be read as a warning, not a measurement of the mechanism. Casner et al. 2014 (not read in full) report a similar split in pilots between retained hands-on skills and degraded cognitive ones under automation.

**3. Making itself progressively less necessary.** [Synthetic] On a fixed set of skills, teaching makes the assistant less necessary; on a growing frontier it did not. The dependence gap under teaching fell only from 0.361 to 0.308 over 1,200 periods, and under review stayed near 0.07; it reaches zero only on withdrawal. Reason: each new discovery restarts the novice phase, and unpractised skills decay. [Hypothesis] An assistant can make itself unnecessary on a frontier only if recipients discover and consolidate new skills faster than the assistant's support is needed per skill; the model gives no case where that happened.

**4. Accumulation across generations without the creator.** [Synthetic] After withdrawal at mid-run, myopic-choice learners went from 0.013 in the first generation to 0.401 and 0.403 in the next two, the practice level. Teaching then withdrawal ended at 0.393 (practice 0.409): teaching left no lasting per-skill advantage, only the extra skills it had helped discover. Under assisted discovery (automated prerequisites), the population discovered the most skills (22.6) but held almost none independently (0.084); on withdrawal with the loss rule, it forgot 9.75 of them and ended knowing 16.6. **Discoveries made on automated ground are not inherited.** Recovery in every case relied on the retained base layer and independent rediscovery (see built-ins). [Empirical, not read in full] Tennie et al. 2009 locate the ratchet in faithful process transmission plus teaching, conformity and sanctions; they do not claim accumulation needs the original innovator, and people build on earlier inventors' products through artefacts and practices.

**5. Independence through ordinary work rather than drills.** [Synthetic] Review of the learner's own productive work kept independence at or above the no-assistant level (0.409 without the feedback bonus, 0.474 with it) while raising output. Automation with 30% drills held only 0.359 and nearly stopped discovery (0.33 outside A). So drills are a costly repair for having automated the ordinary work; if the ordinary work stays the learner's own, they are unnecessary. The caveat is the first built-in above: this is close to true by construction, and the empirical content is whether real assisted work keeps the generative step with the person.

**6. Influence on preferences, vocabulary and what to investigate.** [Synthetic] Raising β from 0 to 1 delayed the first discovery outside the assistant's space (median period 64 to 91) and barely changed the total (4.92 to 4.83), because A was finite. That is the only thing the model can say, and it is weak. [Hypothesis] Influence over what to investigate is the channel most likely to create dependence that no performance test will show, because the recipient stays independently capable *inside* a space the assistant chose. The model does not represent conceptual vocabulary at all; testing this needs a model where the representation itself is learned (link to the representation-revision notes).

**7. Recipients collectively exceeding the assistant.** [Synthetic] In every condition except automation, the population discovered skills the assistant could not represent (about 4 to 5 of the roughly 7 reachable). Assisted discovery reached the first of them fastest (median period 3) while recipients held almost nothing independently. So exceeding the assistant and being independent of it are separate properties: dependent recipients can discover beyond the assistant by standing on automated ground, but cannot keep what they find when the ground is withdrawn.

## 5. Audit of the recursive closure result (Theorem 2)

**The five conditions as stated are not sufficient.** [Formal] `closure_audit.py` constructs a counterexample: an essential condition c is unheld and regenerable only through a rule from g; g cannot be re-founded and can lapse on its own, and g is not in the fragile set U. Every check passes (admitted state regenerable: True), and after g lapses with no gated transition, c is unrecoverable (after lapse: False).

**Repaired statement.** Sufficient, under Theorem A's cost assumptions: (i) every loss not caused by a gated transition is in U, and the gate checks regenerability from S∖U; (ii) the gate's criterion is reified and observed; (iii) no transition is ungated, which means failing closed whenever any protective component is degraded. Exhaustive check: 7,775 reachable states over 321 instances, 0 unsafe. It follows by induction from Theorem A (each admitted state is regenerable from S∖U, and uncontrolled losses stay inside U), so it is a theorem within the model, not just a simulation result. "External ground" is then a consequence of the criterion, not a separate condition.

**Necessary?** No, not in the absolute sense. The conditions are non-redundant relative to each other (dropping any one admits a counterexample within the family tested), but safety can also be had by other means: a universal veto (nothing is ever removed) or entrenchment (the essential conditions cannot be touched). Those are safe and useless, which is the next point.

**Safety vs ability to act.** [Formal, exhaustive within the family] Admitted removals out of 10 fall as the share of lapsable conditions rises: 7.88 at 0, 7.82 at 0.2, 6.92 at 0.4, 4.10 at 0.6, 1.53 at 0.8. The repaired criterion stays safe by refusing more. A gate that is always safe can be one that never lets the system act; the price of the repair is paid in admitted actions, and it is steep once most conditions can lapse.

## 6. Prior art read, and what it means for novelty

Read in full (via a fetch tool's account of the full text): Bastani et al. 2025, PNAS, randomised trial (above); the later notice for it changes only an affiliation. Tennie, Call and Tomasello 2009, most of the text (the last 6% unread).

Identified and DOI-checked but not read in full: Salomon, Perkins and Globerson 1991; Risko and Gilbert 2016 (abstract only); Budzyń et al. 2025; Wood, Bruner and Ross 1976; Kalyuga et al. 2003; Henrich 2004; Clark and Chalmers 1998; Barnett and Ceci 2002; Casner et al. 2014; Lee et al. 2025; Hutchins 1995; Bainbridge 1983. Several publisher sites refused the fetch. These are the papers the claims in sections 1 and 4 lean on most where marked; I would want Salomon et al., Henrich and Kalyuga et al. read before any external use.

Novelty, honestly stated:

* The distinction between assisted performance and retained capability is Salomon et al.'s "effects with" vs "effects of", and is old. The distinction between transferring a process and supplying a product is in the cumulative-culture literature. Scaffolding with fading is Wood, Bruner and Ross. Automation-induced deskilling is Bainbridge. None of this is ours.
* What may be ours, pending the unread papers: (a) stating independence as the existence of a regeneration path in the recipient's own floor, which ties these literatures to the regeneration theorems and gives a checkable criterion; (b) the myopic-threshold result, that under immediate-performance choice dependence is triggered by beating a novice and is insensitive to how far the assistant exceeds that; (c) the finding that discoveries made on automated ground are not inherited, which separates exceeding an assistant from being independent of it. (b) and (c) are synthetic and could be artefacts of the model.

## 7. Falsifiable predictions

1. In a randomised study, the unaided-exam effect of an assistant should depend on which party performed the generative step, measured from logs, more than on the assistant's accuracy. (Bastani's arms are consistent; a direct test would vary accuracy while holding the interaction style fixed.)
2. Under free choice, the share of work handed to an assistant should jump once the assistant beats novice performance and change little as it improves further.
3. Work produced on automated prerequisites should be lost disproportionately when the assistant is withdrawn, compared with work produced on prerequisites the person practised.
4. Hint-only guardrails should produce no-effect results (as Bastani found) unless they also keep the person practising at the frontier of their own level; adding critique of the person's own work should be needed for a gain.

## 8. What this does not settle

The model is mine, small, and its favourable regimes depend on assumptions listed in section 3. It has no learned representations, so it cannot address conceptual vocabulary. It treats the assistant as fixed apart from capability; an assistant that adapts to keep the recipient practising was not modelled. No result here should be cited as evidence about real people beyond the two empirical studies named, and only one of those was read in full.
