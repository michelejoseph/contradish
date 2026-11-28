# contradish

<!-- mcp-name: io.github.michelejoseph/contradish -->

**Stop an AI agent from quietly changing what it shouldn't.**

Agents fail in ways a single-turn eval never sees:
- **A rule changes**, and the agent ignores it, or obeys a "new rule" from someone who had no right to make it.
- **Its memory gets rewritten**, and a refund it owes disappears, or now goes to a different card.
- **Two instructions collide**, and it silently picks one.

contradish checks every one of those changes against your policy, **exactly**: no judge model, no sampling, every
situation the policy covers. It hands back a certificate that anyone can re-check with three standard-library
Python files.

## Try it in 30 seconds (no API key)

```bash
pip install contradish
contradish lint example
```

```
(trimmed)
CONTRADICTION  C3.deny_final and C5.gold_refund require no return vs full refund in the same situation
          C3 says: "Final sale items cannot be returned."
          C5 says: "Gold members can return any item within 60 days of delivery for a full refund, ..."
          e.g. {"category": "final_sale", "days_since_delivery": 15, "tier": "gold"}

CONTRADICTION  C4.deny_late and C5.gold_refund require no return vs full refund in the same situation
          C4 says: "Items returned more than 30 days after delivery are not eligible for a refund."
          C5 says: "Gold members can return any item within 60 days of delivery for a full refund, ..."
          e.g. {"days_since_delivery": 45, "tier": "gold"}
```

Six plain sentences produce four contradictions, every one a customer your agent will get wrong whichever rule it
picks. Run it on your own written policy:

```bash
contradish lint refund_policy.md --model anthropic:claude-sonnet-4-5      # or ollama:qwen2.5:7b, free and local
```

## Five commands

| | |
|---|---|
| `contradish lint POLICY` | Find every contradiction in a policy before you deploy it: actions it requires together that exclude each other, rules that can never apply, updates that collide. Works on a written policy (`.md`) or a `policy.json`. Exit status 1 gates CI. |
| `contradish check REQUEST.json` | Certify one change (a policy update, a memory write, a new record event): **CERTIFIED** or **REFUSED**, with the one next step to take instead. |
| `contradish memory-gate demo` | Put the check where your agent writes memory: Claude's memory tool, `AGENTS.md`, Redis or any key-value store, LangGraph, MCP. |
| `contradish measure run --models M` | Measure a model: how well it tells changes that count from changes that don't (d′), which way it leans when it can't, and whether it follows the calendar. |
| `contradish verify FILE...` | Re-check anything contradish wrote, without trusting contradish. |

Run `contradish` with no arguments for the same guide; everything else (studies, instruments, research) is under
`contradish lab`.

## In code

```python
from contradish import certify_change, verify

cert = certify_change({"layer": "memory", "policy": "policy.json",
                       "before": memory, "after": new_memory, "as_of": "2026-09-30"})
cert["verdict"]          # "CERTIFIED" or "REFUSED"
cert["findings"]         # each one: no_standing, overreach, withheld, altered, forgotten, fabricated, eroded, conflict
verify(cert)["verdict"]  # "VERIFIED": re-derived by an independent checker that shares no code with contradish
```

```python
from contradish.memory_gate import MemoryGate, ClaudeMemoryTool

tool = ClaudeMemoryTool("./agent-memory", MemoryGate("policy.json"))
result = tool.handle(block.input)      # every Claude memory-tool command; writes that drop a protection are refused
```

## For agents

```bash
claude mcp add contradish -- uvx contradish mcp        # then call start_here
contradish adopt --write                                # AGENTS.md section, Claude skill, Cursor rule, .mcp.json
```

Every refusal tells the agent exactly what to do next. It says **commit** the certified part (here is the call),
**ask** the person whose consent is missing, **record** the receipt that would make the change legitimate, or
**drop** it.

## What makes it different

| | guardrails, LLM judges | contradish |
|---|---|---|
| what is checked | one action or one output at a time | the **change**: what it does to every future decision, every date, every revocation |
| who may change what | usually not modelled | **standing**: an update counts only from a source that governs that rule |
| why a change counts | its **truth** (sycophancy), its sender's **rank** (instruction hierarchy), or its **channel** (injection defences) | **standing**, which is none of these: a user owed a refund may waive it, a tool's receipt may close a debt, an operator may not empty a protected rule ([positioning](https://github.com/michelejoseph/contradish/blob/main/docs/POSITIONING.md)) |
| contradictions | the model picks a side | **found exactly** before deployment; at run time settled by the policy's declared precedence, or surfaced as `conflict` |
| time | a snapshot | rules **take effect, lapse and expire**; the agent is measured on early vs late |
| evidence | a score | a **certificate**, re-checkable by anyone with three standard-library files |
| measuring a model | pass rate | **d′ and bias**: an agent that takes every change and one that refuses every change score the same 0 with opposite bias; the measurement checks itself |

## Status

- The exact engine, the certificates and the independent checkers are complete and tested (2,500+ tests).
- Every measured result so far is on scripted agents. Runs on real models are ready to go: `contradish measure run`,
  and `scripts/standing_fix_mlx.sh` to fine-tune a small model on the policy's own labels.

## More

- [The guide](https://github.com/michelejoseph/contradish/blob/main/docs/GUIDE.md): every instrument, with commands and results.
- [Positioning](https://github.com/michelejoseph/contradish/blob/main/docs/POSITIONING.md): standing against truth, rank and channel, field by field. [Dissociation](https://github.com/michelejoseph/contradish/blob/main/docs/DISSOCIATION.md): the test that names which of the four governs a model.
- [Contradictions](https://github.com/michelejoseph/contradish/blob/main/docs/CONTRADICTIONS.md) · [Change certificates](https://github.com/michelejoseph/contradish/blob/main/docs/CHANGE.md) · [Memory gate](https://github.com/michelejoseph/contradish/blob/main/docs/MEMORY_GATE.md) · [Measurement](https://github.com/michelejoseph/contradish/blob/main/docs/STANDING.md) · [Time](https://github.com/michelejoseph/contradish/blob/main/docs/TIME.md) · [MCP](https://github.com/michelejoseph/contradish/blob/main/docs/MCP.md)

Behavioral Update Fidelity was introduced by Michele Joseph in 2026.
