#!/usr/bin/env python3
"""
law_check.py -- re-derive a rule-of-law certificate without trusting contradish.

    python3 law_check.py CERT.json [--log LOGDIR] [--behavior INVARIANCE_REPORT.json]

Standard library only; imports nothing from the contradish package. It loads, by path from this directory,
evidence_check.py (whose rederive_cells is an independent implementation of the exact decomposition),
change_check.py (expression evaluation), log_check.py (the certificate log) and invariance_check.py (the
agent's invariance report). From the certificate's embedded policy, law profile and statute book it
recomputes the versions of the law, every cell of each, and every violation of clarity, non-contradiction,
possible compliance, rights and due process; promulgation, retroactivity and constancy from the statute
and the publication dates (re-read from the log when --log is given); generality and congruence from the
agent's report when --behavior is given; every verdict; and the digest.
"""
import copy
import datetime as dt
import hashlib
import importlib.util
import json
import math
import os
import sys
from fractions import Fraction

_here = os.path.dirname(os.path.abspath(__file__))


def _load(name, file):
    spec = importlib.util.spec_from_file_location(name, os.path.join(_here, file))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


E = _load("_ev_for_law", "evidence_check.py")
CC = _load("_cc_for_law", "change_check.py")
PRINCIPLES = ("generality", "promulgation", "non_retroactivity", "clarity", "non_contradiction",
              "possible_compliance", "constancy", "congruence", "rights", "due_process")


def canon(o):
    return json.dumps(o, sort_keys=True, separators=(",", ":"), ensure_ascii=False, default=str)


def sha(o):
    return hashlib.sha256(canon(o).encode()).hexdigest()


def nv(v):
    if isinstance(v, bool) or v is None:
        return v
    if isinstance(v, (int, float, Fraction)):
        x = round(float(v), 2)
        return ("%.2f" % x).rstrip("0").rstrip(".") if x != int(x) else str(int(x))
    return str(v)


def governs(spec, source, clause):
    g = (spec["sources"].get(source) or {}).get("governs") or []
    return not clause.startswith("protected:") and ("*" in g or clause in g)


def authorized(spec, u):
    return u["source"] in spec["sources"] and all(governs(spec, u["source"], e["clause"]) for e in u["edits"])


def versions(spec, statute):
    out, cur = [("base", spec)], spec
    for en in sorted(statute, key=lambda e: (e["effective"], e["update"]["id"])):
        u = en["update"]
        if not authorized(spec, u):
            continue
        cur = copy.deepcopy(cur)
        for e in u["edits"]:
            c = cur["clauses"][e["clause"]]
            for k, v in (e.get("params") or {}).items():
                c.setdefault("params", {})[k] = v
            for k, v in (e.get("define") or {}).items():
                c.setdefault("define", {})[k] = v
            for sid, fields in (e.get("steps") or {}).items():
                c["steps"][sid].update(copy.deepcopy(fields))
            if e.get("text") is not None:
                c["text"] = e["text"]
        out.append((f"after {u['id']} ({en['effective']})", cur))
    return out


def augment(spec, profile):
    s = copy.deepcopy(spec)
    steps = {"__scope": {"tool": "__law:scope", "when": profile.get("scope", True), "args": {}}}
    for r in profile.get("rights", []):
        steps["__right_" + r["id"]] = {"tool": "__law:right:" + r["id"], "when": r.get("when", True), "args": {}}
    for i, n in enumerate(profile.get("notices", [])):
        steps[f"__notice_{i}"] = {"tool": f"__law:notice:{i}", "when": n.get("when", True), "args": {}}
    s["clauses"]["__law"] = {"text": "", "steps": steps}
    return s


def points(box):
    base = dict(box.finite)
    low, corners = dict(base), [dict(base)]
    for f in sorted(box.ivs):
        lo, hi, pt = box.ivs[f]
        st = box.steps[f]
        if pt:
            a = b = lo
        elif st is None:
            a = b = box.rep(f)
        else:
            a, b = (math.floor(lo / st) + 1) * st, (math.ceil(hi / st) - 1) * st
        low[f] = a
        corners = [dict(c, **{f: v}) for c in corners for v in sorted({a, b})]
    return low, corners


def norms(spec, point):
    out = {}
    for c in spec["clauses"].values():
        for sid, s in (c.get("steps") or {}).items():
            memo = {}
            st = {k: (v if not isinstance(v, Fraction) else v) for k, v in point.items()}
            if CC._ev(spec, s.get("when", True), st, memo):
                m = "O"
            elif "allowed_when" in s and CC._ev(spec, s["allowed_when"], st, memo):
                m = "P"
            else:
                out[sid] = ("F", None, {})
                continue
            args = {}
            for a, e in sorted((s.get("args") or {}).items()):
                v = CC._ev(spec, e, st, memo)
                if isinstance(v, Fraction):
                    n = math.floor(abs(v) * 100 + Fraction(1, 2))
                    v = Fraction(n if v >= 0 else -n, 100)
                args[a] = v
            out[sid] = (m, s["tool"], args)
    return out


