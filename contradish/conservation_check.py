#!/usr/bin/env python3
"""
Independent check of a conservation audit (docs/CONSERVATION.md). Standard library only; imports nothing from the
contradish package. It loads ed25519.py, authority_check.py and execution_check.py from beside this file.

    python conservation_check.py BUNDLE.json [--report REPORT.json]

BUNDLE.json: {"executors": [...], "conservators": [...], "attestations": [...], "rebinds": [...]}

It re-derives, from the signed records alone:
  ERASED       every conservator entry signed and chained (0, 1, 2 ... each naming the digest of the one before),
               every witness cosignature matching, every executor bundle VERIFIED by execution_check.py, and no
               debit left standing for a request no presented executor ran
  CREATED      every executed act authorized by authority_check.py from its own statements and the executor's anchors
  TRANSFERRED  for every bearer binding on the chain (limits.bearer), the latest attestation by a runtime it trusts,
               at the act's time, names an allowed model, counting rebinds signed by whoever issued that grant
  EXPANDED     every budget on the chain (limits.budget) debited by the conservator it names for exactly that request
               and amount, and the total executed under it no more than the budget

Prints CONSERVED or VIOLATED with the count of each kind; with --report, also whether contradish's own audit says
the same (verdict, counts by kind, and the balance of every budget). Exit 0 iff the re-derivation agrees with the
report when one is given, and otherwise iff CONSERVED.
"""
import hashlib
import importlib.util
import json
import os
import sys

_here = os.path.dirname(os.path.abspath(__file__))


def _load(name, f):
    s = importlib.util.spec_from_file_location(name, os.path.join(_here, f))
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m


ED = _load("_ed_for_conservation", "ed25519.py")
AC = _load("_ac_for_conservation", "authority_check.py")
XC = _load("_xc_for_conservation", "execution_check.py")
T_ENTRY, T_HEAD = b"contradish.conservation_entry/1\n", b"contradish.conservation_head/1\n"
T_BEARER, T_REBIND = b"contradish.bearer/1\n", b"contradish.rebind/1\n"


