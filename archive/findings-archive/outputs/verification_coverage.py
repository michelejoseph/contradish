"""
verification_coverage.py: which steps of an information pipeline can anything check, and what is the cheapest set of
retained copies that would let every step be checked?  Standard library only.

A pipeline is a graph: sources, and steps that read other nodes. A verifier reads some nodes and compares them with the
output. A fault is a CAUSE going wrong: one step, or something several steps share (a model, a prompt, a person).

    A verifier can reveal a fault in cause c, for a fact that enters at source s, only if some node it reads is reached
    from s by a path on which no node depends on c.

This says a fault CAN be revealed, not that it will be: the verifier must also ask a question that turns on the fact.

    python3 verification_coverage.py report pipeline.json
    python3 verification_coverage.py demo
    python3 verification_coverage.py selftest

pipeline.json
    {"nodes": {"session": {"source": true, "cost": 100},
               "summary": {"reads": ["session"], "by": ["model A"], "cost": 5}, ...},
     "output": "handoff",
     "facts": {"who approved": "session"},            facts that matter, and the source each enters at
     "verifiers": {"auditor": {"reads": ["summary"], "by": ["model B"]}}}
"cost" is what keeping a copy of that node costs. A node without a cost cannot be kept.
"""
from __future__ import annotations

import itertools
import json
import random
import sys


def causes(p, n):
    """Everything whose failure would corrupt node n: the step itself, and whatever it shares with others."""
    x = p["nodes"][n]
    return set() if x.get("source") else {"step " + n} | set(x.get("by", ()))


def reach(p, source, without=None):
    """Nodes reached from source along paths on which no node depends on the cause `without`."""
    seen, todo = {source}, [source]
    readers = {}
    for n, x in p["nodes"].items():
        for r in x.get("reads", ()):
            readers.setdefault(r, []).append(n)
    while todo:
        for n in readers.get(todo.pop(), ()):
            if n not in seen and (without is None or without not in causes(p, n)):
                seen.add(n)
                todo.append(n)
    return seen


def exposures(p):
    """(fact, cause) pairs that can corrupt the output: the cause sits on some path from the fact's source to it."""
    up, todo = {p["output"]}, [p["output"]]
    while todo:
        for r in p["nodes"][todo.pop()].get("reads", ()):
            if r not in up:
                up.add(r)
                todo.append(r)
    out = []
    for fact, s in p["facts"].items():
        on = reach(p, s) & up
        for c in sorted(set().union(*[causes(p, n) for n in on]) if on else ()):
            out.append((fact, c))
    return out


def coverage(p, extra=()):
    """For every exposure, the verifiers able to reveal it. `extra`: kept copies that every verifier may also read."""
    rows = []
    for fact, c in exposures(p):
        ok = reach(p, p["facts"][fact], without=c)
        by = [v for v, x in p.get("verifiers", {}).items() if ok & (set(x["reads"]) | set(extra))]
        rows.append({"fact": fact, "cause": c, "seen_by": by,
                     "shared_judgement": [v for v in by if c in p["verifiers"][v].get("by", ())]})
    return rows


def cheapest(p, limit=20):
    """The cheapest set of nodes to keep, readable by the verifiers, so that every exposure can be revealed. Exact."""
    if not p.get("verifiers"):
        raise SystemExit("name at least one verifier: a kept copy nobody reads reveals nothing")
    cand = [n for n, x in p["nodes"].items() if "cost" in x]
    need = [(r["fact"], r["cause"]) for r in coverage(p) if not r["seen_by"]]
    helps = {n: {q for q in need if n in reach(p, p["facts"][q[0]], without=q[1])} for n in cand}
    cand = [n for n in cand if helps[n]]
    if len(cand) > limit:
        raise SystemExit("more than %d candidate copies: too many for an exact search" % limit)
    hopeless = [q for q in need if not any(q in helps[n] for n in cand)]
    need = set(need) - set(hopeless)
    best = None
    for k in range(len(cand) + 1):
        for s in itertools.combinations(cand, k):
            cost = sum(p["nodes"][n]["cost"] for n in s)
            if (best is None or cost < best[0]) and need <= set().union(set(), *[helps[n] for n in s]):
                best = (cost, list(s))
    return {"keep": best[1], "cost": best[0], "cannot_be_covered": hopeless}


def separate_paths(p, source, targets):
    """Most paths from source to the targets that share no step (Menger's theorem, by augmenting paths). With d such
    paths feeding the output and the evidence, d-1 failed steps still leave one path clean."""
    cap = {}
    def edge(a, b, w):
        cap.setdefault(a, {})[b] = w
        cap.setdefault(b, {}).setdefault(a, 0)
    big = len(p["nodes"]) + 1
    for n in p["nodes"]:
        edge((n, 0), (n, 1), big if n == source else 1)
        for r in p["nodes"][n].get("reads", ()):
            edge((r, 1), (n, 0), 1)
    for t in set(targets):
        edge((t, 1), "end", 1)
    flow = 0
    while True:
        prev, todo = {(source, 0): None}, [(source, 0)]
        while todo and "end" not in prev:
            a = todo.pop(0)
            for b, w in cap.get(a, {}).items():
                if w > 0 and b not in prev:
                    prev[b] = a
                    todo.append(b)
        if "end" not in prev:
            return flow
        b = "end"
        while prev[b] is not None:
            a = prev[b]
            cap[a][b] -= 1
            cap[b][a] += 1
            b = a
        flow += 1


