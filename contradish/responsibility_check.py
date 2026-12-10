"""
Independent checker for contradish.responsibility_cert/1 (docs/RESPONSIBILITY.md). Standard library only; imports
nothing from contradish. It loads ed25519.py (standard library only) from the same folder.

  python responsibility_check.py CERT.json

From the organization's root key and the signed records alone, it re-derives who is a member, which transfers were
accepted, who held each scope when each decision was taken, who was authorized to act, and so the verdict and the
accountable people for every decision. Each delegation chain the certificate shows is checked link by link.
"""
import hashlib
import importlib.util
import json
import os
import sys

_d = os.path.dirname(os.path.abspath(__file__))
_s = importlib.util.spec_from_file_location("_ed25519_for_responsibility", os.path.join(_d, "ed25519.py"))
ED = importlib.util.module_from_spec(_s)
_s.loader.exec_module(ED)

PREFIX = b"contradish.responsibility/1\n"
_ok = {}


def cj(x):
    return json.dumps(x, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")


def unsigned(r):
    return {k: v for k, v in r.items() if k != "sigs"}


def rid(r):
    return hashlib.sha256(cj(unsigned(r))).hexdigest()


def sig_ok(r, key):
    s = (r.get("sigs") or {}).get(key)
    if not isinstance(key, str) or not isinstance(s, str):
        return False
    m = PREFIX + cj(unsigned(r))
    k = (key, s, hashlib.sha256(m).digest())
    if k not in _ok:
        try:
            _ok[k] = ED.verify(bytes.fromhex(key), m, bytes.fromhex(s))
        except ValueError:
            _ok[k] = False
    return _ok[k]


def text(*xs):
    return all(isinstance(x, str) and x != "" for x in xs)


def within(outer, inner):
    return inner == outer or inner.startswith(outer + "/")


def members(root, records):
    ms = [r for r in records if r.get("type") == "member"]
    keys = {}
    for r in ms:
        if text(r.get("name"), r.get("key"), r.get("at")) and r.get("kind") == "person" and sig_ok(r, root):
            keys.setdefault(r["name"], set()).add(r["key"])
    out = {n: ("person", next(iter(k)), None) for n, k in keys.items() if len(k) == 1}
    agents = {}
    for r in sorted(ms, key=lambda r: (str(r.get("at")), rid(r))):
        if r.get("kind") != "agent" or not text(r.get("name"), r.get("key")) or not sig_ok(r, root):
            continue
        op = r.get("operator")
        if op not in out or out[op][0] != "person" or not sig_ok(r, out[op][1]):
            continue
        if r["name"] in out and out[r["name"]] != ("agent", r["key"], op):
            out.pop(r["name"], None)
            agents[r["name"]] = "conflict"
            continue
        if agents.get(r["name"]) != "conflict":
            out[r["name"]] = ("agent", r["key"], op)
    return out


def changes(root, records, who):
    """[(time, order, id, kind, record)] for assignments, accepted transfers and delegations; and pending offers."""
    by = {rid(r): r for r in records}
    first_accept = {}
    for r in records:
        if r.get("type") != "accept":
            continue
        t = by.get(r.get("transfer"))
        if not t or t.get("type") != "transfer" or not text(r.get("at")):
            continue
        rec = who.get(t.get("to"))
        if rec and rec[0] == "person" and sig_ok(r, rec[1]) and str(r["at"]) >= str(t.get("at")):
            cur = first_accept.get(rid(t))
            if cur is None or (str(r["at"]), rid(r)) < cur:
                first_accept[rid(t)] = (str(r["at"]), rid(r))
    out, pending = [], []
    for r in records:
        k = r.get("type")
        if k == "assign":
            hs = r.get("holders")
            if text(r.get("scope"), r.get("at")) and isinstance(hs, list) and hs and sig_ok(r, root) \
                    and all(who.get(h, ("",))[0] == "person" for h in hs):
                out.append((str(r["at"]), 0, rid(r), k, r))
        elif k in ("transfer", "delegate"):
            f = who.get(r.get("from"))
            if not (text(r.get("scope"), r.get("from"), r.get("to"), r.get("at")) and f and sig_ok(r, f[1])
                    and r.get("to") in who):
                continue
            if k == "delegate":
                out.append((str(r["at"]), 2, rid(r), k, r))
            elif rid(r) in first_accept:
                out.append((first_accept[rid(r)][0], 1, rid(r), k, r))
            else:
                pending.append(r)
    return sorted(out, key=lambda e: e[:3]), pending


def holders_of(table, scope):
    keys = [s for s in table if within(s, scope)]
    return set(table[max(keys, key=len)]) if keys else set()


def at_time(ch, t):
    table, dels = {}, []
    for when, _, _, k, r in ch:
        if when > t:
            break
        if k == "assign":
            table[r["scope"]] = set(r["holders"])
        elif k == "transfer":
            h = holders_of(table, r["scope"])
            if r["from"] in h:
                table[r["scope"]] = (h - {r["from"]}) | {r["to"]}
        else:
            dels.append(r)
    return table, dels


def expected(root, records):
    who = members(root, records)
    ch, pending = changes(root, records, who)
    res = {}
    for r in records:
        if r.get("type") != "decision":
            continue
        key = r.get("id")
        if not text(r.get("id"), r.get("scope"), r.get("actor"), r.get("at")):
            res.setdefault(key, []).append(("MISRECORDED", [], None))
            continue
        a = who.get(r["actor"])
        if a is None:
            res.setdefault(key, []).append(("ORPHANED", [], None))
            continue
        if not sig_ok(r, a[1]):
            res.setdefault(key, []).append(("MISRECORDED", [], None))
            continue
        table, dels = at_time(ch, str(r["at"]))
        hs = holders_of(table, r["scope"])
        reach = set(hs)
        grew = True
        while grew:
            grew = False
            for d in dels:
                if d["from"] in reach and d["to"] not in reach and within(d["scope"], r["scope"]):
                    reach.add(d["to"])
                    grew = True
        if hs and r["actor"] in reach:
            res.setdefault(key, []).append(("ACCOUNTABLE", sorted(hs), (str(r["at"]), r["scope"], dels, hs)))
        else:
            res.setdefault(key, []).append(("OUTSIDE", [a[2] if a[0] == "agent" else r["actor"]], None))
    return res, pending


def check(cert):
    probs = []
    if cert.get("schema") != "contradish.responsibility_cert/1":
        return ["not a contradish.responsibility_cert/1"]
    if hashlib.sha256(cj({k: v for k, v in cert.items() if k != "digest"})).hexdigest() != cert.get("digest"):
        probs.append("the digest does not match the certificate")
    want, pending = expected(cert["root"], cert["records"])
    got = cert["result"]["results"]
    if sorted(str(g.get("decision")) for g in got) != sorted(str(k) for k, v in want.items() for _ in v):
        return probs + ["the result must list every decision record exactly once"]
    used = {k: list(v) for k, v in want.items()}
    counts = {}
    for g in got:
        options = used.get(g.get("decision"), [])
        match = next((o for o in options if o[0] == g.get("verdict") and o[1] == g.get("accountable")), None)
        if match is None:
            exp = options[0] if options else ("?", [], None)
            probs.append(f"{g.get('decision')}: {exp[0]}, accountable {exp[1]}; not {g.get('verdict')}, "
                         f"{g.get('accountable')}")
            continue
        options.remove(match)
        counts[match[0]] = counts.get(match[0], 0) + 1
        if match[0] == "ACCOUNTABLE":                       # every link of the chain shown must be a real delegation
            _, scope, dels, hs = match[2]
            prev = None
            for step in g.get("chain") or []:
                ok = any(d["from"] == step.get("from") and d["to"] == step.get("to") and d["scope"] == step.get("scope")
                         and d["at"] == step.get("at") and within(d["scope"], scope) for d in dels)
                if not ok or (prev is None and step.get("from") not in hs) or (prev is not None and step.get("from") != prev):
                    probs.append(f"{g.get('decision')}: the delegation chain shown is not in the record")
                    break
                prev = step.get("to")
            if g.get("chain") and prev != g.get("actor"):
                probs.append(f"{g.get('decision')}: the chain shown does not end at the actor")
    for v in ("ACCOUNTABLE", "OUTSIDE", "ORPHANED", "MISRECORDED"):
        if cert["result"]["counts"].get(v, 0) != counts.get(v, 0):
            probs.append(f"the counts say {cert['result']['counts'].get(v, 0)} {v}, not {counts.get(v, 0)}")
    shown = sorted((p.get("scope"), p.get("from"), p.get("to"), p.get("at")) for p in cert["result"].get("pending", []))
    if shown != sorted((p["scope"], p["from"], p["to"], p["at"]) for p in pending):
        probs.append("the pending offers are not the transfers nobody accepted")
    return probs


def main(argv=None):
    a = list(sys.argv[1:] if argv is None else argv)
    if len(a) != 1:
        print("usage: python responsibility_check.py CERT.json")
        return 2
    with open(a[0], encoding="utf-8") as f:
        cert = json.load(f)
    probs = check(cert)
    if probs:
        print("REJECTED")
        for p in probs[:20]:
            print("  " + p)
        return 1
    c = cert["result"]["counts"]
    print("VERIFIED  " + ", ".join(f"{n} {v.lower()}" for v, n in c.items() if n)
          + "; every accountable person re-derived from the signatures")
    return 0


if __name__ == "__main__":
    sys.exit(main())
