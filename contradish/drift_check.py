#!/usr/bin/env python3
"""
Independent checker for contradish.drift-cert/1 (docs/DRIFT.md). Standard library only; imports nothing from
contradish. Re-derives, from the certificate's own document, every decision and every grant's effective meaning, and
rejects the certificate on any disagreement or a wrong digest.

    python contradish/drift_check.py CERT.json        exit 0 iff VERIFIED

The rule it re-derives: a definition's history counts only its owners' entries. Each grant reference has a binding.
frozen keeps the meaning on the day of signing; live takes the meaning on the day of the act. consent starts from the
meaning at signing and walks every later accepted change in date order (and grantor confirmations, after same-day
changes): a change by someone with standing over the grant (its grantor, or a name it lists) replaces the meaning; a
change by anyone else can only remove from it (set intersection, the lower limit, a condition that must still hold).
An act is AUTHORIZED if some grant admits it on every reference; ESCALATE if not, but some grant's current definitions
admit it on every reference the effective meaning refuses; UNAUTHORIZED otherwise.
"""
import hashlib
import json
import sys


def sha(o):
    return hashlib.sha256(json.dumps(o, sort_keys=True, separators=(",", ":"), ensure_ascii=False,
                                     default=str).encode("utf-8")).hexdigest()


def accepted(defn):
    own = set(defn.get("owners") or [])
    rows = [(h["at"], i, h) for i, h in enumerate(defn.get("history") or [])]
    rows.sort(key=lambda r: (r[0], r[1]))
    return [h for _, _, h in rows if h.get("by") in own]


def val(doc, name, day):
    out = None
    for h in accepted(doc["definitions"][name]):
        if h["at"] <= day:
            out = h["value"]
    return out


class Role:
    def __init__(self, kind, ref):
        self.kind, self.ref = kind, ref

    def mean(self, v):
        if self.kind == "covers":
            return set(v or [])
        if self.kind == "limit":
            return v
        return v is not None and v == self.ref.get("equals")

    def meet(self, a, b):
        if self.kind == "covers":
            return a & b
        if self.kind == "limit":
            return None if (a is None or b is None) else min(a, b)
        return bool(a) and bool(b)

    def ok(self, m, act):
        if self.kind == "covers":
            return act.get("item") in m
        if self.kind == "limit":
            return m is not None and act.get("amount") is not None and act["amount"] <= m
        return bool(m)

    def out(self, m):
        return sorted(m, key=str) if self.kind == "covers" else m


def roles(g):
    r = [Role(k, g[k]) for k in ("covers", "limit") if g.get(k)]
    return r + [Role("requires", x) for x in g.get("requires") or []]


def stand(g):
    return set(g.get("standing") or []) | {g["grantor"]}


def meaning(doc, g, role, day):
    name, bind = role.ref["ref"], role.ref.get("bind", "consent")
    first, now = role.mean(val(doc, name, g["signed"])), role.mean(val(doc, name, day))
    if bind == "frozen":
        return first, now
    if bind == "live":
        return now, now
    steps = [(h["at"], 0, h["by"], h["value"], False) for h in accepted(doc["definitions"][name])
             if g["signed"] < h["at"] <= day]
    steps += [(c["at"], 1, c.get("by"), None, True) for c in g.get("confirmations") or []
              if c.get("ref") == name and g["signed"] < c["at"] <= day]
    steps.sort(key=lambda s: (s[0], s[1]))
    m = first
    for at, _, by, v, is_confirm in steps:
        if is_confirm:
            if by in stand(g):
                m = role.mean(val(doc, name, at))
        elif by in stand(g):
            m = role.mean(v)
        else:
            m = role.meet(m, role.mean(v))
    return m, now


def verdict(doc, act):
    esc = False
    for g in doc.get("grants") or []:
        if g.get("to") != act.get("actor") or g.get("act") != act.get("act") or g["signed"] > act["at"]:
            continue
        rs = roles(g)
        ms = [meaning(doc, g, r, act["at"]) for r in rs]
        miss = [(r, m) for r, m in zip(rs, ms) if not r.ok(m[0], act)]
        if not miss:
            return "AUTHORIZED"
        if all(r.ok(m[1], act) for r, m in miss):
            esc = True
    return "ESCALATE" if esc else "UNAUTHORIZED"


def main(path):
    cert = json.load(open(path, encoding="utf-8"))
    errs = []
    if cert.get("schema") != "contradish.drift-cert/1":
        errs.append("not a contradish.drift-cert/1")
    body = {k: v for k, v in cert.items() if k != "digest"}
    if sha(body) != cert.get("digest"):
        errs.append("digest does not match the certificate")
    doc = cert.get("doc") or {}
    for i, (act, d) in enumerate(zip(cert.get("acts") or [], cert.get("decisions") or [])):
        v = verdict(doc, act)
        if v != d.get("verdict"):
            errs.append(f"act {i}: certificate says {d.get('verdict')}, re-derived {v}")
    if len(cert.get("acts") or []) != len(cert.get("decisions") or []):
        errs.append("acts and decisions differ in number")
    grants = {g["id"]: g for g in doc.get("grants") or []}
    for a in cert.get("analysis") or []:
        g = grants.get(a["grant"])
        if g is None:
            errs.append(f"analysis names unknown grant {a['grant']}")
            continue
        for r, rec in zip(roles(g), a.get("references") or []):
            eff, now = meaning(doc, g, r, cert["as_of"])
            if r.out(eff) != rec.get("effective") or r.out(now) != rec.get("letter"):
                errs.append(f"grant {a['grant']} {rec.get('ref')}: effective or current meaning differs")
    if errs:
        print("REJECTED")
        for e in errs:
            print("  " + e)
        return 1
    print(f"VERIFIED  {len(cert.get('acts') or [])} decisions, {len(cert.get('analysis') or [])} grants re-derived")
    return 0


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("usage: python drift_check.py CERT.json")
        sys.exit(2)
    sys.exit(main(sys.argv[1]))
