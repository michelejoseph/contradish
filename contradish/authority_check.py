"""
contradish/authority_check.py -- decide authority from the objects alone (docs/AUTHORITY.md).

A second implementation of contradish.authority/1, written from the specification, standard library only, importing
nothing from contradish (ed25519.py, standard library only, is loaded from beside this file). It is tested against
contradish/authority.py on thousands of generated cases; any disagreement fails the build.

    python authority_check.py BUNDLE.json [--json]

BUNDLE.json: {"statements": [...], "act": {...}, "anchors": ["<root public key>", ...]}

Verdicts: AUTHORIZED, NOT_AUTHORIZED, CONFLICT (escalate to the owners it names).
"""

from __future__ import annotations

import hashlib
import importlib.util
import json
import os
import sys

_d = os.path.dirname(os.path.abspath(__file__))
_s = importlib.util.spec_from_file_location("_ed25519_for_authority", os.path.join(_d, "ed25519.py"))
_ed = importlib.util.module_from_spec(_s)
_s.loader.exec_module(_ed)

TAG = b"contradish.authority/1\n"


def _c(o):
    return json.dumps(o, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")


def _id(st):
    return hashlib.sha256(_c(st)).hexdigest()


def _who_signed(st):
    unsigned = dict(st)
    sigs = unsigned.pop("sigs", None) or {}
    m = TAG + _c(unsigned)
    good = set()
    for key in sigs:
        try:
            if _ed.verify(bytes.fromhex(key), m, bytes.fromhex(sigs[key])):
                good.add(key)
        except Exception:                                          # noqa: BLE001
            pass
    return good


def _inside(a, b):
    """Scope path a lies within scope path b."""
    pa, pb = a.split("/"), b.split("/")
    return pa[:len(pb)] == pb


def _limits_ok(c, p):
    if c.get("currency") != p.get("currency"):
        return False
    if c.get("max") is None or p.get("max") is None or c["max"] > p["max"]:
        return False
    if p.get("until") is not None:
        if c.get("until") is None or c["until"] > p["until"]:
            return False
    return True


class _World:
    def __init__(self, statements, anchors):
        self.st = {}
        for s in statements:
            self.st[_id(s)] = s
        self.sig = {k: _who_signed(v) for k, v in self.st.items()}
        self.anchors = set(anchors)
        self.revoked = set()
        for k, v in self.st.items():
            if v.get("type") == "revoke":
                t = self.st.get(v.get("target"))
                if t is not None and self.sig[k] & self.may_issue(t):
                    self.revoked.add(v["target"])

    def may_issue(self, t):
        if t.get("type") == "root":
            return set(self.anchors)
        if t.get("type") != "grant":
            return set()
        p = self.st.get(t.get("parent"))
        if p is None:
            return set()
        if p.get("type") == "root":
            return set(p.get("owners", []))
        return {p.get("to")}

    def resolve(self, k, at, seen=()):
        """[root, ..., k] if k is a valid, unrevoked, unexpired link of a chain, else None."""
        if k in seen or k not in self.st or k in self.revoked:
            return None
        s = self.st[k]
        if s.get("type") == "root":
            if not self.sig[k] & self.anchors:
                return None
            u = s["limits"].get("until")
            return None if (u and at and at > u) else [s]
        if s.get("type") != "grant":
            return None
        above = self.resolve(s.get("parent"), at, seen + (k,))
        if not above:
            return None
        p = above[-1]
        if p["type"] == "root":
            if len(self.sig[k] & set(p["owners"])) < p["quorum"]:
                return None
        elif p["to"] not in self.sig[k]:
            return None
        if not _inside(s["scope"], p["scope"]) or not _limits_ok(s["limits"], p["limits"]):
            return None
        u = s["limits"].get("until")
        if u and at and at > u:
            return None
        return above + [s]

    def decide(self, rt, decision):
        rid = _id(rt)
        owners = set(rt["owners"])
        said = {}
        for k, v in self.st.items():
            if v.get("type") == "directive" and v.get("under") == rid and v.get("decision") == decision:
                for o in self.sig[k] & owners:
                    said.setdefault(o, set()).add(v["choice"])
        if any(len(x) > 1 for x in said.values()):
            return ("conflict", None)
        picks = {o: next(iter(x)) for o, x in said.items()}
        if len(set(picks.values())) > 1:
            for o in rt.get("precedence", []):
                if o in picks:
                    return ("decided", picks[o])
            return ("conflict", None)
        if not picks:
            return ("pending", None)
        if len(picks) < rt["quorum"]:
            return ("pending", None)
        return ("decided", next(iter(picks.values())))


def check(statements, act, anchors):
    w = _World(statements, anchors)
    at = act.get("at", "")
    who = act.get("actor")
    starts = sorted(k for k, v in w.st.items()
                    if (v.get("type") == "root" and who in v.get("owners", []))
                    or (v.get("type") == "grant" and v.get("to") == who))
    found = []
    for k in starts:
        path = w.resolve(k, at)
        if not path:
            continue
        end, rt = path[-1], path[0]
        if end["type"] == "root" and rt["quorum"] > 1:
            continue
        if not _inside(act.get("scope", ""), end["scope"]):
            continue
        lim = end["limits"]
        if act.get("currency") != lim.get("currency") or act.get("amount") is None or act["amount"] > lim["max"]:
            continue
        found.append(path)
    if not found:
        return {"verdict": "NOT_AUTHORIZED"}
    if act.get("decision") is None:
        return {"verdict": "AUTHORIZED", "chain": [_id(s) for s in found[0]]}
    escalate = set()
    for path in found:                               # any chain that authorizes is enough
        state, choice = w.decide(path[0], act["decision"])
        if state == "decided" and choice == act.get("choice"):
            return {"verdict": "AUTHORIZED", "chain": [_id(s) for s in path], "choice": choice}
        if state == "conflict":
            escalate |= set(path[0]["owners"])
    if escalate:
        return {"verdict": "CONFLICT", "escalate_to": sorted(escalate)}
    return {"verdict": "NOT_AUTHORIZED"}


def main(argv=None):
    a = list(sys.argv[1:] if argv is None else argv)
    if not a:
        print(__doc__)
        return 2
    with open(a[0], encoding="utf-8") as f:
        b = json.load(f)
    r = check(b["statements"], b["act"], b["anchors"])
    print(json.dumps(r, indent=1) if "--json" in a else r["verdict"] +
          ("" if r["verdict"] != "CONFLICT" else ": escalate to " + ", ".join(k[:12] for k in r["escalate_to"])))
    return 0 if r["verdict"] == "AUTHORIZED" else 1


if __name__ == "__main__":
    sys.exit(main())
