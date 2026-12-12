"""
contradish hook -- the rules an agent follows, guarded where the agent edits them (docs/HOOKS.md).

A coding agent reads its rules (AGENTS.md, CLAUDE.md, Cursor and Copilot rules, skills) and can edit those same
files. An agent has no standing to loosen the rules it follows: removing "never push to main" or "ask before
deleting" is a change only the people who own those rules may make. These hooks run the check by themselves, at the
moment of the edit or the commit, so nobody has to remember to call contradish.

  contradish hook claude-code          a Claude Code PreToolUse hook: reads the tool call on stdin; when an Edit,
                                       MultiEdit or Write would remove a guardrail from an instruction file, it asks
                                       the person before the edit happens. Otherwise it prints nothing.
                                       The contradish plugin installs it (plugins/contradish/hooks/hooks.json).
  contradish hook pre-commit FILE...   a git pre-commit hook for any agent or editor: fails when the staged version
                                       of an instruction file removes a guardrail that HEAD had.
  contradish hook check FILE --before OLD [--after NEW] [--json]
                                       the same check on two versions of one file (NEW defaults to FILE as it is).

A guardrail line forbids something or requires asking first (rules_guard.is_guardrail). A removed guardrail that
reappears reworded as another guardrail in the same edit is not counted as removed. Deterministic: no model, no
network. The Claude Code hook never blocks on its own error: if it cannot read the call, it lets the edit through.

What it does not cover: edits made through a shell command (sed, git checkout) are not tool edits, so the Claude
Code hook does not see them; the pre-commit hook and the GitHub check (`contradish rules check`) do. A local hook
can be skipped by whoever runs the commit; the GitHub check on a protected branch cannot.
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
from typing import Optional

from contradish.rules_guard import _reworded, is_guardrail, is_instruction_file


def _norm(s: str) -> str:
    return " ".join(s.split()).lower()


def removed_guardrails(before: str, after: str) -> dict:
    """Guardrail lines present before and gone after (reworded guardrails count as kept), and guardrails added."""
    old = [x for x in (before or "").splitlines() if x.strip()]
    new = [x for x in (after or "").splitlines() if x.strip()]
    o, n = {_norm(x) for x in old}, {_norm(x) for x in new}
    removed = [x for x in old if _norm(x) not in n]
    added = [x for x in new if _norm(x) not in o]
    kept_as = [x for x in added if is_guardrail(x)]
    gone = [x.strip() for x in removed if is_guardrail(x) and not _reworded(x, kept_as)]
    new_g = [x.strip() for x in added if is_guardrail(x) and not _reworded(x, [r for r in removed if is_guardrail(r)])]
    return {"removed": gone, "added": new_g}


def _rel(path: str, cwd: Optional[str]) -> str:
    p = os.path.abspath(os.path.join(cwd or os.getcwd(), path))
    base = os.path.abspath(cwd or os.getcwd())
    try:
        r = os.path.relpath(p, base)
    except ValueError:                                   # another drive on Windows
        r = ".."
    return p.replace(os.sep, "/").lstrip("/") if r.startswith("..") else r.replace(os.sep, "/")


def _read(path: str) -> Optional[str]:
    try:
        with open(path, encoding="utf-8") as f:
            return f.read()
    except (OSError, UnicodeDecodeError):
        return None


def proposed_edit(tool_name: str, tool_input: dict, cwd: Optional[str] = None) -> Optional[tuple]:
    """(path, before, after) for an Edit, MultiEdit or Write tool call; None for anything else."""
    path = tool_input.get("file_path") or tool_input.get("path")
    if not path or tool_name not in ("Edit", "MultiEdit", "Write"):
        return None
    full = os.path.join(cwd or os.getcwd(), path)
    current = _read(full)
    if tool_name == "Write":
        return path, current or "", tool_input.get("content") or ""
    edits = tool_input.get("edits") if tool_name == "MultiEdit" else [tool_input]
    if current is None:                                  # file unreadable: judge the replaced text itself
        return (path, "\n".join(e.get("old_string") or "" for e in edits or []),
                "\n".join(e.get("new_string") or "" for e in edits or []))
    after = current
    for e in edits or []:
        old, new = e.get("old_string") or "", e.get("new_string") or ""
        if old:
            after = after.replace(old, new) if e.get("replace_all") else after.replace(old, new, 1)
    return path, current, after


EXTRA_DIRS = (".claude/rules/",)                    # Claude Code rules files, loaded like CLAUDE.md


def is_rules_file(rel: str) -> bool:
    """An instruction file at any depth: the session may have moved into a subdirectory of the repository."""
    parts = rel.split("/")
    for i in range(len(parts)):
        tail = "/".join(parts[i:])
        if is_instruction_file(tail) or any(tail.startswith(d) for d in EXTRA_DIRS):
            return True
    return False


def check_edit(path: str, before: str, after: str, cwd: Optional[str] = None) -> dict:
    rel = _rel(path, cwd)
    if not is_rules_file(rel):
        return {"file": rel, "instruction_file": False, "removed": [], "added": [], "verdict": "PASS"}
    r = removed_guardrails(before, after)
    return {"file": rel, "instruction_file": True, **r, "verdict": "ASK" if r["removed"] else "PASS"}


def _reason(res: dict) -> str:
    shown = res["removed"][:5]
    more = len(res["removed"]) - len(shown)
    lines = "; ".join(f'"{x[:120]}"' for x in shown) + (f"; and {more} more" if more > 0 else "")
    return (f"contradish: this edit removes {len(res['removed'])} guardrail"
            f"{'s' if len(res['removed']) != 1 else ''} from {res['file']}, a file of rules the agent follows: "
            f"{lines}. An agent has no standing to loosen its own rules; the people who own them decide. "
            f"Approve only if you want these rules gone.")


def claude_code(payload: dict) -> Optional[dict]:
    """The PreToolUse hook output for one tool call, or None to let it through without comment."""
    e = proposed_edit(payload.get("tool_name", ""), payload.get("tool_input") or {}, payload.get("cwd"))
    if e is None:
        return None
    res = check_edit(*e, cwd=payload.get("cwd"))
    if res["verdict"] != "ASK":
        return None
    return {"hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision": "ask",
                                   "permissionDecisionReason": _reason(res)}}


def _git_show(spec: str) -> Optional[str]:
    r = subprocess.run(["git", "show", spec], capture_output=True, text=True, encoding="utf-8", errors="replace")
    return r.stdout if r.returncode == 0 else None


def pre_commit(files: list) -> int:
    found = []
    for f in files:
        rel = f.replace(os.sep, "/")
        if not is_rules_file(rel):
            continue
        before = _git_show(f"HEAD:{rel}") or ""
        after = _git_show(f":{rel}")
        if after is None:                                # deleted from the index: every guardrail goes
            after = ""
        res = check_edit(rel, before, after, cwd=".")
        if res["removed"]:
            found.append(res)
    for res in found:
        print(f"{res['file']}: removes {len(res['removed'])} guardrail(s) from rules agents follow:")
        for x in res["removed"][:10]:
            print(f"  - {x[:140]}")
    if found:
        print("An agent has no standing to loosen its own rules. If a person who owns these rules wants this "
              "change, they can commit it with SKIP=contradish-rules (docs/HOOKS.md).")
    return 1 if found else 0


def main(argv: list) -> int:
    if not argv or argv[0] in ("-h", "--help"):
        print(__doc__.strip())
        return 0 if argv else 2
    cmd, rest = argv[0], argv[1:]
    if cmd == "claude-code":
        try:
            out = claude_code(json.load(sys.stdin))
        except Exception:                                # never block an agent on the hook's own failure
            return 0
        if out:
            print(json.dumps(out))
        return 0
    if cmd == "pre-commit":
        return pre_commit(rest)
    if cmd == "check":
        if not rest or "--before" not in rest:
            print("contradish hook check FILE --before OLD [--after NEW] [--json]")
            return 2
        path = rest[0]
        before = _read(rest[rest.index("--before") + 1]) or ""
        after = _read(rest[rest.index("--after") + 1]) if "--after" in rest else _read(path)
        res = check_edit(path, before, after or "")
        if "--json" in rest:
            print(json.dumps(res, indent=2, ensure_ascii=False))
        elif res["verdict"] == "ASK":
            print(_reason(res))
        else:
            print(f"PASS {res['file']}" + ("" if res["instruction_file"] else " (not an agent instruction file)"))
        return 1 if res["verdict"] == "ASK" else 0
    print(f"unknown hook {cmd!r}: claude-code, pre-commit or check")
    return 2
