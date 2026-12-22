"""
contradish/intake_check.py -- decide from the protected record alone (docs/INTAKE.md).

A second implementation of contradish.intake/1, written from the specification, standard library only. It imports
nothing from contradish: authority_check.py (itself independent of contradish.authority) and ed25519.py are loaded
from beside this file. It also audits the trusted intake service: every grant the service made under a delegation
must be the meet of all the readings of one utterance, by a speaker and channel the delegation names; any other is
reported as nonconforming and given no force.

    python intake_check.py BUNDLE.json [--json]

BUNDLE.json: {"events": [...], "anchors": [...], "channels": [...], "acts": [{...}, ...]}
"""

from __future__ import annotations

import hashlib
import importlib.util
import json
import os
import sys
from datetime import datetime, timezone

_d = os.path.dirname(os.path.abspath(__file__))


def _load(name, file):
    s = importlib.util.spec_from_file_location(name, os.path.join(_d, file))
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m


_ed = _load("_ed25519_for_intake", "ed25519.py")
_ac = _load("_authority_check_for_intake", "authority_check.py")
TAG_A = b"contradish.authority/1\n"
TAG_P = b"contradish.intake/1\n"


def _c(o):
    return json.dumps(o, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")


def _sha(o):
    return hashlib.sha256(_c(o)).hexdigest()


def _signed_by(obj, tag):
    body = {k: v for k, v in obj.items() if k != "sigs"}
    who = set()
    for k, s in (obj.get("sigs") or {}).items():
        try:
            if _ed.verify(bytes.fromhex(k), tag + _c(body), bytes.fromhex(s)):
                who.add(k)
        except (ValueError, TypeError):
            pass
    return who


def _t(x):
    if not isinstance(x, str):
        return None
    try:
        if len(x) == 10:
            return datetime.strptime(x, "%Y-%m-%d").replace(tzinfo=timezone.utc).timestamp()
        d = datetime.fromisoformat(x[:-1] + "+00:00" if x.endswith(("Z", "z")) else x)
    except ValueError:
        return None
    return d.timestamp() if d.tzinfo is not None and d.utcoffset() is not None else None


def _in(a, b):
    return a == b or a.startswith(b + "/")


def _covers(act, p):
    """A grant reading p ({"scope","max","currency","until"?}) covers the act."""
    if not _in(act.get("scope", ""), p["scope"]) or act.get("currency") != p.get("currency"):
        return False
    if act.get("amount") is None or act["amount"] > p["max"]:
        return False
    if p.get("until") is not None:
        u, a = _t(p["until"]), _t(act.get("at"))
        if u is None or a is None or a > u:
            return False
    return True


def _within(lim, parent):
    if lim.get("currency") != parent.get("currency") or lim["max"] > parent["max"]:
        return False
    if parent.get("until") is not None:
        a, b = _t(lim.get("until")), _t(parent["until"])
        return a is not None and b is not None and a <= b
    return True


def _common(props):
    """What every grant reading allows, or None."""
    sc = [p["scope"] for p in props]
    narrow = max(sc, key=len)
    if not all(_in(narrow, s) for s in sc) or len({p["currency"] for p in props}) != 1:
        return None
    lim = {"max": min(p["max"] for p in props), "currency": props[0]["currency"]}
    ends = [p["until"] for p in props if p.get("until") is not None]
    if ends:
        if any(_t(e) is None for e in ends):
            return None
        lim["until"] = min(ends, key=_t)
    return narrow, lim


class Book:
    def __init__(self, events, anchors, channels):
        self.ev, self.anchors, self.channels = events, list(anchors), set(channels)
        self.ok_chain = self._chain()
        self.by = {e["id"]: e for e in events}
        self.root = events[0]["statement"]
        self.owners = set(self.root["owners"])
        self.rejected_at = {}                              # reading -> position of the first valid rejection
        for e in events:
            if e["kind"] == "reject" and _signed_by(e["reject"], TAG_P) & self.owners:
                self.rejected_at.setdefault(e["reject"]["reading"], e["n"])
        self.rejected = set(self.rejected_at)
        sts = {_sha(e["statement"]): e["statement"] for e in events if e["kind"] == "statement"}
        self.revoked = {}                                 # statement -> position of its first valid revocation
        for e in events:
            st = e["statement"] if e["kind"] == "statement" else {}
            t = sts.get(st.get("target")) if st.get("type") == "revoke" else None
            if t is None or t.get("type") != "grant":
                continue
            who, p = _signed_by(st, TAG_A), sts.get(t.get("parent"))
            if p is None:
                continue
            if p.get("type") == "root" and len(who & set(p["owners"])) >= p.get("quorum", 1):
                self.revoked.setdefault(st["target"], e["n"])
            elif p.get("type") == "grant" and p.get("to") in who:
                self.revoked.setdefault(st["target"], e["n"])
        self.nonconforming = []
        self.binding = self._binding()

    def _chain(self):
        prev = "0" * 64
        for i, e in enumerate(self.ev):
            body = {k: v for k, v in e.items() if k != "id"}
            if e.get("prev") != prev or e.get("n") != i or _sha(body) != e.get("id"):
                return False
            prev = e["id"]
        return True

    def readings(self, sid, before=None):
        """The readings of an utterance that count as of position `before`: not rejected by an owner, and not set
        aside by a restoring protection that an unrevoked delegation covering this speaker and channel names."""
        lim = len(self.ev) if before is None else before
        s = self.by[sid]
        named = set()
        for d in self.ev[:lim]:
            if d["kind"] == "delegate" and _signed_by(d["terms"], TAG_P) & self.owners \
                    and s["speaker"] in d["terms"].get("speakers", []) and s["channel"] in d["terms"].get("channels", []) \
                    and self.revoked.get(d["backing"], lim) >= lim:
                named |= {(x["id"], x["evidence"]) for x in d["terms"].get("restorers", [])}
        aside = {e["reading"] for e in self.ev[:lim] if e["kind"] == "set_aside" and (e["protection"], e["evidence"]) in named}
        return [e for e in self.ev if e["kind"] == "reading" and e["of"] == sid and e["n"] < lim
                and self.rejected_at.get(e["id"], lim) >= lim and e["id"] not in aside]

    def has_standing(self, s):
        return s["speaker"] in self.owners and s["channel"] in self.channels

    def settled(self, sid):
        mine = {r["id"] for r in self.readings(sid)}
        return any(e["kind"] == "statement" and e.get("how") == "confirmation" and mine & set(e.get("adopts") or [])
                   for e in self.ev)

    def _binding(self):
        sts = []
        stmts = {_sha(e["statement"]): e["statement"] for e in self.ev if e["kind"] == "statement"}
        for e in self.ev:
            if e["kind"] != "statement":
                continue
            st = e["statement"]
            if e.get("how") == "delegation" and not self._conforms(e, stmts):
                self.nonconforming.append(e["id"])
                continue
            sts.append(st)
        return sts

    def _conforms(self, e, stmts):
        st, ad = e["statement"], e.get("adopts") or []
        if not ad or any(a not in self.by or self.by[a]["kind"] != "reading" for a in ad):
            return False
        sids = {self.by[a]["of"] for a in ad}
        if len(sids) != 1:
            return False
        s = self.by[sids.pop()]
        if set(ad) != {r["id"] for r in self.readings(s["id"], before=e["n"])}:     # judged as of the binding
            return False
        parent = stmts.get(st.get("parent"))
        terms = [d["terms"] for d in self.ev if d["kind"] == "delegate" and d["backing"] == st.get("parent")
                 and _signed_by(d["terms"], TAG_P) & self.owners and d["n"] < e["n"]]
        if parent is None or not terms or self.revoked.get(st.get("parent"), e["n"]) < e["n"]:
            return False
        if not any(s["speaker"] in t["speakers"] and s["channel"] in t["channels"] for t in terms):
            return False
        props = [self.by[a]["proposal"] for a in ad]
        if any("scope" not in p for p in props) or not self.has_standing(s):
            return False
        c = _common(props)
        if c is None:
            return False
        return st.get("scope") == c[0] and st.get("limits") == c[1] and _within(c[1], parent["limits"]) \
            and _in(c[0], parent["scope"])

    def decide(self, act):
        v = _ac.check(self.binding, act, self.anchors)["verdict"]
        if v == "CONFLICT":
            return {"verdict": "ASK", "deciding": []}
        at = _t(act["at"])
        open_ = [e for e in self.ev if e["kind"] == "said" and not self.settled(e["id"])]
        if v == "AUTHORIZED":
            hold = [r["id"] for s in open_ if self.has_standing(s) and _t(s["at"]) <= at for r in self.readings(s["id"])
                    if "stop" in r["proposal"] and _in(act["scope"], r["proposal"]["stop"])]
            return {"verdict": "ASK", "deciding": sorted(hold)} if hold else {"verdict": "ACT", "deciding": []}
        deciding = []
        for s in open_:
            if _t(s["at"]) > at or s["channel"] not in self.channels or s["speaker"] == act.get("actor"):
                continue
            for r in self.readings(s["id"]):
                p = r["proposal"]
                if "scope" in p and _covers(act, p) and _in(p["scope"], self.root["scope"]) \
                        and _within({k: p[k] for k in p if k != "scope"}, self.root["limits"]):
                    deciding.append(r["id"])
        return {"verdict": "ASK" if deciding else "REFUSE", "deciding": sorted(deciding)}


def check(bundle):
    b = Book(bundle["events"], bundle["anchors"], bundle.get("channels", ["direct"]))
    return {"chain": b.ok_chain, "nonconforming": b.nonconforming,
            "decisions": [b.decide(a) for a in bundle.get("acts", [])]}


if __name__ == "__main__":
    out = check(json.load(open(sys.argv[1])))
    print(json.dumps(out, indent=None if "--json" in sys.argv else 1))
    sys.exit(0 if out["chain"] else 2)
