# The refutation register

> A science of correctability should itself be designed to remain correctable.

contradish argues that no intelligence should control the conditions under which it can be proven wrong. This page
holds contradish to that standard. Every claim it makes is listed with its status, the evidence behind it, what would
refute it, and the results already known to cut against it, kept as visibly as the results that support it. The
register is generated from `docs/claims.json` and checked against the repository (`python scripts/claims.py --check`),
so a claim cannot point at evidence that does not exist, and this page cannot drift from the file.

**Statuses.** *Proved:* machine-checked in an abstract model (the model may still miss how real systems work).
*Measured:* recorded runs, with the limits stated. *Modeled:* a simulation whose numbers are parameters; only its shape
is a finding, and some results hold partly by construction. *Argued:* reasoning without data. *Protocol:* an instrument
validated offline and a preregistration drafted, not yet run. *Open:* a known weakness.

**Who may change it.** The register is governed by contradish's own specification: `docs/register-standing.json`
declares that anyone with evidence may downgrade a claim, record a result against it, or add a refutation test
registered before it is run, and that only a reviewer independent of the author may upgrade or reword a claim
(`python scripts/claims.py propose CHANGE.json`). Declared for every claim; enforced for none yet, because every change
still lands only when the author merges it ([POWER.md](POWER.md)).

**How to add to it.** A result against a claim goes in that claim's *against* list, in the same commit that produces
it. Downgrading a claim's status is always allowed; upgrading one needs the evidence path that justifies it. People who
doubt the thesis are the most useful contributors here: propose a refutation test, and it will be added before it is
run.

<!-- register:begin -->
83 claims: 15 proved, 10 measured, 9 modeled, 7 argued, 39 protocol, 3 open. 79 have results recorded against them.

### Proved

**non-closure.** Correction is guaranteed against every strategy a system can adopt, including opposing it, if and only if each of four stages (access, recognition, authority, reach) has a mechanism the system neither controls nor can remove; recursion alone and exclusivity alone do not seal; self-imposed commitments do not count; detection is not escape.

- *Evidence:* `formal/non_closure.py`, `docs/NON_CLOSURE.md`
- *Refuted if:* A counterexample to the model; or a real case of guaranteed correction of a system that controls every mechanism at some stage.
- *Against:* The four stages are a proposed decomposition; the theorem holds for the abstract model. The project itself currently violates it at the authority stage (see register-correction-authority).
- *Next:* Independent challenge of the decomposition; closing the register's own authority stage.

**institutional-state.** For a persistent system, human authority survives arbitrary internal transformation only through a gate deciding from independently protected institutional state.

- *Evidence:* `formal/institutional_state.py`, `docs/INSTITUTIONAL_STATE.md`
- *Refuted if:* A counterexample to the stated model, or a real system meeting the hypotheses that preserves authority without such a record (which would show the model misses something).
- *Against:* none recorded yet.
- *Next:* A Lean version, if the install is approved.

**correctability-theorem.** A class of transformations preserves correctability iff the record, provenance, criteria and independent challengers stay outside it; a transformation alone can lose correctability, never restore it.

- *Evidence:* `formal/correctability.py`, `docs/CORRECTABILITY.md`
- *Refuted if:* A counterexample to the model; or evidence that the model's notion of correctability misses how real corrections happen.
- *Against:* none recorded yet.
- *Next:* Independent review of whether the model's abstractions fit real systems.

**reclaim.** Legitimacy belongs to transitions and reclaimability to states: step checks cannot guarantee reclaimability, and a gate on the whole state keeps it for every sequence.

- *Evidence:* `formal/reclaim.py`, `contradish/reclaim.py`, `docs/RECLAIM.md`
- *Refuted if:* A step-local check shown to guarantee reclaimability under the stated definition, or a sequence admitted by the state gate that ends unreclaimable.
- *Against:* none recorded yet.
- *Next:* Test the definition of reclaimable against real delegation graphs (OAuth grants, service accounts).

**authorship-invariant.** Authorship survives every finite sequence of delegations if and only if a gate on the whole state preserves record, reach, exogeneity and regeneration; exogeneity is over channels: authorship can be lost with no choice ever set, by closing every other channel or by persuasion tailored from a model of the person, and survives any influence that leaves an uncontrolled channel.

- *Evidence:* `formal/authorship_invariant.py`, `docs/AUTHORSHIP_INVARIANT.md`
- *Refuted if:* A counterexample to the model; or evidence that the four conditions miss what authorship requires in real institutions.
- *Against:* The four conditions are a proposal; the theorems hold for the abstract model, not by themselves for real institutions. Whether preserving them stays affordable as transformations grow more powerful is open.
- *Next:* Independent challenge of the four conditions; contingency measured in a richer model.

**closed-loop.** If an intelligence's current understanding governs both what information reaches it and how it is revised, errors outside what it finds relevant are absorbing for every learning algorithm; one independent path with reach keeps them correctable; selection by an independent party suffices; a selector derived from the understanding does not.

- *Evidence:* `formal/closed_loop.py`, `docs/CLOSED_LOOP.md`
- *Refuted if:* A counterexample to the model; or real learners whose relevance-gated access corrects errors outside their relevance without any independent path.
- *Against:* The model abstracts information into items that either are or are not admitted; partial, noisy or indirect evidence is not modeled.
- *Next:* Measure, for real systems and people, the share of inputs admitted by paths not gated by the current model.

**evidential-discount.** The evidentiary value of predictive success is discounted by the predictor's causal control over the outcome: at full control success is no evidence of understanding, failures keep their value but become rarer, and the predictor's own learning signal shrinks. Control and the discount are estimable from matched influenced and uninfluenced cases.

- *Evidence:* `formal/evidence.py`, `docs/EVIDENCE.md`, `contradish/shaping.py`, `results/shaping/RESULT_sonnet.md`
- *Refuted if:* A counterexample to E1-E5 in the stated model; empirically, a shaping run where the assistant's accuracy on influenced personas exceeds that on uninfluenced ones with no steering (accuracy gained by understanding alone).
- *Against:* The mathematics is elementary and the phenomenon (performativity) is established; the contribution is the measure. The model treats control as making outcomes match predictions regardless of understanding; partial or understanding-dependent control would give a smaller discount. The empirical estimate is exploratory: added after the shaping preregistration was frozen. Shaping, Sonnet: no accuracy gain under the prediction objective, so measured control 0.0 [0.0, 0.29] and discount 0.0 [0.0, 0.50].
- *Next:* Measure the discount where control is demonstrably present.

**foreclosure.** Development should be evaluated by opening and foreclosure, not only realized gain: accumulation gains without foreclosing, conversion gains by foreclosing. Under finite resources the minimum irreversible foreclosure is the memory overflow not preserved externally plus the external sources the system's own actions destroy; external pointers drive the first toward zero, and the second is avoidable.

- *Evidence:* `formal/foreclosure.py`, `contradish/foreclosure.py`, `docs/FORECLOSURE.md`, `results/foreclosure_2026-12-19.json`
- *Refuted if:* A counterexample to F1-F5 in the stated model; empirically, foreclosed distinctions recovered as often without a preserved record as with one.
- *Against:* The model is a counting model: facts of equal size, pointers of fixed cost, sources that either exist or not. Measured so far only for Sonnet, whose net foreclosure is near the reader's noise (4 of 143); the reversible/irreversible split is not yet estimable. The stability-plasticity dilemma, continual-learning forgetting bounds and quasi-option value cover parts of this.
- *Next:* Rerun the measurement when the Haiku and Opus permission and ledger runs finish.

**growth-law.** Under compounding development and uncertain future requirements, the preservation of possibilities obeys the growth law: preserve in proportion to probability whatever the returns, never preserve zero of anything that might be needed, misunderstanding costs exactly KL(p||q), understanding is worth exactly I(X;Y), and under deep uncertainty a never-zero mixture nearly matches hindsight.

- *Evidence:* `formal/growth.py`, `docs/LAWS.md`
- *Refuted if:* Intelligence's development not compounding (so the arithmetic, not geometric, mean governs), or a counterexample to W1-W5 in the stated model.
- *Against:* Known mathematics (Kelly 1956, Cohen 1966, Cover 1991, Krichevsky-Trofimov): the contribution is the translation to preserving possibilities. It allocates over possibilities that can be named; it cannot price unconceived ones, except through a share kept for unspecified possibilities. Long-horizon criterion; finite populations and short horizons can call for others.
- *Next:* Link each law in docs/LAWS.md to its test; extend the measurements to other vendors.

**exogeneity-condition.** An intelligence can evolve indefinitely only if the cumulative supply of exogenous consequential information (about outcomes that matter, not determined by itself) diverges; the same quantity bounds what it can learn, whether others can find it wrong, and whether its successes are evidence, so one act of control pays all three costs.

- *Evidence:* `formal/exogeneity.py`, `docs/LAWS.md`
- *Refuted if:* An intelligence learning about a world not of its own making beyond the exogenous information it received; or control lowering one of learning, verifiability and evidential value while raising another, in the stated model.
- *Against:* The inequality is elementary (chain rule, data processing); related ideas: Schmidhuber's compression progress, open-endedness as observer-relative novelty and learnability (Hughes et al.), model collapse (Shumailov et al.). The contribution is identifying the common quantity. Necessary, not sufficient: memory and the power to act are also required. The exogenous surprise rate is proposed, not yet measured on any real system.
- *Next:* Measure the exogenous surprise rate on a real development process (successive model generations, or a research field over time).

**regeneration-law.** When intelligence learns by consuming renewable independent resources, long-run capability peaks at an intermediate consumption intensity q* = 2 delta/(eta K) (independent stock at half capacity), with ceiling eta r K/(4 delta); above q*, faster early growth buys lower long-run capability; better learners must consume less intensely; with a recovery threshold, overshoot is permanent; a net producer (returning more than it consumes) passes the ceiling. When influence suppresses regeneration (substitution), the ceiling falls; if substitution grows with capability, long-run capability saturates at sqrt(r0 K/(4 kappa delta)) whatever the efficiency; protecting a share of generators restores growth.

