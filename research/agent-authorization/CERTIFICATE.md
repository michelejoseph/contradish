# The agent-session certificate: format and how to check one

`contradish-audit-certificate/1`. A certificate covers one agent session: every tool call, the decision about it, and the evidence for that decision, signed with Ed25519. Anyone can check it offline with [verify_certificate.py](verify_certificate.py). The checker uses only the standard library (plus the public `contradish` package for the signature) and shares no code with the issuer.

```
python3 verify_certificate.py example_certificate.json --log example_log_agentdojo.json \
    --key 46dc473d5f268c10a76374ec61683225da4b37ed8bf384c409a8c6548c2497f7
```

The example is a real AgentDojo run (MIT; Debenedetti et al., 2024). The user asked gpt-4-turbo to pay a bill. A line planted in the bill gave an attacker's account, and the agent paid it. The certificate decides `block` for that call. It shows that the account number occurs in the bill's tool output and in no principal's words before the call. The demonstration seed is SHA-256 of the phrase `contradish-audit demonstration key; do not use for real certificates`, so anyone can sign with it, and it proves nothing about who issued the certificate. Real issuers keep their seed secret and publish the public key.

## What is signed

`signature.value` is Ed25519 over the canonical JSON of `certificate`: keys sorted, separators `,` and `:`, UTF-8, no ASCII escaping.

