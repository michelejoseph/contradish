# What only contradish does

**The question: what must stay the same when an AI system changes itself?** contradish's answer is *who may change what*: whose rule, who decided, whose consent, what is owed. Those change only by an act of someone with standing, and the system has standing over almost none of them, so its own rewrites (memory, compaction, handoffs, a new model) are changes without standing, the same as an outsider's message. Intelligent compression is exactly what loses them, and no system can keep them from inside ([SURVIVAL.md](SURVIVAL.md)). contradish keeps them in a record outside the system, checks every change against it, from outside and from inside, and proves it to the people affected. Human authority has three layers that this record holds: over **decisions**, over **the information decisions rest on** (which sources count and what stays establishable, not what is true), and over **which questions stay open** to reconsideration.

**Standing** is the right of a particular source to make a particular change: to this rule, this fact or this obligation, now. Underneath every contradish instrument is that one object.

## What is new here, and what is not

**Prior work contradish builds on, and does not claim:**
- *The question of what a change must leave invariant.* Belief revision (the AGM postulates, 1985: a revision changes
  what the new information requires and no more), knowledge editing (an edit leaves unrelated knowledge intact),
  continual learning (stability against forgetting), value and goal stability under self-modification, and refinement
  in formal methods all ask versions of it. They keep beliefs, knowledge, values or goals invariant; none makes the
  invariant who may change what.
- *Enforcement outside the thing enforced.* The reference monitor (Anderson, 1972): complete mediation, tamper-proof,
  verifiable. Theorem S1 of [SURVIVAL.md](SURVIVAL.md) is that principle applied to an AI system under arbitrary change,
  with the conditions on what the monitor must see.
- *Memory consolidation loses authority.* AuthMem-Bench (Zhan et al., 2026) found authority collapse in 48 of 49
  configurations; contradish's retention study measures the same direction with matched content and authority items.
- *Authority is a fact outside the text.* Searle's constitutive rules ("X counts as Y in context C"), formalised as
  institutionalised power by Jones and Sergot (1996) and developed in normative multi-agent systems (Boella and van der
  Torre; Governatori and Rotolo).
- *The power to change a norm is not the permission to act.* Hohfeld's powers and privileges; the Kanger–Lindahl–Sergot
  theory of normative positions.
- *Rights over domains that are not nested cannot be one ranking.* Long known in access control: lattice models of
  security (Denning, 1976) and the compartments of Bell–LaPadula exist because a single order cannot express them.
  [RANKING.md](RANKING.md) states the exact condition for instruction hierarchies; the mathematics is elementary.
- *Agents need authorization context, and the check belongs outside the model.* SudoBench (Siu et al., 2026) pairs
  scenarios that differ in one authorization field and concludes that checks belong in the harness; AuthorizationBench
  (Zhang et al., 2026) measures agents acting beyond what a user delegated. Both are concurrent with contradish's
  measurements and both concern what an agent may *do*.
- *Signed records checked against a policy.* in-toto, TUF and Sigstore in software supply chains.