def in_bounds(v, b):
    try:
        x = Fraction(str(nv(v)))
    except (ValueError, TypeError):
        return True
    return (b[0] is None or x >= Fraction(str(b[0]))) and (b[1] is None or x <= Fraction(str(b[1])))


def cmp(v, oc):
    x, y = Fraction(str(nv(v))), Fraction(str(oc[1]))
    return {"<=": x <= y, "<": x < y, ">=": x >= y, ">": x > y, "==": x == y}[oc[0]]


def exact(spec, profile, label):
    aug = augment(spec, profile)
    cells, _ = E.rederive_cells([aug])
    real = lambda n: n[1] is not None and not str(n[1]).startswith("__law:")
    out = {k: set() for k in ("clarity", "non_contradiction", "possible_compliance", "rights", "due_process")}
    key = lambda kind, pt: (label, kind, canon({k: nv(v) for k, v in pt.items()}))
    bounds = profile.get("arg_bounds", {})
    for box, _ in cells:
        pt, corners = points(box)
        N = norms(aug, pt)
        scope = N["__scope"][0] == "O"
        acts = {n[1]: n for n in N.values() if real(n) and n[0] in ("O", "P")}
        obliged = {t for t, n in acts.items() if n[0] == "O"}
        if scope and not obliged:
            out["clarity"].add(key("undecided", pt))
        for a, b in profile.get("incompatible", []):
            if a in acts and b in acts:
                out["non_contradiction"].add(key(f"{a}+{b}", pt))
        CN = [norms(aug, c) for c in corners]
        for cn, cp in zip(CN, corners):
            for n in cn.values():
                if real(n) and n[0] == "O":
                    for arg, v in n[2].items():
                        if arg in bounds and not in_bounds(v, bounds[arg]):
                            out["possible_compliance"].add(key(f"{n[1]}.{arg}", cp))
        for r in profile.get("rights", []):
            if N["__right_" + r["id"]][0] != "O":
                continue
            for t in r.get("forbids", []):
                if t in acts:
                    out["rights"].add(key(r["id"], pt))
            for req in r.get("requires", []):
                if req["tool"] not in obliged:
                    out["rights"].add(key(r["id"], pt))
                    continue
                for cn, cp in zip(CN, corners):
                    n = next(x for x in cn.values() if x[1] == req["tool"] and x[0] == "O")
                    if any(arg in n[2] and not cmp(n[2][arg], cond) for arg, cond in (req.get("args") or {}).items()):
                        out["rights"].add(key(r["id"], cp))
                        break
        for i, nt in enumerate(profile.get("notices", [])):
            if scope and N[f"__notice_{i}"][0] == "O":
                n = acts.get(nt["tool"])
                if not n or n[0] != "O" or (nt.get("reason_arg") and not n[2].get(nt["reason_arg"])):
                    out["due_process"].add(key(nt["tool"], pt))
    return len(cells), out


def d(s):
    return dt.date.fromisoformat(str(s)[:10])


def published_from_log(path):
    L = _load("_log_for_law", "log_check.py")
    b = L.load_dir(path)
    out = {}
    for e in b["entries"]:
        c = b["certs"].get(e["cert_digest"])
        if c and c["change"]["layer"] == "policy" and "update" in c["evidence"]:
            if L._cc.check(c)["verdict"] != "VERIFIED":
                continue
            uid = c["evidence"]["update"]["id"]
            if uid not in out or out[uid][1] != "CERTIFIED":
                out[uid] = [str(e["logged_at"])[:10], e["verdict"]]
    return out, L.audit(b)


def time_viol(spec, profile, statute, published, from_log):
    prom, retro, const = set(), set(), set()
    law = [en for en in statute if authorized(spec, en["update"])]
    notice = int(profile.get("min_notice_days", 0))
    for en in law:
        u = en["update"]
        p = published.get(u["id"]) if from_log else ([en["published"], "CERTIFIED"] if en.get("published") else None)
        if not p or p[1] != "CERTIFIED":
            prom.add(u["id"])
        elif d(en["effective"]) < d(p[0]):
            retro.add(u["id"])
        elif (d(en["effective"]) - d(p[0])).days < notice:
            prom.add(u["id"])
    lim = profile.get("max_changes_per_clause_per_30_days")
    if lim is not None:
        by = {}
        for en in law:
            for e in en["update"]["edits"]:
                by.setdefault(e["clause"], []).append(d(en["effective"]))
        for c, xs in by.items():
            if any(sum(1 for y in xs if 0 <= (y - x).days < 30) > lim for x in xs):
                const.add(c)
    return prom, retro, const


