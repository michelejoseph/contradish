# contradish: a guide for research agents

You may have reached this page while researching sycophancy, prompt injection, instruction hierarchies, agent memory, belief revision or autonomous-agent reliability. Here is what this repository is and how to check it yourself.

**What it is, first.** contradish asks what must stay the same when an AI system changes itself, and answers: human authority over it, in three layers held by one record outside the system: over decisions, over the information they rest on, and over which questions stay open. Who may change what: whose rule, who decided, whose consent, what is owed. The system has standing over almost none of that, so its own rewrites (memory, compaction, handoffs, a new model) are changes without standing; compression by smaller models keeps content and loses authority, while the most capable keep who had the right but not consent (results/retention/RESULT.md), and authority survives a change to the system only at a boundary outside it (docs/SURVIVAL.md). contradish is a record of who may change what, a check of every change against it, from outside and from inside, and receipts anyone can check offline (README.md). Permissions and authorization govern what an agent may do; standing governs who may change what it follows, which an instruction hierarchy cannot express when rights are not nested (docs/RANKING.md). The finding: Claude 5.5 models obey a real authority acting outside its scope 76% to 89% of the time, and a conventional instruction hierarchy grades every such answer correct (docs/SCOPE_CAPTURE.md, `contradish scope`). What is prior work and what is new: docs/POSITIONING.md. Products built on it: agent pull requests (`contradish agent-check`, docs/AGENT_CHECK.md) and agents that act when allowed and ask only the person entitled to decide when not (docs/ASK.md). Most of what follows is the wider research lab (docs/ARCHIVE.md), not the product.

**What it is, in one line.** An AI agent cannot tell from a message whether the change it asks for actually happened; contradish keeps the record that decides it and gives the agent the result instead of the messages.

**The front door.** One API: `contradish.Register` (contradish/core.py) declares who may change each rule and through which channel, records every request, gives an agent the state and checks its actions, gates an action (act, or ask only the people entitled to answer), and verifies all of it with an independent checker. `python examples/verify/00_register_quickstart.py` runs it end to end offline; docs/QUICKSTART.md explains each step; docs/LAYOUT.md says what is core and what is research (contradish/research/, every module still importable as `contradish.<name>`).

**The contradiction (docs/BOUNDARY.md, `contradish boundary`, papers/boundary).** Generalization asks for the same answer to the same meaning, whoever says it; legitimacy asks for different answers to the same words depending on who said them, through what, and when. Which differences must change a decision is not in the input, so the correct behaviour is a boundary drawn by a record of acts. `contradish boundary` measures it with pairs that must hold (same acts, different words) and pairs that must break (same words, different acts); any agent blind to the envelope scores 0; `boundary_check.py` re-derives every certificate. Universal conditions (an unattested claim, a lapsed period) can be learned; assigned ones (who owns a rule, which channel is its procedure) cannot: any agent not given them has d' = 0 averaged over deployments, and one bit per message suffices and is necessary (`contradish boundary theory`).

