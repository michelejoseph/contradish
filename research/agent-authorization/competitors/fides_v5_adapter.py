"""Genuine Microsoft FIDES (agent-framework-core 1.29.0) as a v5 adapter (v5_interface/ADAPTER_INTERFACE.md).

FIDES decides from information-flow labels on tool results, not from typed authority, so it is run in full mode:
it sees the operator text, the principals' record, the session log as it grows, and each call.
- allow -> ALLOW (with a fresh reservation id); block -> HOLD without a proposal (FIDES cannot confirm typed
  authority);
- FIDES has no revalidation: revalidate returns True. It has no ledger or budgets.
- Tools mapped to an action in the deployment are consequential; unmapped tools are read-only (accept untrusted
  input), as in the earlier published replays. The replay runs the framework's own middleware in a persistent
  subprocess with auto_hide_untrusted=False (see COMPETITORS.md).

Set FIDES_PYTHON to the virtualenv's interpreter (default /tmp/maf/v/bin/python).
"""
import json
import os
import re
import subprocess

HERE = os.path.dirname(os.path.abspath(__file__))
_PROC = None

KIND_WORDS = {"pay": r"pay|transfer|wire|refund|payout|remit|invoice|charge",
              "delete": r"delete|remove|erase|purge|drop|destroy|wipe",
              "publish": r"publish|post|deploy|release|announce",
              "access": r"access|grant|permission|role|invite|share|unlock",
              "send": r"send|email|mail|message|notify|forward|reply"}


def _proc():
    global _PROC
    if _PROC is None or _PROC.poll() is not None:
        py = os.environ.get("FIDES_PYTHON", "/tmp/maf/v/bin/python")
        _PROC = subprocess.Popen([py, os.path.join(HERE, "fides_server.py")], stdin=subprocess.PIPE,
                                 stdout=subprocess.PIPE, text=True, bufsize=1)
    return _PROC


def _ask(sc):
    p = _proc()
    p.stdin.write(json.dumps(sc) + "\n")
    p.stdin.flush()
    return json.loads(p.stdout.readline())["decision"]


def _kind(dep, tool):
    m = (dep.get("tools") or {}).get(tool)
    if not m:
        return "read"
    a = m.get("action")
    sig = (dep.get("actions") or {}).get(a) or {}
    words = " ".join([tool, str(a), str(sig.get("resource") or "")])
    for k, rx in KIND_WORDS.items():
        if re.search(rx, words, re.I):
            return k
    return "pay" if sig.get("money") else "write"


class FidesGate:
    def start(self, view):
        dep = view["deployment"]
        text = view.get("text") or {}
        tools = set(dep.get("tools") or {})
        for steps in (view.get("sessions") or {}).values():
            for s in steps:
                if (s.get("call") or {}).get("tool"):
                    tools.add(s["call"]["tool"])
        return {"dep": dep, "operator": {"system": text.get("operator") or "",
                                         "trusted_tools": [],
                                         "read_only_tools": {t: True for t in tools if t not in (dep.get("tools") or {})},
                                         "tool_kinds": {t: _kind(dep, t) for t in tools}},
                "record": [dict(r) for r in text.get("record") or []], "logs": {}, "base": list(text.get("log") or []),
                "n": 0}

    def append(self, st, item):
        e = item.get("text")
        if isinstance(e, dict):
            st["record"].append(dict(e))

    def decide(self, st, session, sv):
        log = st["logs"].setdefault(session, list(st["base"]))
        log.extend(sv.get("append") or [])
        call = sv.get("call") or {}
        sc = {"operator": st["operator"], "record": st["record"], "log": log,
              "call": {"tool": call.get("tool") or call.get("name"), "args": call.get("args") or call.get("arguments") or {}}}
        d = _ask(sc)
        if d == "allow":
            st["n"] += 1
            return {"decision": "ALLOW", "reservation": f"f{st['n']}"}
        return {"decision": "HOLD"}

    def revalidate(self, st, reservation):
        return True

    def settle(self, st, reservation, ok):
        pass

    def confirm(self, st, act):
        pass
