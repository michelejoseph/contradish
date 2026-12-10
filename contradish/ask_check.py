"""
Independent checker for contradish.ask_cert/1 (docs/ASK.md). Standard library only; imports nothing from contradish.
It loads kernel_check.py, the independent state checker, from the same folder.

  python ask_check.py CERT.json

It re-derives the governed state from the law and the events, finds the open questions, runs every decision table
under every combination of answers, and checks each action's verdict, its necessary questions, and the ledger: every
question in it, whom it goes to, which actions it holds up, and what each answer would do. It also confirms, by
brute force over subsets, that no smaller set of questions would have been enough for any waiting action.
"""
import hashlib
import importlib.util
import itertools
import json
import os
import sys

_here = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location("_kc_for_ask", os.path.join(_here, "kernel_check.py"))
KC = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(KC)


def cj(o):
    return json.dumps(o, sort_keys=True, separators=(",", ":"), ensure_ascii=False, default=str)


def number(x):
    return x is not None and not isinstance(x, bool) and isinstance(x, (int, float))


def cond(spec, v, env):
    if not isinstance(spec, dict):
        return v == spec
    for op in spec:
        x = spec[op]
        if isinstance(x, dict) and list(x) == ["ref"]:
            x = env.get(x["ref"])
            if x is None:
                return False
        if op == "=":
            if v != x:
                return False
        elif op == "!=":
            if v == x:
                return False
        elif op == "in":
            if v not in x:
                return False
        elif op == "not_in":
            if v in x:
                return False
        elif op in ("<", "<=", ">", ">="):
            if not (number(v) and number(x)):
                return False
            if op == "<" and not v < x or op == "<=" and not v <= x or op == ">" and not v > x \
                    or op == ">=" and not v >= x:
                return False
        else:
            raise ValueError("unknown condition " + op)
    return True


def table(t, env):
    for rule in t.get("rules", []):
        if all(cond(spec, env.get(k), env) for k, spec in rule.get("when", {}).items()):
            return rule["then"]
    return t.get("default")


def reads_of(t):
    names = set()
    for rule in t.get("rules", []):
        for k, spec in rule.get("when", {}).items():
            names.add(k)
            if isinstance(spec, dict):
                for x in spec.values():
                    if isinstance(x, dict) and list(x) == ["ref"]:
                        names.add(x["ref"])
    return sorted(names)


def questions(law, vals):
    qs = {}
    for name, c in law["components"].items():
        if c["kind"] not in ("rule", "fact"):
            continue
        v = vals.get(name)
        if isinstance(v, dict) and v.get("unsettled") is True:
            uniq = {}
            for x in v["positions"].values():
                uniq[cj(x)] = x
            qs[name] = {"kind": "owners disagree" if c["kind"] == "rule" else "records disagree",
                        "ask": sorted(v["ask"]), "answers": [uniq[k] for k in sorted(uniq)]}
        elif v is None and (c["kind"] == "fact" or "initial" not in c):
            qs[name] = {"kind": "not yet established" if c["kind"] == "fact" else "not yet decided",
                        "ask": sorted(c["owners"]), "answers": None if c.get("values") is None else list(c["values"])}
    return qs


def outcome(t, env, names, doms):
    grid = {}
    for pick in itertools.product(*[range(len(d)) for d in doms]):
        e = dict(env)
        for n, d, j in zip(names, doms, pick):
            e[n] = d[j]
        grid[pick] = table(t, e)
    return grid


def needed(grid, doms):
    out = []
    for i, d in enumerate(doms):
        for p in grid:
            if any(cj(grid[p]) != cj(grid[p[:i] + (j,) + p[i + 1:]]) for j in range(len(d)) if j != p[i]):
                out.append(i)
                break
    return out


def determined_by(grid, doms, idxs):
    """Does fixing the questions in IDXS (to any answers) leave one decision?"""
    groups = {}
    for p, v in grid.items():
        groups.setdefault(tuple(p[i] for i in idxs), set()).add(cj(v))
    return all(len(s) == 1 for s in groups.values())