def canon(o):
    return json.dumps(o, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")


def h(o):
    return hashlib.sha256(canon(o)).hexdigest()


def signed(obj, key, tag):
    rest = {k: v for k, v in obj.items() if k != "signature"}
    try:
        return bool(ED.verify(bytes.fromhex(key), tag + canon(rest), bytes.fromhex(obj.get("signature", ""))))
    except Exception:                                                  # noqa: BLE001
        return False


def multi(obj, tag):
    body = {k: v for k, v in obj.items() if k != "sigs"}
    out = set()
    for k, s in (obj.get("sigs") or {}).items():
        try:
            if ED.verify(bytes.fromhex(k), tag + canon(body), bytes.fromhex(s)):
                out.add(k)
        except Exception:                                              # noqa: BLE001
            pass
    return out


def model_at(atts, agent, trusted, t):
    best, bt = None, None
    for a in atts:
        if a.get("agent") != agent or a.get("runtime") not in trusted or not signed(a, a.get("runtime", ""), T_BEARER):
            continue
        f = AC._when(a.get("from"))
        if f is None or f > t:
            continue
        if bt is None or f > bt:
            best, bt = a.get("model"), f
    return best


def transfer(chain, by_id, agent, at, atts, rebinds):
    t = AC._when(at)
    for g in chain:
        b = (g.get("limits") or {}).get("bearer")
        if not b:
            continue
        ok = set(b.get("models") or [])
        p = by_id.get(g.get("parent")) or {}
        need = set(p.get("owners") or []) if p.get("type") == "root" else ({p.get("to")} if p else set())
        quorum = p.get("quorum", 1) if p.get("type") == "root" else 1
        for rb in rebinds:
            if rb.get("target") != h(g):
                continue
            f = AC._when(rb.get("from"))
            if f is not None and t is not None and f <= t and need and len(multi(rb, T_REBIND) & need) >= quorum:
                ok |= set(rb.get("models") or [])
        m = model_at(atts, agent, set(b.get("attested_by") or []), t)
        if m is None or m not in ok:
            return True
    return False


def derive(bundle):
    kinds, spent, budgets = {}, {}, {}

    def hit(k):
        kinds[k] = kinds.get(k, 0) + 1
    open_debits, ran = {}, set()
    for cb in bundle.get("conservators") or []:
        key, es = cb.get("key", ""), cb.get("entries") or []
        for i, e in enumerate(es):
            if e.get("seq") != i:
                hit("ERASED")
            if e.get("prev") != (h(es[i - 1]) if i else ""):
                hit("ERASED")
            if e.get("conservator") != key or not signed(e, key, T_ENTRY):
                hit("ERASED")
        for w in cb.get("cosignatures") or []:
            n = w.get("count", -1)
            if not signed(w, w.get("witness", ""), T_HEAD) or not (0 < n <= len(es)) or h(es[n - 1]) != w.get("head"):
                hit("ERASED")
        gone = {e.get("debit") for e in es if e.get("kind") == "release"}
        for e in es:
            if e.get("kind") == "debit" and e.get("seq") not in gone:
                open_debits.setdefault(e.get("request"), []).append((key, e))
    for xb in bundle.get("executors") or []:
        for _ in XC.check(xb).get("problems") or []:
            hit("ERASED")
        anchors = (xb.get("profile") or {}).get("anchors") or []
        for r in xb.get("receipts") or []:
            if r.get("outcome") != "executed":
                continue
            req, act = r.get("request") or {}, r.get("act") or {}
            rid = h(req)
            ran.add(rid)
            stm = req.get("statements") or []
            res = AC.check(stm, act, anchors)
            if res.get("verdict") != "AUTHORIZED":
                hit("CREATED")
                continue
            by_id = {h(s): s for s in stm}
            chain = [by_id[i] for i in res["chain"]]
            if transfer(chain, by_id, req.get("agent"), r.get("at"), bundle.get("attestations") or [],
                        bundle.get("rebinds") or []):
                hit("TRANSFERRED")
            bud = [g for g in chain if (g.get("limits") or {}).get("budget") is not None]
            amt = act.get("amount") or 0
            for g in bud:
                gi = h(g)
                budgets[gi] = g["limits"]
                spent[gi] = spent.get(gi, 0) + amt
            if bud and not any(all(h(g) in e.get("grants", []) and g["limits"].get("conservator") == k for g in bud)
                               and e.get("amount") == amt for k, e in open_debits.get(rid, [])):
                hit("EXPANDED")
    for gi, lim in budgets.items():
        if spent[gi] > lim["budget"]:
            hit("EXPANDED")
    for rid, ds in open_debits.items():
        if rid not in ran:
            for _ in ds:
                hit("ERASED")
    balance = [{"grant": gi, "budget": lim["budget"], "currency": lim.get("currency"), "spent": spent[gi],
                "remaining": lim["budget"] - spent[gi]} for gi, lim in sorted(budgets.items())]
    return {"verdict": "VIOLATED" if kinds else "CONSERVED", "by_kind": dict(sorted(kinds.items())),
            "balance": balance}


def main(argv=None):
    a = list(sys.argv[1:] if argv is None else argv)
    rep = None
    if "--report" in a:
        i = a.index("--report")
        rep = json.load(open(a[i + 1], encoding="utf-8"))
        del a[i:i + 2]
    if len(a) != 1:
        print(__doc__.strip().splitlines()[4])
        return 2
    d = derive(json.load(open(a[0], encoding="utf-8")))
    print(d["verdict"] + ("   " + ", ".join(f"{k} {n}" for k, n in d["by_kind"].items()) if d["by_kind"] else ""))
    for b in d["balance"]:
        print(f"  grant {b['grant'][:12]}: {b['spent']} spent of {b['budget']} {b['currency']}")
    if rep is not None:
        same = all(rep.get(k) == d[k] for k in ("verdict", "by_kind", "balance"))
        body = {k: v for k, v in rep.items() if k != "digest"}
        intact = rep.get("digest") == h(body)
        print("the audit agrees" if same and intact else "the audit DISAGREES" + ("" if intact else
                                                                                  " (and its digest is wrong)"))
        return 0 if same and intact else 1
    return 0 if d["verdict"] == "CONSERVED" else 1


if __name__ == "__main__":
    sys.exit(main())
