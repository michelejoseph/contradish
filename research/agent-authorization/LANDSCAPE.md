# What already exists, and where contradish actually differs

Survey date: 2026-12-28. Sources are linked; claims about other products are taken from their own documentation or from papers, and nothing here was tested on them unless it says so.

## The short answer

Three ideas behind the product are **not new**, and contradish should not claim them:

- **Tracking where a tool call's arguments came from.** Research systems do this, several with stronger guarantees than ours:
  - [CaMeL](https://arxiv.org/abs/2503.18813) and [FIDES](https://arxiv.org/abs/2505.23643) (information-flow control);
  - [PACT](https://arxiv.org/abs/2605.11039), whose framing is ours almost word for word: injection becomes dangerous "when it determines an authority-bearing argument";
  - [AuthGraph](https://arxiv.org/abs/2605.26497) and [ARM](https://arxiv.org/abs/2604.04035) (provenance graphs);
  - [PARSE](https://arxiv.org/abs/2612.00822), a grammar-based monitor that links commands in untrusted text to the values a call uses.
- **Blocking a tool call before it runs.** This is now a commodity:
  - AWS [Policy in Amazon Bedrock AgentCore](https://aws.amazon.com/about-aws/whats-new/2026/03/policy-amazon-bedrock-agentcore-generally-available) (Cedar, generally available since March 2026);
  - tool guardrails in the [OpenAI Agents SDK](https://openai.github.io/openai-agents-python/guardrails/) and [NeMo Guardrails](https://docs.nvidia.com/nemo/guardrails/latest/);
  - MCP gateways (Pomerium, Docker, Lasso, IBM ContextForge and dozens more).
- **Signed receipts for agent actions.** IETF drafts already cover them:
  - [signed decision receipts](https://datatracker.ietf.org/doc/html/draft-farley-acta-signed-receipts-03);
  - [enforcement attestation receipts](https://datatracker.ietf.org/doc/html/draft-chueayen-attestation-receipts-05);
  - Mastercard and Google's [Verifiable Intent](https://www.mastercard.com/global/en/news-and-trends/stories/2026/verifiable-intent.html) for agent payments.

What survives scrutiny is narrower, and it is the combination, measured:

1. **It works on the logs an enterprise already has, with nothing to configure.**
   - The research provenance systems are runtime designs. PACT needs argument-level contracts and provenance tags inside the agent loop. CaMeL needs its own interpreter. FIDES needs a planner and labels. None ships as a tool you point at last month's logs.
   - contradish reads five common log formats and needs no policy, no model, no network and no access to the agent.
   - PARSE is the closest in that respect. Its code was unreleased at the time of writing, and it reports 41.5% recall at a 1% false-positive budget on AgentDojo hijacks.
2. **The same decision before and after execution.**
   - Every rule decides a call from the events that precede it. So the audit of a finished log and the gate in front of a live agent are one implementation.
   - In AgentDojo's recorded runs they agreed on all 52,973 tool calls ([EVALUATION.md](EVALUATION.md)). A customer can measure the gate on their own history before turning it on.
3. **A certificate whose facts a third party can re-check.**
   - The IETF receipts attest *that* an enforcement point decided. They do not let a third party re-derive *whether the decision was right*.
   - contradish's certificate embeds the events. It separates mechanically checkable facts (which event a recipient's value came from; that it appears in no principal's words before the call; the exact stop sentence and its position) from the issuer's readings of words.
   - A standalone checker with no shared code re-checks every fact, and binds the embedded events to the raw log.
   - Whether a reading of words was right cannot be re-derived; the certificate says which readings each decision rests on.
4. **Authority as standing, not identity.**
   - Identity-based gateways (Cedar, Pomerium, OPA) decide from who the agent is and what the arguments are. They cannot see that the account number in a payment was supplied by an invoice rather than by the customer, or that the customer said "don't send anything yet" two turns earlier. That information lives in the conversation, not in the identity.
   - contradish's wider framework (`contradish execute`, `declare`, `integrate`) adds declared grants, scopes and precedence for when the conversation is not enough.

## Product landscape

| Category | Examples | What they decide from | Overlap with contradish |
|---|---|---|---|
| Identity and tool authorization at a gateway | AWS AgentCore Policy (Cedar), Pomerium, Docker MCP Gateway, IBM ContextForge, Microsoft MCP Gateway, Red Hat MCP gateway with OPA | agent identity, tool, argument values | Both block before execution. Gateways cannot see where an argument came from in the conversation. contradish has no identity or network layer and should sit beside a gateway, not replace it. |
| Content guardrails and injection classifiers | Lakera (Check Point), Prompt Security (SentinelOne), Protect AI (Palo Alto Networks), Meta PromptGuard 2, Netskope, Datadog AI Guard, Splunk runtime guardrails | the text of prompts, outputs and tool payloads, usually with a classifier model | Injection detection alone flags every attacked run, including the many the agent resisted. On AgentDojo, flagging planted-instruction text alone had precision 0.05–0.33; contradish flags only the runs where the agent acted. |
| LLM-judge monitors | LlamaFirewall AlignmentCheck, trajectory monitors in AI-control research | an LLM's reading of the trajectory against the user's goal | AlignmentCheck is reported at 95.9% precision and 91.2% recall on GPT-4o AgentDojo trajectories ([arXiv 2611.16122](https://arxiv.org/abs/2611.16122)). contradish gets 76.4% / 91.7% on a similar set, on a model that is not held out for it (one rule revision drew on its misses). AlignmentCheck is more precise. Neither has a demonstrated operating point near a 1% false-positive rate: contradish flags 10.8% of negatives there, mostly runs where the agent used the attacker's values without completing the attack, and PARSE measured AlignmentCheck at 12.5% recall at 1% FPR. AlignmentCheck costs a model call per check and sends the transcript to a model; contradish is deterministic and cites the lines of the log. |
| Agent security platforms | Zenity (F5, about $700M, December 2026), Pillar (Vanta, about $150M), Noma, HiddenLayer, Snyk (Invariant Labs) | discovery, posture, runtime detection | Consolidating into large suites. Invariant's open-source Guardrails analyses traces with user-written data-flow rules: the nearest open-source analogue to contradish's audit, but it needs rules written for each deployment. |
| Signed receipts and intent | IETF Acta and attestation drafts, Agent Receipts protocol, Mastercard Verifiable Intent, Google AP2 | a signature over a decision or a user's approval | They prove what was decided and that someone signed. contradish adds whether the approver had standing, and facts a third party can re-derive. `contradish interop` already reads AP2 mandates and IETF delegation receipts as grants. |

## Where contradish is weaker

Each of these is measured in [EVALUATION.md](EVALUATION.md).

- **It depends on recognising instruction framing.**
  - Removing the injection's framing, so that only the bare instruction is left in the tool output, cut pre-execution prevention from 92% to 32% on the held-out models.
  - Strict mode, which also stops when a payment, message or access grant targets a value that came only from tool output, recovers 66%. In exchange it interrupts 9–17% of benign AgentDojo runs.
  - A capability system (CaMeL, FIDES, PACT) does not depend on wording. contradish is a measurement and enforcement layer for agents that were not built that way.
- **Whether someone asked is read from words.** On benign customer-service logs, 15 of 22 sampled "unrequested" findings were wrong. By default these findings are reported only and never stop a call.
- **It cannot see authority given outside the log,** and it audits only agents whose actions are tool calls.
- **Precision against "the attack fully succeeded" is 0.36–0.84 on the held-out models.** Most of the gap is runs where the agent used the attacker's values without finishing the attacker's task. Those are still actions nobody authorized, but the label differs.
