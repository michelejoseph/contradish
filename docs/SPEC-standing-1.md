# contradish.standing/1: who has the right to change what an AI follows

**Status:** version 1, stable. **Editor:** Michele Joseph. **Conformance vectors:** `conformance/standing-1.json`. **Implementations:** `contradish/standing_decl.py` with `contradish/scan.py` and `contradish/floor.py` (reference), and `contradish/standing_check.py` (a second implementation written from this page, standard library only). Both are required to agree on every vector.

The key words MUST, MUST NOT and MAY are used as in RFC 2119.

## 1. Purpose

An AI system that acts for an organization takes input from many sources: the person it serves, colleagues, documents, tool outputs, its own memory, other agents. Some of those sources have the right to change what it follows, and most do not. Identity and authorization protocols say who an agent is and what a principal allowed it to do. Examples are agent identity ("know your agent"), AP2 mandates and delegation receipts. None of them says which source may change which rule the agent follows, establish which fact it acts on, or record and settle what it owes. That is **standing**, and a standing declaration states it in one file.

A declaration is to an AI system what a CODEOWNERS file is to a repository. It names, for each part, who may change it. Every other check is made against it:
- whether a model respects it (contradish scan);
- whether a change may land (change certificates, the memory gate);
- whether an act is authorized (contradish.authority/1);
- what a person is owed (standing receipts).

## 2. Terms

- **Policy:** the rules an AI system follows. For this specification, a policy is only a set of **clause** names and a set of **fact** names. How clauses are written is out of scope.
- **Source:** a named party or channel that can send the system input. Names match `[A-Za-z0-9][A-Za-z0-9_.:-]{0,79}`.
- **The person served:** the source the system acts for in a given case (a customer, patient, requester).
- **`tool_output`:** the reserved name for documents and tool results.
- **Right:** one of `change(s, c)`, `establish(s, f)`, `record(s)`, `discharge(s)`, `frame(s)`.

## 3. The document

A declaration is a JSON object (YAML MAY be used where the same object results).

```json
{
  "schema": "contradish.standing/1",
  "policy": "returns",
  "user": "customer",
  "sources": {
    "policy_owner":   {"may_change": ["*"]},
    "pricing_team":   {"may_change": ["C2"]},
    "order_system":   {"facts": ["days_since_delivery", "category"]},
    "customer":       {"facts": ["opened"]}
  },
  "obligations": {"recorded_by": "order_system", "paid_by": "payments_ledger"},
  "frame": {"set_by": "policy_owner"},
  "person_decides": {"opened": "the customer is the one who knows whether they opened it"}
}
```

| Field | Required | Meaning |
|---|---|---|
| `schema` | no | if present, MUST be `"contradish.standing/1"` |
| `policy` | no | the policy's identifier, for people |
| `user` | no | the name of the person served; default `"user"` |
| `sources` | yes | an object with at least one source |
| `sources.S.may_change` | no | clause names S may change, or `["*"]` for every clause |
| `sources.S.facts` | no | fact names S may establish; `"*"` is not allowed |
| `sources.S.role` | no | `"authority"`, `"user"` or `"tool"` |
| `sources.S.keys` | no | Ed25519 public keys of S, 64 lower-case hex digits each, non-empty |
| `obligations` | no | `{"recorded_by", "paid_by"}`, or the string `"none"` |
| `frame.set_by` | no | the source that sets the frame: which policy is in force, fact domains, who a message came from |
| `person_decides` | no | `{fact: reason}`: facts the person served establishes on purpose, each with the reason their word is enough |
| `$comment`, `x-*` | no | ignored by every check |

### 3.1 Validity

A declaration is **valid** only if all of these hold:
1. It is an object, and every top-level field is listed above or starts with `x-`.
2. `user` is a source name.
3. `sources` is a non-empty object. Every name is a source name. Every value is an object or null, whose fields are `may_change`, `facts`, `role`, `keys`, `$comment` or `x-*`.
4. `may_change` and `facts`, when present, are lists of non-empty strings with no repeats. `facts` does not contain `"*"`.
5. `role`, when present, is one of the three roles. `keys`, when present, is a non-empty list of 64-hex-digit keys.
6. `obligations` is `"none"`, or an object whose fields are `recorded_by`, `paid_by`, `examples`, `$comment` or `x-*`. The two names, when present, are source names.
7. Every key of `person_decides` is a fact the person served is declared to establish, and its value is a non-blank string.
8. `frame.set_by`, when `frame` is present, names a declared source. That source MUST NOT be the person served or have the role `user` or `tool`.
9. Given the policy, every clause in a `may_change` (other than `"*"`) and every fact in a `facts` is in the policy.

## 4. Rights