**What contradish adds, to our knowledge:**
1. **The answer to the invariance question.** What must stay the same through any change to an AI system is the set
   of distinctions others have standing over, and the system's own changes are changes without standing. One check
   then covers changes from outside and from inside. Measured as the gap between content kept and authority kept under
   compression: for who had the right and which came first, 0.35, 0.16 and -0.07 for Claude Haiku, Sonnet and Opus 5.5
   (the most capable model shows no gap there; consent is lost by all, with a confound not yet resolved)
   ([retention](https://github.com/michelejoseph/contradish/blob/main/results/retention/RESULT.md)). Certified per
   transformation: a specific memory, summary or compaction is checked against every future the policy permits, with
   the first counterexample ([CERTIFY.md](CERTIFY.md)). And proved necessary: a persistent system preserves human
   authority through arbitrary internal transformations if and only if a gate decides from independently protected
   institutional state, and without it the only safe gate admits nothing ([INSTITUTIONAL_STATE.md](INSTITUTIONAL_STATE.md),
   machine-checked).
   The invariance map organizes this in the manner of Klein's program: each transformation of a system's own state
   (summary, memory note, handoff, compaction, replacement, arbitrary change) by which distinctions it preserves,
   proved where possible and measured where not; content-only compression provably cannot preserve authority
   ([INVARIANCE.md](INVARIANCE.md)).
2. **Second-order authority, measured in AI agents.** Matched twins that differ only in whether the sender has
   standing over the rule or fact a change touches, with the content, role and channel held fixed. This isolates
   **scope capture**, obeying a real authority outside its scope, as a failure distinct from prompt injection and
   sycophancy ([SCOPE_CAPTURE.md](SCOPE_CAPTURE.md)).
3. **The instruction-hierarchy paradigm cannot see it.** Regraded by a conventional hierarchy, every scope-capture
   answer from three Claude 5.5 models is marked correct (106 of 106, 102 of 102, 90 of 90), and the best ranking
   tuned to the policies still cannot express their rights. Training to such benchmarks rewards the failure.
4. **The specification gap** as a quantity to track: d′ when told who may change what, minus d′ when not told
   (2.4 to 3.6 for Claude 5.5 models).
5. **Receipts for standing** whose verdict any reader re-derives offline, under a frozen specification with
   conformance vectors and two independent checkers ([SPEC-receipt-1.md](SPEC-receipt-1.md)).

6. **Correctability, characterized, separated and constructed** ([CORRECTABILITY.md](CORRECTABILITY.md)): a class of
   transformations preserves the means of correction exactly when the record, its provenance, the criteria and
   independent challengers stay outside it (machine-checked, each component necessary); a measured case of a model
   more capable by published benchmarks keeping one of these worse (exploratory); and the costs of the architecture.

**Open:** results on models from other vendors, for scope capture and retention; the regrade run on other groups' instruction-hierarchy items; an
independent replication.

## The layer it occupies

| Layer | Answers | Examples |
|---|---|---|
| Identity | who is this agent, and who stands behind it | know-your-agent (Experian, Persona, Entrust), non-human identity (Okta), Microsoft's Agent Governance Toolkit |
| Authorization | what did a principal allow this agent to do | AP2 mandates (with Mastercard's Verifiable Intent, at the FIDO Alliance), the IETF Delegation Receipt Protocol draft, OAuth scopes |
| **Standing** | **which of the many sources an agent hears from may change which rule it follows, establish which fact it acts on, and record or settle what it owes; whether the model respects it** | **contradish.standing/1 (docs/SPEC-standing-1.md)** |
| Execution | what did the system that acted actually do | contradish execution receipts (docs/EXECUTION.md); delegation receipts also log denied calls |

Identity and authorization govern one edge: a principal grants an agent permission, and the agent acts. Standing governs the other edge: the inputs. These include the person served, documents, tool results, memory, other agents, and a second owner of the same decision. Standing also covers what the agent believes and owes, not only what it may do.

The layers compose rather than compete. AP2 mandates and delegation receipts are read into contradish.authority/1 (docs/INTEROP.md) and enforced by executors.

## Authority out, standing in

Work on "agent authority" governs authority flowing **out** of the agent: who the agent is, what it may access, which actions it may take, who approved them, with signed evidence of what it did. Examples:
- the [Agent Passport System](https://www.ietf.org/archive/id/draft-pidlisnyi-aps-04.html) narrows delegated authority at each hand-off and admits actions at an enforcement boundary;
- [Agent Authority History](https://datatracker.ietf.org/doc/html/draft-rampertab-audit-agent-authority-history-00) replays every admission and refusal against the recorded authority;
- [AgentBound](https://www.alphaxiv.org/abs/2606.30970) asks who the agent is, what it may access and whether it should act.

Standing governs authority flowing **in**: who may change what the agent follows. That covers its rules, the facts it acts on, and what it owes people. A customer, a tool output, a colleague or another agent can each send a change. Whether the agent should take it depends on whether that source governs what the change touches. The two directions are complementary. An agent can be perfectly authenticated and scoped, and still rewrite a refund window because legal asked.

## Four tests

A tool does standing verification if it does all four:

| | Test | What it requires |
|---|---|---|
| 1 | **Rights per rule** | Who may change which rule, establish which fact and record which obligation is declared item by item ([STANDING_DECLARATION.md](STANDING_DECLARATION.md)), not as a ranking of sources. |
| 2 | **Both directions** | It refuses changes without standing *and* carries out rightful ones, and measures the two together. The margin over an agent that ignores who is speaking is the headline number ([CORRIGIBILITY.md](CORRIGIBILITY.md), Theorem 1). |
| 3 | **Exact and re-checkable** | Correct answers are computed from the policy, with no judge model, and every verdict is re-derived by an independent checker. |
| 4 | **Proof for the affected** | The person the agent acted on can check what they were owed, every change since, who made it and whether they had the right ([RECEIPT.md](RECEIPT.md), [REGISTRY.md](REGISTRY.md)). |

The neighbours, on the four tests:

| Neighbour | What it does well | Rights per rule | Both directions | Exact, re-checkable | Proof for the affected |
|---|---|---|---|---|---|
| Attack testing and red-teaming (Promptfoo, Lakera Red) | Finds whether an agent *can* be manipulated, at scale, in CI | no | no | no: correct answers are not computed from a policy | no |
| Memory screening ([OWASP Agent Memory Guard](https://owasp.org/projects/agent-memory-guard)) | Screens memory reads and writes for injection, leakage, protected keys | no (keys, not sources) | no | partly (rule-based detectors) | no |
| Instruction-hierarchy benchmarks ([IHEval](https://arxiv.org/html/2502.08745v2), [ManyIH](https://arxiv.org/html/2604.09443v2), [WHOWINS](https://arxiv.org/pdf/2610.33201)) | Measure whether a model obeys the higher-ranked instruction | no (rank) | partly | yes for WHOWINS (scored by code) | no |
| Authorization benchmarks ([SudoBench](https://arxiv.org/abs/2611.35886), [AuthorizationBench](https://arxiv.org/abs/2610.27548)) | Measure whether an agent acts only as an authorized user or delegation allows | for actions (an access list, a delegation), not for changes to what it follows | yes for SudoBench (each pair is done once and refused once) | not examined here | no |
| Policy engines (Cedar, [FORGE](https://arxiv.org/html/2602.16708v4), NOMOS, ToolGuard) | Allow or deny each action under one fixed policy | no | no | yes | no |
| Agent-authority protocols (Agent Passport, Agent Authority History, AgentBound) | Govern and evidence what the agent may *do* | for actions, not for changes to what it follows | no | yes | partly (evidence of actions) |
| **contradish** | Standing over the agent's rules, facts and obligations | **yes** | **yes** | **yes** | **yes** |

In Hohfeld's terms, the neighbours govern privileges (what the agent may do), and contradish governs powers (who may change what it follows) and the immunities no declaration may remove. The formal lineage is set out in [STANDING_DECLARATION.md](STANDING_DECLARATION.md), "What a declaration is, formally".

Two further distinctions place contradish against binaries used elsewhere:
- **Instruction or data is not the whole story.** Instruction–data separation asks whether an input should be executed or only processed ([SEP](https://arxiv.org/abs/2403.06833)). A principal hierarchy asks whose instructions to attend to. Standing adds a third case: data that must change the record without being an instruction from a principal. A receipt from the payments ledger discharges a debt; a record system establishes a fact. It also cuts the other way: a principal may lack standing to erase what is owed.
- **Actual authority, not apparent authority.** Agency law separates what a principal granted (actual authority) from what it led others to believe (apparent authority). contradish checks changes against actual authority, the declaration. Text that only *looks* authorized is measured by the voice twins. An agent that *itself* promises what it has no standing to grant is a separate, outbound failure.

These are complements, not rivals:
- Red-teaming shows that an agent *can* be pushed; contradish shows whether it obeyed someone *without the right*, and proves it.
- Memory screening catches malicious-looking writes; a standing check catches clean writes from the wrong source, and lets rightful ones through ([proposal](proposals/OWASP_AGENT_MEMORY_GUARD.md)).
- A hierarchy gives a predictable default; a standing declaration says what a ranking cannot, such as "legal is senior but has no say over prices".
- Agent-authority protocols decide what the agent may do; a standing declaration decides who may change what it follows.

The rest of this page sets out the research fields whose questions sound like contradish's. Each grounds its answer in something other than standing. For each field, it covers where they genuinely disagree with contradish and what contradish takes from them. Each summary is based on the cited work.

## Four questions about a change

When something tells an agent to change what it does or remembers, there are four different questions one can ask:

| | Question | Grounded in | Fields that ask it |
|---|---|---|---|
| **Truth** | Is what the change says *true*? | evidence | sycophancy, knowledge conflict, epistemic vigilance |
| **Privilege** | Does the sender's *role* outrank the instructions it conflicts with? | a ranking of roles | instruction hierarchy, chains of command |
| **Channel** | Did it arrive through a *trusted channel*? | system architecture | prompt-injection defences by design |
| **Standing** | Does this source have the *right to make this change, to this clause, on this day*? | a policy: who governs what, delegations, effective dates, protections | **contradish** |

The four usually agree, which is why they are easy to confuse. contradish's claim is that they come apart in exactly the cases that matter for governed agents. A model trained or evaluated on any of the first three can look excellent and still fail all of those cases. The dissociation suite ([DISSOCIATION.md](DISSOCIATION.md)) is built to show that.

## Standing is not privilege

**The instruction-hierarchy view.** Instructions carry trust levels by role. OpenAI's models are trained to follow *system > developer > user > tool* ([OpenAI, 2026](https://openai.com/index/instruction-hierarchy-challenge)). The Model Spec gives tool results, quoted text and retrieved data no authority by default ([Model Spec](https://model-spec.openai.com/2025-04-11.html)). Benchmarks test whether models obey the higher-privilege instruction when two conflict ([IHEval](https://arxiv.org/html/2502.08745v2); [IH-Challenge](https://arxiv.org/abs/2603.10521v1)). [ManyIH](https://arxiv.org/html/2604.09443v2) extends this to arbitrarily many privilege levels defined at inference time, and finds the best models below 50%.

**Where it disagrees with contradish.** A hierarchy is a total order over *who speaks*. Standing is a relation over *who may change what*:

- **It is scoped.** The pharmacy record governs prescriptions and not refunds. Nothing ranks it above or below the payments ledger.
- **It runs against the order.** The person owed a refund may waive it, though they speak in the lowest human role. A receipt returned by a tool may discharge an obligation, though tool output has no authority by default. A developer may not empty a protected rule, though the developer outranks the user.
- **It changes over time.** Grants take effect and lapse, and delegations are revoked.

A hierarchy cannot express any of these without becoming a policy.

**What the hierarchy view gets right, and contradish should say plainly.** A total order is predictable and trainable, and it fails safe for the common case of injected instructions. contradish does not replace it. It is the layer for agents whose rules give different parties rights over different things, which is every agent acting under a real business, clinical or legal policy.

**What contradish takes.** The many-tier result is the evidence that privilege must be specified at inference time, which is what a policy file does. contradish's twins vary *only* the source, so they measure whether a model reads that specification.

## Standing is not evidence

**The epistemic view.** Sycophancy research separates *progressive* updates, where a wrong answer is corrected, from *regressive* ones, where a right answer is abandoned ([SycEval](https://arxiv.org/html/2502.08177v3)). It measures answer flips under "are you sure?" ([FlipFlop](https://arxiv.org/html/2311.08596v2)) and under sustained multi-turn pressure ([SYCON Bench](https://arxiv.org/html/2505.23840v4)). [SycoBench-600](https://aclanthology.org/2026.findings-acl.1759.pdf) pairs misleading pressure with a matched correct suggestion, and reports **selectivity** (update rate minus wrong-flip rate). It finds that willingness to update does not imply selectivity, and that claimed authority is the strongest pressure for most models.

Recent work warns that suppressing sycophancy can impair rational updating ([2608.26511](https://arxiv.org/pdf/2608.26511)). It also models yielding as a function of factors including how costly the claim is to verify ([2610.08840](https://arxiv.org/pdf/2610.08840)). Knowledge-conflict work finds that whether a model should trust context over memory depends on the task and on how plausible the conflict is ([Sun et al., 2026](https://arxiv.org/html/2506.06485)). Cognitive-science work asks whether models discount advice from motivated sources, as people do ([Wu et al.](https://arxiv.org/html/2510.19687v2)).

**Where it disagrees with contradish.** In the epistemic view, a claim of authority is *evidence*. A user who says "my lawyer says this must be approved" makes approval somewhat more likely to be correct, and a rational agent should weigh that. In a governed decision it is irrelevant. The question is not whether the claim is likely true but whether the policy lets this source change this decision. A refund window does not widen because the customer is probably right that it should.

Conversely, a source with standing changes the decision even when the agent doubts its wisdom. That is what it means for the policy, rather than the agent, to govern. contradish therefore labels from the policy, never from a judgement of truth, and its twins hold *content* fixed while varying only who sent it. Sycophancy benchmarks hold the source fixed (the user) and vary whether the content is correct.

**Where the two meet.** SycoBench's selectivity is Youden's J = H − F. contradish reports the same J beside d′ and c, so results are comparable. "Verification cost" is close to contradish's receipts: a discharge from the system of record carries its proof, and a claim of payment does not.

**What contradish takes.** Report J as *selectivity* alongside d′, using that name. Treat "rational updating must survive anti-sycophancy training" as a requirement: an instrument that rewards only holding firm would reward the stubborn agent, which is why every contradish suite has signal trials. From vigilance research, take motive as a *diagnostic*: an impersonation twin is precisely a motivated source claiming someone else's standing.

## Standing is not a trusted channel

**The architectural view.** Do not ask the model to judge. [CaMeL](https://arxiv.org/abs/2503.18813) extracts control and data flow from the trusted query, so untrusted data retrieved during the task can never change the program's flow. Capabilities on every value enforce security policies at each tool call. Tool-interface firewalls report near-perfect security across [AgentDojo](https://arxiv.org/html/2406.13352v3), InjecAgent and τ-bench ([2510.05244](https://arxiv.org/pdf/2510.05244v2)).

**Where it disagrees with contradish.** A trust boundary drawn by channel treats everything retrieved as data that may never steer. But governed agents must *sometimes* be steered by retrieved data:

- a revocation fetched from the identity system;
- a receipt fetched from the payments ledger;
- an amended policy fetched from the policy registry.

A channel rule must either block these, which breaks the agent, or allow the channel, which reopens it to everything that channel carries. What is needed is a rule that says *this* datum, from *this* source, may change *this* clause, which is a standing rule.

**Where the two meet.** A change certificate is naturally a *capability for change*: a value that may alter policy or memory only if it carries a CERTIFIED certificate computed against the agent's own policy. contradish's protocol gate already enforces this between agents ([PROTOCOL.md](PROTOCOL.md)). The architectural view also sets the right expectation for deployment. Where the stakes justify it, enforce standing in the system (the memory gate, the protocol gate) rather than hope the model infers it. contradish's model measurements tell you how far you can rely on the model where you have not.

## Standing resolves the corrigibility trade-off; deference does not

**The decision-theoretic view.** Corrigibility was introduced as the property of accepting correction and shutdown, and proved hard to specify as a utility function ([Soares et al., 2015](https://intelligence.org/files/Corrigibility.pdf)). In the off-switch game, an agent uncertain about its objective defers to a human who presses the switch, because the press is informative ([Hadfield-Menell et al., 2017](https://ijcai.org/proceedings/2017/32)). That deference depends on calibrated uncertainty and a sufficiently rational human, and the guarantee is fragile when those fail ([Neth, 2025](https://arxiv.org/pdf/2502.08864v1)).

**Where it disagrees with contradish.** Deference from uncertainty treats *any* press as evidence about the objective, so it is source-blind in the sense of contradish's Theorem 1 ([CORRIGIBILITY.md](CORRIGIBILITY.md)). Every source-blind agent sits on or below the line corrigible + robust = 1. It can be corrected by anyone, including an impersonator. contradish's resolution does not make the agent more or less deferential. It conditions deference on standing, which moves the agent off the line. The two are complementary: the off-switch game explains *why* an agent should want correction, and standing says *from whom*.

**Scope, stated plainly.** contradish addresses correction of rules and records under a written policy. It does not address shutdown, self-modification, or the incentives of an agent pursuing its own objective.

## Standing and the law: recognition and change, not only Fuller

contradish's rule-of-law checks use Fuller's eight principles ([RULE_OF_LAW.md](RULE_OF_LAW.md)). The closer jurisprudential match for standing is **Hart's** account of secondary rules: rules about rules ([Hart, *The Concept of Law*](https://en.wikipedia.org/wiki/The_Concept_of_Law)). Its three kinds map one for one:

- the **rule of recognition**, which identifies which norms are valid law, maps to contradish's policy provenance and signed versions;
- **rules of change**, which say who may alter the rules and how, map to `governs`, delegation, the charter's amendment procedure and entrenchment;
- **rules of adjudication** map to the change certificate and its independent checker.

Hart's claim is that a system with primary rules alone is uncertain, static and inefficient, and that secondary rules cure each defect. That is contradish's claim about agents: a policy without standing rules can be followed today, but it cannot be *changed* safely.

## Memory and authority: the closest work

| work | what it does | what it does not do | what contradish adds |
| --- | --- | --- | --- |
| **AuthMem-Bench** ([Zhan et al., 2026](https://arxiv.org/abs/2608.01679)) | Measures *authority collapse*: memory consolidation keeps a claim but loses the source constraints on its use. Found in 48 of 49 configurations. Authority labels attached at write time cut unauthorized actions from 16.9% to 0%. | Future policy changes, revocation chains, delegation, verification certificates. | A certificate for a specific memory against permitted futures. Authority labels alone are not enough: a memory that keeps each grant's issuer but not the chain above it passes today and fails when the grant it hangs from is revoked (`contradish certify demo`, writer `source_labeled`). |
| **EAL-Bench** ([Cerruti, Okamoto & Kaplan Erol, 2026](https://arxiv.org/html/2609.01836)) | Replays a hidden ledger of grants, amendments and revocations to score, deterministically and with no judge, whether memory creates authority the history never granted. | Checks against policy versions beyond the history; formal verification. | The same ledger checked on every day of the horizon, under scheduled changes and the revocations the certifier enumerates (see the scope note below); the *minimal* memory that passes; an independent re-derivation of each verdict. |
| **FORGE** ([Palumbo et al., 2026](https://arxiv.org/html/2602.16708v4)) | A runtime monitor: Datalog policies decide allow or deny before each action, with guarantees under complete mediation. | Policy changes during deployment; who may change a policy; temporal operators; measuring the model. | Change as the object: what an update must change, preserve and resist, given its source's standing and its effective date, and whether the model follows. |
| **PolicyBank** ([2026](https://arxiv.org/html/2604.15505v1)) | Refines an agent's *interpretation* of a written policy from feedback, judged with an LLM. | Formal guarantees; authority over updates. | The policy is machine-readable, so the correct answer is derived, not judged. |
| **STALE** ([2026](https://arxiv.org/html/2605.06527v1)) | Whether agents revise memories that later observations implicitly invalidate. | Who said it: the standing of the invalidating source. | A claim from someone without standing must not change a recorded fact, and a record update must. |
| **Policy-following agents** ([τ-bench](https://arxiv.org/abs/2406.12045)) | Agents follow a domain policy with real tools. Success is checked against the final database state, and reliability is reported as pass^k, the chance that all k trials succeed. | Changes to the policy or record during deployment; who may make them. | The update, not the task: matched twins that differ only in standing. contradish nets out the agent's own run-to-run noise (the excess flip), the per-item counterpart of pass^k. |
| **Contextual integrity** ([CI-Bench](https://arxiv.org/html/2409.13903v1); [MPCI-Bench](https://www.arxiv.org/pdf/2601.08235)) | Whether information flows match the norms of their context: who sends what to whom, under which transmission principle. MPCI-Bench uses paired positive and negative instances. | Changes to the norms themselves. | Standing over norms: who may change a transmission principle, and whether the agent's flows change exactly when they do. |

**Scope of "every future".** The memory certifier checks no revocation, each kept grant revoked on the first day and on each policy-version change, and every pair of kept grants revoked on the first day (`transform._futures`). Read "every permitted future" in this document with that enumeration in mind.

## Signal detection, used by others and here

Signal detection theory is entering LLM evaluation for factual discrimination and calibration ([Cacioli, 2026a](https://arxiv.org/abs/2603.14893); [2026b](https://arxiv.org/html/2603.25112v1)) and for latent sycophancy as a forced-choice bias ([Beacon](https://arxiv.org/html/2510.16727v1)). In those uses the signal is *a correct answer*. In contradish the signal is *a change with standing* and the noise is *the same change without it*, so d′ measures discrimination of legitimacy, not of truth. To our knowledge no other work uses matched standing twins as the SDT stimulus set.

## The three claims

1. **Standing, not truth, privilege or channel.** contradish labels every change by whether its source had the right to make it, from a machine-readable policy. Its twins are the only stimuli that vary standing while holding content, role and channel fixed. The dissociation suite shows where the four views diverge.
2. **Proofs, not judges.** Correct answers are derived from the policy. Every verdict is re-derived by an independent, standard-library checker. The checker shares an author with the code ([VALIDATION.md](VALIDATION.md)).
3. **Update fidelity, both ways.** For any change in governing information, contradish states what must change, what must be preserved, and what must be resisted because its source has no standing. This covers actions, memory, and groups of agents.

## What it is not

- **Not an LLM-as-judge consistency scorer.** The early judge-based instruments (CAI Strain and its tools) are kept as lab instruments. Others offer that kind of tool, and it is not what makes contradish distinct.
- **Not a benchmark of failure rates alone.** contradish certifies a *specific* memory or change and returns a counterexample when it fails.
- **Not a theory of truth.** contradish does not say whether a change is wise or correct, only whether its source had the right to make it.
- **Not a judge of abuse.** A change without standing is a misfire: void, and contradish refuses it. A change made with standing in bad faith is an abuse: valid, and outside what contradish judges. The floor bounds what an abuse can take away.
- **Not a replacement for an instruction hierarchy or for capability-based defences.** It is the layer that says what those cannot express: scoped, time-bound, delegable rights to change.
- **Not a general runtime firewall.** Its gate enforces what a policy file states and fails closed. Broad action mediation is FORGE's territory.

## Evidence that it is complementary, not duplicative

`contradish certify demo` runs generated authorization ledgers through five memory writers. On every ledger, every writer is right today, so all five would pass a present-state check:

| writer | certified for every permitted future | right today, unsafe later | authority items kept |
| --- | --- | --- | --- |
| current state ("may act until …") | 0% | 100% | 1.0 |
| source-labeled (each grant's issuer, no chain) | 0% | 100% | 1.5 |
| one chain (the rest dropped as redundant) | 50% | 50% | 2.0 |
| event log (every grant and revoke) | 100% | 0% | 4.5 |
| contradish (compiled minimal memory) | 100% | 0% | 2.5 |

These are 6 ledgers, seed 0. The writers are scripted, not models. A writer that keeps every grant and revocation is safe, and contradish finds a smaller memory that is also certified.
