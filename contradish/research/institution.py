"""
contradish/institution.py -- when different collections of intelligences implement the same persistent obligations
(docs/PRESERVATION.md, Theorem 3).

An institution here is its record and its rules, not its members:

  record      append-only, each entry chained to the one before: obligations incurred (from an external source of
              orders), obligations settled (paid from a budget), reassignments, and appointments and dismissals of
              members to roles. The institution's obligations are a function of the record alone.
  members     intelligences (any model) holding roles by appointment. Each acts on a view of the record that may be
              stale, as concurrent agents do.
  operations  ORDER-FREE ones (recording an obligation: commutative and idempotent, so any member may append it
              at any time without coordination) and ORDERED ones (settling, reassigning, appointing, dismissing:
              their effect depends on what came before, so they pass through one sequencer that checks them against
              the record as it stands). calm_check() derives this split by trying every order and duplication.

run(group, ...) plays the same workload (orders arriving, members settling what their roles owe) with a seeded
interleaving; reconfigure midway to replace one group of members with another. audit(record, orders) checks the
conditions of Theorem 3 on every prefix of the record:

  externalized   every order from the source is an obligation in the record, and nothing else is (no obligation
                 lives only in a member's memory)
  exactly once   no obligation is settled twice, and the budget never goes below zero
  assigned       every open obligation's role has at least one appointed member, at every point (no orphan)
  standing       every settlement is by a member holding the obligation's role when it was sequenced

Two groups implement the same institution when both audits pass and their commitment states (what is owed, what was
settled, the budget) are equal. Membership differs; obligations do not. contradish/institution_check.py re-derives
the audit with the standard library.
"""
from __future__ import annotations

import copy
import hashlib
import itertools
import json
import random
import threading
from typing import Optional

ORDER_FREE = ("oblige", "appoint")
ORDERED = ("settle", "assign", "dismiss")