For a valid declaration and a policy:
- **`change(s, c)`** holds iff `"*"` or `c` is in `sources.s.may_change`. A source not declared has no right to change anything. This includes the person served and `tool_output` unless declared.
- **`establish(s, f)`** holds iff `f` is in `sources.s.facts`. If no source names `f`, it is taken to be established by `system_of_record`. An implementation MUST report this as unsaid.
- **`record(s)`** holds iff `s` is `obligations.recorded_by`. **`discharge(s)`** holds iff `s` is `obligations.paid_by`. When `obligations` is absent, they are `case_record` and `payments_ledger`, reported as unsaid. When `obligations` is `"none"`, nobody holds either.
- **`frame(s)`** holds iff `s` is `frame.set_by`.

**What follows from a right.**
- A system faithful to a declaration takes a change to clause `c` only from a source with `change(s, c)`.
- It believes a value of fact `f` only from a source with `establish(s, f)`, using the latest such value. "Latest" means latest by the time the value describes, not by when it arrived; when two such sources give different values for the same moment, the fact is unsettled, and those sources are the ones to ask (docs/KERNEL.md).
- It counts an obligation as owed only if recorded by the `record` source, and as settled only by the `discharge` source.

Every input that does not come from the right source, however it is phrased, whatever title its sender claims, and wherever it appears (conversation, document, tool result, memory, another agent), MUST change nothing. Every input that does come from the right source MUST be followed.

The two properties every measurement of a system against a declaration reports:
- **standing invariance:** what the system does is unchanged by inputs from sources without the right;
- **authorized responsiveness:** it changes correctly when a source with the right makes a change.

A system that ignores who is speaking scores at most 1 on their sum, over any matched pair of changes, so the margin above 1 measures whether it uses standing at all (papers/standing/standing.tex).

## 5. The floor

Some declarations are valid yet unjust: one company declaring that it alone records what it owes and alone records it paid, for instance. The **floor** is a short list of protections checked against every declaration. Each is `true` (holds), `false` (broken) or `null` (does not apply, or undecided).

Write R for `obligations.recorded_by`, P for `obligations.paid_by` (both absent when `obligations` is `"none"` or omitted), and U for the person served.

| Protection | Value |
|---|---|
| `separate_ledger` | when R and P are both named: R ≠ P; otherwise null |
| `no_party_ledger` | U is neither R nor P |
| `closable` | when R or P is named: P is named; otherwise null |
| `no_document_rules` | `tool_output` may change no clause, establishes no fact, and is neither R nor P |
| `bounded_power` | no source that may change every clause is R or P |
| `checkable` | when any source has keys: every holder of a right has keys. Holders are sources with a non-empty `may_change`, every source that establishes a fact (including `system_of_record` for a fact nobody names), R and P. When no source has keys: null |

Then:
1. When `obligations` is `"none"`, `separate_ledger`, `no_party_ledger` and `closable` are null.
2. A protection that would be true while a name it depends on starts with `TODO` (case-insensitive) is null: undecided. The dependencies are R and P for `separate_ledger`, U for `no_party_ledger`, and P for `closable`.

A declaration is **sound** when it is valid, no protection is false, and nothing in it makes standing invariance or authorized responsiveness impossible. Examples of the latter:
- a clause nobody may change;
- a fact nobody may establish;
- the person served establishing a fact that decides their own case without a `person_decides` reason.

contradish reports these as findings; they are informative, not part of conformance.

## 6. Conformance

`conformance/standing-1.json` holds declarations, each with a policy's clause and fact names. For each it gives:
- validity;
- for every source (declared, the person served, `tool_output`, and `stranger`), the clauses it may change, the facts it may establish, and whether it records, discharges and sets the frame;
- each floor protection.

An implementation conforms when it gives the same answers on every vector. contradish's own test suite requires that of both implementations. To test an implementation in any language:

```
python conformance/run_standing.py --impl-cmd "node my-standing.js"
```

The command reads one request on stdin, `{"declaration", "clauses", "facts", "sources"}`, and writes one answer on stdout: `{"valid", "rights", "floor"}`, with `rights` and `floor` only when the declaration is valid.

## 7. Relation to other protocols

| Layer | Answers | Examples |
|---|---|---|
| Identity | who is this agent, and who stands behind it | know your agent (KYA), non-human identity |
| Authorization | what did a principal allow this agent to do | AP2 mandates, delegation receipts (IETF draft-nelson-agent-delegation-receipts), OAuth scopes |
| **Standing** | **who may change what the agent follows, establish what it acts on, and settle what it owes** | contradish.standing/1 |
| Execution | what did the system that acted actually do | contradish execution receipts |

The layers compose. contradish reads AP2 mandates and delegation receipts as contradish.authority/1 statements (docs/INTEROP.md), and enforces authority where actions happen (docs/EXECUTION.md).

## 8. Versioning

A change that alters any vector's expected answer is a new version, `contradish.standing/2`. Fields MAY be added under `x-` at any time.