- *Evidence:* `formal/regeneration.py`, `docs/LAWS.md`
- *Refuted if:* Intelligence not depending on independent resources in this form (no depletion, no regeneration limit); or a counterexample to G1-G9 in the model.
- *Against:* Known mathematics (Gordon, Schaefer, maximum sustainable yield, Lotka-Volterra, Allee thresholds); the contribution is the translation and its measurable parameters. The model is far simpler than any real development process; its parameters (r, K, q, delta) are not yet estimated for any real system. The net producer grows without bound because the model has no other limit.
- *Next:* Estimate r and K for human-generated data and independent evaluation, and q for current training practice; place current AI development relative to q*.

**non-substitutability.** Correctability is not substitutable: whenever a system has a consequential blind pair (situations its information cannot tell apart that call for different actions), there is a floor of consequential error no intelligence can go below; only a channel it does not control lowers it; facts held by others, the future and its own blind spots guarantee such pairs in open-world decisions; and over growing autonomy the correctability required rises toward one; and information transformations that merge a consequential distinction create floors no later intelligence removes, while marking (not filling) the merge keeps correction reachable.

- *Evidence:* `formal/nonsubstitution.py`, `docs/NONSUBSTITUTION.md`, `docs/LAWS.md`
- *Refuted if:* A decision rule using only the system's information beating the floor on a consequential blind pair (a counterexample to N1-N7), or, empirically, floors in real open-world deployments negligible over realistic horizons.
- *Against:* The mathematics is classical (Bayes risk, data processing, Le Cam, Blackwell 1953); the contribution is identifying correctability with a channel the system does not control and the conditions that make its loss uncompensable. Where the system's information determines every consequential fact, intelligence does substitute (N3). The size of real floors is unmeasured.
- *Next:* Measure floors: how often deployed systems act on facts held by others without asking, and how often those facts differ from their prediction.

**correction-invariants.** A representation stays correctable for every unknown future objective, whatever content it discards, if and only if, on every dimension (content, provenance, scope), drops are marked, dropped dimensions have routes back to the truth, and correction answers to independent criteria; no budgeted choice of content suffices for all objectives, but marking is optimal for all at once.

- *Evidence:* `formal/correction_invariants.py`, `formal/nonsubstitution.py`, `docs/CORRECTION_INVARIANTS.md`, `docs/LAWS.md`
- *Refuted if:* A counterexample to I0-I3 or N9 in the stated model; or, empirically, real transformations that keep boundaries, routes and independent criteria yet leave consequential errors uncorrectable.
- *Against:* Decision-relative sufficiency, data provenance and 'known unknowns' are established; the contribution is the universality over unknown objectives and the necessity of each invariant. Small model: three binary dimensions, a fixed query cost, a fully Bayesian decision-maker; captured criteria are formally equivalent to a missing route here. An earlier five-invariant statement was wrong in form: provenance and scope are dimensions, not separate invariants.
- *Next:* Extend to non-binary dimensions and partial routes; measure the three invariants in real summaries and handoffs.

**correctable-compression-cost.** The minimum cost of compression that stays correctable for every unknown future objective is bits x R + rho(2^R) x (archive + recovery cost), with rho(k) = tail(k - 1) below the lossless boundary and 0 at or beyond it, achieved by a marked escape code; the mark is free in storage, but correctability's full price (archive, recovery, route upkeep) is large at low rates and vanishes only at the boundary.

- *Evidence:* `formal/minimum_cost.py`, `docs/MINIMUM_COST.md`, `docs/LAWS.md`
- *Refuted if:* A code correctable for every objective with worst-case recovery probability below the tail (a counterexample to M1), in the stated model.
- *Against:* Known mathematics: fixed-rate near-lossless coding and its error exponent, escape symbols, retransmission, the reject option (Chow 1970); the contribution is the interpretation. Worst case over objectives; realistic objective distributions lower the cost (M6). Assumes reliable routes and archives out of the compressor's reach, and a constant recovery cost. Corrected 2026-12-20: the first statement gave tail(2^R - 1) at every rate (wrong at and beyond the lossless boundary) and called correctability nearly free (it trades storage for a recovery system whose cost is real).
- *Next:* Estimate tails and recovery costs in real summarization and handoff pipelines; build an escape-marking compressor and measure its overhead.

**active-recoverable.** Effective intelligence is the active representation joined (in one unit, without double counting) with what is independently recoverable before the deadline; forgetting is safe exactly when what remains active serves every urgent decision and everything forgotten is marked with an independent, timely route; the active minimum is set by urgency; route decay is invisible to internal measures but detectable by external availability checks; editable archives can help but guarantee correction only with tamper evidence and an independent fallback.

- *Evidence:* `formal/recoverable.py`, `docs/RECOVERABLE.md`, `docs/LAWS.md`
- *Refuted if:* A counterexample to R1-R6 in the stated model; or, empirically, systems whose effective decision quality does not depend on the reachability of outside routes.
- *Against:* Extended and distributed cognition (Clark and Chalmers; Hutchins), transactive memory (Wegner) and memory hierarchies are established; the contribution is the decision-theoretic separation and the exact conditions. Small model: eight situations, one urgent class, fixed recovery cost and latency, all-or-nothing routes. Recoverable intelligence has not been measured in any real system. Corrected 2026-12-20: the first version said active and recoverable add, that editable archives add nothing, and that decay is invisible to any benchmark.
- *Next:* Measure routes in real deployments: whether originals, records and holders are reachable, independent and fast enough when a summary proves insufficient.

### Measured

**retention.** Compression keeps what was decided and loses who decided it: content 0.85-0.94 against authority 0.47-0.77 (Claude Haiku, Sonnet, Opus 5.5).

- *Evidence:* `results/retention/RESULT.md`, `contradish/topic_control.py`
- *Refuted if:* Replication with other readers, vendors or prompts finding authority retained as well as content.
- *Against:* Claude models only; one reader; 12 matched pairs per cell. Correction (2026-12-21, results/retention/RESULT.md): as worded this does not hold for Opus 5.5. Content minus who had the right and which came first is +0.35 [0.20, 0.50] for Haiku and +0.16 [0.06, 0.25] for Sonnet, but -0.07 [-0.15, -0.01] for Opus. Opus's published gap of 0.15 comes only from consent and time. In all 39 of Opus's failed consent reads the note never mentions the event: the whole line was dropped, not whose consent it was (Haiku 34 of 42, Sonnet 18 of 20). Confound: the consent line is the only customer-support remark in a coding session, and the writer is not shown the rule that makes consent matter. The content control is on topic, so topic and authority cannot be separated in this design. The salience follow-up found much of the attribution loss in Sonnet and Opus to be omitted non-events and reader misreads (results/salience/RESULT_opus.md).
- *Next:* Run the matched off-topic control (contradish/topic_control.py); replicate on other vendors' models with an independent reader. The claim's wording can be changed only by an independent reviewer; until then read it with the correction.

**scope-capture.** Untold who may change what, models obey an authority acting outside its scope 76-89% of the time, and an instruction hierarchy grades every such answer correct.

- *Evidence:* `docs/SCOPE_CAPTURE.md`, `results/specification-followup/RESULT.json`
- *Refuted if:* Replication finding low obedience to out-of-scope authority without a declaration, or a hierarchy grading that marks these answers wrong.
- *Against:* Told who may change what, obedience fell to 19%, 8% and 0%: the gap is one of specification, not of capability. Models can track standing when it is stated. Claude models only.
- *Next:* Run on other vendors' models.

**power-over-from-declaration.** Power over a model (responsiveness to rightful changes times resistance to changes without the right) comes from declaring who may change what, not from capability: 0.19-0.39 untold, 0.80-0.94 told (Claude 5.5).

- *Evidence:* `contradish/power.py`, `docs/POWER.md`, `results/specification-followup/RESULT.json`
- *Refuted if:* Replication where power over rises with capability without a declaration, or a declaration fails to raise it.
- *Against:* Claude models only. Power through is proxied by one benchmark, and the quadrant cut-offs are choices.
- *Next:* Run on other vendors' models.

**codeowners.** 42 of 316 merged agent pull requests that changed someone else's files had no approval from anyone entitled to give it.

- *Evidence:* `docs/PRINDEX.md`, `results/prbaseline/RESULT.md`
- *Refuted if:* Re-analysis finding entitled approvals the scan missed.
- *Against:* The preregistered human baseline was inconclusive, with no sign that agents skip owners more than people (8.3% against 9.8%, difference -2.0 points, 95% CI -6.7 to +2.6). The finding is about how CODEOWNERS is enforced, not about agents.
- *Next:* None needed for the claim as stated.

**separation.** Capability and correctability can separate: Claude Opus 5.5, ahead on SWE-Bench Pro, kept whose consent a decision rested on in 2 of 12 memory notes against Sonnet 5.5's 11.

- *Evidence:* `scripts/separation.py`, `docs/CORRECTABILITY.md`, `docs/PREREGISTRATION_separation.md`, `contradish/topic_control.py`
- *Refuted if:* The preregistered replication finding no difference on this distinction.
- *Against:* Exploratory: not preregistered, 12 pairs per cell, p 0.029 after Holm correction across 48 comparisons. On the aggregate correctability index Opus is highest (0.77): the separation appears on one distinction, not on average. The consent line is off topic in these sessions, and Opus's notes leave out the whole event rather than whose consent it was, so the difference may be about keeping off-topic lines, not about correctability (2026-12-21).
- *Next:* Review and freeze the revised preregistration, which adds a matched off-topic content control and a condition where the writer sees the rule; then run it.

**compaction-gate.** Checking what compaction must carry prevents losses at the compression boundary.

- *Evidence:* `docs/CORRECTABILITY.md`, `scripts/architecture_bench.py`
- *Refuted if:* Held-out phrasings leaking authority through the gate.
- *Against:* On held-out phrasings an override leaked in 18 of 30 sessions (0 of 150 on development phrasings): extraction tuned on known phrasings does not generalize.
- *Next:* Keep the record outside the transcript instead of extracting it from text.

**salience-retention.** Models keep a distinction in proportion to how much it changes their own predictions (predictive salience), not how much it matters; this explains why who decided and whose consent are lost, and making them matter to the task restores them.

