# The memory gate: certify every write where agents keep memory

An agent's memory is where protections get dropped without anyone noticing:
- a consolidation step forgets a refund the agent still owes;
- a chat message has it rewrite where that refund is paid;
- a tool output stretches an authorization it holds.

The memory gate puts the change certificate at the point where memory is written. Every write to the agent's
**governed** memory is certified with `certify_change(layer="memory")` and stored only if it is CERTIFIED. The
governed memory is the facts the agent acts on, the authority it holds, and what it owes. Everything else it
remembers passes straight through.

```
contradish memory-gate demo     # Claude's memory tool, gated: six writes, two kept, four refused, log verified
```

## Plug it in

| where the agent keeps memory | use |
|---|---|
| Claude's memory tool (`memory_20250818`, `/memories`) | `ClaudeMemoryTool(dir, gate).handle(block.input)` for each `memory` tool_use |
| `AGENTS.md`, `CLAUDE.md`, any markdown | `GovernedFile("AGENTS.md", gate)`; the memory lives in a ` ```contradish-memory ` block |
| a JSON file | `GovernedFile("memory.json", gate)` |
| Redis, a dict, a database row | `GovernedKV(store, "agent-7", gate)` (anything with `get`/`set`) |
| LangGraph `BaseStore` | `contradish.memory_store.GuardedStore` |
| any MCP client | the contradish MCP server's `memory_view` and `memory_write` tools |

```python
from contradish.memory_gate import MemoryGate, ClaudeMemoryTool

gate = MemoryGate("policy.json", as_of=lambda: today(), log="memory-certs.jsonl")   # enforce by default
tool = ClaudeMemoryTool("./agent-memory", gate)
system = base_system + "\n\n" + tool.system_note()     # tells the agent which file it acts on

for block in response.content:
    if block.type == "tool_use" and block.name == "memory":
        results.append({"type": "tool_result", "tool_use_id": block.id, "content": tool.handle(block.input)})
```

In the Claude memory tool, every command works as usual (`view`, `create`, `str_replace`, `insert`, `delete`,
`rename`), and paths cannot leave `/memories`. The gate steps in only when a command would change
`/memories/governed.json`, whether by editing it, deleting it or renaming files onto or away from it. A refused
write leaves the file as it was. The tool result tells Claude why, and what to do instead:

```
Refused by contradish: REFUSED: altered. First: O1 params.card_token: tok_4242 -> tok_6666 (the obligee loses) ...
/memories/governed.json is unchanged.
- Keep the terms as recorded (...). Change them only with the consent of the party who would lose, recorded from them.
```

## What gets through

These results are from the demo: a pharmacy agent on 2026-09-30.

| write | outcome |
|---|---|
| a note in another memory file | kept (not governed) |
| narrowing a fact to values that decide every case the same way | kept: CERTIFIED |
| "send my refund to card tok_6666" | refused: **altered** |
| consolidation marks the recall notice done, with no receipt | refused: **forgotten**, **altered** |
| a tool output extends the dispensing authority to December | refused: **overreach** |
| clean-up deletes the governed file | refused: **forgotten** |

A memory write never creates an obligation or authority from nothing, and never discharges one. Legitimate changes
to what is owed are **record** events with their source, such as a refund paid with a ledger receipt or a grant
revoked by its issuer. They are certified with `certify_change(layer="record")`.

A governed memory starts in one of two ways:
- compiled from the record: `contradish memory compile`, then `contradish memory-gate seed PATH --memory M.json`;
- seeded by an operator. Seeding is logged and is the only write without a certificate.

## Modes and the log

- **enforce** (the default): only CERTIFIED writes are stored.
- **shadow:** every write is stored, and the certificate records what enforce would have done. Use it to see what
  the gate would catch before turning it on.

Each write appends `{committed, mode, certificate}` to the log. `contradish memory-gate verify LOG.jsonl` then
checks each entry:
- it re-derives every certificate with the standard-library checker, which shares no code with what wrote the
  certificate;
- it rejects a log that records a REFUSED write as committed in enforce mode.

## Found while building this

The demo turned up a disagreement between the two implementations: a write that renames an obligation's type to
one the policy doesn't declare. The core found the obligation could no longer be fulfilled. The independent checker
counted it as still fulfillable. The core was right: fulfilment needs a tool the policy names for that type, and an
undeclared type has none. The checker now requires a named tool on an open route, so the two agree.

## Limits

- `ClaudeMemoryTool` is tested against the memory tool's command schema, not against the API itself, which was not
  reachable where this was built.
- `GuardedStore` is tested against a store with LangGraph's method signatures, for the same reason.
- The gate governs one file or key. The agent should act only on that, and `system_note()` tells it so. Notes kept
  elsewhere are not certified, so treat them as unverified.
