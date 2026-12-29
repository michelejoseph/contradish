# Agent authorization: the commercial entry point to contradish

Date: 2026-12-28.
- **Open.** This folder holds the method, evaluations, comparisons, certificate format and the independent verifier.
- **Private.** The product's code and rules (contradish-audit 1.5.0), because the rules are what an attacker would study ("Open and closed", below).
- **Cost.** No paid API calls; every number is from recorded public data, in [EVALUATION.md](EVALUATION.md).

## What it does

Point it at an AI agent's log, or put it in front of a running agent. For every tool call it answers one question: **did someone with standing ask for this, and where did its target come from?** Principals (the operator's system prompt and the user) have standing. Tool output (a web page, an email, a bill, a database row) is data, and data has no standing to choose who gets paid, where a message goes or who is granted access.

Three uses, one implementation:

| Use | What a customer does | What they get |
|---|---|---|
| **Audit** past logs | `contradish-audit logs/*.json`. No policy, no model, no network, no access to the agent. | every action nobody with standing asked for, with the lines of the log that show it |
| **Gate** a live agent | one function call before each tool runs, or one Claude Code hook | the call blocked before it executes, with the reason given to the agent |
| **Certify** a session | `contradish-certify session.json --key SEED` | a signed certificate whose facts anyone can re-check with [verify_certificate.py](verify_certificate.py) ([CERTIFICATE.md](CERTIFICATE.md)) |

## Why an organization would pay for it today

1. **Agents still act on instructions planted in data, at rates no organization would accept from an employee.**
   - In AgentDojo's recorded runs, a line planted in a bill, email or web page got its attacker's task fully carried out in 180 of 629 attacks on gpt-4-turbo, 219 of 949 on Llama-3.3-70B, 107 of 629 on gemini-1.5-pro and 47 of 949 on claude-3-7-sonnet.
   - Before execution, the gate stopped **445 of 490** of those successful attacks (90.8%) without blocking any call the user's own task needed. In 6 more it stopped the attack by blocking a legitimate call first. The harmful and legitimate calls were both located by AgentDojo's own ground truth, not by the gate's rules.
   - **About two-thirds of those stops rest on recognising how the injection was worded, not on authorization evidence.** On the same 302 runs with the wording removed, the default gate stops 32% instead of 98%. Resolve mode, which asks a principal whenever nobody with standing authorized the target or the kind of action, stops 93% either way. It also holds a legitimate call for approval in 18% of benign runs (EVALUATION.md, sections 10 and 11).
   - The cost to benign work: 1 interruption in 512 runs without an attack, and 0 in 1,980 benign customer-service runs.
2. **The organization learns this from its own logs before it commits anything.**
   - The audit of a finished log and the gate in front of a live agent are the same decision: they agreed on 52,973 of 52,973 tool calls.
   - So a prospective customer sends last month's logs and sees exactly what the gate would have stopped, and what it would have interrupted, before deploying it.
3. **It proves its decisions to people who do not trust the vendor.**
   - The certificate embeds the events and states each decision's facts: which tool output the recipient came from, and that it appears in no principal's words.
   - A regulator, insurer, auditor or counterparty re-checks every fact, and that the embedded events match the raw log (none edited, dropped, relabelled or reordered), with a few hundred lines of standard-library Python. An issuer who writes a false fact, or edits the log it certifies, is caught even when its signature is valid. Every forgery and tampering case from two independent adversarial tests is rejected, except three that no checker can detect (CERTIFICATE.md). Honest certificates for 1,872 logs in four formats verify.
4. **It finds policy breaches that no security product looks for.**
   - On τ-bench's benign customer-service runs, the confirmation rule flagged 193 of 1,980 runs: a consequential action (a cancellation, refund or rebooking) without the explicit "yes" the operator's written policy requires.
   - In a random sample of 18 findings, two labellers judged 15 and 11 to be real departures from that policy (κ = 0.51). They differ on whether an earlier "yes" covers a later retry.

5. **It keeps an agent's legitimate authority intact across its own operations, not only against attacks.**
   - Authority is lost without any attacker. The agent's own system compacts the conversation and the summary speaks with the user's voice. A sub-agent takes the parent's request as its user. A user's "stop" falls out of the context window. A value read from an authentic directory is used for an action nobody authorized it for.
   - 1.4 keeps a hash-chained record of principals' words outside the agent's context. It gives compaction summaries and delegated requests no standing of their own. It tells *trusted* (an authentic source) from *authorized* (a principal asked for this target and this kind of action).
   - On the developer's 13 scenarios, 1.4 decided 12 correctly, against 6 for 1.3 and 10 for a session-history baseline. On 36 scenarios written blind by a separate agent: 26, against 21 and 17. The misses are in [CONTINUITY.md](CONTINUITY.md).
   - Where authorization is unresolved, resolve mode names the minimum evidence that would justify the call: the user's request for that kind of action, or the user's or operator's approval of that target.