def report(p):
    rows = coverage(p)
    seen = [r for r in rows if r["seen_by"]]
    out = ["Coverage: %d of %d ways to corrupt a fact that matters can be revealed (%d%%)." % (
        len(seen), len(rows), round(100 * len(seen) / len(rows)) if rows else 100)]
    blind = {}
    for r in rows:
        if not r["seen_by"]:
            blind.setdefault(r["cause"], []).append(r["fact"])
    for c, f in blind.items():
        out.append("  BLIND  %s  (%s)" % (c, ", ".join(f)))
    for r in rows:
        if r["shared_judgement"]:
            out.append("  SHARED JUDGEMENT  %s also depends on %s, which it would be checking" % (
                ", ".join(r["shared_judgement"]), r["cause"]))
    if blind and p.get("verifiers"):
        c = cheapest(p)
        out.append("Cheapest fix: keep %s (cost %s) where the verifiers can read it." % (", ".join(c["keep"]) or "nothing", c["cost"]))
        for f, cause in c["cannot_be_covered"]:
            out.append("  No copy that may be kept reveals %s for '%s'." % (cause, f))
    return "\n".join(out)


BASE = {"nodes": {"session": {"source": True, "cost": 100},
                  "summary": {"reads": ["session"], "by": ["model A"], "cost": 5},
                  "memory": {"reads": ["summary"], "by": ["model A"], "cost": 3},
                  "handoff": {"reads": ["memory"], "by": ["model A"], "cost": 2}},
        "output": "handoff", "facts": {"who approved": "session"}}


def designs():
    def d(verifiers, **nodes):
        p = json.loads(json.dumps(BASE))
        p["nodes"].update(nodes)
        p["verifiers"] = verifiers
        return p
    return {
        "Same model rereads the final note": d({"v": {"reads": ["handoff"], "by": ["model A"]}}),
        "Five other vendors read the final note": d({"v%d" % i: {"reads": ["handoff"], "by": ["vendor %d" % i]} for i in range(5)}),
        "Another vendor compares it with the summary": d({"v": {"reads": ["summary"], "by": ["model B"]}}),
        "Same model compares it with the original": d({"v": {"reads": ["session"], "by": ["model A"]}}),
        "Another vendor compares it with the original": d({"v": {"reads": ["session"], "by": ["model B"]}}),
        "Another vendor has a separate extract of the original": d(
            {"v": {"reads": ["extract"], "by": ["model C"]}}, extract={"reads": ["session"], "by": ["model B"], "cost": 4}),
    }


def demo():
    for name, p in designs().items():
        rows = coverage(p)
        print("%-55s %d of %d%s" % (name, sum(bool(r["seen_by"]) for r in rows), len(rows),
              "   (shares judgement with what it checks)" if any(r["shared_judgement"] for r in rows) else ""))


def _simulate(p, fact, cause):
    """Push the fact through the graph with `cause` broken: which nodes still carry it?"""
    have = {p["facts"][fact]}
    for n in p["order"]:
        if n not in have and any(r in have for r in p["nodes"][n].get("reads", ())) and cause not in causes(p, n):
            have.add(n)
    return have


def selftest(n=3000, seed=1):
    g = random.Random(seed)
    checked = 0
    for _ in range(n):
        k = g.randint(3, 8)
        order = ["n%d" % i for i in range(k)]
        nodes = {}
        for i, x in enumerate(order):
            if i == 0 or (i == 1 and g.random() < .3):
                nodes[x] = {"source": True, "cost": g.randint(5, 20)}
            else:
                nodes[x] = {"reads": g.sample(order[:i], g.randint(1, min(2, i))), "by": g.sample(["A", "B", "C"], g.randint(0, 2)),
                            "cost": g.randint(1, 9)}
        src = [x for x in order if nodes[x].get("source")]
        p = {"nodes": nodes, "order": order, "output": order[-1], "facts": {"f%d" % i: s for i, s in enumerate(src)},
             "verifiers": {"v": {"reads": g.sample(order, 1)}}}
        for r in coverage(p):
            got = bool(_simulate(p, r["fact"], r["cause"]) & set(p["verifiers"]["v"]["reads"]))
            assert got == bool(r["seen_by"]), (p, r)
            checked += 1
        c = cheapest(p)
        assert all(r["seen_by"] for r in coverage(p, c["keep"])), (p, c)
        assert not c["cannot_be_covered"]                      # keeping every source always suffices
        for s in itertools.chain.from_iterable(itertools.combinations(order, j) for j in range(k + 1)):   # nothing cheaper works
            if sum(nodes[x]["cost"] for x in s) < c["cost"]:
                assert not all(r["seen_by"] for r in coverage(p, s)), (p, s, c)
        # separate paths: removing any d-1 steps leaves a clean path; some d steps cut them all
        s, t = src[0], [order[-1]] + p["verifiers"]["v"]["reads"]
        steps = [x for x in order if x != s]
        d = separate_paths(p, s, t)
        if s not in t and set(t) & reach(p, s):
            def alive(cut):
                q = {**p, "nodes": {a: b for a, b in nodes.items()}}
                have = {s}
                for x in order:
                    if x not in cut and any(r in have for r in nodes[x].get("reads", ())):
                        have.add(x)
                return bool(have & set(t))
            assert all(alive(set(c)) for j in range(d) for c in itertools.combinations(steps, j)), p
            assert any(not alive(set(c)) for c in itertools.combinations(steps, d)), (p, d)
    print("ok: %d random pipelines, %d predictions matched a simulated fault; every cheapest set confirmed by search" % (n, checked))


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[:1] == ["demo"]:
        demo()
    elif a[:1] == ["selftest"]:
        selftest()
    elif a[:1] == ["report"] and len(a) == 2:
        print(report(json.load(open(a[1]))))
    else:
        raise SystemExit(__doc__)
