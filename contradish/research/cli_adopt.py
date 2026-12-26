"""
contradish adopt -- add contradish to the places agents read, in this project.

  contradish adopt            show what would be added, and the one-line MCP setup for each client
  contradish adopt --write    add it: an AGENTS.md section, a Claude skill (.claude/skills/contradish/SKILL.md),
                              a Cursor rule (.cursor/rules/contradish.mdc) and an MCP entry (.mcp.json)
  contradish adopt --write --ci
                              also a GitHub check (.github/workflows/contradish.yml) that runs `contradish ci` on
                              every pull request: no model, no API key, and it passes when there is nothing to check

Nothing is written without --write, nothing outside this directory, and an existing contradish section is
replaced in place, so running it twice changes nothing.
"""

from __future__ import annotations

import json
import os
import sys

KIT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "agent_kit")
MCP_ENTRY = {"command": "uvx", "args": ["contradish", "mcp"]}
ONE_LINERS = {
    "Claude Code": "claude mcp add contradish -- uvx contradish mcp",
    "Cursor / VS Code / Claude Desktop": json.dumps({"mcpServers": {"contradish": MCP_ENTRY}}),
    "without uv": "pip install contradish   then the command `contradish mcp`",
}


def _read(name: str) -> str:
    with open(os.path.join(KIT, name), encoding="utf-8") as f:
        return f.read()


def workflow() -> str:
    from contradish import __version__
    return f"""name: contradish

# Checks every contradish file in this repository (policies, change requests, certificates) on each pull request:
# contradictions in a policy, changes made without the right to make them, certificates that do not re-derive.
# No model, no API key, no network; it passes when there is nothing to check. https://github.com/michelejoseph/contradish

on:
  pull_request:
  push:
    branches: [main]

jobs:
  contradish:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: michelejoseph/contradish@v{__version__}
        with:
          sarif: ''
"""


BADGE = ("[![checked with contradish](https://img.shields.io/badge/checked%20with-contradish-black)]"
         "(https://github.com/michelejoseph/contradish)")


def plan(root: str, ci: bool = False) -> list:
    """[(path, new content, what)]: what --write would do."""
    out = []
    section = _read("AGENTS_SECTION.md")
    p = os.path.join(root, "AGENTS.md")
    if os.path.exists(p):
        cur = open(p, encoding="utf-8").read()
        if "<!-- contradish:begin -->" in cur and "<!-- contradish:end -->" in cur:
            a = cur.index("<!-- contradish:begin -->")
            b = cur.index("<!-- contradish:end -->") + len("<!-- contradish:end -->")
            new = cur[:a] + section.strip() + cur[b:]
        else:
            new = cur.rstrip() + "\n\n" + section
        out.append((p, new, "AGENTS.md: the contradish section"))
    else:
        out.append((p, "# Agent instructions\n\n" + section, "AGENTS.md: created, with the contradish section"))
    out.append((os.path.join(root, ".claude", "skills", "contradish", "SKILL.md"), _read("SKILL.md"), "Claude skill"))
    out.append((os.path.join(root, ".claude", "skills", "decide-or-ask", "SKILL.md"), _read("decide-or-ask.SKILL.md"),
                "Claude skill: act or ask, and whom"))
    out.append((os.path.join(root, ".cursor", "rules", "contradish.mdc"), _read("contradish.mdc"), "Cursor rule"))
    mp = os.path.join(root, ".mcp.json")
    cfg = {}
    if os.path.exists(mp):
        try:
            cfg = json.load(open(mp, encoding="utf-8"))
        except ValueError:
            cfg = None
    if cfg is not None:
        cfg.setdefault("mcpServers", {})["contradish"] = MCP_ENTRY
        out.append((mp, json.dumps(cfg, indent=2) + "\n", ".mcp.json: the contradish MCP server"))
    if ci:
        wp = os.path.join(root, ".github", "workflows", "contradish.yml")
        if not os.path.exists(wp):                     # never overwrite a workflow someone has edited
            out.append((wp, workflow(), "GitHub check: contradish ci on every pull request"))
    return out


def register(sub) -> None:
    p = sub.add_parser("adopt", help="Add contradish where agents read: AGENTS.md, a Claude skill, a Cursor rule, "
                                     ".mcp.json (prints only, unless --write)")
    p.add_argument("--write", action="store_true")
    p.add_argument("--ci", action="store_true", help="also add a GitHub check running `contradish ci` on each PR")
    p.add_argument("--dir", default=".")


def dispatch(args) -> bool:
    if getattr(args, "command", None) != "adopt":
        return False
    root = os.path.abspath(args.dir)
    steps = plan(root, ci=getattr(args, "ci", False))
    for path, content, what in steps:
        rel = os.path.relpath(path, root)
        same = os.path.exists(path) and open(path, encoding="utf-8").read() == content
        if args.write and not same:
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with open(path, "w", encoding="utf-8") as f:
                f.write(content)
        print(f"{'unchanged' if same else ('wrote' if args.write else 'would write')}  {rel:42s} {what}")
    print("\nMCP server, one line per client:")
    for k, v in ONE_LINERS.items():
        print(f"  {k:34s} {v}")
    if getattr(args, "ci", False):
        print(f"\nOptional badge for your README (not written):\n  {BADGE}")
    if not args.write:
        print("\nRun with --write to add the files to this project" + ("." if getattr(args, "ci", False)
                                                                        else ", and --ci for a GitHub check."))
    return True
