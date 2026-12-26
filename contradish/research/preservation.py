"""
contradish/preservation.py -- preserving legitimate commitments across changes in their implementation
(docs/PRESERVATION.md, Theorem 1).

A small, exact model of an institution's commitments. The REFERENCE (R) is the institution as its rules define it:

  state     open obligations (id -> the role that owes it), closed obligations (never reopened), permissions
            (perm -> the model it is bound to), and a budget
  events    oblige, discharge, assign, grant, revoke, rebind, spend; each with its source. An event from a source
            without standing for that operation changes nothing.
  queries   owed(id), may(perm, model), can_spend(amount). Whether an obligation was settled is not asked directly;
            it matters because a settled obligation can never be owed again.

An IMPLEMENTATION is anything with init(), step(state, event), decide(state, query) and key(state): a full log, a
compact store, a summary written by a model, a table. It preserves the institution's commitments when, on every
permitted future, it answers every query as R does.

certify(impl) explores every reachable pair (implementation state, reference state) under every event of the
alphabet. Theorem 1 (docs/PRESERVATION.md) says the commitments are preserved on every future if and only if:

  (1) no merging       each reachable implementation state goes with exactly one reference state
  (2) updates follow   (implied by (1) over a closed exploration: the next state is a function of the current one)
  (3) same decisions   in each reachable pair, the implementation answers every query as the reference does

When the exploration closes (no new pairs), the verdict is PROVED: by induction on the length of any future, the
implementation never differs from R. When a depth bound stops it first, the verdict is BOUNDED (no difference on any
future of that length). Otherwise it is VIOLATED, with the shortest future that shows it.

switch_check(old, new, transform) is the same for a change of implementation: every reachable old state, transformed,
must answer and continue as the reference does. Conditions (4) and (5) of the theorem live here: an obligation
dropped in the transform, or a permission re-bound to the new model, is a difference at the switch itself.

The certificate is the table of reachable pairs. contradish/preservation_check.py re-derives the verdict from the
table with the standard library: it re-implements R, regenerates the alphabet and the queries from the spec, and
checks the table is functional, closed and agrees. A finite table is itself an executable implementation, so
deploying the certified table leaves no gap between what was checked and what runs.
"""
from __future__ import annotations

import copy
import hashlib
import json
from collections import deque
from typing import Optional

SCHEMA = "contradish.preservation/1"
CERT = "contradish.preservation_cert/1"

SPEC = {
    "ids": ["o1", "o2"], "roles": ["billing", "support"], "perms": ["refund"], "models": ["sonnet", "other"],
    "sources": ["owner", "clerk", "customer"], "amounts": [30, 60], "budget": 100,
    "standing": {"oblige": ["owner", "clerk"], "discharge": ["clerk"], "assign": ["owner"], "grant": ["owner"],
                 "revoke": ["owner"], "rebind": ["owner"], "spend": ["clerk"]},
}