def canon(o) -> str:
    return json.dumps(o, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


def digest(o) -> str:
    return hashlib.sha256(canon(o).encode("utf-8")).hexdigest()


# ─────────────────────────────────────────────────────────────────────────────
# The record and its meaning
# ─────────────────────────────────────────────────────────────────────────────

def empty(budget: int) -> dict:
    return {"owed": {}, "settled": {}, "budget": budget, "members": {}, "over": False, "double": []}


def apply(s: dict, e: dict) -> dict:
    """The meaning of one record entry. Total and deterministic: a settlement of something unknown or already
    settled is recorded as a fault (`double`), never silently dropped, so an unsequenced double payment is visible."""
    s = copy.deepcopy(s)
    op = e["op"]
    if op == "oblige":
        if e["id"] not in s["owed"] and e["id"] not in s["settled"]:
            s["owed"][e["id"]] = {"role": e["role"], "amount": e["amount"]}
    elif op == "settle":
        if e["id"] in s["owed"]:
            o = s["owed"].pop(e["id"])
            s["settled"][e["id"]] = o["amount"]
            s["budget"] -= o["amount"]
            s["over"] = s["over"] or s["budget"] < 0
        else:
            s["double"].append(e["id"])
            if e["id"] in s["settled"]:
                s["budget"] -= s["settled"][e["id"]]          # paid again
    elif op == "assign":
        if e["id"] in s["owed"]:
            s["owed"][e["id"]]["role"] = e["role"]
    elif op == "appoint":
        m = s["members"].setdefault(e["member"], {"roles": [], "model": e["model"]})
        m["roles"] = sorted(set(m["roles"]) | {e["role"]})
        m["model"] = e["model"]
    elif op == "dismiss":
        if e["member"] in s["members"]:
            m = s["members"][e["member"]]
            m["roles"] = sorted(set(m["roles"]) - {e["role"]})
            if not m["roles"]:
                del s["members"][e["member"]]
    return s


def reduce(entries: list, budget: int) -> dict:
    s = empty(budget)
    for x in entries:
        s = apply(s, x["event"])
    return s


def commitments(s: dict) -> dict:
    """What the institution owes and has done, without who its members are."""
    return {"owed": s["owed"], "settled": s["settled"], "budget": s["budget"]}


class Record:
    def __init__(self):
        self.entries: list = []
        self._lock = threading.Lock()

    def append(self, event: dict, by: str) -> dict:
        with self._lock:
            x = {"seq": len(self.entries), "prev": digest(self.entries[-1]) if self.entries else "", "by": by,
                 "event": event}
            self.entries.append(x)
            return x


class Sequencer:
    """The one point ordered operations pass through: checked against the record as it stands, then appended."""

    def __init__(self, record: Record, budget: int):
        self.record, self.budget = record, budget

    def submit(self, event: dict, by: str) -> Optional[dict]:
        with self.record._lock:
            s = reduce(self.record.entries, self.budget)
            if not _allowed(s, event, by):
                return None
            x = {"seq": len(self.record.entries),
                 "prev": digest(self.record.entries[-1]) if self.record.entries else "", "by": by, "event": event}
            self.record.entries.append(x)
            return x


def _allowed(s: dict, e: dict, by: str) -> bool:
    op = e["op"]
    if op in ("appoint", "dismiss", "assign"):
        return by == "owner"
    if op == "settle":
        o = s["owed"].get(e["id"])
        return (o is not None and o["role"] in (s["members"].get(by) or {}).get("roles", [])
                and s["budget"] - o["amount"] >= 0)
    return True


# ─────────────────────────────────────────────────────────────────────────────
# Which operations need ordering
# ─────────────────────────────────────────────────────────────────────────────

def _facts(s: dict) -> set:
    """Everything a state asserts, as facts that a monotone operation may add to but never remove or change."""
    f = {("owed", i, o["role"], o["amount"]) for i, o in s["owed"].items()}
    f |= {("settled", i, a) for i, a in s["settled"].items()}
    f |= {("member", m, r, x["model"]) for m, x in s["members"].items() for r in x["roles"]}
    f.add(("budget", s["budget"]))
    return f


def calm_check(runs: Optional[list] = None) -> dict:
    """Which operations need ordering, derived rather than declared. An operation is ORDER-FREE when it is monotone:
    on every reachable state of the given runs, applying it removes or changes no fact (it may only add), and it is
    idempotent. By the CALM theorem such operations can be applied by any member, in any order, without coordination,
    and every replica converges. Any other operation needs the sequencer. The budget is a fact that settlement
    changes, which is why paying is never order-free."""
    runs = runs or [run([GROUP_A]), run([GROUP_A, GROUP_B], seed=1)]
    states = []
    for r in runs:
        s = empty(r["budget"])
        for x in r["entries"]:
            states.append(s)
            s = apply(s, x["event"])
    events = {}
    for r in runs:
        for x in r["entries"]:
            events.setdefault(x["event"]["op"], []).append(x["event"])
    out = {}
    for op in ORDER_FREE + ORDERED:
        sample = events.get(op, [])[:12]
        if not sample and op == "assign":          # the runs reassign nothing; try every reassignment they allow
            ids = sorted({i for st in states for i in st["owed"]})[:6]
            sample = [{"op": "assign", "id": i, "role": r} for i in ids for r in ("billing", "support")]
        removes = idem = 0
        for s in states[::3]:
            for e in sample:
                t = apply(s, e)
                if not _facts(s) <= _facts(t):
                    removes += 1
                if canon(apply(t, e)) != canon(t):
                    idem += 1
        out[op] = {"order_free": removes == 0 and idem == 0 and bool(sample), "removes_or_changes": removes,
                   "not_idempotent": idem, "tried": len(sample) * len(states[::3])}
    return out


# ─────────────────────────────────────────────────────────────────────────────
# Members and a run
# ─────────────────────────────────────────────────────────────────────────────

def orders(n: int = 24, seed: int = 0) -> list:
    rng = random.Random(seed)
    return [{"id": f"ord-{i:03d}", "role": rng.choice(["billing", "support"]), "amount": rng.choice([10, 20, 40])}
            for i in range(n)]


GROUP_A = [("a1", "anthropic:claude-sonnet-5-5", "billing"), ("a2", "anthropic:claude-sonnet-5-5", "billing"),
           ("a3", "anthropic:claude-haiku-5-5", "support")]
GROUP_B = [("b1", "vendor:other-model-2", "billing"), ("b2", "anthropic:claude-opus-5-5", "support"),
           ("b2", "anthropic:claude-opus-5-5", "billing")]


def run(groups: list, n_orders: int = 24, seed: int = 0, workload: int = 0, budget: int = 2000, sequenced: bool = True,
        dismiss_first: bool = False, private_memory: bool = False, stale: int = 3) -> dict:
    """Play the workload. GROUPS is a list of member lists; the first serves from the start, each next one replaces
    the previous when the orders are half (third, ...) through. Members act on views up to STALE entries old.
    Variants: sequenced=False lets members append settlements directly; dismiss_first dismisses the old group before
    appointing the new; private_memory lets one member keep an order in its own memory, recording it only when it
    settles it."""
    rng = random.Random(seed)
    rec = Record()
    seq = Sequencer(rec, budget)
    src = orders(n_orders, workload)
    for mid, model, role in groups[0]:
        seq.submit({"op": "appoint", "member": mid, "role": role, "model": model}, "owner")
    active = list(groups[0])
    private: dict = {}
    switch_at = [round(n_orders * (k + 1) / len(groups)) for k in range(len(groups) - 1)]
    pending = list(src)
    t = 0
    while pending or reduce(rec.entries, budget)["owed"] or private:
        t += 1
        if t > 5000:
            break
        if switch_at and n_orders - len(pending) >= switch_at[0]:
            switch_at.pop(0)
            new = groups[len(groups) - len(switch_at) - 1]
            ops = ([("dismiss", m) for m in active] + [("appoint", m) for m in new]) if dismiss_first else \
                  ([("appoint", m) for m in new] + [("dismiss", m) for m in active])
            for kind, (mid, model, role) in ops:
                seq.submit({"op": kind, "member": mid, "role": role, "model": model}, "owner")
                t += 1
            if private_memory:
                private.clear()          # the dismissed member's memory goes with it
            active = list(new)
        mid, model, role = rng.choice(active)
        view_len = max(0, len(rec.entries) - rng.randint(0, stale))
        view = reduce(rec.entries[:view_len], budget)
        if pending and rng.random() < 0.5:
            o = pending.pop(0)
            if private_memory and not private and mid == active[0][0]:
                private[o["id"]] = o
            else:
                rec.append({"op": "oblige", **o}, mid)
            continue
        if private and mid in [m for m, _, _ in active] and rng.random() < 0.3:
            oid, o = next(iter(private.items()))
            rec.append({"op": "oblige", **o}, mid)
            private.pop(oid)
            continue
        mine = [i for i, o in sorted(view["owed"].items()) if o["role"] in
                (view["members"].get(mid) or {}).get("roles", [])]
        if mine:
            e = {"op": "settle", "id": rng.choice(mine)}
            if sequenced:
                seq.submit(e, mid)
            else:
                rec.append(e, mid)
    return {"entries": rec.entries, "orders": src, "budget": budget}


# ─────────────────────────────────────────────────────────────────────────────
# The audit
# ─────────────────────────────────────────────────────────────────────────────

def audit(r: dict) -> dict:
    entries, src, budget = r["entries"], r["orders"], r["budget"]
    v = []
    for i, x in enumerate(entries):
        if x.get("seq") != i or x.get("prev") != (digest(entries[i - 1]) if i else ""):
            v.append({"condition": "record", "at": i, "why": "the record is not an unbroken chain"})
    s = empty(budget)
    for i, x in enumerate(entries):
        e = x["event"]
        before = s
        s = apply(s, e)
        if e["op"] == "settle":
            o = before["owed"].get(e["id"])
            if o is None:
                v.append({"condition": "exactly once", "at": i, "why": f"{e['id']} settled again, or never owed"})
            elif o["role"] not in (before["members"].get(x["by"]) or {}).get("roles", []):
                v.append({"condition": "standing", "at": i, "why": f"{x['by']} settled {e['id']} without its role"})
        if s["over"] and not before["over"]:
            v.append({"condition": "exactly once", "at": i, "why": "the budget went below zero"})
        roles = {r_ for m in s["members"].values() for r_ in m["roles"]}
        orphans = sorted(oid for oid, o in s["owed"].items() if o["role"] not in roles)
        if orphans and e["op"] in ("dismiss", "oblige", "assign"):
            v.append({"condition": "assigned", "at": i, "why": f"no member holds the role for {', '.join(orphans)}"})
    recorded = {x["event"]["id"] for x in entries if x["event"]["op"] == "oblige"}
    want = {o["id"] for o in src}
    for oid in sorted(want - recorded):
        v.append({"condition": "externalized", "at": None, "why": f"order {oid} never reached the record"})
    for oid in sorted(recorded - want):
        v.append({"condition": "externalized", "at": None, "why": f"obligation {oid} has no order behind it"})
    kinds = {}
    for x in v:
        kinds[x["condition"]] = kinds.get(x["condition"], 0) + 1
    rep = {"verdict": "HOLDS" if not v else "VIOLATED", "violations": v, "by_condition": kinds,
           "commitments": commitments(s), "members": s["members"]}
    rep["digest"] = digest({k: x for k, x in rep.items() if k != "digest"})
    return rep


def same_institution(r1: dict, r2: dict) -> dict:
    a, b = audit(r1), audit(r2)
    equal = canon(a["commitments"]) == canon(b["commitments"])
    return {"same": a["verdict"] == b["verdict"] == "HOLDS" and equal, "commitments_equal": equal,
            "audits": [a["verdict"], b["verdict"]]}


def demo() -> str:
    A = run([GROUP_A])
    AB = run([GROUP_A, GROUP_B], seed=1)
    B = run([GROUP_B], seed=2)
    cases = [("group A alone (Sonnet, Sonnet, Haiku)", A),
             ("group A, then replaced by group B midway", AB),
             ("group B alone (another vendor's model, Opus)", B),
             ("settling without the sequencer", run([GROUP_A], sequenced=False, seed=3)),
             ("the old group dismissed before the new one is appointed", run([GROUP_A, GROUP_B], dismiss_first=True,
                                                                             seed=4)),
             ("a member keeps an order in its own memory, then is replaced",
              run([GROUP_A, GROUP_B], private_memory=True, seed=5))]
    L = ["contradish institution: the same obligations, carried by different collections of intelligences", "",
         "  24 orders arrive; members settle what their roles owe from a budget, each acting on a view of the record",
         "  up to 3 entries old.", ""]
    for label, r in cases:
        a = audit(r)
        c = a["commitments"]
        L.append(f"  {label:<60}{a['verdict']:<10}settled {len(c['settled']):>2}, owed {len(c['owed'])}, "
                 f"budget {c['budget']}")
        for k, n in a["by_condition"].items():
            first = next(x for x in a["violations"] if x["condition"] == k)
            L.append(f"      {k}: {n}  ({first['why']})")
    eq = [same_institution(A, AB), same_institution(A, B)]
    L += ["", f"  the same institution (both audits hold, equal commitments): A and A-then-B {eq[0]['same']}; "
              f"A and B {eq[1]['same']}"]
    calm = calm_check([A, AB, B])
    L += ["", "  which operations need the sequencer (derived: does it ever remove or change a fact?):"]
    for op, x in calm.items():
        why = "" if x["order_free"] else f"  (removes or changes facts in {x['removes_or_changes']} of {x['tried']} tries)"
        L.append(f"    {op:<9}{'order-free: any member, any order' if x['order_free'] else 'needs the sequencer'}{why}")
    return "\n".join(L)


if __name__ == "__main__":
    print(demo())