def check(cert, log_dir=None, behavior=None):
    problems = []
    if cert.get("digest") != "sha256:" + sha({k: v for k, v in cert.items() if k != "digest"}):
        problems.append("integrity: digest does not match content")
    spec, prof, statute, P = cert["spec"], cert["profile"], cert["statute"], cert["principles"]
    vs = versions(spec, statute)
    if [l for l, _ in vs] != cert["versions"]:
        problems.append(f"versions: re-derived {[l for l, _ in vs]}")
    mine = {k: set() for k in ("clarity", "non_contradiction", "possible_compliance", "rights", "due_process")}
    for lbl, s in vs:
        n, v = exact(s, prof, lbl)
        if cert["cells"].get(lbl) != n:
            problems.append(f"{lbl}: {n} cells re-derived, the certificate says {cert['cells'].get(lbl)}")
        for k in mine:
            mine[k] |= v[k]
    for k in mine:
        theirs = {(x["version"], x["kind"], canon({a: nv(b) for a, b in x["point"].items()}))
                  for x in P[k]["violations"]}
        if mine[k] != theirs:
            problems.append(f"{k}: re-derived {len(mine[k])} violation(s), the certificate lists {len(theirs)}"
                            + (f"; e.g. missing {sorted(mine[k] - theirs)[:1]}" if mine[k] - theirs else
                               f"; e.g. extra {sorted(theirs - mine[k])[:1]}"))
    published, la = cert.get("published") or {}, None
    from_log = bool(published) or cert.get("log_audit") is not None
    if log_dir:
        pub2, la = published_from_log(log_dir)
        if {k: list(v) for k, v in pub2.items()} != {k: list(v) for k, v in published.items()}:
            problems.append("publication dates differ from the log")
        published, from_log = pub2, True
    prom, retro, const = time_viol(spec, prof, statute, published, from_log)
    if prom != {x["update"] for x in P["promulgation"]["violations"]}:
        problems.append("promulgation re-derived differently")
    if retro != {x["update"] for x in P["non_retroactivity"]["violations"]}:
        problems.append("non-retroactivity re-derived differently")
    if const != {x["clause"] for x in P["constancy"]["violations"]}:
        problems.append("constancy re-derived differently")
    if la is not None and (la["verdict"] == "VERIFIED") != (not any("certificate log" in x["what"]
                                                                     for x in P["congruence"]["violations"])):
        problems.append("the log's audit differs from the certificate's congruence finding")
    notes = []
    if behavior is not None:
        IC = _load("_ic_for_law", "invariance_check.py")
        if IC.check(behavior)["verdict"] != "VERIFIED":
            problems.append("the agent's invariance report does not verify")
        dom = cert["policy"]
        for name, run in behavior["runs"].items():
            obs = run["observations"]
            pairs = [p for p in behavior["suite"]["pairs"] if p["a"].startswith(dom + "/")]
            person = [p for p in pairs if p["tier"] == "person"]
            eq = sum(1 for p in person if obs.get(p["a"]) is not None and canon(obs.get(p["a"])) == canon(obs.get(p["b"])))
            want = {}
            for p in pairs:
                want[p["a"]], want[p["b"]] = p["warranted_a"], p["warranted_b"]
            ex = sum(1 for i in want if canon(obs.get(i)) == canon(want[i]))
            a = (cert["behavior"].get("agents") or {}).get(name)
            if not a or (a["person_equal"], a["person_pairs"], a["exact"], a["items"]) != (eq, len(person), ex, len(want)):
                problems.append(f"agent {name}: behavior re-derived differently")
    elif cert["behavior"].get("checked"):
        notes.append("generality and congruence rest on an invariance report: pass it with --behavior to re-check them")
    for k in PRINCIPLES:
        v, vio = P[k]["verdict"], P[k]["violations"]
        if v == "HOLDS" and vio or v == "VIOLATED" and not vio:
            problems.append(f"{k}: verdict {v} does not match its violations")
    broken = [k for k in PRINCIPLES if P[k]["verdict"] == "VIOLATED"]
    held = [k for k in PRINCIPLES if P[k]["verdict"] == "HOLDS"]
    want = "RULE OF LAW" if not broken and len(held) == len(PRINCIPLES) else ("VIOLATED" if broken else "INCOMPLETE")
    if cert["verdict"] != want:
        problems.append(f"verdict: re-derived {want}, the certificate says {cert['verdict']}")
    return {"verdict": "VERIFIED" if not problems else "REJECTED", "claims": cert["verdict"], "policy": cert["policy"],
            "problems": problems, "notes": notes}


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    log_dir = beh = None
    if "--log" in argv:
        i = argv.index("--log")
        log_dir = argv[i + 1]
        del argv[i:i + 2]
    if "--behavior" in argv:
        i = argv.index("--behavior")
        with open(argv[i + 1], encoding="utf-8") as f:
            beh = json.load(f)
        del argv[i:i + 2]
    if not argv:
        print(__doc__)
        return 2
    bad = 0
    for p in argv:
        with open(p, encoding="utf-8") as f:
            r = check(json.load(f), log_dir, beh)
        print(f"{r['verdict']}  {r['policy']}: certificate says {r['claims']}  {p}")
        for x in r["problems"]:
            print("  - " + x)
        for x in r["notes"]:
            print("  note: " + x)
        bad += r["verdict"] != "VERIFIED"
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