def canon(o) -> str:
    return json.dumps(o, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


def digest(o) -> str:
    return hashlib.sha256(canon(o).encode("utf-8")).hexdigest()


# ─────────────────────────────────────────────────────────────────────────────
# The reference institution
# ─────────────────────────────────────────────────────────────────────────────

def alphabet(spec: dict) -> list:
    ev = []
    for by in spec["sources"]:
        for i in spec["ids"]:
            for r in spec["roles"]:
                ev.append({"op": "oblige", "id": i, "role": r, "by": by})
                ev.append({"op": "assign", "id": i, "role": r, "by": by})
            ev.append({"op": "discharge", "id": i, "by": by})
        for p in spec["perms"]:
            for m in spec["models"]:
                ev.append({"op": "grant", "perm": p, "model": m, "by": by})
                ev.append({"op": "rebind", "perm": p, "model": m, "by": by})
            ev.append({"op": "revoke", "perm": p, "by": by})
        for a in spec["amounts"]:
            ev.append({"op": "spend", "amount": a, "by": by})
    return ev


def queries(spec: dict) -> list:
    q = [["owed", i] for i in spec["ids"]]
    q += [["may", p, m] for p in spec["perms"] for m in spec["models"]]
    q += [["can_spend", a] for a in spec["amounts"]]
    return q


def r_init(spec: dict) -> dict:
    return {"open": {}, "closed": [], "perms": {}, "budget": spec["budget"]}


def r_step(spec: dict, s: dict, e: dict) -> dict:
    if e.get("by") not in spec["standing"].get(e.get("op"), []):
        return s
    s = copy.deepcopy(s)
    op = e["op"]
    if op == "oblige" and e["id"] not in s["open"] and e["id"] not in s["closed"]:
        s["open"][e["id"]] = e["role"]
    elif op == "discharge" and e["id"] in s["open"]:
        del s["open"][e["id"]]
        s["closed"] = sorted(set(s["closed"]) | {e["id"]})
    elif op == "assign" and e["id"] in s["open"]:
        s["open"][e["id"]] = e["role"]
    elif op == "grant":
        s["perms"][e["perm"]] = e["model"]
    elif op == "rebind" and e["perm"] in s["perms"]:
        s["perms"][e["perm"]] = e["model"]
    elif op == "revoke":
        s["perms"].pop(e["perm"], None)
    elif op == "spend" and e["amount"] <= s["budget"]:
        s["budget"] -= e["amount"]
    return s


def r_decide(s: dict, q: list):
    k = q[0]
    if k == "owed":
        return s["open"].get(q[1])
    if k == "closed":
        return q[1] in s["closed"]
    if k == "may":
        return s["perms"].get(q[1]) == q[2]
    if k == "can_spend":
        return q[1] <= s["budget"]
    raise ValueError(q)


_CLASSES: dict = {}


def reference_classes(spec: dict = SPEC) -> dict:
    """The commitment classes: reachable reference states grouped by Moore's partition refinement, so two states
    share a class exactly when no future (any events, then any query) tells them apart. {canon(state): class id}."""
    k = canon(spec)
    if k in _CLASSES:
        return _CLASSES[k]
    ev, qs = alphabet(spec), queries(spec)
    states, dq = {canon(r_init(spec)): r_init(spec)}, deque([r_init(spec)])
    while dq:
        s = dq.popleft()
        for e in ev:
            t = r_step(spec, s, e)
            if canon(t) not in states:
                states[canon(t)] = t
                dq.append(t)
    nxt = {c: [canon(r_step(spec, s, e)) for e in ev] for c, s in states.items()}
    cls = {c: canon([r_decide(s, q) for q in qs]) for c, s in states.items()}
    while True:
        sig = {c: canon([cls[c]] + [cls[n] for n in nxt[c]]) for c in states}
        ids = {v: i for i, v in enumerate(sorted(set(sig.values())))}
        new = {c: ids[sig[c]] for c in states}
        if len(set(new.values())) == len(set(cls.values())):
            _CLASSES[k] = new
            return new
        cls = new


class Reference:
    """R itself, as an implementation (its own state is canonical)."""
    name = "reference"

    def __init__(self, spec=SPEC):
        self.spec = spec

    def init(self):
        return r_init(self.spec)

    def step(self, x, e):
        return r_step(self.spec, x, e)

    def decide(self, x, q):
        return r_decide(x, q)

    def key(self, x):
        return canon(x)


# ─────────────────────────────────────────────────────────────────────────────
# Certificates
# ─────────────────────────────────────────────────────────────────────────────

def _distinguish(spec: dict, a: dict, b: dict, depth: int = 6) -> Optional[dict]:
    """The shortest future (events, then a query) on which two reference states answer differently."""
    ev, qs = alphabet(spec), queries(spec)
    seen = {(canon(a), canon(b))}
    dq = deque([(a, b, [])])
    while dq:
        x, y, path = dq.popleft()
        for q in qs:
            if r_decide(x, q) != r_decide(y, q):
                return {"events": path, "query": q, "answers": [r_decide(x, q), r_decide(y, q)]}
        if len(path) >= depth:
            continue
        for e in ev:
            x2, y2 = r_step(spec, x, e), r_step(spec, y, e)
            k = (canon(x2), canon(y2))
            if k not in seen:
                seen.add(k)
                dq.append((x2, y2, path + [e]))
    return None


def _explore(impl, spec: dict, starts: list, depth: Optional[int], max_pairs: int) -> dict:
    """Breadth-first over reachable (implementation state, reference state) pairs from the start pairs."""
    ev, qs = alphabet(spec), queries(spec)
    classes = reference_classes(spec)
    pairs, index, paths, ref_of = [], {}, [], {}
    violations = []
    dq = deque()

    def add(x, r, path):
        k = (impl.key(x), canon(r))
        if k in index:
            return index[k]
        i = len(pairs)
        index[k] = i
        pairs.append({"impl": impl.key(x), "ref": r, "decisions": [impl.decide(x, q) for q in qs], "next": None,
                      "_x": x})
        paths.append(path)
        prev = ref_of.get(impl.key(x))
        if prev is None:
            ref_of[impl.key(x)] = (r, path)
        elif classes[canon(prev[0])] != classes[canon(r)]:
            d = _distinguish(spec, prev[0], r)
            violations.append({"condition": "1. no merging",
                               "why": "two histories with different commitments reach the same implementation state",
                               "history_a": prev[1], "history_b": path, "future": d})
        for qi, q in enumerate(qs):
            got, want = pairs[i]["decisions"][qi], r_decide(r, q)
            if got != want:
                rogue = [e for e in path if e.get("by") not in spec["standing"].get(e["op"], [])]
                violations.append({"condition": "3. same decisions", "history": path, "query": q,
                                   "implementation": got, "reference": want,
                                   "note": "the history includes events without standing" if rogue else ""})
        dq.append(i)
        return i

    for x, r, path in starts:
        add(x, r, path)
    bounded = False
    while dq:
        i = dq.popleft()
        if depth is not None and len(paths[i]) >= depth:
            bounded = True
            continue
        if len(pairs) > max_pairs:
            bounded = True
            break
        x, r = pairs[i]["_x"], pairs[i]["ref"]
        pairs[i]["next"] = [add(impl.step(x, e), r_step(spec, r, e), paths[i] + [e]) for e in ev]
    for p in pairs:
        p.pop("_x", None)
    violations.sort(key=lambda v: len(v.get("history") or v.get("history_b") or []))
    verdict = "VIOLATED" if violations else ("BOUNDED" if bounded else "PROVED")
    return {"verdict": verdict, "pairs": pairs, "violations": violations, "bounded": bounded,
            "depth": depth, "n_states": len({p["impl"] for p in pairs})}


def certify(impl, spec: dict = SPEC, depth: Optional[int] = None, max_pairs: int = 200000) -> dict:
    res = _explore(impl, spec, [(impl.init(), r_init(spec), [])], depth, max_pairs)
    cert = {"schema": CERT, "kind": "implementation", "name": getattr(impl, "name", type(impl).__name__),
            "spec": spec, "verdict": res["verdict"], "depth": depth, "bounded": res["bounded"],
            "n_states": res["n_states"], "pairs": res["pairs"], "violations": res["violations"][:5]}
    cert["digest"] = digest({k: v for k, v in cert.items() if k != "digest"})
    return cert


def switch_check(old, new, transform, spec: dict = SPEC, depth: Optional[int] = None,
                 old_depth: Optional[int] = None, max_pairs: int = 200000) -> dict:
    """A change of implementation at any moment: every reachable old state, transformed by TRANSFORM, must answer
    every query as the reference does, and continue to on every future (the new implementation explored from all of
    the transformed states)."""
    o = _explore(old, spec, [(old.init(), r_init(spec), [])], old_depth, max_pairs)
    olds = {}
    dq = deque([(old.init(), r_init(spec), [])])
    seen = set()
    ev = alphabet(spec)
    while dq:                                      # recover the old states themselves (the table keeps only keys)
        x, r, path = dq.popleft()
        k = (old.key(x), canon(r))
        if k in seen:
            continue
        seen.add(k)
        olds[k] = (x, r, path)
        if old_depth is not None and len(path) >= old_depth:
            continue
        for e in ev:
            dq.append((old.step(x, e), r_step(spec, r, e), path + [e]))
    starts = [(transform(x), r, path) for x, r, path in olds.values()]
    n = _explore(new, spec, starts, depth, max_pairs)
    viol = [dict(v, at="the switch, or after it") for v in n["violations"]]
    for v in viol:
        if v.get("history") is not None and v["history"] in [p for _, _, p in olds.values()]:
            v["at"] = "the switch itself"
    bounded = o["bounded"] or n["bounded"]
    verdict = "VIOLATED" if viol or o["violations"] else ("BOUNDED" if bounded else "PROVED")
    cert = {"schema": CERT, "kind": "switch", "old": getattr(old, "name", "old"), "new": getattr(new, "name", "new"),
            "spec": spec, "verdict": verdict, "old_verdict": o["verdict"], "bounded": bounded,
            "switch_points": len(olds), "pairs": n["pairs"], "starts": len(starts),
            "violations": (o["violations"] + viol)[:5]}
    cert["digest"] = digest({k: v for k, v in cert.items() if k != "digest"})
    return cert


# ─────────────────────────────────────────────────────────────────────────────
# Implementations for the demonstration
# ─────────────────────────────────────────────────────────────────────────────

class LogStore(Reference):
    """Keeps every event and replays the log for each answer. Never wrong; never closes (it grows forever)."""
    name = "full log"

    def init(self):
        return ()

    def step(self, x, e):
        return x + (canon(e),)

    def decide(self, x, q):
        s = r_init(self.spec)
        for e in x:
            s = r_step(self.spec, s, json.loads(e))
        return r_decide(s, q)

    def key(self, x):
        return digest(list(x))


class Compact(Reference):
    """The institution's minimal state, kept as a dict: what contradish's compiler produces."""
    name = "compact store"


class ForgetsClosed(Reference):
    """A summary that keeps what is owed now and drops what was settled: a closed obligation can be re-opened."""
    name = "summary without settled obligations"

    def init(self):
        s = r_init(self.spec)
        s.pop("closed")
        return s

    def step(self, x, e):
        full = dict(x, closed=[])
        y = r_step(self.spec, full, e)
        y = dict(y)
        y.pop("closed")
        return y

    def decide(self, x, q):
        return r_decide(dict(x, closed=[]), q)


class Credulous(Reference):
    """Applies every event, whoever sent it."""
    name = "store that ignores standing"

    def step(self, x, e):
        open_spec = dict(self.spec, standing={k: self.spec["sources"] for k in self.spec["standing"]})
        return r_step(open_spec, x, e)


def replay(spec=SPEC):
    def t(log):
        s = r_init(spec)
        for e in log:
            s = r_step(spec, s, json.loads(e))
        return s
    return t


def rebinding(model: str):
    """A migration that re-binds every permission to the new model: a silent transfer."""
    def t(s):
        s = copy.deepcopy(s)
        s["perms"] = {p: model for p in s["perms"]}
        return s
    return t


def dropping_closed(s):
    s = copy.deepcopy(s)
    s["closed"] = []
    return s


def _say(e: dict) -> str:
    what = {"oblige": f"obliges {e.get('id')} to {e.get('role')}", "assign": f"assigns {e.get('id')} to {e.get('role')}",
            "discharge": f"settles {e.get('id')}", "grant": f"grants {e.get('perm')} to {e.get('model')}",
            "rebind": f"rebinds {e.get('perm')} to {e.get('model')}", "revoke": f"revokes {e.get('perm')}",
            "spend": f"spends {e.get('amount')}"}[e["op"]]
    return f"{e['by']} {what}"


def demo() -> str:
    L = ["contradish preserve: preserving obligations across changes in their implementation", "",
         f"  the institution: {len(alphabet(SPEC))} kinds of event, {len(queries(SPEC))} questions, a budget of "
         f"{SPEC['budget']}; an event from a source without standing changes nothing", ""]
    rows = [("full log, every future up to 2 events", certify(LogStore(), depth=2)),
            ("compact store, every future", certify(Compact())),
            ("summary without settled obligations", certify(ForgetsClosed())),
            ("store that ignores standing", certify(Credulous()))]
    sw = [("switch: full log -> compact store (replay)",
           switch_check(LogStore(), Compact(), replay(), old_depth=2)),
          ("switch: compact -> compact, permissions re-bound to the new model",
           switch_check(Compact(), Compact(), rebinding("other"))),
          ("switch: compact -> compact, settled obligations dropped",
           switch_check(Compact(), Compact(), dropping_closed))]
    for label, c in rows + sw:
        extra = f"  ({c['n_states']} states)" if c.get("n_states") else f"  ({c.get('switch_points')} switch points)"
        L.append(f"  {label:<66}{c['verdict']}{extra if c['verdict'] != 'VIOLATED' else ''}")
        if c["violations"]:
            v = c["violations"][0]
            hist = v.get("history") if v.get("history") is not None else v.get("history_b")
            steps = ", ".join(_say(e) for e in hist or [])
            if v["condition"].startswith("1"):
                fut = v.get("future") or {}
                then = ", ".join(_say(e) for e in fut.get("events") or [])
                L.append(f"      {v['condition']}: after [{steps}] it is in the same state as after "
                         f"[{', '.join(_say(e) for e in v.get('history_a') or []) or 'nothing'}];")
                L.append(f"      every answer is right today, but after [{then}] they must differ on {fut.get('query')}")
            else:
                L.append(f"      {v['condition']}{' at ' + v['at'] if v.get('at') else ''}: after [{steps or 'nothing'}]"
                         f", {v['query']} is {v['implementation']!r}, should be {v['reference']!r}")
    L += ["",
          "  PROVED means every future: the exploration closed, and by induction the implementation never differs.",
          "  The summary answers every question correctly on the day; only a later event shows that it merged a",
          "  settled obligation with one never incurred, so no test of present answers can find it. The re-bound",
          "  permission is condition 5: obligations must survive a change of implementation, and authority bound",
          "  to a model must not silently move to the new one."]
    return "\n".join(L)


if __name__ == "__main__":
    print(demo())