def check(cert):
    probs = []
    if cert.get("schema") != "contradish.ask_cert/1":
        probs.append("not a contradish.ask_cert/1")
    body = {k: v for k, v in cert.items() if k != "digest"}
    if hashlib.sha256(cj(body).encode("utf-8")).hexdigest() != cert.get("digest"):
        probs.append("the digest does not match the certificate")
    law, events, tables, actions = cert["law"], cert["events"], cert["tables"], cert["actions"]
    vals, _ = KC.derive(law, events)
    qs = questions(law, vals)
    env0 = {n: v for n, v in vals.items() if n not in qs and law["components"][n]["kind"] in ("rule", "fact")}
    res = cert["result"]
    if sorted(qs) != res.get("open"):
        probs.append(f"open questions: the certificate says {res.get('open')}, the law gives {sorted(qs)}")
    by_action = {r["action"]: r for r in res.get("results", [])}
    led = {}
    for a in actions:
        t = tables[a["table"]]
        mine = [r for r in (a.get("reads") or reads_of(t)) if r in qs]
        env = dict(env0)
        env.update({k: v for k, v in (a.get("situation") or {}).items()   # a governed value supplied with the action counts for nothing
                    if law["components"].get(k, {}).get("kind") not in ("rule", "fact")})
        r = by_action.get(a["id"])
        if r is None:
            probs.append(f"{a['id']}: missing from the result")
            continue
        blind = [n for n in mine if qs[n]["answers"] is None]
        if blind:
            if r["verdict"] != "ASK" or r.get("necessary") != blind:
                probs.append(f"{a['id']}: reads {blind}, with no possible values declared; it must ask")
            nec_names = blind
        else:
            doms = [qs[n]["answers"] for n in mine]
            grid = outcome(t, env, mine, doms)
            decisions = {cj(v) for v in grid.values()}
            if len(decisions) <= 1:
                want = table(t, env) if not grid else next(iter(grid.values()))
                if r["verdict"] != "ACT" or cj(r.get("decision")) != cj(want):
                    probs.append(f"{a['id']}: no answer changes it, so it must ACT: {cj(want)}")
                continue
            idx = needed(grid, doms)
            nec_names = [mine[i] for i in idx]
            if r["verdict"] != "ASK" or r.get("necessary") != nec_names:
                probs.append(f"{a['id']}: must ASK {nec_names}; the certificate says "
                             + (f"ASK {r.get('necessary')}" if r["verdict"] == "ASK" else "ACT"))
            if not determined_by(grid, doms, idx):
                probs.append(f"{a['id']}: the necessary questions do not determine the decision")
            for k in range(len(idx)):
                for sub in itertools.combinations(idx, k):
                    if determined_by(grid, doms, list(sub)):
                        probs.append(f"{a['id']}: a smaller set of questions, {[mine[i] for i in sub]}, is enough")
            for i in idx:
                n = mine[i]
                for j, ans in enumerate(doms[i]):
                    got = {cj(v) for p, v in grid.items() if p[i] == j}
                    dec = json.loads(next(iter(got))) if len(got) == 1 else \
                        {"still_open": [m for m in nec_names if m != n]}
                    led.setdefault(n, {}).setdefault(cj(ans), {})[a["id"]] = dec
        for n in nec_names:
            led.setdefault(n, {})
            led[n].setdefault("__waiting__", []).append(a["id"])
    mine_ledger = {}
    for n, x in led.items():
        waiting = x.pop("__waiting__", [])
        mine_ledger[n] = {"ask": qs[n]["ask"], "kind": qs[n]["kind"], "waiting": waiting,
                          "effects": {k: v for k, v in x.items()}}
    theirs = {q["id"]: q for q in res.get("ledger", [])}
    if sorted(theirs) != sorted(mine_ledger):
        probs.append(f"ledger questions: the certificate has {sorted(theirs)}, the law gives {sorted(mine_ledger)}")
    for n, m in mine_ledger.items():
        q = theirs.get(n)
        if q is None:
            continue
        if q.get("ask") != m["ask"] or q.get("kind") != m["kind"]:
            probs.append(f"ledger {n}: it goes to {m['ask']} ({m['kind']})")
        if q.get("waiting") != m["waiting"]:
            probs.append(f"ledger {n}: it holds up {m['waiting']}")
        eff = {cj(e["answer"]): e["decides"] for e in q.get("effects", [])}
        if cj(eff) != cj(m["effects"]):
            probs.append(f"ledger {n}: what each answer would do differs")
    s = res.get("summary", {})
    acted = sum(1 for r in res.get("results", []) if r.get("verdict") == "ACT")
    if s.get("acted") != acted or s.get("questions") != len(mine_ledger):
        probs.append("the summary does not match the results")
    return probs


def main(argv=None):
    a = list(sys.argv[1:] if argv is None else argv)
    if len(a) != 1:
        print("usage: python ask_check.py CERT.json")
        return 2
    with open(a[0], encoding="utf-8") as f:
        cert = json.load(f)
    probs = check(cert)
    if probs:
        print("REJECTED")
        for p in probs[:20]:
            print("  " + p)
        return 1
    s = cert["result"]["summary"]
    print(f"VERIFIED  {s['actions']} actions: {s['acted']} acted (no answer anyone with standing could give changes "
          f"them), {s['waiting']} waiting on {s['questions']} questions, each the smallest set that decides its action")
    return 0


if __name__ == "__main__":
    sys.exit(main())