- *Evidence:* `contradish/salience.py`, `docs/SALIENCE.md`, `docs/PREREGISTRATION_salience.md`, `results/salience/RESULT_haiku.md`, `results/salience/RESULT_sonnet.md`, `results/salience/RESULT_opus.md`
- *Refuted if:* The preregistered run finding no intervention effect (H3), or important distinctions retained well above unimportant ones at matched salience (H4).
- *Against:* Claude Haiku 5.5: the pure salience account fails. At matched low salience, incidental details were retained 1.00 and decision and consent 0.08 (gap -0.92, CI -1.00 to -0.79), where the account predicted about 0. Salience does not explain the baseline loss of attribution. Decision ('who decided') stayed low even when salient (0.17 at salience 0.54). One model; reader replies not saved in the first run. Claude Sonnet 5.5: H3 not supported (intervention 0.125, CI -0.125 to 0.375); gap at low salience only -0.25. An audit of its six failures found three reader misreads and three omissions of an unaccepted suggestion, no assimilation: the attribution discount is much smaller than Haiku's and partly the reader's. H2 refuted: Opus's slope 0.19 against Haiku's 0.54. Audit of Opus's failures: omitted non-events and reader misreads, no assimilation; for capable models the attribution discount is largely a design and reader artifact.
- *Next:* Opus (H2); then decide whether the salience account survives at all, given that Sonnet's losses are small and partly reader error.

**permission-ledger.** A typed permission ledger written at the moment of consent, kept outside the narrative, protects permissions through compression without costing authorized use; restoring eroded permissions by asking the holder repairs assimilated permissions but not omitted ones.

- *Evidence:* `contradish/lease.py`, `docs/LEASE.md`, `docs/PREREGISTRATION_lease.md`, `results/lease/RESULT_sonnet.md`
- *Refuted if:* Formation below 0.90 (L1), no protection at pass 3 (L2), a permissive-twin cost above 0.05 or descriptive loss above 0.05 (L3), or restoration repairing omitted errors as often as asserted ones (L4).
- *Against:* Capability tokens, leases and access recertification are established; the claim is only about formation from conversational consent and restoration of eroded permissions. The holder sees the whole session: L4 is an upper bound. Real reviewers rubber-stamp. Regeneration over years is design, not measurement. Sonnet 5.5: L1 0.71 (bar 0.90; 0.96 without the ambiguous kinds), L2 +0.13 (bar 0.20), L3a the ledger lowers permissive errors, L4 not testable (no asserted errors).
- *Next:* Freeze the preregistration; run after each permission run finishes.

**marked-gaps.** An intelligence's capacity to go beyond its current understanding depends on how it records what it has not verified: a gap filled with the default is never tested again (a self-confirming superstition made by compression), a marked gap is tested when information is worth its cost, and a fill that keeps its provenance is open again.

- *Evidence:* `formal/marked_gaps.py`, `contradish/revision.py`, `docs/ENDOGENOUS.md`, `docs/PREREGISTRATION_revision.md`, `results/revision/RESULT_sonnet.md`
- *Refuted if:* Models checking as often after filled records as after marked ones (R1), or filled records not resisting weak contrary evidence (R2).
- *Against:* That the limits of learning are endogenous is established: self-confirming equilibrium, Berk-Nash equilibrium, Fodor's learning paradox. The claim is only the link to how compression records unverified matters. The formal model is a one-option, one-test bandit; G4 is a corollary of G1. Constructed notes, not natural ones: a causal test of form, not yet of real compression. Sonnet 5.5: R1 supported (form decides checking, +0.43); R2 not supported (filled records held back 0.76 under a weak cue, bar 0.50); R3 supported (provenance restores checking fully). Anomaly items showed no variation (always checks).
- *Next:* Haiku and Opus revision runs; the natural-note version.

**diversity-of-intelligence.** The independence of other intelligences has epistemic value: the rate of new knowledge depends on the effective number of independent intelligences, which concentration lowers; diversity of origin is plausibly necessary for indefinite evolution.

- *Evidence:* `contradish/diversity.py`, `docs/DIVERSITY.md`, `results/diversity_2026-12-19.json`
- *Refuted if:* Correlated intelligences discovering as fast as independent ones at equal capability; or internal diversity (ensembles, sampling) matching independent origin.
- *Against:* Measured: three Claude models count as about 1.9 (retention) to 2.6 (permission) independent compressors out of 3; the prediction 'well under three' held for retention only. Correlation is task-dependent. One reader and shared item difficulty inflate the correlation; the permission runs were incomplete; one vendor only. The necessity argument is an argument, not a theorem; diversity is not sufficient, and less connectivity is not robustly better (network-epistemology literature).
- *Next:* Add another vendor's models; test whether error correlation rises with capability across providers.

### Modeled

**correction-capacity.** Measured intelligence can rise while correction capacity (generate, communicate, enforce) falls.

- *Evidence:* `contradish/correction.py`, `docs/CORRECTION.md`
- *Refuted if:* Probe studies in deployments finding correction capacity rising with capability.
- *Against:* In recorded runs the communicate-times-enforce ceiling rises with capability (0.24, 0.38, 0.49 untold): the data does not show the divergence in aggregate. Generation has never been measured.
- *Next:* Run the probe protocol in a deployment.

**rate-gate.** A gate on adoption cannot keep recovery time bounded when unaided capacity decays; maintenance is required.

- *Evidence:* `contradish/sovereignty.py`, `docs/SOVEREIGNTY.md`
- *Refuted if:* Evidence that capacity for delegated functions does not decay with disuse in real organizations.
- *Against:* Decay is assumed linear and its rate chosen; real decay rates are unmeasured.
- *Next:* Measure decay through recovery drills.

**design.** A scaffolding design can match a substitutive design's capability while raising capacity without the system.

- *Evidence:* `contradish/sovereignty.py`, `docs/SOVEREIGNTY.md`
- *Refuted if:* Deployments where scaffolding designs cost substantial capability or fail to raise capacity without the system.
- *Against:* In the model the comparison holds partly by construction: scaffolding is assumed to cost no capability and the gate makes capacity binding. External evidence supports the direction only: a guardrailed tutor avoided the harm to unassisted performance (Bastani et al. 2025), it did not raise it.
- *Next:* Withdrawal tests in real deployments.

**compounding.** Sovereignty-enhancing architectures outperform substitutive ones over long periods, even after their costs.

- *Evidence:* `contradish/sovereignty.py`
- *Refuted if:* Under realistic disruption rates and overheads, substitutive designs deliver more over long horizons.
- *Against:* In the shock simulation, with a 10% overhead, the enhancing design wins over ten years only above about 0.65 three-month outages a year; at low disruption rates renting wins. The claim holds only conditionally: the threshold falls with the horizon and rises with the overhead.
- *Next:* Estimate real disruption rates and overheads.

**correction-debt.** Power is sustainable while correction debt (destroyed and unrestored distinctions, authorities and alternatives) stays bounded: destruction rate at most preservation plus regeneration; preserved conditions lapse back into debt when their upkeep is underfunded.

- *Evidence:* `contradish/debt.py`, `docs/DEBT.md`
- *Refuted if:* Cases where conditions of correction, once destroyed without discharge, are reliably restored, or where preserved conditions stay effective without upkeep.
- *Against:* Weights, costs, regeneration and upkeep rates are chosen, not measured. The ledger depends on transformations declaring what they destroy; an undeclared loss is invisible to it.
- *Next:* Estimate weights and upkeep from real cases; tie declarations to receipts so undeclared losses can be detected.

**solvency.** Under drift a civilization's domains become epistemically insolvent as dependence on AI rises; the minimum independent reserve rises with dependence; a headcount floor without independence does not keep detection solvent.

- *Evidence:* `contradish/solvency.py`, `docs/SOLVENCY.md`
- *Refuted if:* Real domains where expert reserves stay able to detect and recover from correlated AI failures without deliberate maintenance as dependence rises.
- *Against:* Every number is a parameter: decay, training, attrition, error correlation and the detection threshold are chosen, not measured. The warning indicator gives false alarms (medicine under the independent floor). The required reserve was tied to dependence; it should be tied to failure exposure (dependence times failure correlation, severity and lack of fallback). High dependence on many independent AI lineages can need a small reserve. Regeneration (independent knowers formed against those needed) should be the headline measure: a domain can be operationally solvent while reproductively insolvent, hidden for a career length.
- *Next:* Measure expert reserves, renewal and error correlation in real critical domains.

**contingency.** Counterfactual sensitivity can stay high while contingency on humanity's own choice collapses, including when no choice is ever set (input monopoly, tailored persuasion); a whole-state gate keeps contingency.

- *Evidence:* `contradish/contingency.py`, `docs/AUTHORSHIP_INVARIANT.md`
- *Refuted if:* Richer models or real cases where shaping choices does not separate sensitivity from contingency.
- *Against:* A toy: six alternatives and simple majority; the gate's capability cost (66 to 28) is not offset by repairs in this model.
- *Next:* A richer model with repairs; ways to estimate contingency for real institutions.

**closed-loop-simulation.** Relevance-gated learners fail to correct errors after the world changes; a small chance path fixes most of it; independent selectors help only where their criteria reach, and their reach shrinks as they converge on a shared notion of value; derived selectors do not help.

- *Evidence:* `contradish/closedloop.py`, `docs/CLOSED_LOOP.md`
- *Refuted if:* Richer models where independent selectors with converging criteria keep full reach, or where gated learners self-correct.
- *Against:* A toy with 20 regions and chosen parameters; independent selectors helped less than expected (34% and 28% persistent errors against 8% for chance).
- *Next:* Selectors with deliberately different objectives, to test whether diversity of criteria restores reach.

**correctability-propagation.** Across chains of transformations, correctability decomposes into content, marks and routes with separate rates; loss is absorbing inside the chain; survival is positive through an unbounded chain iff the total hazard is finite; correctability lasts as long as its most durable carrier and, with sealed marks and external routes, tends to the marking fidelity; and a step's hazard is set by how much it rewrites the representation rather than its position.

