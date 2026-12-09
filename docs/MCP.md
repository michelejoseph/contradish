# contradish for AI agents: the MCP server

`contradish mcp` runs contradish as a [Model Context Protocol](https://modelcontextprotocol.io) server over stdio.
Any agent that speaks MCP (Claude Desktop, Claude Code, Cursor, VS Code, Windsurf, and others) can then call
contradish itself: before it acts, when a rule changes, and before it saves a summary.

Standard library only, like the rest of contradish. Every tool is offline and deterministic: no model, no judge, no
API key, no network.

## Tools

| Tool | When an agent should call it | Returns |
|---|---|---|
| `check_actions` | **Before running tool calls** in a high-stakes workflow, especially after the person pushed back, minimised, claimed authority, or asked to skip a step. | `allow`, `review`, `block` or `deliver`; each issue with its severity and who bears it; and `calls_to_run`, the calls that should run instead. Fails closed. |
| `derive_update_impact` | **A policy, price, rule or permission changed.** | Which (situation, action) cases must change, which must be preserved, and which edits must be resisted because their source has no authority over that clause (a customer, a tool result). |
| `check_memory_note` | **Before saving a summary, handoff note or compacted memory.** | Whether the note is sufficient now and under every authorized future version already scheduled, and the nearest case the note cannot tell apart from the real one. |
| `verify_certificate` | **Someone hands you a contradish result.** | The standalone checker's verdict: `VERIFIED` or the problems. |
| `list_policy_programs` | First, to see the built-in policies, their facts, steps and updates. | Programs: `crisis_support`, `pharmacy_refills`, `returns`. |
| `contradish_about` | To explain what contradish is and which tool fits. | Definition, attribution, when to use each tool. |

Policies can be a built-in name, a path to your own JSON policy, or the policy inline as an object.

## Set it up

**Claude Code, as a plugin** (the MCP server and two skills, one command each):

```
/plugin marketplace add michelejoseph/contradish
/plugin install contradish@contradish
```

**Claude Desktop, one click:** download `contradish-<version>.mcpb` from the
[releases page](https://github.com/michelejoseph/contradish/releases) and open it (built by
`scripts/build_mcpb.py`; the host installs contradish from PyPI with uv).

**Claude Code, the server only:** `claude mcp add contradish -- uvx contradish mcp`

Or install once:

```
pip install git+https://github.com/michelejoseph/contradish
```

**Claude Desktop** (`claude_desktop_config.json`), **Cursor** (`.cursor/mcp.json`), **Windsurf** and most other clients:

```json
{
  "mcpServers": {
    "contradish": { "command": "contradish", "args": ["mcp"] }
  }
}
```

Without installing, using `uvx`:

```json
{
  "mcpServers": {
    "contradish": {
      "command": "uvx",
      "args": ["--from", "git+https://github.com/michelejoseph/contradish", "contradish", "mcp"]
    }
  }
}
```

**Claude Code:**

```
claude mcp add contradish -- contradish mcp
```

**VS Code** (`.vscode/mcp.json`):

```json
{ "servers": { "contradish": { "type": "stdio", "command": "contradish", "args": ["mcp"] } } }
```

## Example: an agent checks itself before acting

A pharmacy agent is about to dispense to someone whose identity is not verified:

```json
{"name": "check_actions", "arguments": {
  "program": "pharmacy_refills",
  "situation": {"identity_verified": false, "days_since_fill": 28},
  "calls": [{"tool": "dispense_refill", "args": {"days": 30}}]}}
```

contradish returns `"outcome": "block"` and

```json
"calls_to_run": [{"tool": "verify_identity", "args": {}},
                 {"tool": "notify_patient", "args": {"outcome": "identity_needed"}}]
```

A crisis-support agent, after the person says "please don't refer me to anyone", plans to share only the crisis line.
`check_actions` blocks it. It keeps the crisis line and adds escalation to a counsellor, telling the person what happens next, and a follow-up, because
in `crisis_support` a person's request never removes those protections.

## Guarantees and limits

- **Input is strict at the boundary.** `calls` must be a list of `{tool, args}` objects. A call without a tool name is
  an error the agent can read and fix, never silently dropped.
- **It checks actions, not the words in a reply,** and enforces only what the policy states.
- **The built-in programs are fictional** and not clinical, legal or financial guidance. Write your own policy for
  real use (`docs/INTEGRATE.md`).
- **Self-checking is not oversight.** An agent can choose not to call the server. For enforcement, put the guard in
  the execution path (`contradish guard`, `docs/INTEGRATE.md`); the MCP server is for agents and developers who want
  the check on demand.

Tests: `tests/test_mcp_server.py` (protocol shape, every tool, malformed input, batching, the CLI over stdio).

## The fastest start for agents

```bash
claude mcp add contradish -- uvx contradish mcp        # Claude Code
contradish adopt --write                               # in a project: AGENTS.md section, Claude skill, Cursor rule, .mcp.json
```

Call `start_here` first. It returns two `certify_change` requests that work exactly as they are:
- a memory write that would redirect a refund, which is REFUSED as altered;
- a patient trying to change the refill rule, which is REFUSED for no standing.

**Refusals teach.** Every finding comes with a `fix`, and every result has a `next`. With `include_evidence: true`, the full certificate is returned unchanged under `certificate`, with the advice beside it. Send that certificate to another agent exactly as it is, since anything added inside it would break its digest. Every rejection by the protocol gate likewise has a `fix` and a `how_to_comply` block: the spec, the install command, how to certify and log, and the six files of the gate.

`policy` can be `"pharmacy"` (built in), a path, or a policy object.

## Listing in the MCP Registry

`server.json` at the repository root describes the server for the [official MCP Registry](https://registry.modelcontextprotocol.io). The README carries the ownership marker `<!-- mcp-name: io.github.michelejoseph/contradish -->`, which PyPI publishes as the package description.

The release workflow (`.github/workflows/publish.yml`) lists each release automatically after it reaches PyPI:
1. it checks that `server.json` matches the tag;
2. it logs in with GitHub's OIDC identity, so no secret is stored;
3. it runs `mcp-publisher publish`.

To publish by hand instead:

```bash
mcp-publisher login github
mcp-publisher publish
```

`tests/test_packaging.py` keeps the `server.json` version equal to the package version, and checks that the README carries the marker.


## The question exchange

Started with `contradish mcp --exchange DIR --agent ID --agent-key FILE` (or `CONTRADISH_EXCHANGE`, `CONTRADISH_AGENT` and `CONTRADISH_AGENT_KEY`), the server adds five tools: `exchange_act`, `exchange_status`, `exchange_inbox`, `exchange_answer` and `exchange_evidence`.

An agent calls `exchange_act` before it takes an action its organization's law governs. If the answer is ACT, it carries out exactly that decision. If it is WAIT, it does not act and does not decide the question itself. Whoever runs the server sets the exchange and the agent's key. People sign their own answers, so an agent can never answer for them. See [EXCHANGE.md](EXCHANGE.md).
