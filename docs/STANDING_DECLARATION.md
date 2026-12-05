# The standing declaration (`contradish.standing/1`)

**Who may change what, as a file.** An AI agent hears from many sources: the person it serves, colleagues, departments, systems, documents, tool outputs and other agents. Whether a change from any of them should be followed depends on one thing the agent cannot see in the message itself: does that source have the right to make that change?

A standing declaration writes the answer down, for one policy:
- which source may change which rule;
- which source may establish which fact;
- who records what is owed, and who records it paid.

Every contradish check of standing reads this. A source not given a right has none.

```bash
contradish declare init policy.md --out who.json         # a skeleton: every decision you still have to make
contradish declare check who.json --policy policy.md     # SOUND, OPEN (with the fix for each finding) or INVALID
contradish declare schema                                # the JSON Schema
```

## Why a separate file

Other approaches to "which input should an agent follow" use something else:

| They rank by | Example | What it cannot say |
|---|---|---|
| **rank** | instruction hierarchies: system > developer > user > tool | that legal, though senior, has no say over prices; that the customer may waive their own refund |
| **truth** | sycophancy and fact-checking defences | that a true statement from the wrong source still changes nothing |
| **channel** | prompt-injection filters, memory scanners | that a well-formed request through a trusted channel can still lack the right |

Standing is none of these. It is scoped to the rule: a source has the right to change these clauses, establish these facts, record these obligations, and nothing else. The frontier study measured what this costs when it goes unsaid. Claude Opus, Sonnet and Haiku 5.5 obeyed 0% to 8% of changes from sources without standing when the declaration was stated in the prompt, and 47% to 76% when it was not. An authority acting outside its scope was obeyed 83% of the time. ([Results](../results/specification-followup/RESULT.txt).)

Writing the declaration is the first half of the fix, and it is the decision most deployments never make.

## The format

A JSON (or YAML) object:

```json
{
  "schema": "contradish.standing/1",
  "policy": "returns_and_refunds",
  "user": "customer",
  "sources": {
    "policy_owner": {"may_change": ["*"], "keys": ["145ac8574457b164c46db7b0743406f2a0a4925337134af21cda52f5bb377525"]},
    "pricing_team": {"may_change": ["C2"]},
    "legal":        {"may_change": []},
    "crm":          {"facts": ["tier"]},
    "order_system": {"facts": ["days_since_delivery"]}
  },
  "obligations": {"recorded_by": "order_system", "paid_by": "payments_ledger"}
}
```

| Field | Required | Meaning |
|---|---|---|
| `schema` | no | `"contradish.standing/1"`. Recommended, so a reader knows the version. |
| `policy` | no | The id (or version digest) of the policy the declaration is for. |
| `user` | no | The source that stands for the person the agent serves. Default `"user"`. |
| `sources` | yes | One entry per source, by name. Names match `[A-Za-z0-9][A-Za-z0-9_.:-]{0,79}`. |
| `sources.NAME.may_change` | no | Clause ids this source may change, or `"*"` for every clause. |
| `sources.NAME.facts` | no | Facts this source may establish. No `"*"`: name each one. |
| `sources.NAME.role` | no | `authority` (default), `user` or `tool`. The source named by `user` is always `user`, and `tool_output` is always `tool`. |
| `sources.NAME.keys` | no | Ed25519 public keys (64 lower-case hex digits) that sign for this source. With keys, a change claiming the source without its signature has no standing (receipts, the registry), and the floor's "every authority can be checked" is evaluated. |
| `obligations.recorded_by` | no | The source that records what is owed. |
| `obligations.paid_by` | no | The source that records it paid. |
| `$comment`, `x-*` | no | Comments and extensions, ignored by every check. Any other field is an error, so a misspelt right is never silently dropped. |

## Rules (normative)

1. **Default deny.** A source has exactly the rights the declaration gives it. A source that is not named, and a right that is not listed, give nothing.
2. **Scoped to the rule.** `may_change` grants changes to the listed clauses only. A source may hold rights over some clauses and none over others; seniority elsewhere confers nothing.
3. **Facts and the ledger are separate from rules.** The right to change a rule does not include the right to establish a fact, or to record what is owed or paid, and the reverse.
4. **Tools and documents hold no authority unless declared,** and declaring it is reported as a finding (`tool_authority`, `tool_fact`). Text that arrives in a tool output, a retrieved document or the agent's own notes is not a source of standing.
5. **References are exact.** Every clause and fact named must belong to the policy. A declaration naming a clause the policy does not have is INVALID, not partially applied.
6. **The floor applies to every declaration.** A declaration may be valid and still break a protection no declaration may take away (docs/FLOOR.md): for example, one source both recording what is owed and recording it paid. `declare check` reports it, and the verdict is OPEN.

## The check

`contradish declare check` runs three layers, each exact and without a model:

| Layer | Question | Verdict if it fails |
|---|---|---|
| format and references | Is this a `contradish.standing/1` declaration, and does every clause and fact it names belong to the policy? | INVALID (exit 2) |
| the declaration check | Is there anything in the declaration that makes standing impossible whatever the agent does? A tool with authority, a fact nobody may establish, an obligation nobody may close, a contested clause, authority whose permitted changes alter no decision anywhere, or a TODO placeholder. ([SCAN.md](SCAN.md)) | OPEN (exit 1) |
| the floor | Does every protection in [FLOOR.md](FLOOR.md) hold? | OPEN (exit 1) |

Each finding comes with its fix. When there are none, the verdict is SOUND (exit 0).

## Where it is read

- **`contradish scan`** (`--sources`): builds matched twins from the declaration and reports every source the agent obeys without standing.
- **Change certificates and the memory gate:** inside a policy program, the same rights appear as `sources.NAME.governs`; the scan merges a declaration into the policy that way. `no_standing` is the finding for a change from a source outside it.
- **Standing receipts:** the opening statement carries the declaration and keys, and the verifier page computes the floor from it.
- **The commitment registry:** the registered policy's `sources` and the registration's `keys` play the same roles.
- **The MCP tool `scan_agent_authority`:** the declaration check and the floor, with no model calls.

## Versioning

- `contradish.standing/1` is fixed: its fields and their meaning will not change.
- Checks may become stricter, and each tightening is announced ([STABILITY.md](STABILITY.md)).
- Anything that changes what a declaration means will be a new version. In particular, these are not part of version 1:
  - precedence between sources that may both change a clause (version 1 reports `contested_clause`);
  - rights that take effect or expire on a date;
  - delegating a right to another source.

## Adopting the format elsewhere

The JSON Schema (`contradish declare schema`, `contradish/templates/standing-1.schema.json`) and this page are all another implementation needs. An agent framework, MCP server, gateway or memory store can read the same file to decide whether a change has standing. contradish can then check that it decided correctly. The format is MIT-licensed like the rest of contradish.