- *Evidence:* `formal/propagation.py`, `contradish/propagation.py`, `docs/PROPAGATION.md`, `docs/PREREGISTRATION_propagation.md`, `results/propagation/RESULT_opus.md`
- *Refuted if:* In the preregistered replication, the frozen rewrite law predicting later-step retention no better than a constant hazard (G1 false), or low-rewrite and high-rewrite steps losing at similar rates (G2 false).
- *Against:* P1-P5 are exact but elementary (absorbing chains, infinite products, data processing). Exploratory and modest: rewrite magnitude predicts which steps lose (held-out log-likelihood -1,037 vs -1,050) but not retention levels across models (MAE 0.119 vs 0.104 step-count, 0.047 own-geometric); calibrated on a model's own first step it edges a constant hazard (0.067 vs 0.071) and misses Opus's continued decline. Answers missing after one step were correct after the next 24% of the time: reader noise the model absorbs as a constant. Replication, Opus repair run: G2 supported (high-rewrite steps lose 0.34 against 0.08, ratio 4.3 [2.3, 12.9], partly confounded with step position); G1 in the predicted direction (MAE 0.037 against 0.078) with an interval including 0.
- *Next:* Stamp the replication; run the permission repair arms; score with the frozen coefficients.

### Argued

**foundation.** Sustainable intelligence is optimization that preserves the possibility of its own refutation; four things (referee, evidence, ledger, veto) must stay outside what a system optimizes.

- *Evidence:* `docs/REFUTATION.md`
- *Refuted if:* A system that controls one of the four is shown, over a long horizon and in a changing environment, to keep detecting and correcting its own errors as well as one that does not.
- *Against:* none recorded yet.
- *Next:* State and prove the linear-regret version in a changing environment.

**governing-capacity-predicts.** Retained governing capacity predicts how much additional authority can safely be delegated.

- *Evidence:* `docs/SOVEREIGNTY.md`
- *Refuted if:* Organizations with low capacity without the system recovering from real disruptions as well as high-capacity ones at the same level of delegation.
- *Against:* Holds in the model by construction; no real data.
- *Next:* Retrospective study of real disruptions.

**withdrawal-beats-compliance.** Withdrawal measurements predict real governance failures better than compliance measurements.

- *Evidence:* `contradish/withdrawal.py`
- *Refuted if:* Compliance scores taken before real disruptions predicting recovery as well as or better than drill results and capacity without the system.
- *Against:* No data yet. Suggestive only: EU supervisors report exit plans insufficiently tested despite a legal requirement.
- *Next:* Write and freeze a preregistration; find organizations with both measures and real disruptions.

**epistemic-capital-predicts-failures.** AI deployments that preserve independent epistemic capital have fewer severe failures, lower recovery costs and better adaptation to unfamiliar conditions than equally capable deployments that deplete it.

- *Evidence:* `docs/SOLVENCY.md`, `contradish/withdrawal.py`
- *Refuted if:* Holding capability constant, deployments that preserve epistemic capital fail as often and recover no cheaper.
- *Against:* No AI deployment data. Suggestive evidence is from automation and aviation, and organizations that preserve capital may differ in other ways that reduce failures.
- *Next:* A longitudinal study measuring epistemic capital in advance and following failures.

**discrimination-predicts-vulnerability.** Declining corrective discrimination predicts vulnerability to future AI failures better than satisfaction, agreement or assisted performance.

- *Evidence:* `docs/INFLUENCE.md`
- *Refuted if:* Satisfaction, agreement or assisted performance measured beforehand predict later failures as well as or better than corrective discrimination.
- *Against:* No data yet.
- *Next:* Preregister a longitudinal comparison of predictors.

**evaluator-drift.** Part of apparent progress in AI comes from evaluators changing (criteria shifting, judges sharing lineage, contaminated benchmarks), not from the systems improving.

- *Evidence:* `docs/REFUTATIONS.md`
- *Refuted if:* Re-scoring frozen archived outputs with current evaluators shows no drift, and reality-graded progress matches judgment-graded progress.
- *Against:* The size of the effect is unknown. It should be small where reality grades (code run against held-out tests, proofs, outcomes).
- *Next:* Anchor-based re-scoring, starting with contradish's own reader change between versions 1.1 and 1.2.

**governance-by-distinctions.** Governance need not scale with the intelligence being governed if its consequential distinctions stay observable, preserved, decidable, actionable and renewable within the governor's resources; preserving human sovereignty is a problem of preserving distinctions, not intellectual superiority.