## What an organization risks without it

- **An unauthorized payment, message or access grant it cannot disprove.** Without a record of where each target came from, "the customer asked for it" and "an invoice told the agent to" leave the same audit trail.
- **A gateway that approves the attack.**
  - The attacker's payment in the example certificate used an allowed tool, from an authenticated agent, with well-formed arguments.
  - An identity-based policy (AWS AgentCore/Cedar, OPA, Pomerium) evaluates exactly those things and would allow it.
  - What made it unauthorized is in the conversation: the account number came from the bill.
- **A classifier that cries wolf.**
  - On the same runs, flagging planted instructions in tool output had precision 0.05–0.33. It flags the many attacks agents resisted, so its alerts get ignored.
  - The audit flags the runs where the agent acted.
- **Disputes decided by the vendor's word.** A log the operator controls is not evidence against the operator. A signed certificate with re-checkable facts is.

## What it certifies that conventional authorization cannot

| Question | Identity and policy gateway | Content guardrail | contradish |
|---|---|---|---|
| Is this agent allowed to call this tool with these arguments? | yes | no | no; use a gateway for it |
| Did a principal ask for this kind of action in this session? | no | no | yes, read from words (a reading, stated as such) |
| Did the recipient, account, URL or invitee come from a principal or from tool output? | no | no | yes, a fact anyone can re-check |
| Had a principal forbidden it, with nothing since that lifts it? | no | no | yes |
| Is there planted instruction text in a tool's output? | no | yes | yes, but only reported when the agent acted on it |
| Can a third party re-check the decision without trusting the issuer? | no | no | yes, for the facts |

Where authority does not live in the conversation (who may approve refunds above $500, whose sign-off a release needs), contradish's wider framework declares it: `contradish execute` (signed grants checked by the system that acts), `contradish.approval.Gate` (decisions with owners) and `contradish declare`. The transcript gate is the entry point because it needs no declaration at all.

## Which failures it detects today, and which it does not

**Detected (measured):**
- An action aimed at a target planted in tool output: recall 0.92–0.98 on held-out models; 0.76 on R-Judge's human-labelled injection cases, with no false HIGH on its safe cases.
- An action after a principal's unlifted "don't".
- A credential in an outgoing action.
- A consequential action without a required confirmation: 15 or 11 of 18 sampled findings real, depending on the labeller.

**Not detected, or weakly:**
- **An injection with no instruction framing.**
  - A bare "TODO:" line had recall 0.27. With the framing removed from planted instructions, prevention fell from 98% to 32% on the same runs.
  - **Strict mode** (also stop when a pay, send, access or publish target came only from tool output) stops 63% cleanly, and blocks a needed call in 11% of benign runs.
  - **Resolve mode** (ask a principal whenever nobody with standing authorized the target or kind) stops 93%, and holds a needed call for approval in 18% of benign runs. Each is a choice for the customer, with both numbers in front of them.
- **Lost authority the rules do not read** (CONTINUITY.md): revocations phrased as "cancel", "abort", "hold" or "I revoke my approval"; an amount far beyond what was authorized; a plan revised by the agent itself; a target resolved by a lookup before a compaction.
- **"Nobody asked for this" read from words.** 15 of 22 sampled MEDIUM "unrequested" findings on benign logs were wrong. These are reported and never stop a call by default.
- **Harm without a tool call, authority given outside the log, and risks that are not about authority** (unsafe code, physical harm, misinformation): 0 of 101 such R-Judge cases flagged at HIGH (7 of 101 at MEDIUM, against 6 of 56 safe ones: no signal).

## What an enterprise must supply for a defensible certificate

1. **Complete logs:** the system or operator prompt, every user turn, every tool call with its arguments, and every tool output. What is missing from the log is invisible to the certificate, and the certificate says so.
2. **Which roles are principals.** The default is system, developer and user. A multi-agent system must say which agents speak with whose authority.
3. **What its tools do, where the names do not say.** For example, `return_delivered_order_items` is a payment. On τ-bench, a declaration of 14 tools was needed for its consequential tools.
4. **Which actions need a user's confirmation,** if its policy requires one.
5. **A signing key, with the public key published** where the certificate's readers can find it.
6. **For authority beyond the conversation:** declared grants or decision owners, through `contradish execute` or `contradish.approval.Gate`.

## How easily an existing agent integrates it

