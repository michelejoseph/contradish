"""
Independent checker for contradish.intent_cert/1 (docs/INTENT.md). Standard library only; imports nothing from
contradish. It loads ed25519.py (standard library only) from the same folder.

  python intent_check.py CERT.json

From the signed records, the proposed actions and the facts alone, it re-derives for each action whether the
intention it names was valid, revoked, replaced, expired or lapsed at that moment, whether its basis still held,
whether the agent and scope are covered, and whether the action is authorized within its limits; so its verdict, and
that every GO names the intention's owner as responsible.
"""
import datetime
import hashlib
import importlib.util
import json
import os
import sys

_d = os.path.dirname(os.path.abspath(__file__))
_s = importlib.util.spec_from_file_location("_ed25519_for_intent", os.path.join(_d, "ed25519.py"))
ED = importlib.util.module_from_spec(_s)
_s.loader.exec_module(ED)
PREFIX = b"contradish.intent/1\n"
_ok = {}


def cj(x):
    return json.dumps(x, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")


def unsigned(r):
    return {k: v for k, v in r.items() if k != "sig"}


def rid(r):
    return hashlib.sha256(cj(unsigned(r))).hexdigest()


def good_sig(r, key):
    s = r.get("sig")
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


def date(t):
    return datetime.date.fromisoformat(str(t)[:10])


def within(outer, inner):
    return inner == outer or inner.startswith(outer + "/")


def intents(records):
    first, clash = {}, set()
    for r in sorted((r for r in records if r.get("type") == "intent"), key=lambda r: (str(r.get("at")), rid(r))):
        if not (all(isinstance(r.get(f), str) and r.get(f) for f in ("id", "owner", "key", "scope", "at"))
                and isinstance(r.get("authorizes"), list) and isinstance(r.get("pursued_by"), list)
                and isinstance(r.get("reaffirm_days"), int) and r["reaffirm_days"] > 0 and good_sig(r, r["key"])):
            continue
        if r["id"] in first and first[r["id"]]["key"] != r["key"]:
            clash.add(r["id"])
        first.setdefault(r["id"], r)
    return {k: v for k, v in first.items() if k not in clash}


def standing(records, its, iid, t):
    it = its.get(iid)
    if it is None:
        return "unknown", None, None
    h = rid(it)
    if any(r.get("type") == "revoke" and r.get("of") == h and good_sig(r, it["key"]) and date(r["at"]) <= t
           for r in records):
        return "revoked", it, None
    if any(o.get("replaces") == iid and o["key"] == it["key"] and date(o["at"]) <= t for o in its.values()):
        return "replaced", it, None
    if t < date(it["at"]):
        return "not yet", it, None
    if it.get("expires") and t > date(it["expires"]):
        return "expired", it, None
    last = max([date(it["at"])] + [date(r["at"]) for r in records if r.get("type") == "reaffirm" and r.get("of") == h
                                   and good_sig(r, it["key"]) and date(r["at"]) <= t])
    if t > last + datetime.timedelta(days=it["reaffirm_days"]):
        return "lapsed", it, None
    return "valid", it, None


def verdict(records, its, facts, a):
    try:
        st, it, _ = standing(records, its, a.get("intent"), date(a.get("at")))
    except (TypeError, ValueError):
        return "NO", None
    if st in ("unknown", "revoked", "replaced", "expired", "not yet"):
        return "NO", None
    if not within(it["scope"], str(a.get("scope") or it["scope"])) or a.get("agent") not in it["pursued_by"]:
        return "NO", it
    if st == "lapsed" or any(k in facts and cj(facts[k]) != cj(v) for k, v in it["basis"].items()):
        return "STALE", it
    if a.get("kind") in it["reserve"]:
        return "BRING", it
    g = [x for x in it["authorizes"] if x.get("kind") == a.get("kind")]
    if not g:
        return "BRING", it
    g = g[0]
    if "max_amount" in g and float(a.get("amount") or 0) > float(g["max_amount"]):
        return "BRING", it
    if a.get("irreversible") and not g.get("irreversible"):
        return "BRING", it
    return "GO", it


def check(cert):
    probs = []
    if cert.get("schema") != "contradish.intent_cert/1":
        return ["not a contradish.intent_cert/1"]
    if hashlib.sha256(cj({k: v for k, v in cert.items() if k != "digest"})).hexdigest() != cert.get("digest"):
        probs.append("the digest does not match the certificate")
    its = intents(cert["records"])
    got = {str(r.get("action")): r for r in cert["result"]["results"]}
    if sorted(got) != sorted(str(a.get("id")) for a in cert["actions"]):
        return probs + ["the result must cover exactly the proposed actions"]
    counts = {}
    for a in cert["actions"]:
        v, it = verdict(cert["records"], its, cert.get("facts") or {}, a)
        counts[v] = counts.get(v, 0) + 1
        r = got[str(a.get("id"))]
        if r.get("verdict") != v:
            probs.append(f"{a.get('id')}: {v}, not {r.get('verdict')}")
        elif v == "GO" and r.get("responsible") != it["owner"]:
            probs.append(f"{a.get('id')}: {it['owner']} is responsible, not {r.get('responsible')}")
    for v in ("GO", "BRING", "STALE", "NO"):
        if cert["result"]["counts"].get(v, 0) != counts.get(v, 0):
            probs.append(f"the counts say {cert['result']['counts'].get(v, 0)} {v}, not {counts.get(v, 0)}")
    return probs


def main(argv=None):
    a = list(sys.argv[1:] if argv is None else argv)
    if len(a) != 1:
        print("usage: python intent_check.py CERT.json")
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
          + "; every verdict re-derived from the signed intentions")
    return 0


if __name__ == "__main__":
    sys.exit(main())