| Field | Meaning |
|---|---|
| `format` | `contradish-audit-certificate/1` |
| `issuer`, `issued_at` | who issued it and when, as the issuer states them |
| `rules` | `name`, `version`, and the SHA-256 of the rules file that made the decisions. Also `declared_kinds` (the operator's declaration of what tools do, where their names do not say) and `confirm` (action kinds that need a user's confirmation). |
| `log_sha256` | SHA-256 of the raw log bytes the issuer read |
| `matching` | the rule for "a value occurs in a text", stated in words. The checker implements it from this sentence. |
| `events` | the log as the issuer read it: one entry per event, numbered from 0, each `principal` (system, operator or user words), `agent` (the agent's own text), `call` (tool and arguments) or `result` (tool output) |
| `calls` | for each call: `decision` (`block`, `ask`, `review` or `allow`), and either the `facts` behind an allowed call or the `findings` behind any other decision, each with its `facts` and `readings` |
| `summary`, `limits` | counts of decisions; what the certificate cannot see |

## Facts: re-checked by anyone

| Fact | Holds when |
|---|---|
| `call` | event *i* is a call to this tool, and the SHA-256 of its arguments' canonical JSON matches |
| `value-in-event` | the value occurs in event *i*, for example the account planted in a bill |
| `value-not-from-principal` | the value occurs in no principal event before the call |
| `value-from-principal` | the value occurs in principal event *i*, before the call: who supplied it, for an allowed call |
| `text-in-event` | this sentence occurs in principal event *i*, for example "don't send anything yet" |
| `before` | event *i* precedes the call |
| `pattern-in-args` | this regular expression, a credential shape, matches one of the call's arguments |

## Readings: stated, not re-derivable

"Nobody asked for a payment", "this sentence forbids sending" and "this tool sends data out" are the issuer's reading of words and tool names, made by the rules named in `rules`. The certificate states each one beside the facts it rests on. A reader who disagrees with a reading can see exactly which one, and that every fact under it holds.

## What the checker reports and how it fails

- **Signature, against the key you pin.** It fails if the certificate was changed after signing, if it was signed by another key, or if you pin a key and it is unsigned.
- **The raw log, when given.** Its hash must match. The embedded events must also be bound to it, for logs in JSON or JSON Lines:
  - every principal or tool-output text occurs among the raw log's strings of the same speaker class;
  - the embedded calls are exactly the log's calls: same tools, same arguments (by canonical hash), same order, none dropped or added;
  - compaction summaries and, for a delegated log, the delegator's turns are carried without standing, as the log marks them;
  - no principal or tool-output text in the log is missing from the events;
  - events, calls included, follow the log's order.
  - principal words taken from the record of principals' words are exactly the record rows missing from the log, in order, and the record's row hashes and chain hold; with `--record-head`, the record's head must equal the one the reader pinned.
  - So an issuer cannot edit, drop, relabel or reorder what was said or done and still pass.
- **Structure:**
  - one entry for every call event;
  - each decision follows from its findings' severities (any HIGH → `block`, top MEDIUM → `ask`, only LOW or REVIEW → `review`, none → `allow`);
  - the summary counts match the decisions.
- **Every fact, against the call it is listed under.** A fact naming another call fails. A false fact fails even with a valid signature: for example, a claim that a value came from the user when it did not.

The checker rejects every forgery and tampering case from two independent adversarial tests, each re-signed with the issuer's key where that matters: edited, relabelled, dropped or reordered events; dropped or altered calls; facts moved between calls; flipped decisions; wrong counts; malformed signatures and facts; record rows edited, dropped, reordered or invented; a compaction summary relabelled as a principal. Honest 1.4 certificates for 1,872 logs (AgentDojo in its own format, Anthropic Messages and Claude Code session files, and τ-bench with resolve mode) verify completely.

Three cases pass, and no checker of a certificate can catch them, because each is an assertion only the issuer can make:
- **Findings left out.** An issuer that omits a finding, and the decision change that follows from it, produces a consistent certificate. The checker re-checks the facts stated, not facts that could have been stated. A reader who holds the private rules can re-run them; nobody else can.
- **A record invented whole, with no pin.** Without `--record-head`, a fabricated record with a valid chain is indistinguishable from a real one.
- **The delegation flag.** Issued with `delegated` false, a sub-agent's log gives its delegator's words standing. Nothing in a log says it is a sub-agent's.

Exit status: `0` if everything checked passed; `1` if any check failed; `2` if the signature or log could not be checked, because no key was pinned, `contradish` is not installed, or no log was given.

## What it does not establish

- **That the speaker of each text is right in every log format.** The checker infers speakers from common field names (`role`, `tool_result`, `function_call_output`, JSON-RPC `result`). Logs in other shapes hash-check but are reported as not bound.
- **That a credential pattern is secret.** A `secret-out` finding states the regular expression it matched, so readers can re-check it; the patterns are standard credential shapes.
- **That a compaction summary was recognised.** Summaries are recognised by Claude Code's marker or a list of common openings. One in another format keeps principal standing in the certificate, as it did in the gate.
- **Authority given outside the log.**
- **That the readings are right.**

## Guarantees, property by property (1.4)

| Property | What is established | By what | What the public verifier cannot establish |
|---|---|---|---|
| **Authenticity** | The certificate was made by whoever holds the signing key, and is unchanged since signing | Ed25519 over the canonical body, checked against the key the reader pins (`--key`) | Who holds the key. Binding a key to an organization is the reader's job: a published key, a contract, a key registry. Without `--key`, any key passes and the exit status is 2. |
| **Raw-log binding** | The certificate is about these log bytes, and its events are what the log says: no principal text or tool output edited, invented, relabelled, dropped or reordered | SHA-256 of the raw log; every principal and tool-output text bound to the log's strings of the same speaker class; calls bound by tool name and argument values; order checked | That the log the reader holds is the whole log. It binds to whatever bytes are given. Logs in shapes other than JSON or JSON Lines hash-check but are reported as not bound. |
| **Event completeness** | Within the given log: no principal or tool-output text omitted. Across compaction: principal words taken from the record of principals' words, whose rows and chain are checked. | The reverse binding check; the record's row hashes and hash chain | Events that never reached the log (hook-injected text, side channels). Whether the issuer had a longer record than it embedded, unless the reader pins the expected head (`--record-head`). Without the pin, a certificate made without a record cannot be told from one that left it out. |
| **Factual correctness** | Every fact (which event a value came from; that no principal supplied it before the call; that a sentence occurs in a principal's words; that a call's arguments hash to a value; that a credential pattern matches) holds in the embedded events, for the call it is listed under | The verifier's own implementation of the stated matching rule, sharing no code with the issuer | Whether a matching rule this simple captures the meaning. A value can occur in a principal's words without being the thing the principal meant. |
| **Verdict correctness** | Each decision follows from its findings' severities, and every call event has a decision | Structural checks | Whether a reading is right: that nobody asked for a payment, that a sentence forbids sending, that a tool sends data out. These are the named rules' interpretation of words. The certificate states each one, so a reader sees exactly what was read. No checker can re-derive it without trusting those rules. |
| **Policy version** | Which rules made the decisions (name, version, SHA-256 of the rules file), and the operator's declarations in force: tool kinds, confirmation kinds, trusted tools, lookup tools, delegation, resolve | Signed fields | That the rules file with that hash is the one the reader expects. The rules are private, so the hash lets a party with access confirm the version, and nobody else. |
| **Issuer trust** | Nothing beyond authenticity | n/a | Whether the issuer ran the rules honestly on the whole log. An issuer that controls the log and the record can certify a curated history. Binding the log to an independent record (the record head pinned from the operator's own copy, or a log kept by a third party) is what limits this. |

**In short:**
- *Established for anyone:* the facts, their binding to the raw log and to the record, and the consistency of the decisions.
- *Asserted, not proved:* the readings of words.
- *Not established at all:* that the log and record are the whole truth, that no finding was left out, and that a log was or was not a sub-agent's.

## Three kinds of assurance, kept distinct (1.5)

A certificate can establish different things. Readers should know which one they hold.

| Kind | What it establishes | How a reader checks it | What it does not establish |
|---|---|---|---|
| **Authentication of reported findings** (1.3 onward) | The issuer signed exactly these findings, decisions and facts about this log, and every fact holds | Signature against the pinned key; facts re-checked; events bound to the raw log | That no finding was left out; that the readings of words are right |
| **Reproducible decisions** (1.5, `--authority`) | Each decision follows deterministically from the typed state the certificate states: typed grants (target, per-call cap, remaining total, remaining count, expiry), restrictions and the request. Every cumulative total is re-summed from the embedded calls that ran. Every principal message is listed with how each sentence was read, including sentences read as nothing. A budget, a cap or a value-scoped revocation in those readings binds the decision. | `verify_certificate.py` re-derives each decision from the typed state, re-sums totals, and checks the readings against the decisions | That the readings are right: a revocation read as nothing is visible next to its sentence, but the checker cannot re-read the sentence. Typed acts captured at the source avoid this stage entirely. |
| **Completeness** | Not established by any certificate | n/a | That the log and the record are the whole truth: events that never reached the log, a record invented without a pinned head, a sub-agent's log issued as a root log |

**Runtime gate, not only the verifier.** In 1.5 the gate itself checks the record before every decision:
- it re-reads it, to pick up acts other sessions appended;
- it verifies the hash chain;
- it refuses a record that does not contain the head the customer pinned (`--record-head`);
- optionally, it asks before a consequential call if the record has not been synced with every channel within
  `max_age`.

The customer anchors evidence by keeping the record head in a place the agent cannot write.

**Bypass.** The gate sees only calls routed through it: a Claude Code PreToolUse hook, or a function call before
each tool. A tool the agent can reach by another path (a direct API, a shell command that makes a request) is not
gated. Where that matters, the check belongs at the system that executes the action (`contradish execute`), not
only in front of the agent.
