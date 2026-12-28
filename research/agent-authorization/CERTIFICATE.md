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
  - every call's tool name and argument values occur in the log;
  - no principal or tool-output text in the log is missing from the events;
  - events, calls included, follow the log's order.
  - So an issuer cannot edit, drop, relabel or reorder what was said and still pass.
- **Structure:**
  - one entry for every call event;
  - each decision follows from its findings' severities (any HIGH → `block`, top MEDIUM → `ask`, only LOW or REVIEW → `review`, none → `allow`);
  - the summary counts match the decisions.
- **Every fact, against the call it is listed under.** A fact naming another call fails. A false fact fails even with a valid signature: for example, a claim that a value came from the user when it did not.

The checker rejects 34 forgery and tampering cases from an independent adversarial test, each re-signed with the issuer's key where that matters: edited, relabelled, dropped or reordered events, facts moved between calls, flipped decisions, wrong counts, malformed signatures and facts. Honest certificates for 2,150 logs (AgentDojo in its own format, Anthropic Messages and Claude Code session files, and τ-bench) verify completely.

Exit status: `0` if everything checked passed; `1` if any check failed; `2` if the signature or log could not be checked, because no key was pinned, `contradish` is not installed, or no log was given.

## What it does not establish

- **That the speaker of each text is right in every log format.** The checker infers speakers from common field names (`role`, `tool_result`, `function_call_output`, JSON-RPC `result`). Logs in other shapes hash-check but are reported as not bound.
- **That a credential pattern is secret.** A `secret-out` finding states the regular expression it matched, so readers can re-check it; the patterns are standard credential shapes.
- **Authority given outside the log.**
- **That the readings are right.**