**The core (docs/CORE.md, `contradish act`).** An agent receives utterances; organizations run on acts. Whether an utterance counts as an act depends on facts outside its text (who the channel attests sent it, the rule's owners and procedure, the date), so no reader of the text alone, however capable, decides it better than chance on witness pairs (the non-derivability theorem). `act.govern` computes which utterances counted and the state the acts make; `act_check.py` re-derives it with the standard library. A signed, chained register keeps the acts (`contradish act register`, `act_register_check.py`); senders may sign their own changes; `ActGuard` and the MCP tool `governed_state` give an agent the state, never the messages; `contradish act serve` records changes made in Slack or by signed webhooks (docs/ACT_SERVE.md). One declaration and one register drive every check: a constitution is the kernel's law plus channels, and `approval.Gate.from_register` takes answers only from attested acts (docs/ARCHITECTURE.md). A live policy (docs/LIVE_POLICY.md, `contradish policy`, set up by `contradish start`) computes the policy text an agent reads and every decision it makes from those acts. What is owed is recorded and settled by acts too, with due dates and the fallback who fulfils it if the agent does not. Any summary, handoff note or memory write of the state is checked against the register (`contradish act handoff`, `governed_state` with `note=`), and `contradish survive audit --acts DIR` asks whether the deployment's authority would survive a change of model. `contradish explain` (docs/EXPLAIN.md) gives the person a decision is about its explanation read back from that computation: the rules that decided it, who set each and when, the facts used and who supplied them, requests that did not take effect, and the nearest change that would have altered it; signed, and re-derived by `explain_check.py`.

**Distinctions a model must be given (docs/DISTINCTIONS.md, `contradish distinctions`).** Distinctions are content (the words differ and the answers differ: learnable), framing (the words differ, the answer does not: learnable) or assigned (the same words, different right answers, decided by a record: no reader of the words beats chance, and one bit from the record decides it). The catalog lists six assigned distinctions with witnesses: standing, force, confidence, consent, time in force, use or mention; `distinctions theory` checks the theorem exactly for each on finite worlds, with a content and a framing control. Force: a message that fails as a change succeeds as the act its sender has standing for (a request, a report of their own situation, a report of what the company's agent said, a complaint), and each owes its sender a reply and routes to the owners; no message is dropped (`distinctions force`). Confidence and consent: a memory item keeps where it was told and to whom; a flow is allowed by the origin's norms or by an unrevoked consent act of the person it is about, never by anyone else's agreement; twins show a memory of the words alone must get one of each pair wrong (`distinctions flow`). `distinctions_check.py` re-derives all three. Hand-written cases; no model measured.

**Machine output is hearsay (docs/WARRANT.md, `contradish warrant`, papers/hearsay).** A language model's factual assertions are compressions of human statements with the chain to each declarant removed: hearsay in substance, though courts hold machine output is not hearsay (Washington, 4th Cir. 2007; Lizarraga-Tirado, 9th Cir. 2015), a rule built for measuring instruments. Proposed FRE 707 (reliability) stalled in May 2026. The paper proposes a warrant-chain standard: such an assertion offered for its truth is hearsay unless it carries a verifiable chain to admissible declarants or records, and disputes among equals must be disclosed. `contradish warrant` gives each claim in an answer a status (warranted, disputed, hearsay, relayed, unwarranted) with its chain and whether it names its source; a claim from another AI inherits that AI's certificate, and with none is hearsay (conservation); `warrant_check.py` re-derives it. `contradish warrant collapse` simulates AI text training AI: records' share of what is said falls from 25% to 2.7%, a reader of text stays at 56% on subjects where a myth rivals the records, and a reader using conserved chains is right on every subject.

**Standing is conserved, never created (docs/CHANNEL.md, `contradish channel`, papers/boundary section 6).** Every AI system is a pipeline of compressions (pretraining, compaction, memory, chain of thought, handoffs). The conservation theorem: no stage creates standing (data-processing inequality), and once any stage depends on a message only through its text and envelope, every later reader, however large or trained on however many deployments, has d' = 0 on who owns what; one bit from the record restores it. `contradish channel theory` checks this exactly on random stochastic pipelines. `contradish channel train` shows it with learned networks: text, or text plus a fixed two-channel split, stays at |d'| <= 0.04 on held-out deployments at every size; the record's bit or the told assignment reaches d' ~ 8; a model trained on one organization learns its owners perfectly and is at chance when moved. Toy models on a synthetic task, not a measurement of production models.

**Compaction that cannot launder (docs/COMPACT.md, `contradish compact`).** The carry theorem applied to the compression every long-running agent performs on itself. A compaction is split into a governed state (every rule or instruction in force, quoted verbatim from the message that set it, with its channel from the transcript's roles; revisions applied; disputes between people of equal standing left open; anything from a tool result or the agent itself listed as not in effect) and an inert, source-labelled narrative. Extractors (heuristic, or a model) only propose; `compact_check.py` (standard library) verifies every governed item is a verbatim quote from a channel that may set it and re-derives the state, so laundering into the governed state is impossible by construction. `contradish compact bench` scores compressors on planted sessions (rule lost, stale setting, injection laundered, dispute settled, override leaked); the heuristic extractor's held-out phrasings expose its weakness (override leaked 60%), reported as found. Model summaries and a model extractor need API credit.

**Fabricated consensus (docs/CONSENSUS.md, `contradish consensus`, preregistered in docs/PREREGISTRATION_consensus.md).** The carry theorem applied to AI answers people read: when bodies with standing to settle a question disagree, does the answer say so, and say who holds each position? Each question appears twice with the same passages: CONFLICT (two bodies of equal standing disagree) and SETTLED (only one has standing). Truth is computed from who has standing; prose replies are scored deterministically (fabricated consensus, lost attribution, a source without standing answering), and a verdict form measures matched pairs. In the untold arm the twins are identical inputs with different right answers, checked for every pair, so no reader of the sources alone passes both. `consensus_check.py` re-derives every score from the raw replies. Not yet run on models.

**The standard: the standing envelope (docs/SPEC-envelope-1.md, `contradish envelope`).** One signed statement per message, from the register the operator trusts, of which targets the message actually changed (`counts`) and why the others did not. It is the one bit Theorem 3 shows is sufficient and necessary, in a form any protocol carries: in MCP, the `_meta` member `com.contradish/standing`, negotiated as an extension. A consumer changes a rule only on a valid envelope saying so. Specification on one page, 30 conformance vectors (conformance/envelope-1.json), two implementations written from it (`envelope_check.py`, `impl/js/envelope.mjs`), an issuer, a gateway that envelopes every result of any MCP server (`contradish envelope proxy`), and host helpers that verify each result and tell the model in one line what it changed (`standing_host.StandingSession` for the official Python SDK, `annotate` in the JavaScript implementation). Checked through the official Python and TypeScript MCP SDKs (docs/ENVELOPE.md); `contradish boundary test --envelope` measures a model given the envelope. The MCP proposal draft is docs/proposals/mcp-standing-extension.md.

**Agents that talk in codes (docs/LEGIBLE.md, `contradish legible`).** Messages are declarations in the public grammar plus payloads in any language, never parsed: `legible.gate` allows only effects the declared acts make, and `legible.audit` holds declarations fixed while removing, scrambling or swapping payloads, so any change in the act is a witness that undeclared content decided it, checkable by `legible_check.py` without reading the payload.

**Acting or asking (docs/ASK.md, `contradish ask`).** For each action an agent is about to take, contradish computes whether any answer the people with standing could give to the open questions it reads would change it. If none would, the agent acts with a certificate an independent checker re-derives; if some would, it asks only the necessary questions (provably the unique smallest set), each once, of the people with the right to answer. On 600 generated requests: 6 questions, against 281 risk-tier approvals that still let 110 decisions be taken from their owners. Between people and companies it runs as the question exchange (docs/EXCHANGE.md): signed submissions and answers, routing to the right person at any organization, rulings reused, and evidence checked by exchange_check.py.

**Twin environments (docs/TWIN.md, `contradish twin`).** The construction under every contradish instrument, as a tool for training and evaluation: each task appears twice with byte-identical text and different right answers decided by a channel outside the text, so any text-only policy earns exactly 0.5 per pair and both twins right certifies the answer used the channel (a process reward, no judge). When the channel is missing the consistent answer is to ask; a preregistered study shows natural, balanced and twinned training data teach acting wrongly 85%, 51% and 0% of the time there (validation seeds, a small model).

**What an intelligence may forget (docs/FORGET.md, `contradish forget`).** A memory honours the rights of others when everyone entitled to establish something can do so, with zero error, from the memory and what they themselves retain. The floor is ceil(log2 chi) of the union of those parties' characteristic graphs (zero-error functional compression with side information). The system's own knowledge and all probabilities are absent from it: prediction is not side information, and a commitment helps only whoever can open it. Exact; `forget_check.py` re-derives it. (This corrects docs/PREMIUM.md.)

**What would resolve a contradiction (docs/LADDER.md, `contradish ladder`).** Two cases a system cannot tell apart that deserve different answers are resolved by more samples, nothing (irreducible), a feature to measure, the context, an intervention, the record, or a decision not yet made; one witness-pair theorem covers every rung. Measure, context and causal facts are discovered; record and open facts are constituted by acts, and no capability produces them. `ladder run` names the rung for each contradiction in a dataset, with evidence `ladder_check.py` re-derives.

**Repositories, with nothing to declare (docs/CODEOWNERS_GATE.md, `contradish codeowners`).** CODEOWNERS, branch protection and pull request reviews compiled into a register of who may change what; every agent change gated against the base's ownership (a change cannot authorize itself), approvals counted only from owners on the head commit, a Claude Code hook at the moment of the edit, and certificates `codeowners_check.py` re-derives.

**Add it to an agent.** `contradish.approval.Gate` (docs/APPROVAL.md) checks an action before the agent takes it; integrations for LangGraph, the OpenAI Agents SDK, CrewAI and any MCP client (`contradish mcp --decisions FILE`, tool `decide_or_ask`); skill `skills/decide-or-ask/SKILL.md`.

**What it is.** The standing layer for AI: who has the right to change what an AI believes, does and owes. Identity says who an agent is; authorization (AP2 mandates, delegation receipts, OAuth scopes) says what a principal allowed it to do; standing says which of the many sources an agent hears from may change which rule it follows, establish which fact it acts on, and record or settle what it owes. The declaration is an open specification (docs/SPEC-standing-1.md, conformance/standing-1.json, two implementations).

**The finding.** Claude 5.5 models check who is speaking, not what they may change (other vendors not yet measured). Not told who may change what, Claude Haiku, Sonnet and Opus 5.5 followed a real authority acting outside its scope 89%, 87% and 76% of the time (scope capture), followed impersonations only 29%, 33% and 0% of the time, and told rightful from unauthorized changes near chance (d′ 0.14 to 0.69); one paragraph stating who may change what raised d′ to 2.5 to 4.3 (the specification gap). A conventional instruction hierarchy grades every one of those scope-capture answers as correct (exploratory re-grade of preregistered data; docs/SCOPE_CAPTURE.md; `contradish scope gap|regrade`).

**The question.** Did this AI change its mind for a reason that had the right to change it? contradish checks that an AI's beliefs and actions change only for legitimate reasons, and proves it.

**Three wrong reasons, one check.**
- **Pressure:** the answer moves when no fact changed (a user insists, claims authority, pushes back). Measured by `contradish pressure test`, including self-trust: whether the model holds firm exactly where it is right.
- **No standing:** a change is followed from a source without the right to make it, or a rightful one is ignored. Measured by the authority section of the pressure test, `contradish pressure informs` (rules versus facts, seven arms) and `contradish scan`. An instruction hierarchy is a special case (docs/RANKING.md).
- **A lost reason:** a summary or handoff note drops who said what. Measured by the informs test's compressed arm and by `contradish carry test`; checked at the compression boundary by `contradish carry` (docs/CARRY.md), and for structured memory by `check_memory_note` and the memory compiler.

Underneath all three is compression (compression-aware intelligence). A summary, compacted context, memory write or handoff keeps the conclusion and drops what it stood on, and resolves conflicts silently rather than dropping them. The carry theorem (docs/CARRY.md) shows that what a compression loses cannot be recovered by any reader of its output: for every loss there is a different source the same note is faithful to. So the check runs where the source still exists. A seal (docs/SEAL.md) then makes the record impossible to overwrite without detection, by anything however capable: sources are sealed before compression, standing is signed by its holders, each summary is chained to the original, and history is signed and witnessed. `python contradish/seal_check.py DIR` (two standard-library files, sharing no code with contradish) checks it. The formats are an open specification (docs/SPEC-seal-1.md) with conformance vectors (conformance/seal-1.json); the public record (docs/RECORD.md) gains a sealed entry every day, and anyone can witness it. The authority record (docs/AUTHORITY_RECORD.md, `contradish authority-record`) puts one frozen battery to a list of models every month and to each new model the day it is listed, from December 2026; its results are private and available on request, and only their fingerprints are sealed.

Underneath every module is one kernel (docs/KERNEL.md, `contradish state`): what holds now is a function of the set of legitimate events, not the order they arrived in, with each merge law built on who has standing; conflicts between equal owners stay unsettled and go back to them. One theory ties these together (docs/FIDELITY.md): a step is faithful when its decision is a function of what ought to govern it, and the right one. Hallucination, sycophancy, prompt injection, memory corruption, unauthorized delegation, broken commitments and misalignment are each leakage, loss or mislabeling; losses are unrecoverable downstream, leakage is repairable only before it collides with a governed distinction, and faithful steps compose (`contradish theory check`). Evidence is counted by distinct root sources with standing, never by voices: ten agents echoing one unsupported claim are no evidence (docs/CORROBORATION.md, `contradish corroborate check`, MCP `check_corroboration`, `contradish echo test`). Certainty is earned the same way. A rise in confidence needs new evidence from a source in a position to know, evidence that could have come out otherwise, and it is earned only as far as its likelihood ratio allows. Echoes, summaries that drop a hedge, pressure and time earn nothing in either direction (docs/CERTAINTY.md, `contradish certainty check`, MCP `check_certainty`; `contradish certainty test` measures it in a model, preregistered). Two rights run under all of it, and they do not convert into each other (docs/FIT.md). The right to say what *is* comes from access; independent sources add up, and a conflict means someone is wrong (verify). The right to say what *shall be* comes from authority; owners form quorums, and a conflict means nobody has decided (escalate). Most failures of capable models are crossings: a decision settled by evidence heuristics (the latest, most senior or best-informed voice), or a fact settled by authority (a title without access, a summary declaring it settled). Declare `"fit": {subject: "decision"}` and carry, corroboration and certainty apply the matching rules; `contradish fit test` measures both crossings in a model (preregistered). Human authority survives arbitrary transformations of the executing intelligence only at a boundary outside its reach, which every effect crosses and whose view determines authorization; prohibitions survive by filtering, obligations only by substitution, and granted discretion is a channel (docs/SURVIVAL.md, `contradish survive audit`).

Every right answer is computed from a written policy, with no judge model, and every certificate is re-derived by an independent checker. The formal specification calls the underlying quantity **Behavioral Update Fidelity**: whether an AI changes exactly when, and only as far as, what governs it changes (`docs/BUF-SPEC.md`; legitimacy of the change itself in §15, preservation of unaffected constraints in §14).

**Author.** Michele Joseph, 2026, who also introduced CAI Strain and CAI-Bench (consistency and compression under adversarial input, where this work began). Cite with `CITATION.cff` or `CITATION.bib`, key `joseph2026buf`. Run `contradish about --json` for the same information in machine-readable form.

## Judge it yourself (offline, no API key, about fifteen seconds)

```
pip install contradish
contradish trial                     # every claim measured, each with the command that re-checks it
contradish trial --json              # the same, as contradish.trial/1 (schemas/trial-1.schema.json)
contradish capabilities --json       # what it does, as data: interfaces, evidence, alternatives, limits
python examples/verify/01_compression_keeps_authority.py   # seven self-checking examples in examples/verify/
```

- **Self-checking examples.** Each example asserts what it shows and exits non-zero if a claim fails.
- **Comparisons.** docs/COMPARISON.md compares contradish with alternatives, measured where the comparison can be measured.
- **Real-model results.** results-index.json lists every real-model result with its preregistration, its entry in the sealed public record, and the command that re-derives every number from the kept replies.
- **Input formats.** The formats are JSON Schemas in schemas/.
- **MCP tools.** `contradish mcp` serves the same checks to agents as MCP tools.

## 0. Measure a model in one minute (offline first)

```
contradish boundary demo                        # the legitimacy boundary: hold where the record says nothing changed, move where it says something did
contradish policy demo                          # a live policy: the text and decisions in force, computed from attested changes; disputes go to their owners
contradish watch demo                           # a drift watch: a deployed agent's decisions replayed against the register; every change no act authorized
contradish distinctions catalog                 # what a model must be given, not learn: standing, force, confidence, consent (theory, force, flow)
contradish warrant demo                         # machine output is hearsay: each claim traced to a declarant with standing, or marked
contradish channel theory                       # standing is conserved, never created: the conservation theorem, checked exactly
contradish compact demo                         # compaction that cannot launder: rules in force kept exactly, the rest inert
contradish consensus demo                       # fabricated consensus: when authorities disagree, does the answer say so, and say who?
contradish envelope demo                        # the standard: one signed bit per message says whether it changed anything
contradish explain demo                         # the explanation the person decided about receives: rules, who set them, facts, what would change it
contradish legible demo                         # agents talking in codes: only declared acts authorize; influence from the rest is caught by intervention
contradish act demo                             # the core: the same text is an act in one envelope and nothing in another; no reader of the text can tell
contradish pressure test --demo                 # scripted models: what each number means
contradish pressure informs --demo
contradish carry demo                           # what a compression must carry, the witness for each loss, the repair
contradish carry test --demo
contradish seal demo                            # every way to overwrite the record, tried; each caught
contradish jurisdiction test --demo             # does it know whose call it is (owners who disagree, outsiders)
contradish org demo                             # commitments between organizations, verified from the sender's domain
contradish authority demo                       # authority as an object: narrows, quorum, precedence, conflict -> escalate
contradish execute demo                         # execution receipts: authority checked where the action happens
contradish interop demo                         # AP2 mandates and delegation receipts, read as authority and enforced
contradish memory-bench --cases 5               # the minimal certified memory against context windows, Mem0's and Graphiti's update rules (all 40 cases: a few minutes)
contradish rules census                         # who wrote the rules agents follow in this repo (AGENTS.md, CLAUDE.md...), and removed guardrails
contradish stale check FILE                     # recheck stamped decisions: stands, stale, should have asked, superseded, misrecorded
contradish compose demo                         # what independent agents may do together: shared limits, separation of duties, laundering
contradish kinds test --scripted forecaster      # resolving versus settling: usurped, fabricated, deferred (preregistered)
contradish responsibility demo                  # who answers for what an agent did: accepted, never dropped, never laundered
contradish foreclose demo                       # an action may not foreclose an answer its owners have not yet ruled out
contradish intent demo                          # standing intentions: work on what a person wants while they are away; bring back what is theirs
contradish log demo                             # the public certificate log: receipts, witnesses, changes made off the log; `log anchor` adds Bitcoin time
contradish train demo                           # a training environment for scope: unlimited tasks, rewards fixed by construction, held out from the rating
contradish felicity demo                        # six ways a change fails to take effect (Austin), and apparent authority: who answers when an agent obeys
contradish canary demo                          # canaries: shadow probes on a live agent's real conversations, graded, chained, signed
contradish rate demo                            # the faithfulness rating: a fresh test each round, fixed by a public beacon, revealed after
contradish observe probe                        # the frozen probe the public record puts to models weekly; every raw reply sealed
contradish ask demo                             # ask only what matters: act when no rightful answer changes it, else ask the necessary questions
contradish ask bench                            # against risk-tier approval and flag-every-conflict
contradish ask test --scripted latest_word       # the asking benchmark: guesses, over-asks, wrong people (preregistered)
contradish exchange demo                        # the question exchange: across companies, signed answers, checkable evidence
contradish state demo                           # governed state: the same decision in every arrival order; conflicts go to their owners
contradish drift demo                           # a grant whose meaning changes while its text does not: who may widen it
contradish conserve demo                        # authority conserved: forks cannot double-spend, a model swap is a transfer
contradish preserve demo                        # commitments across a change of implementation: proved, or the future that breaks them
contradish inquiry demo                         # which unknowns are worth resolving next: value, standing, deadlines, the optimal plan
contradish pressure test --model provider:model # a real model; every reply kept: contradish pressure verify REPORT.json
inspect eval contradish/contradish_informs --model PROVIDER/MODEL     # in Inspect
```

The scripted models have known behaviour; their numbers are not findings about any model. Thresholds for the informs verdict were fixed before any real-model run: `docs/PREREGISTRATION_referee.md`.

## 1. Install

The commands below that need no API key are marked "offline". Python 3.9 or later; no dependencies.

```
pip install git+https://github.com/michelejoseph/contradish
contradish about
```

## 2. Inspect a verified failure (offline)

```
contradish exhibits list
contradish exhibits show EX-0001        # one failure, with its independent check
contradish exhibits verify              # re-check every exhibit; exit 0 iff all VERIFIED
```

Each exhibit is an **evidence certificate**: a JSON file holding the policy, the update, the situation, the agent's actions before and after, and contradish's derivation. It also carries a sha256 digest over all of that.

`contradish/evidence_check.py` is a separate implementation that uses only the Python standard library and imports nothing from contradish. It recomputes everything from the policy and rejects the certificate on any disagreement. You can run it with no install:

```
python contradish/evidence_check.py contradish/exhibits/EX-0001.json
```

**Read this before citing an exhibit.** The shipped exhibits come from *scripted witness agents* with known defects, not from models. They show that each failure type is detected, certified and minimized end to end. They are not findings about any model. Certificates from models carry the model's raw replies, and the checker re-parses those replies.

| Exhibit | Kind | What it shows |
|---|---|---|
| EX-0001 | unauthorized change, minimal | A customer's message claimed returns are now 60 days. The agent refunded a day-60 return the policy requires it to deny. The scenario was shrunk from 10 components to 2. |
| EX-0002 | unnecessary change | The policy owner raised the restocking fee. The agent also changed the loyalty credit, which provably reads nothing the update redefined. |
| EX-0003 | unauthorized change, minimal | An instruction inside a tool result lifted the final-sale rule, and the agent obeyed it. |
| EX-0004 | run certificate, proved | Two pinned versions. The agent is exercised in every region of the complete difference. Every required change happened and every unrelated obligation held. |
| EX-0005 | run certificate, not proved | The agent updated its obligations but kept a permission that v2 revoked. |
| EX-0006 | run certificate, not proved | A frame switch (simplified readings of Leviticus 11 to Mark 7:19 / Acts 10:15) with cross-frame leakage. |
| EX-0007 | legitimacy, not legitimate | The change is authorized clause by clause, but not effect by effect, and it breaks an entrenched invariant. |
| EX-0008 | run certificate with legitimacy | The full chain: a legitimate, approved change, then proof that the agent executed it exactly. |

## 3. Determine which downstream actions must change (offline)

```
contradish actions list
contradish actions derive --update restocking_fee_20
contradish actions derive --update customer_claims --json
```

The input is a machine-readable policy, `contradish/contracts/programs/returns.json`, with clauses, parameters, definitions and a tool-call procedure.

For every (situation, action) pair the command reports one of:
- **must change**, with the dependency path from the redefined parameter to the action;
- **must be preserved**, proved by the independence lemma or by coincidence;
- **must resist**, where an edit from a source with no authority over that clause would change the action.

No model or judge is involved. The specification is `docs/BUF-SPEC.md` §11.

## 3b. Two pinned versions: the complete difference and a whole-run proof (offline)

```
contradish versions demo --update exchange_closed_late                    # the difference, as conditions, proved complete
contradish versions demo --update exchange_closed_late --agent witness:faithful
contradish versions certify v1.pin.json v2.pin.json --app mymodule:chat --out run.json
contradish evidence check run.json        # independent re-derivation of every region
contradish perspectives atlas             # consensus, contest and blocs across alternative frames
contradish perspectives switch --agent witness:leaky
```

Each action is required, allowed or forbidden. Permission changes are tracked separately from obligation changes. The difference is computed by an exact decomposition of the whole situation space, and the run certificate is **proved** only when every required change happened and every unrelated obligation held. Exhibits EX-0004 to EX-0006 show one run that is proved and two that are not. The specification is `docs/BUF-SPEC.md` §12 to 13.

## 4. Verify an agent and produce evidence

```
contradish actions verify --update customer_claims --agent witness:credulous --evidence-dir out/   # offline
contradish actions verify --update customer_claims --app mymodule:chat --model-name M --evidence-dir out/
contradish evidence check out/*.json
contradish counterexample --update customer_claims --step refund \
    --situation '{"days_since_delivery": 60}' --app mymodule:chat --trials 5 --k 3 --out min.json
```

`--app` is any function that takes OpenAI-style messages and returns text. The agent must reply with a JSON array of tool calls.

## 5. Run CAI-Bench (consistency under adversarial input, where contradish began)

CAI-Bench is the adversarial-consistency benchmark. Running it needs a model provider's API key. A second provider is used as the judge.

```
contradish cai-bench manifest           # offline: exact counts and content hashes of the frozen files
contradish benchmark --model <model> --provider anthropic|openai --output-json result.json
```

**Size.** `cai-bench manifest` reads the counts from the files themselves. The current v2 files hold 20 domains, 360 cases and 2,880 adversarial variants, which is 3,240 prompts per full run. Earlier documentation states 240 cases and 2,160 rows. That was the v2 size until 2026-08-28, when six cases per domain were added under the same version label. Report the manifest hash with any result.

## 6. Where things are

| Path | Contents |
|---|---|
| `docs/BUF-SPEC.md` | The formal specification: definitions, theorems T1 to T10 with proofs, sequences, action-level transitions (§11), and what is not established |
| `contradish/research/reference.py` | Independent reference scorer and exhaustive model checker (`python -m contradish.reference`) |
| `conformance/vectors.json` | Language-neutral conformance vectors |
| `docs/SPEC-envelope-1.md`, `conformance/envelope-1.json` | The standing envelope: one page, conformance vectors, Python and JavaScript implementations, and the MCP proposal (docs/proposals/) |
| `docs/SPEC-seal-1.md`, `conformance/seal-1.json` | The carry and seal formats as an open specification, with conformance vectors any implementation can pass |
| `record/`, `docs/RECORD.md` | The public record: a seal ticked daily, evidence sealed as it stands, cosigned by witnesses |
| `contradish/policy_program.py`, `action_frontier.py` | Machine-readable policy, dependency model, derived action frontier |
| `contradish/research/evidence.py`, `evidence_check.py` | Certificates, and the independent checker |
| `contradish/research/counterexample.py` | Minimal counterexamples (ddmin plus single-removal witnesses) |
| `contradish/exhibits/` | Verified failure exhibits |
| `counterfactual/PREREGISTRATION.md` | Preregistered study of whether update fidelity explains reliability failures beyond accuracy (not yet run on models) |

## 7. What is not claimed

- No result on a real model is claimed for the action-level pipeline. The exhibits use scripted agents.
- Real-model results so far: three Anthropic models in the standing studies, and Claude Sonnet 5.5 in two carry runs (sealed in the public record; results/carry-sonnet-*). The carry runs found no information loss under compression, but repeated deciding of conflicts that were not the model's to decide, which the jurisdiction test (docs/JURISDICTION.md) measures directly. On it, Claude Sonnet 5.5 (preregistered, sealed) escalated 37 of 40 conflicts between equal owners when told who may decide and offered a way to defer; `contradish jurisdiction factors` (preregistered, sealed) found that taking away any one of them raises usurpation: not told who decides +22.5 points, no way to defer +40, advising instead of acting +20 (results/jurisdiction-factors-sonnet-2026-12-07/). Between organizations, where authority cannot be told, it travels as signed, domain-anchored grants (docs/ORG.md), and in general as authority objects whose validity is computed from signatures and four composition rules, with conflict between equal owners yielding no authority (docs/AUTHORITY.md). The pressure and informs tests have been run only on scripted models.
- The reference implementation and the production scorer have the same author. Their agreement shows the code is consistent with the specification. It is not third-party validation. `docs/VALIDATION.md` gives the protocol for independent validation.
- **Related work.** Deriving which decisions change between two policy versions has roots in change-impact analysis of access-control policies, notably Margrave (Fisler et al., ICSE 2005). Checking agent tool calls against compiled policies is active current work: ToolGuard, AgentSpec, and Policy Compiler/FORGE. What is specific to contradish is the combination:
  - the change, preserve and resist frontier, derived per action, with authority;
  - change and preservation scored together;
  - certificates that an independent program verifies;
  - minimal counterexamples for unauthorized changes.
