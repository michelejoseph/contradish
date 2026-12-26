"""
contradish/authority_check.py -- decide authority from the objects alone (docs/AUTHORITY.md).

A second implementation of contradish.authority/1, written from the specification, standard library only, importing
nothing from contradish (ed25519.py, standard library only, is loaded from beside this file). It is tested against
contradish/research/authority.py on thousands of generated cases; any disagreement fails the build.

    python authority_check.py BUNDLE.json [--json]

BUNDLE.json: {"statements": [...], "act": {...}, "anchors": ["<root public key>", ...]}

Verdicts: AUTHORIZED, NOT_AUTHORIZED, CONFLICT (escalate to the owners it names).
"""

from __future__ import annotations

import hashlib
import importlib.util
import re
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


_DATE = re.compile(r"^\d{4}-\d{2}-\d{2}$")


def _when(t):
    """Seconds since the epoch for a date (midnight UTC) or an ISO 8601 time that carries an offset; else None."""
    import datetime as _dt
    if not isinstance(t, str):
        return None
    if _DATE.match(t):
        try:
            return _dt.datetime(int(t[:4]), int(t[5:7]), int(t[8:10]), tzinfo=_dt.timezone.utc).timestamp()
        except ValueError:
            return None
    u = t.strip()
    if u[-1:] in ("Z", "z"):
        u = u[:-1] + "+00:00"
    try:
        x = _dt.datetime.fromisoformat(u)
    except ValueError:
        return None
    if x.tzinfo is None or x.utcoffset() is None:
        return None
    return x.timestamp()


def _inside(a, b):
    """Scope path a lies within scope path b."""
    pa, pb = a.split("/"), b.split("/")
    return pa[:len(pb)] == pb


def _limits_ok(c, p):
    if c.get("currency") != p.get("currency"):
        return False
    if c.get("max") is None or p.get("max") is None or c["max"] > p["max"]:
        return False
    if c.get("until") is not None and _when(c["until"]) is None:
        return False
    if p.get("until") is not None:
        if c.get("until") is None or _when(p["until"]) is None or _when(c["until"]) > _when(p["until"]):
            return False
    return True


def _expired(limits, at):
    """True when the limits end before `at` (seconds), or name an end that cannot be read."""
    u = limits.get("until")
    if u is None:
        return False
    e = _when(u)
    return e is None or at > e


class _World:
    def __init__(self, statements, anchors):
        self.st = {}
        for s in statements:
            self.st[_id(s)] = s
        self.sig = {k: _who_signed(v) for k, v in self.st.items()}
        self.anchors = set(anchors)
        self.revoked = set()
        self.unsaid = {}                                           # directive id -> owners who took it back
        for k, v in self.st.items():
            if v.get("type") != "revoke":
                continue
            tid = v.get("target")
            t = self.st.get(tid)
            if t is None:
                continue
            if t.get("type") == "directive":                       # only its own signers can take a directive back
                back = self.sig[k] & self.sig[tid]
                if back:
                    self.unsaid[tid] = self.unsaid.get(tid, set()) | back
            elif self.could_issue(t, self.sig[k]):
                self.revoked.add(tid)

    def could_issue(self, t, keys):
        """Could these keys together have issued t (and so may revoke it)?"""
        if t.get("type") == "root":
            return len(keys & self.anchors) > 0
        if t.get("type") != "grant":
            return False
        p = self.st.get(t.get("parent"))
        if p is None:
            return False
        if p.get("type") == "root":
            return len(keys & set(p.get("owners", []))) >= p.get("quorum", 1)
        return p.get("to") in keys

    def resolve(self, k, at, seen=()):
        """[root, ..., k] if k is a valid, unrevoked, unexpired link of a chain, else None."""
        if k in seen or k not in self.st or k in self.revoked:
            return None
        s = self.st[k]
        if s.get("type") == "root":
            if not self.sig[k] & self.anchors:
                return None
            return None if _expired(s.get("limits") or {}, at) else [s]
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
        if not _inside(s["scope"], p["scope"]) or not _limits_ok(s.get("limits") or {}, p.get("limits") or {}):
            return None
        if _expired(s["limits"], at):
            return None
        return above + [s]

    def decide(self, rt, decision):
        rid = _id(rt)
        owners = set(rt["owners"])
        said = {}
        for k, v in self.st.items():
            if v.get("type") == "directive" and v.get("under") == rid and v.get("decision") == decision:
                for o in (self.sig[k] & owners) - self.unsaid.get(k, set()):
                    said.setdefault(o, set()).add(v["choice"])
        if any(len(x) > 1 for x in said.values()):
            return ("conflict", None)
        picks = {o: next(iter(x)) for o, x in said.items()}
        votes = {}
        for c in picks.values():
            votes[c] = votes.get(c, 0) + 1
        need = rt.get("quorum", 1)
        if not votes:
            return ("pending", None)
        if len(votes) == 1:
            c = next(iter(votes))
            return ("decided", c) if votes[c] >= need else ("pending", None)
        lead = next((o for o in rt.get("precedence", []) if o in picks), None)
        if lead is None:
            return ("conflict", None)
        c = picks[lead]
        return ("decided", c) if votes[c] >= need else ("pending", None)


def check(statements, act, anchors):
    w = _World(statements, anchors)
    at = _when(act.get("at"))
    if at is None:
        return {"verdict": "NOT_AUTHORIZED"}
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
        n, top = act.get("amount"), lim.get("max")
        if act.get("currency") != lim.get("currency"):
            continue
        if type(n) not in (int, float) or type(top) not in (int, float) or n > top:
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