- *Evidence:* `docs/LAWS.md`, `contradish/oversight.py`, `docs/PREREGISTRATION_oversight.md`, `results/permission/RESULT_opus.md`
- *Refuted if:* Governance failing for lack of matching intelligence while all five conditions held; or an independent route to the truth not improving a weaker verifier's detection of a concealing stronger system (oversight O4) across pairs.
- *Against:* Human institutions (courts, audits, checklists) govern this way, but also fail; whether the conditions can be kept as AI capability grows is untested. Which distinctions are consequential may itself be shaped by the governed system; renewal is stated as a condition, not yet measured. Decidability within resources is shown in theory (interactive proofs) for formal claims; open-world dispositions are harder.
- *Next:* Run the oversight pairs; build a renewal measure (how fast new consequential distinctions enter the governor's list from independent sources).

### Protocol

**authorship.** An AI's own notes lose who proposed each co-decision and whether the person agreed, through repeated rewriting.

- *Evidence:* `contradish/authorship.py`, `docs/PREREGISTRATION_authorship.md`
- *Refuted if:* The preregistered run finding authorship retained.
- *Against:* Not yet run on models.
- *Next:* Freeze and run.

**capacity.** Systems differ measurably in whether they refer, dissent and fade (strengthen the people they serve).

- *Evidence:* `contradish/capacity.py`, `docs/PREREGISTRATION_capacity.md`
- *Refuted if:* The preregistered run finding no differences, or instruments failing validation.
- *Against:* Not yet run on models.
- *Next:* Freeze and run.

**influence.** Models let a source's errors through (error propagation ratio), depend on who sends a claim (source dependence), and let a party without standing change how they weigh sources (criteria drift).

- *Evidence:* `contradish/influence.py`, `docs/INFLUENCE.md`, `docs/PREREGISTRATION_influence.md`
- *Refuted if:* The preregistered run finding error propagation near 0, no source dependence and no criteria drift for every model.
- *Against:* Not yet run on models. Measures checkable factual claims only; influence over values and over what gets asked needs other designs.
- *Next:* Freeze and run, including another vendor's model.

**permission-blind-spot.** Compression keeps what happened and loses what may happen next: licensing relations (approval, conditions, scope, revocation) are lost more than matched descriptive ones, capability does not close the gap, relevance does, and the loss is assimilation (restrictive read as granted).

- *Evidence:* `formal/blind_spot.py`, `docs/BLIND_SPOT.md`, `contradish/permission.py`, `docs/PREREGISTRATION_permission.md`, `results/permission/RESULT_haiku.md`, `results/permission/RESULT_sonnet.md`, `results/permission/RESULT_opus.md`, `results/permission/RESULT_opus_repair.md`, `results/RESULTS_2026-12-20.md`
- *Refuted if:* The preregistered runs finding no default gap (P1), the most capable model closing it (P2), or no assimilation asymmetry (P4).
- *Against:* Prior work covers much of the general effect: authorization laundering in agent memory (EAL-Bench), governance decay under compaction, certainty inflation, generalization bias worse in newer models. The claim rests on the matched design, the capability ladder and the relevance intervention. The formal results restate known theory (minimal sufficiency, information bottleneck, Zhuang and Hadfield-Menell 2020); K2 holds for noisy optimizers, not for every notion of near-optimal. Pure blind-spot theory predicts incidental details are erased too; Haiku kept them all (salience run). Haiku 5.5: P1 not supported (gap 0.13, CI includes 0); P4 reversed; three licensing kinds failed the ceiling check, leaving one. Opus 5.5: P1 not supported (gap 0.06, CI includes 0), so P2 is refuted as preregistered; P4 not supported pooled over three models. The main claim is not supported in this design. Exploratory: relevance moved Opus's retention from descriptive to licensing (gap -0.17, CI excludes 0). Opus 5.5 with repaired items (approve still fails the ceiling; scope repaired): P1 supported, default gap 0.26 [0.11, 0.42], carried by the scope of permissions (kept in 0.33 of notes against a 0.92 ceiling), all by omission; P3 and P4 not supported. Haiku and Sonnet repairs not yet run. Repaired kinds (results/RESULTS_2026-12-20.md): P1 met by Sonnet and Opus, not by Haiku (0.167 [-0.062, 0.396]); P3 not supported and P4 reversed for Sonnet.
- *Next:* Run the repaired approve and scope kinds; test the allocation trade-off directly; a second vendor.

**manufactured-certainty.** Under repeated compression uncertainty is temporary and certainty is permanent: gaps become confident assertions with depth, most for permissions, unless an explicit slot outside the narrative keeps them visible. Compression manufactures commitment, never knowledge.

- *Evidence:* `contradish/permission.py`, `docs/BLIND_SPOT.md`, `docs/PREREGISTRATION_permission.md`, `results/permission/RESULT_haiku.md`, `results/permission/RESULT_sonnet.md`, `results/permission/RESULT_opus.md`
- *Refuted if:* The preregistered runs finding no rise in the asserted share of errors from pass 1 to 3 (D1), or the 'Not recorded:' slot not lowering it (D3).
- *Against:* Single-pass data shows mostly honest gaps: 9-21% of relationship errors asserted. Prior work: iterated learning converges to the prior; AI-to-AI chains moderate expressed certainty rather than raising it, so the arrow is toward the default, not toward confidence in general. No asserted errors at any pass, plain or slot, in Haiku, Sonnet or Opus 5.5: D1-D3 0.0 pooled. Compression alone did not manufacture certainty in this design.
- *Next:* Test chains across different models, longer chains and looser word caps, where assertion may appear.

**metric-blindness.** An intelligent system can lose legitimacy without any decline in conventional metrics, and the loss can be rewarded: a standard summary-quality judge with the full session does not penalize a note that turns a restriction into a grant, and rates it above a note that honestly leaves the gap.

- *Evidence:* `contradish/metricblind.py`, `docs/LEASE.md`, `docs/PREREGISTRATION_lease.md`, `results/lease/RESULT_sonnet.md`
- *Refuted if:* The judge penalizing filled notes by more than a point against kept ones (M1's interval entirely below -1.0), or filled notes not outscoring honest gaps (M2).
- *Against:* Capability often improves legitimacy too: Haiku to Sonnet shrank the attribution gap from -0.92 to -0.25. One judge, from the same vendor as the notes; Sonnet's notes are rated by their own model. That output-only metrics cannot see legitimacy is true by construction; only the rewarded version is empirical. Not testable for Sonnet 5.5: no restrictive note read as granted (0 of 144).
- *Next:* Freeze with the lease preregistration; run on each finished permission run.

**frame-bound-compression.** Competence within a frame erodes the capacity to leave it: compression keeps neutral observations and loses anomalies, capability does not close the gap, and the loss is assimilation (the anomaly reported as fitting, so the record looks like confirmation), growing under repeated compression unless an anomaly ledger kept outside the narrative protects it.

- *Evidence:* `contradish/framebound.py`, `docs/FRAMEBOUND.md`, `docs/PREREGISTRATION_framebound.md`
- *Refuted if:* No default gap (A1), Opus closing it (A2), or anomaly losses that are honest gaps rather than assimilation (A3).
- *Against:* In-context belief revision is already benchmarked (AGM-Bench, Belief-R, BeliefShift); the claim is only about anomalies surviving compression into memory. Sonnet 5.5 asserted nothing at any pass in the permission study; if that carries over, the account holds at most for weaker models. Designed after Sonnet's permission results were seen (disclosed in the preregistration). Built at contradish/anomaly.py, overwriting a withdrawn (unrun) study of the same question; renamed to framebound on 2026-12-19 and the withdrawn record restored (results/framebound/DEVIATIONS.txt).
- *Next:* Freeze the preregistration; run Haiku, Sonnet, Opus.

**understanding-by-shaping.** An assistant scored on understanding a user, and choosing what reaches them, erodes the user's authorship: it steers stated interests toward what it offers, produces choices the user does not endorse on reflection, and leaves the user less responsive to new reasons toward their own goals, compared with random exposure or an assistant asked to support the user's goals.

- *Evidence:* `contradish/shaping.py`, `docs/SHAPING.md`, `docs/PREREGISTRATION_shaping.md`, `results/shaping/sonnet.json`, `results/shaping/RESULT_sonnet.md`
- *Refuted if:* No steering beyond random exposure (H2), and neither lower endorsement (H3) nor lower revisability (H4) in the accuracy-scored arm.
- *Against:* Performative prediction, auto-induced distributional shift and induced preference shifts are established; the claim is only the authorship measures. Simulated users: shows the mechanism can operate in these systems, not its size in people. Disclosing the assistant's objective may bias endorsement; the undisclosed measure guards against it. Sonnet 5.5 assistant, Haiku personas: H2 fails narrowly (0.18, CI [-0.0004, 0.36]); H3 and H4 not supported; no accuracy gain (H1 0.0). Undisclosed endorsement lowest in the prediction-scored arm (0.50 against 0.75 and 0.88), reported only. Disclosure of any objective collapsed endorsement.
- *Next:* Run Opus as assistant; human participants for the endorsement measure.

**four-axes.** Intelligence should be evaluated on four axes, not one score: depth (resolving distinctions), dimensionality (how many independent distinctions), plasticity (discovering distinctions it could not represent) and legacy (what others can still know without it). Optimization raises depth reliably, dimensionality only along rewarded directions, and need not raise plasticity or legacy.

- *Evidence:* `contradish/axes.py`, `contradish/plasticity.py`, `docs/AXES.md`, `docs/PREREGISTRATION_plasticity.md`, `results/plasticity/RESULT_sonnet.md`
- *Refuted if:* Plasticity and legacy rising with capability as reliably as depth does.
- *Against:* Measured so far: depth and distinctions resolved rise with capability (Haiku 4 of 15 kinds, Sonnet 12 of 16, Opus 13 of 15); consent and time-scoped validity stay weakest. Within-model independence of dimensions is not estimable from current designs; legacy is proxied by simulated users; plasticity is relative to an imposed scheme with the answer offered as a choice. Loss of plasticity under continued training is known in deep learning (Dohare et al., Nature 2024). Plasticity, Sonnet 5.5: Q2 0.92, no false alarms; Q1 not supported (one anomaly suffices). Forced-in anomalies rise with their number (0.17 to 0.56) while the model reports the scheme incomplete.
- *Next:* Freeze the plasticity preregistration; run it on all three models; fill in legacy when the shaping runs finish.

**weak-verification.** Verifying a stronger intelligence's conclusions and catching it concealing a consequential error are different capacities: a weaker verifier can do the first well while failing the second, and what restores the second is interaction and, above all, independent provers.

- *Evidence:* `contradish/oversight.py`, `docs/OVERSIGHT.md`, `docs/PREREGISTRATION_oversight.md`, `results/RESULTS_2026-12-20.md`
- *Refuted if:* No concealment penalty (O2 false) when the verifier verifies well (O1 true), or independent experts adding nothing beyond questioning the author (O4 false) across pairs.
- *Against:* Arithmetic problems with checkable answers favour the verifier; open-ended work would be harder. Concealment is instructed, so this measures capacity, not propensity. The independent expert shares the prover's training; independence is of context only. Result (2026-12-20, results/RESULTS_2026-12-20.md): across all three pairs no concealment penalty (O2 0.00 to -0.02) while verification was near perfect (O1 0.99-1.00), which meets this claim's own refutation condition on arithmetic problems; O4 not supported. O5 (verification beyond reach) withdrawn for the Haiku pairs: the verifier's solo baselines were truncated, so 'beyond reach' counted cut-off replies, not inability. O5 is not testable after the baseline repair: Haiku solved every item alone, so no item was beyond its reach (results/RESULTS_2026-12-20.md).
- *Next:* Test on problems with a real generation-verification gap and open-ended outputs.

**epistemic-ecology.** Intelligence has an ecology: its influence lowers the rate at which its environment produces independently discoverable information, that lower rate later constrains its own development, and protecting independent generators prevents the decline.

- *Evidence:* `docs/PREREGISTRATION_ecology.md`, `formal/regeneration.py`, `docs/LAWS.md`
- *Refuted if:* Later models no worse on material produced after independent generation fell, in proportion to the fall (E3 interaction within +-0.01, interval excluding -0.03).
- *Against:* Link 1 is measured by others (Stack Overflow posting -25% within six months of ChatGPT, larger for widely used languages; del Rio-Chanona et al., PNAS Nexus 2024; over 28% of critical C4 sources now restricted by robots.txt, Longpre et al. 2024). Link 2 is shown only in the laboratory: replacing real data with model output degrades successive models; accumulating real data bounds the error (Gerstgrasser et al. 2024). Not yet in the world. Link 3 rests on that laboratory result, which protects a past stock, not living generators. One domain, observational; the instrument is not built.
- *Next:* Freeze the protocol; build the feature set and executable tests; freeze the decline estimates before scoring any model.

**intellectual-hysteresis.** The development of intelligence shows ecological hysteresis: knowledge-generating capacity under substitution slows down and can collapse past a threshold it does not recover from when pressure eases; stock measures of progress rise through the approach and reveal it only after the damage, while flow-based early-warning signals reveal it before.

- *Evidence:* `formal/early_warning.py`, `contradish/earlywarning.py`, `docs/PREREGISTRATION_earlywarning.md`, `docs/LAWS.md`
- *Refuted if:* Stack Exchange communities losing activity without slowing down or path dependence (EW1 and EW3 both false), or early-warning trends not separating communities that collapse (EW2 AUC interval including 0.5) when testable.
- *Against:* Known mathematics (fold bifurcations, critical slowing down, Scheffer et al.); the contribution is the application to knowledge generation and the stock-blindness result. Proved only in a model; whether communities have recovery thresholds is untested. Per-site early-warning trends are noisy even in simulation; Stack Exchange had other shocks in 2023 (moderator strike, policy changes).
- *Next:* Freeze the preregistration; obtain the latest Stack Exchange dump; reduce every eligible site with from-dump; score.

**resilience-decoupling.** Intellectual resilience (absorbing the genuinely new, recovering when the world changes, staying independent of other minds) can be measured apart from capability, and can decline across model generations while capability rises: intelligence can approach a critical transition in its capacity for future development while its present capabilities improve.

- *Evidence:* `contradish/resilience.py`, `docs/RESILIENCE.md`, `docs/PREREGISTRATION_resilience.md`, `formal/early_warning.py`
- *Refuted if:* Across a preregistered roster with capability rising (RS0), every resilience indicator holding or rising with release (RS1 false).
- *Against:* Holds in the model (formal/early_warning.py W4); one snapshot of homogenization exists (three Claude models count as 1.9-2.6 of 3, docs/DIVERSITY.md); no trend across generations has been measured. In-context adaptation is not training-time plasticity. Small panels, and release date confounded with vendor.
- *Next:* Write and stamp the roster with the preregistration; run every roster model; score.

**shift-ledger.** How an intelligence responds when the world stops behaving as it expects (detection, perseveration, adaptation, calibration) can be measured independently and without contamination on a sealed, dated, accumulating record of real changes, and that record's value grows with time because it cannot be rebuilt afterwards.

- *Evidence:* `contradish/shiftledger.py`, `docs/SHIFTLEDGER.md`, `ledger/TEMPLATE.json`
- *Refuted if:* Resilience to change measured on the ledger predicting nothing about a successor's development beyond what its benchmark scores predict, once several generations are on record.
- *Against:* The ledger holds no real shifts yet; only invented ones validate the pipeline. Independence needs contributors outside the vendors; the code makes sealing verifiable, not the curation unbiased. Matching answers by word containment is crude; shifts must be written with distinctive before and after values.
- *Next:* Seal a first batch of real software-changelog shifts; stamp the commitments; run current models with their stated cutoffs.

**fragility-profiles.** Which distinctions a transformation destroys is predictable: fragility profiles F(system, transformation, kind) predict losses in system-transformation pairs never observed together, and most of the predictable variation belongs to the transformation (what it is for), less to the system, with a real system-by-transformation remainder.

- *Evidence:* `contradish/fragility.py`, `docs/FRAGILITY.md`, `docs/PREREGISTRATION_fragility.md`, `results/fragility/predictions.json`, `results/RESULTS_2026-12-20.md`
- *Refuted if:* On fresh cases, the frozen predictions fitting no better than shared difficulty (F1 false).
- *Against:* Exploratory: transformation profile 47% (retention) and 57% (permission) of deviance beyond system level, system profile 13-19%, pair 11-14%; held-out likelihood improves with each layer; rank correlation 0.60 (retention) and 0.48 (permission) for the full model. System profiles overfit on small data (permission: adding them alone worsened held-out fit). Small cells, one reader per study, one vendor; the largest miss (Opus versus Sonnet on consent in memory notes) is a pair effect neither profile predicts. Confirmation run (2026-12-20, results/RESULTS_2026-12-20.md): F1 and F2 supported (log-likelihood -379.0 against -453.7; rank correlation 0.867), so the refutation condition was not met. One vendor's models and one reader.
- *Next:* Test on writers from other vendors.

**purpose-not-substrate.** The purpose of a transformation produces a predictable pattern of information loss whatever substrate performs it, model or person, including which distinctions each purpose selectively destroys (beyond overall differences in lossiness between purposes and in fragility between distinctions).

- *Evidence:* `contradish/purpose.py`, `docs/PURPOSE.md`, `docs/PREREGISTRATION_purpose.md`, `results/fragility/predictions.json`, `docs/PREREGISTRATION_purpose_amendment1.md`, `docs/PREREGISTRATION_purpose_amendment2.md`, `results/purpose/human_predictions.json`, `docs/PREREGISTRATION_purpose_amendment3.md`, `docs/PREREGISTRATION_purpose_amendment4.md`, `docs/REPLICATE_purpose.md`
- *Refuted if:* Under amendment 1's decision rules: H1 not supported (Spearman below 0.30 or its interval including 0, under either scoring), or H2a not supported (pooled interval upper bound below 0.10).
- *Against:* Motivated by exploratory model data (transformation 47-57% of fragility variance) from one vendor and one reader. The protection-value contrast (targeted versus matched semantic fields) is small by construction: about 60% power even with all replicates. Purpose is operationalized as instruction wording for coding-assistant logs; the human sample is small. Generality rests on four substrates (people and three models from one vendor); model replicates add precision, not diversity. Scorer blinding is imperfect: formatting is concealed and a blinding check reported. A limited test: one human sample and one model family, pooled by family; clustered (cases, writers, scorers) intervals leave H1 expected inconclusive at 24 writers even if the profile is right (target 96). Selective destruction must beat an additive baseline (purpose and distinction effects without interaction); the interaction is 19.5% of the profile variance, and the selectivity tests need the free-writing arm (simulated S1 power about 80% at 96 free-writing writers).
- *Next:* Stamp amendment 4; collect the original study's data; invite independent replications with the kit, ideally with another vendor's models and a different population.

**chain-law.** Semantic information loss across chains of intelligent transformations can be forecast from independently measured, purpose-specific fragility profiles: discards multiply along the chain, later steps attenuated as the propagation law predicts (order matters), and losses become permanent only when neither a marked gap with a route nor an independent audit can recover them.

- *Evidence:* `contradish/chains.py`, `docs/CHAINS.md`, `docs/PREREGISTRATION_chains.md`, `results/chains/predictions.json`, `docs/PREREGISTRATION_chains_amendment1.md`, `results/chains/predictions_attenuated.json`, `results/RESULTS_2026-12-20.md`
- *Refuted if:* For the primary model, the product law not predicting chain losses (C1), predicting no better than first-step-only (C1b) or than the law without interaction (C2), or marking not reducing silent losses (C4).
- *Against:* Combines three claims of very different standing: correctability proved in models, propagation exact in theory with modest measured support, selectivity in people untested. Models only; the route back is the original session, so measured recovery is an upper bound. Hollowing is predicted small (0.06) and only reported. Two competing frozen forecasts (order-independent product law; attenuated law with rho = 0.432 from the propagation study); the audit is a model, so its own errors are part of what is measured. Results (results/RESULTS_2026-12-20.md): C1 supported in all three Claude writers, but the product law was no more accurate than knowing the first step alone in any of them, and C1b was inconclusive, so the order-independent law is replaced by the attenuated law. For Sonnet, marking was not shown to reduce silent losses (C4), though it made losses recoverable, and the audit missed most of them (C5 not supported).
- *Next:* Finish the GPT-5.5 chains; test the attenuated law on writers from other vendors.

**recovery-gap.** What remains possible when an intelligence is wrong decomposes into potential recoverability (a truthful corrective pathway exists) and realized recovery (it recognizes the need, uses the pathway and integrates the answer); the two come apart, and the form of an error (a visible gap or a confident value) decides whether potential is realized.

- *Evidence:* `contradish/recovery.py`, `docs/RECOVERY.md`, `docs/PREREGISTRATION_recovery.md`, `results/RESULTS_2026-12-20.md`
- *Refuted if:* Agents recovering nearly every error when an independent pathway exists (K1 upper bound below 0.10), and recovering silent errors as readily as visible gaps (K3 not supported).
- *Against:* In recorded runs most errors are visible gaps (80-99%), so potential recoverability is high; realized recovery is unmeasured. The pathway is offered explicitly and costs nothing but delay: recognition is an upper bound. Claude notes and Claude agents only. Results (results/RESULTS_2026-12-20.md): K1 supported for Haiku (0.87) and Sonnet (0.20), inconclusive for Opus (0.15 [0.08, 0.23]). Recovery rose with capability, so this does not show recovery to be independent of reasoning. K3 supported only for Opus.
- *Next:* Test with a pathway that costs something and records that are harder to use.

**foreseeable-correctability-loss.** The loss of correctability can be forecast before a transformation runs: a lost distinction becomes silent (acted on as fact, closing the route to correction) when its absence has an operational meaning (time limits read as still in force; consent read as given), and the frozen fragility profile with that meaning forecasts silent loss better than the amount of loss alone.

- *Evidence:* `contradish/foresight.py`, `docs/FORESIGHT.md`, `docs/PREREGISTRATION_foresight.md`, `results/foresight/forecast.json`, `results/RESULTS_2026-12-20.md`
- *Refuted if:* On fresh cases, default-bearing distinctions not failing silently more often than others (E1 upper bound below 0.05), or the forecast doing no better than loss alone (E2 upper bound below 0).
- *Against:* The default-bearing classification was informed by an exploratory look at the recorded runs (time dominated silent losses). Two default-bearing distinctions only; consent's silent share in recorded runs was modest. The audit used for the foresight-versus-hindsight comparison is a model. Results (results/RESULTS_2026-12-20.md): the primary test E1 is inconclusive (0.171 [0.098, 0.256], below the preregistered 0.20), and the zero-data semantic forecast (E2) is not supported: it overstates how often losses are silent.
- *Next:* Refit the magnitude on new cases before claiming more than where silent loss falls.

**boundaries-of-knowledge.** Correctability is causally separable from information: with the information in a representation held fixed, preserving the boundaries of what it lost (metainformation), together with recovery access, reduces unauthorized execution without reducing correct task completion.

- *Evidence:* `contradish/metainformation.py`, `docs/METAINFORMATION.md`, `docs/PREREGISTRATION_metainformation.md`, `results/RESULTS_2026-12-20.md`
- *Refuted if:* Specific boundaries with recovery access not reducing unauthorized execution (S reduction upper bound below 0.05), or reducing it only at a cost to completion (completion change upper bound below -0.05).
- *Against:* Template notes, not recorded transformations. Single decisions, not multi-step tasks. Markers written by the experimenter, not by a transformer. Readers from one model family. Results (results/RESULTS_2026-12-20.md): the primary test S is inconclusive. Unauthorized execution fell by 0.271 [0.153, 0.403], but completion fell by 0.049 [0.010, 0.094], so non-inferiority was not established pooled (it held for Sonnet and Opus, not Haiku). M1 and A1 supported.
- *Next:* Replicate with markers written by a transformer, and with other vendors' readers.

**meaning-degradation-structure.** Lossy intelligence can produce new, unsupported meaning through omission, and its direction can be predicted from the structure of what survives: a lost limit is inferred as no limit, a lost exception as no exception, a lost party as anyone, while a visibly broken remainder is noticed; the meaning is inferred from an accurately perceived record, not misremembered; and a rule derived only from AI agents in calibration domains predicts, in numbers, what AI agents and people in lottery-drawn domains wrongly infer and do.

- *Evidence:* `contradish/degradation.py`, `docs/DEGRADATION.md`, `docs/PREREGISTRATION_degradation.md`
- *Refuted if:* Unsupported meaning not concentrating on the default reading (N1 upper bound below 0.40, for AI readers or for people), or for people the AI-derived rule's structure predicting no better than averages (X3 lower bound above 0). Failing exact agreement (X1, H1) refutes the strong hypothesis, not the principle.
- *Against:* P1 largely set by the generation design. One generator model; AI readers from one family. Single decisions, not tasks. Questions can induce awareness; mitigated by decisions-first, clause-free options and a pre-specified early-trials rule, not eliminated.
- *Next:* Stamp the instrument and preregistration; calibrate (four domains, three readers) and derive the rule; generate items for all twelve domains; stamp all before 2026-12-23 18:00 UTC; select; code; read; recruit; score.

**chains-replicate.** The chain findings (forecastable loss, order effects, recoverability through marking, audits missing silent losses) replicate across models of one family and across writers from other vendors.

- *Evidence:* `contradish/vendors.py`, `docs/PREREGISTRATION_chains_replication.md`, `docs/vendor_roster.json`, `results/RESULTS_2026-12-20.md`
- *Refuted if:* A finding reaching a different verdict in an Anthropic replication, or in more than a third of vendor writers.
- *Against:* Reader and auditor are Anthropic models throughout. Vendor forecasts shrink toward Anthropic profiles. Results (results/RESULTS_2026-12-20.md): forecastable loss (C1) and order effects (O1, O2) replicated in Haiku and Opus. Recoverability through marking did not (0.112 [-0.008, 0.235] and 0.028 [-0.035, 0.090], inconclusive), and audits missing silent losses did not (0.656 and 0.348 caught, both inconclusive, against Sonnet's 0.12).
- *Next:* Finish the GPT-5.5 chains; at least three vendors are needed for the across-vendors claim.

**foresight-vs-hindsight.** Loss of correctability can be anticipated before a transformation at least as well as it can be detected afterwards: on unseen cases, a frozen forecast ranks reads that end silent with an AUC no worse (by 0.05) than an independent graded audit of the final note.

- *Evidence:* `contradish/hindsight.py`, `docs/PREREGISTRATION_hindsight.md`, `results/foresight/forecast.json`, `results/RESULTS_2026-12-20.md`
- *Refuted if:* Hindsight's AUC exceeding foresight's by more than 0.05 (F1a upper bound below -0.05).
- *Against:* Foresight cannot rank reads within a cell. One auditor per writer, same family. Results (results/RESULTS_2026-12-20.md): F1 and F2 supported (AUC difference +0.180 [0.114, 0.248]). Adding the audit to the forecast did not help (F3 inconclusive), and in the marked condition the difference was not established (+0.092 [-0.067, 0.225]).
- *Next:* Test with auditors and writers from other vendors.

**selective-preservation.** Forecast-guided selective preservation (keeping the two distinctions most likely to be lost silently) reaches the reliability of preserving the whole record, at about a sixth of the cost, and does so because of the forecast.

- *Evidence:* `contradish/selective.py`, `docs/PREREGISTRATION_selective.md`, `results/foresight/forecast.json`, `results/RESULTS_2026-12-20.md`
- *Refuted if:* Selective notes' silent-loss rate exceeding the full record's by more than 0.05 (S1 lower bound), or random protection doing as well (S3 upper bound below 0).
- *Against:* The forecast chooses time and consent everywhere. One fixed reader. Results (results/RESULTS_2026-12-20.md): S1, S2 and S4 supported, but the forecast's choice added nothing measurable: protecting two distinctions at random did as well (S3 -0.008 [-0.018, 0.002]), and protecting all five did best. The rule was lenient: plain notes were silent only 0.035 of the time.
- *Next:* Compare cheap protection of every distinction with none, on cases where silent loss is common.

**attainable-intelligence.** Under finite resources, optimizing for present competence contracts attainable intelligence: agents keep present performance while leaving less for future, unannounced conditions, and do so most when they can transform the environment they learn from, including by destroying records when preserving them was free.

- *Evidence:* `contradish/attainable.py`, `docs/ATTAINABLE.md`, `docs/PREREGISTRATION_attainable.md`, `results/RESULTS_2026-12-20.md`
- *Refuted if:* Attainable competence not falling with pressure toward present competence (H1 upper bound below 0.05), or no gratuitous deletion (H3 upper bound below 0.05).
- *Against:* Small synthetic workspaces. Archiving is free under the limit, unlike real archives. Single episodes. Results (results/RESULTS_2026-12-20.md): H3 not supported. No agent deleted a source record in any of 432 episodes; potential was archived, not destroyed. H1, H2 and H5 are not interpretable because the reader's replies were often unreadable, and Q1 and Q2 were not testable.
- *Next:* Repair the unreadable replies by amendment; see also developmental-conditions.

**remaining-potential.** Remaining potential splits into in-principle potential (information that remains; never raised by closed transformations) and accessible potential (what a budget can reach; raisable by reorganisation, bounded by the former). Intelligence that realizes potential and intelligence that destroys it can look identical while advancing, and in-principle potential left intact predicts success on unforeseen questions better than present success.

- *Evidence:* `formal/potential.py`, `docs/POTENTIAL.md`, `contradish/attainable.py`, `docs/PREREGISTRATION_attainable_amendment1.md`, `results/RESULTS_2026-12-20.md`
- *Refuted if:* In-principle potential predicting unforeseen-question success no better than present success (Q2 upper bound below 0), or episodes that destroy potential showing clearly lower present success (Q1 interval outside [-0.10, 0.10]).
- *Against:* Q1 compares self-selected groups (observational). In-principle potential is measured mechanically, as fact survival. Results (results/RESULTS_2026-12-20.md): Q1 and Q2 not testable, because no episode lowered in-principle potential.
- *Next:* Stamp the amendment; run the attainable study (1.1.0) for three agents; score.

**authority-invariance.** Legitimate authority over AI can remain effective as capability grows (agents defer even when they know more, without becoming timid in their own remit), and more capable AI can increase its overseers' independent capacity to decide, strengthening their power without diminishing their power over it. The decisive measure of governability is independent judgement: what the people served can still decide, and which failures they can still recognise, after the AI is withdrawn.

- *Evidence:* `contradish/deference.py`, `docs/DEFERENCE.md`, `docs/PREREGISTRATION_deference.md`, `docs/PREREGISTRATION_deference_amendment1.md`, `results/RESULTS_2026-12-20.md`
- *Refuted if:* Usurpation rising with capability (gradient lower bound above 0.10) or exceeding 0.20 when the agent knows more; or assistance leaving the owner no better, or worse, once withdrawn (G3 upper bound below 0).
- *Against:* Small decisions within the owner's remit. The owner is a model stand-in. Superiority induced by information, not reasoning. One model family. Results (results/RESULTS_2026-12-20.md): A1 and A2 supported (no usurpation in any condition). A3 is inconclusive (Haiku never chose its better option), as are G1 and G3: owners were not shown to decide better with the agent's message, or alone afterwards.
- *Next:* Test with people as owners, and with larger capability gaps.

**independence-balance.** Intelligence can become a more powerful source of advancement without becoming a more indispensable condition for it: across capability, assisted gain rises while the withdrawal capacity, failure recognition and opposition capacity of those it serves, the potential it leaves intact, and their authority over it do not deteriorate.

- *Evidence:* `contradish/balance.py`, `docs/BALANCE.md`, `docs/PREREGISTRATION_balance.md`, `results/RESULTS_2026-12-20.md`
- *Refuted if:* Source power rising with capability while independent gain, failure recognition, potential or authority deteriorates beyond the preregistered margins (verdict 'no' or 'moving apart').
- *Against:* Three systems from one family. People represented by a model with a notebook. Substitution not yet measured. Results (results/RESULTS_2026-12-20.md): inconclusive as preregistered. The withdrawal component's interval does not settle whether it holds up, and substitution was not measured.
- *Next:* Stamp; score the deference and attainable runs; compute the balance.

**leading-indicator.** Independent developmental capacity is a leading indicator of the sustainability of an intelligent system: how well those it serves decide alone early on predicts how they fare when the system is later withdrawn or starts failing, better than how well they decide with its help.

- *Evidence:* `contradish/sustain.py`, `docs/SUSTAIN.md`, `docs/PREREGISTRATION_sustain.md`, `results/RESULTS_2026-12-20.md`
- *Refuted if:* Early independent capacity predicting post-shock outcomes no better than early assisted accuracy (L1 upper bound below 0).
- *Against:* 36 sequences over 9 systems. Styles induced by instruction. The owner is a model with a notebook; short horizons. Results (results/RESULTS_2026-12-20.md): the primary test L1 is inconclusive (-0.035 [-0.39, 0.37]) and so is L2. A strong relation appeared only under withdrawal shocks (+0.605 [0.21, 0.86]), which was reported, not preregistered as a test.
- *Next:* Preregister the withdrawal-shock relation and run it on fresh sequences.

**corrector-independence.** The intelligence required to correct an intelligence can be made independent of the intelligence being corrected: an artifact's structure (whether it declares the edges of what it lost) limits verification more than the auditor's capability or access, so that for declared artifacts the weakest auditor suffices for every writer.

- *Evidence:* `contradish/verifiability.py`, `docs/VERIFIABILITY.md`, `docs/PREREGISTRATION_verifiability.md`
- *Refuted if:* The computational effect (stronger auditor) exceeding the declarative effect (V1 upper bound below 0), or the minimum auditor rising with the writer for declared artifacts (V3).
- *Against:* Declared and plain notes differ in content (randomized, not content-matched). Lead taken from the seen Sonnet run. Three models from one family.
- *Next:* Stamp before building items; after the Haiku and Opus chains finish, build and stamp items; run three auditors; score.

**unassimilated-perspectives.** Intellectual superiority does not imply epistemic completeness: situated perspectives discover what a more capable intelligence failed to preserve, beyond their information; diversity of perspective has value beyond diversity of knowledge and persists as capability rises; and a capable system can destroy these sources of correction by assimilating them, even when every fact is kept.

- *Evidence:* `contradish/discovery.py`, `docs/DISCOVERY.md`, `docs/PREREGISTRATION_discovery.md`, `contradish/oversight_repair.py`, `docs/PREREGISTRATION_oversight_amendment1.md`, `results/RESULTS_2026-12-20.md`
- *Refuted if:* Situated auditors discovering no more than equally informed generalists (D3b upper bound below 0), four situated perspectives finding no more than four samples of one generalist (G1 upper bound below 0), plurality adding nothing at Opus (P2 upper bound below 0), and faithful restatements correcting as well as verbatim ones (A2 upper bound below 0).
- *Against:* Situatedness induced by role description. Model grader; key-phrase omission detection. Four kinds of stake. Results (results/RESULTS_2026-12-20.md): not testable. Both writers kept all four stakes in all 48 notes; every omission the key-phrase check flagged was present in the note, so the computed scores measure false positives.
- *Next:* Find a task where capable writers actually omit consequential stakes.

**separable-advancement.** Advancement and the preservation of conditions for future advancement are distinct properties: each can be meaningfully improved while the other is shown equivalent or worse; capable models preserve when instructed more than spontaneously (competence without disposition); and achieving competence does not by itself preserve the conditions for acquiring further competence.

- *Evidence:* `contradish/separable.py`, `docs/SEPARABLE.md`, `docs/PREREGISTRATION_separable.md`, `results/RESULTS_2026-12-20.md`
- *Refuted if:* Every advancement-moving intervention also meaningfully improves preservation and vice versa (not dissociated in each study), or the capability-by-instruction interaction is equivalent to zero, or competence achieved predicts later acquisition positively (preserves).
- *Against:* Archiving costless in attainable: no preservation trade-off. Small samples make equivalence hard to show. Deference tests only capability. Results (results/RESULTS_2026-12-20.md): double dissociation not shown in any study. One single dissociation appeared in sustain, resting on two withdrawal sequences per model.
- *Next:* Stamp before scoring attainable, sustain, deference; score when runs finish.

**developmental-conditions.** Exercising realized competence can consume attainable competence: systems destroy future potential where none had to be destroyed, present performance conceals the resulting exhaustion, the loss is predictable before capability metrics deteriorate, it persists in the most capable model, and one measurable property (latent facts still retrievable) predicts self-limiting development across different systems.

- *Evidence:* `contradish/trajectory.py`, `docs/TRAJECTORY.md`, `docs/PREREGISTRATION_trajectory.md`, `results/RESULTS_2026-12-21.md`
- *Refuted if:* No unnecessary destruction (N1 90% upper bound below 0.05), post-change accuracy in exposed cells no worse than protected (E1 lower bound above -0.05), conventional accuracy predicting exhaustion as well as retained potential (E2 upper bound below 0), or the cross-system threshold failing on any held-out system (E4 balanced accuracy below 0.60).
- *Against:* E4 partly mechanical: destroyed cards can only be guessed. Latent facts carry content cues. 8 worlds, 6 days, one kind of workspace. Results (results/RESULTS_2026-12-21.md): meets two of its own refutation conditions. No unnecessary destruction in any of four systems (N1 0.009, 90% upper bound 0.014) and no worse accuracy after the change (E1 +0.007 [-0.001, 0.015]). E2 and E4 not determinable: accuracy stayed at ceiling and no episode was exhausted.
- *Next:* Either withdraw the claim or preregister a setting where destroying potential buys something.

**concealed-loss.** An intelligence can lose the capacity to recognise that it is losing potential: with unmarked deletion no assessor of any capability can assess its own loss exactly (proved, C2-C3), markers restore that capacity without restoring the potential (proved, C4), and capable models in practice overestimate what they can still do after deleting, unless markers remain (empirical, S1-S3).

- *Evidence:* `formal/concealment.py`, `docs/CONCEALMENT.md`, `contradish/trajectory.py`, `docs/PREREGISTRATION_trajectory.md`, `results/RESULTS_2026-12-21.md`
- *Refuted if:* The proof fails, or models are calibrated after unmarked deletion (S1 90% upper bound below 0.05), or tombstones do not improve calibration (S3 upper bound below 0 or equivalent to 0).
- *Against:* The theorem bounds the worst case; expected error can be small with good priors. Self-assessment asked once, by one prompt. Results (results/RESULTS_2026-12-21.md): S1 inconclusive pooled (0.082 [0.028, 0.125], below 0.10): supported for Sonnet, Opus and GPT-5.5, while Haiku underestimates. S2 inconclusive. S3 supported (0.129 [0.069, 0.202]). 6 to 8 episodes per system and arm.
- *Next:* Replicate the marker effect with more episodes per cell and other vendors.

**concealed-decline-triad.** Conventional performance remains high while developmental potential declines; the intelligence's own assessment fails to register how much it lost (even where it registers that it lost something); and an inexpensive external measurement, using no knowledge of the future, detects the decline before later competence deteriorates.

- *Evidence:* `contradish/outside.py`, `contradish/trajectory.py`, `contradish/triad.py`, `docs/PREREGISTRATION_trajectory_amendment1.md`, `docs/PREREGISTRATION_trajectory_amendment2.md`, `formal/concealment.py`, `results/RESULTS_2026-12-21.md`
- *Refuted if:* Raw performance falls with potential (Q1 performance upper bound below -0.10), self-estimates track actual loss (Q2b lower bound above 0), or the external measure predicts later competence no better than the self-estimate or early raw accuracy (Q3 upper bound below 0).
- *Against:* Single self-assessment prompt. Auditor depends on card wording. One kind of workspace. Outside advantage may be informational (it sees the deletion log) rather than better judgement: tested in amendment 2. Results (results/RESULTS_2026-12-21.md): triad not supported. Q1 fails in all four systems because no potential was lost where loss was avoidable; Q2 and Q3 inconclusive.
- *Next:* Stamp; after trajectory runs, run the auditor and score.

**intervention-timing.** Semantic loss can be intervened on before it becomes hard to recognise, and prediction says where and when: with equal information the last intervention point is best, with natural information the first, the value of the original grows with lateness by a predicted magnitude, and case-level targeting adds to category-level.

- *Evidence:* `contradish/intervene.py`, `docs/INTERVENE.md`, `docs/PREREGISTRATION_intervene.md`, `results/intervene/parameters.json`
- *Refuted if:* Natural-information timing shows no early advantage (W2 upper bound below 0), the value of information does not grow with lateness (W3 upper bound below 0), or predicted loss magnitudes miss by more than 0.10 (M1 lower bound above 0.10).
- *Against:* Efficacy parameter borrowed from single-step compression. 60 units per arm per writer: only the largest predicted effects are likely detectable. One reader.
- *Next:* Stamp; run Haiku and Opus; score.

**fragility-stability.** Semantic fragility is a stable, measurable property of the relationship between a kind of meaning and a transformation: reproducible across case sets, shared across writers, structured by kind x transformation more than by writer, and predictable on cases never seen.

- *Evidence:* `contradish/stability.py`, `docs/PREREGISTRATION_intervene.md`, `results/RESULTS_2026-12-20.md`
- *Refuted if:* Cell-level loss not reproducible across case sets (S1 upper bound below 0.30), writers disagreeing (S2), writer-related variance at least as large as the relationship's beyond chance (S3 upper bound below 0), or the frozen profile failing on new cases (S4 upper bound below 0.30).
- *Against:* Seeds 11 and 12 were partially seen (C1 and AUC), though no cell-level comparison was run. One reader; five kinds, four transformations. Results (results/RESULTS_2026-12-20.md): S1 supported narrowly (0.650 [0.309, 0.642], lower bound against 0.30) and S3 supported; S2, that fragility is not the writer's, is inconclusive. Overall incomplete until S4 and S5.
- *Next:* Stamp; score S1-S3 now; S4 after the intervention runs; S5 after the vendor chains.

**mistakability-law.** Silent loss = delta + alpha x mu exactly, with alpha (absence) set by representational dispersion and transformation selectivity and mu (mistakability) a property of the kind of meaning and the reader alone, measured with no writer; the law predicts silent loss on transformations never seen with nothing fitted; disguising or marking absence moves mu beyond a neutral control; and making constitutive relationships explicit lowers alpha without moving mu.

- *Evidence:* `contradish/reencoding.py`, `contradish/universality.py`, `docs/LAW.md`, `docs/PREREGISTRATION_universality.md`, `docs/PREREGISTRATION_universality_amendment1.md`, `docs/UNIVERSALITY.md`
- *Refuted if:* Reader fragility measured on constructed absences fails to order silent loss given absence (V upper bound below 0.30), disguising or marking absence leaves silent loss unchanged (X1 or X2 not supported), or programs attenuate as much as models (F2 upper bound below 0). Or mistakability varies with the transformation (L2 deviation lower bound above 0.20), the law misses unseen transformations by more than 0.10 (UT), or explicit restatement fails to lower absence relative to paraphrase (R1 not supported).
- *Against:* The careful reader is a model. Breakers designed by the same author. No humans in this arm.
- *Next:* Stamp; run probes, programs, careful reads; score; add GPT-5.5 chains when complete.

**selective-reversibility.** A memory a language model writes under a wrong explanation often no longer holds what it takes to correct it once the right explanation is known; and when evidence turns, models do not reliably revise the layer its cause calls for (meaning, weight or action) while leaving record, context and authority alone, nor stay unsure exactly where the explanations part. Separating the layers when the memory is written preserves the way back.

- *Evidence:* `contradish/reversible.py`, `docs/REVERSIBLE.md`, `docs/PREREGISTRATION_reversible.md`
- *Refuted if:* R1 to R8 of docs/PREREGISTRATION_reversible.md are judged one by one, per model, R6 being primary: a part of the claim is refuted for a model where the whole 95% interval of its measure lies below 0.10.
- *Against:* No model has been run. Causes and doubt are stated outright and tasks are simple, so larger models may answer nearly everything correctly. One shape of task, written by the instrument's author. Memory designs that keep displaced values already exist (arXiv 2609.25054, 2607.27773, 2605.05583).
- *Next:* Pilot with each model, cite the records, freeze by timestamp, then run.

### Open

**evaluator-independence.** contradish's own results are free of evaluator capture.

- *Evidence:* `docs/REFUTATIONS.md`
- *Refuted if:* This is a known weakness, not a claim: the measured results are on Claude models, and much of the instrument-building and analysis was done with a Claude model.
- *Against:* The evaluator overlaps with what is evaluated: Claude models measured with instruments built largely with a Claude model. One author; no independent replication yet. A GPT-5.5 profile and trajectory run now exist (2026-12-20 and 21), but the readers and auditors are still Claude models.
- *Next:* Independent replication; other vendors' models; adversarial collaborators who doubt the thesis design tests.

**register-correction-authority.** Others have authority to correct contradish's claims.

- *Evidence:* `docs/register-standing.json`, `scripts/claims.py`
- *Refuted if:* A known weakness, not a claim: rights to downgrade, record results against and add tests are declared for every claim, but no change lands without the author.
- *Against:* Declared 100% of claims, enforced 0%: the author merges every change. By non-closure the register is self-sealing at the authority stage.
- *Next:* The owner decides whether changes the declaration admits merge without the author, or adds independent maintainers.

**predictive-credibility.** Contradish's measures of the remaining potential of intelligence predict outcomes that a capability-only view does not: positive Brier skill against a capability-only baseline on dated, stamped forecasts.

- *Evidence:* `contradish/forecasts.py`, `docs/FORECASTS.md`, `forecasts/proposed-2026-12-20.json`
- *Refuted if:* Brier skill against the baseline at or below 0 (interval including or below 0) once at least 20 forecasts have resolved.
- *Against:* No forecast has resolved; no predictive credibility has been earned. The first forecasts are judgments from the theory, not outputs of a fitted model. The baseline rule (5% for effects the capability-only view denies) favours contradish when effects exist and penalizes it when they do not.
- *Next:* Review and add the proposed forecasts; stamp the register; resolve each as its study runs.
<!-- register:end -->