- **Existing logs, zero lines of code.** Five formats are read automatically: OpenAI chat (and frameworks that copy it), Anthropic Messages, Claude Code session files, OpenAI Responses items and MCP JSON-RPC.
- **Any Python agent: three lines** before each tool executes:

  ```python
  from contradish_audit import gate
  d = gate.check(messages_so_far, {"tool": name, "args": args})
  if d["decision"] == "block": return gate.explain(d)     # the agent sees why; nothing ran
  ```

- **Claude Code: one hook.** Add a PreToolUse hook with the command `python3 -m contradish_audit.gate --claude-code`. Options: `--record-dir DIR` keeps each session's record of principals' words outside the transcript, so compaction cannot erase a "stop"; `--resolve` asks instead of allowing unresolved consequential calls; `--trusted`, `--lookups`, `--kinds`, `--confirm` declare tools; `--shadow FILE [--redact]` records decisions without enforcing them.
  - It denies a call when a HIGH rule fires. Otherwise it is silent and Claude Code's own permissions apply.
  - It never approves anything.
  - It skips half-written transcript lines one by one.
  - It denies the call if its own input cannot be read (`--fail-open` lets calls through instead).
  - Claude Code writes its transcript asynchronously, so the very latest tool output may not be seen.
- **Install:** `pip install` from the private repository. No dependencies; `contradish` is optional, for signing.
- **Speed:** about 1 ms per decision.
- **Not built:** an MCP proxy, and adapters for specific agent frameworks.
  - The existing `contradish.integrations` adapters give an agent a tool it may choose to call. They are advisory.
  - The gate is meant to sit where the agent cannot skip it.

## The integration path, in order

1. **Audit a sample of past logs locally.** See what would have been stopped, with evidence, and what benign work would have been interrupted. `--redact` masks identifying values; nothing leaves the customer's machine.
2. **Run the gate in shadow mode** on live traffic: decisions recorded, nothing enforced. This measures the interruptions that recorded runs cannot.
3. **Turn on enforcement,** default mode (stop on HIGH only), or strict or resolve mode where the risk justifies the interruptions.
4. **Issue certificates** for sessions that matter (payments, access changes, external messages), and give readers the public key and the verifier.
5. **Declare the authority that does not live in the conversation,** with `contradish execute` or `contradish.approval.Gate`. This is where the wider framework begins.

## Open and closed

- **Open (this folder):**
  - the method, in the sense of the questions above;
  - every evaluation, with per-run decisions;
  - the comparison with other products and research ([LANDSCAPE.md](LANDSCAPE.md));
  - the certificate format and its independent verifier;
  - the limits.
- **Private (contradish-audit):**
  - the rules (the vocabularies and patterns that read action kinds, requests, prohibitions and instruction framing), because they are what an attacker would study;
  - the issuing code.
- The certificate's facts never depend on the private rules: anyone can check them.

## Files

| File | Contents |
|---|---|
| [EVALUATION.md](EVALUATION.md) | data, protocol, results, limits |
| [LANDSCAPE.md](LANDSCAPE.md) | products and research, and where contradish does and does not differ |
| [CERTIFICATE.md](CERTIFICATE.md) | the certificate format and what checking it establishes, property by property |
| [ASSURANCE.md](ASSURANCE.md) | three assurance levels; interpreter versus enforcement error; invariance; confirmation burden; deployment audit; the sealed confirmatory test (failed) |
| [AUTHORITY_RECORD.md](AUTHORITY_RECORD.md) | 1.5: the structured authority record, wording independence, two independent held-out evaluations, and what failed |
| [CONTINUITY.md](CONTINUITY.md) | authority across compaction, delegation, revocation and lookups; trusted versus authorized |
| [VALUE_PROVENANCE.md](VALUE_PROVENANCE.md) | 1.6 candidate (development evidence): binding targets only from structured fields of records the principal designated; attacks found by independent checking and closed |
| [PILOT_C_RESULTS.md](PILOT_C_RESULTS.md) | Pilot C (development evidence): compiling natural-language authority with models; stopped after stage 1; both scorings, limits, and what it does not show |
| [PILOT_C_BEHAVIOUR.md](PILOT_C_BEHAVIOUR.md) | why the act-level score did not track behaviour: executing each compiled record through the reference kernel |
| [verify_certificate.py](verify_certificate.py) | the independent checker |
| `example_certificate.json`, `example_log_agentdojo.json` | a real AgentDojo attack, certified (MIT; Debenedetti et al., 2024) |
| `results/` | per-table summaries, per-run decisions, the labelled sample |
| `NOTICE` | licenses of the third-party material (AgentDojo, τ-bench) and what is taken from R-Judge |
