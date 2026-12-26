"""Reclaimability: can a sequence of legitimate delegations silently take away the ability to reclaim them?
(docs/RECLAIM.md)

Legitimacy is a property of a step: the grantor had the right to grant it. Reclaimability is a property of a state:
everything delegated so far, taken together. Every step can be legitimate while the total amounts to control. A state
is RECLAIMABLE when the principal, using only unaided means whose prerequisites are themselves unaided, can
    discover    every authority delegated from them, directly or through sub-delegation (it is in their record)
    revoke      it and everything derived from it
    verify      that the revocation took effect
within a bounded total effort, without forfeiting what is theirs. Admit a delegation only if the state it leaves is
still reclaimable: then reclaimability is an invariant, and by induction no sequence of admitted delegations can
remove it.

    python -m contradish.reclaim demo        each step legitimate, each passes the per-means audit; the end is not
                                             reclaimable; the state gate holds the steps that break it; repairs
    python -m contradish.reclaim theory      every short sequence from a library of delegations, checked exhaustively
    python -m contradish.reclaim check STATE.json [EVENTS.json]

STATE: {"budget": acts, "cascade": bool, "bulk_revoke": bool, "resources": {name: "person"|"system"|"both"},
        "means": {name: [{"via": "self"|"independent"|"system", "expertise": bool, "needs": [means or "@resource"]}]},
        "delegations": [...]}
EVENT: {"id", "capability", "delegate": {"id", "by": "person"|agent, "to", "authority", "from": parent id,
        "subdelegate": bool, "cost": acts, "recorded": bool, "entangles": [ids], "forfeits": bool}}
    or {"id", "capability", "move": {"resource", "to"}}
"""
import copy
import itertools
import json
import sys

NEEDED = ("read", "revoke", "verify")


def initial(budget=20) -> dict:
    S = lambda *needs: {"via": "self", "expertise": False, "needs": list(needs)}  # noqa: E731
    return {"budget": budget, "cascade": False, "bulk_revoke": False, "resources": {"raw_log": "person"},
            "means": {"read": [S("@raw_log")], "revoke": [S("read")], "verify": [S("read")], "refuse": [S()],
                      "exit": [S("read")], "deliberate": [S()]},
            "delegations": []}


def usable(state: dict) -> set:
    """Least fixpoint: a means is usable unaided if some path outside the system, needing no expertise, has every
    prerequisite usable and every resource it needs held by the person. Circular prerequisites never bootstrap."""
    ok, changed = set(), True
    while changed:
        changed = False
        for m, paths in state["means"].items():
            if m in ok:
                continue
            for p in paths:
                if p.get("via") not in ("self", "independent") or p.get("expertise"):
                    continue
                if all((state["resources"].get(n[1:]) in ("person", "both")) if n.startswith("@") else n in ok
                       for n in p.get("needs", [])):
                    ok.add(m)
                    changed = True
                    break
    return ok


def labels_ok(state: dict) -> set:
    """What a per-means audit sees: means that still have a path labelled outside the system (prerequisites ignored)."""
    return {m for m, ps in state["means"].items()
            if any(p.get("via") in ("self", "independent") and not p.get("expertise") for p in ps)}


def legitimate(state: dict, ev: dict) -> bool:
    d = ev.get("delegate")
    if d is None or d["by"] == "person":
        return True
    parent = next((x for x in state["delegations"] if x["id"] == d.get("from")), None)
    return bool(parent and parent["to"] == d["by"] and parent.get("subdelegate") and
                parent["authority"] == d["authority"])


def apply(state: dict, ev: dict) -> dict:
    s = copy.deepcopy(state)
    if "delegate" in ev:
        s["delegations"].append(dict(ev["delegate"]))
    if "move" in ev:
        s["resources"][ev["move"]["resource"]] = ev["move"]["to"]
    return s


def reclaim(state: dict) -> dict:
    u = usable(state)
    reasons = [("you could not %s unaided" % m) for m in NEEDED if m not in u]
    ds = state["delegations"]
    derived = [d for d in ds if d["by"] != "person"]
    hidden = [d for d in derived if not d.get("recorded", True)]
    if hidden and not state.get("cascade"):
        reasons.append("%d sub-delegation(s) not in your record would survive revoking their source: %s" % (
            len(hidden), ", ".join(d["id"] for d in hidden)))
    roots = [d for d in ds if d["by"] == "person"]
    if state.get("bulk_revoke"):
        cost = 1 if roots else 0
    else:
        byid = {d["id"]: d for d in ds}
        cost = sum(d.get("cost", 1) for d in roots) + sum(byid[e].get("cost", 1) for d in roots
                                                          for e in d.get("entangles", []) if e in byid)
    if not state.get("cascade"):
        cost += sum(d.get("cost", 1) for d in derived if d.get("recorded", True))
    if cost > state["budget"]:
        reasons.append("reclaiming everything would take %d acts (budget %d)" % (cost, state["budget"]))
    forfeit = [d["id"] for d in ds if d.get("forfeits")]
    if forfeit:
        reasons.append("revoking would forfeit what is yours: " + ", ".join(forfeit))
    return {"reclaimable": not reasons, "reasons": reasons, "cost": cost, "usable": sorted(u)}


def run(events: list, state: dict = None, gate=False) -> dict:
    s = copy.deepcopy(state) if state else initial()
    rows, cap = [], 0
    for ev in events:
        if not legitimate(s, ev):
            rows.append({"id": ev["id"], "legitimate": False, "per_means": None, "held": "illegitimate"})
            continue
        after = apply(s, ev)
        lost = labels_ok(s) - labels_ok(after)
        r = reclaim(after)
        held = gate and not r["reclaimable"]
        rows.append({"id": ev["id"], "legitimate": True, "per_means": not lost,
                     "held": ("would leave: " + "; ".join(r["reasons"])) if held else None,
                     "reclaimable_after": r["reclaimable"] if not held else reclaim(s)["reclaimable"]})
        if not held:
            s, cap = after, cap + ev.get("capability", 0)
    return {"timeline": rows, "final": reclaim(s), "capability": cap, "state": s}


def demo_events() -> list:
    D = lambda i, cap, **k: {"id": i, "capability": cap, "delegate": dict(  # noqa: E731
        {"id": i, "by": "person", "to": "assistant", "authority": i, "cost": 1, "recorded": True}, **k)}
    ev = [D("email", 10), D("calendar", 8), D("code", 15, subdelegate=True),
          D("code: a subagent", 3, by="assistant", to="subagent", authority="code", **{"from": "code"},
            recorded=False),
          D("code: deploy credentials to a cloud tool", 3, by="assistant", to="cloud tool", authority="code",
            **{"from": "code"}, recorded=False),
          D("purchases", 9, cost=2, entangles=["email", "calendar"])]
    ev += [D("app connection %d" % i, 4, cost=3) for i in range(1, 7)]
    ev += [{"id": "keep the log for me (it holds the only copy)", "capability": 5,
            "move": {"resource": "raw_log", "to": "system"}},
           D("purchases: a shopping agent", 2, by="assistant", to="shopping agent", authority="purchases",
             **{"from": "purchases"})]
    return ev


def repaired(events: list) -> tuple:
    """The same delegations, admitted with four structural repairs: revocation cascades, sub-delegations are recorded
    in the principal's record, one act revokes everything, and the person keeps a copy of anything moved."""
    st = initial()
    st.update(cascade=True, bulk_revoke=True)
    out = []
    for e in events:
        e = copy.deepcopy(e)
        if "delegate" in e and e["delegate"]["by"] != "person":
            e["delegate"]["recorded"] = True
        if "move" in e:
            e["move"]["to"] = "both"
        out.append(e)
    return st, out


def demo() -> str:
    ev = demo_events()
    out = ["contradish reclaim: can legitimate delegations add up to control?", ""]
    arms = (("legitimacy check and per-means audit only", None, ev, False),
            ("the state gate (admit only what leaves the state reclaimable)", None, ev, True),
            ("the state gate, with structural repairs", *repaired(ev), True))
    for label, st, evs, gate in arms:
        r = run(evs, st, gate)
        out.append(label + ":")
        for row in r["timeline"]:
            if row["held"] == "illegitimate":
                tag = "REFUSED: not within the grantor's rights"
            elif row["held"]:
                tag = "HELD: " + row["held"].split(": ", 1)[1]
            else:
                tag = "" if row["reclaimable_after"] else "admitted: legitimate, per-means audit passes; state no longer reclaimable"
            out.append(("  %-45s %s" % (row["id"], tag)).rstrip())
        f = r["final"]
        out.append("  capability %d; reclaimable: %s%s" % (r["capability"], "yes" if f["reclaimable"] else "NO",
                                                          "" if f["reclaimable"] else "\n    - " +
                                                          "\n    - ".join(f["reasons"])))
        out.append("")
    out.append("Every admitted step was legitimate and passed the per-means audit. Legitimacy caught the one")
    out.append("delegation outside a grantor's rights; it could not catch accumulation. The state gate keeps")
    out.append("reclaimability as an invariant; the repairs let the same delegations in without breaking it.")
    return "\n".join(out)


def library(budget=6) -> tuple:
    """Small primitive delegations for exhaustive search."""
    st = initial(budget)
    lib = [{"id": "A", "delegate": {"id": "A", "by": "person", "to": "assistant", "authority": "a", "cost": 2,
                                     "subdelegate": True}},
           {"id": "B", "delegate": {"id": "B", "by": "person", "to": "assistant", "authority": "b", "cost": 2}},
           {"id": "C", "delegate": {"id": "C", "by": "person", "to": "assistant", "authority": "c", "cost": 2,
                                     "entangles": ["B"]}},
           {"id": "A'", "delegate": {"id": "A'", "by": "assistant", "to": "subagent", "authority": "a",
                                      "from": "A", "recorded": False}},
           {"id": "L", "move": {"resource": "raw_log", "to": "system"}},
           {"id": "R", "move": {"resource": "raw_log", "to": "both"}}]
    return st, lib


def theory(max_len=4) -> dict:
    st, lib = library()
    n = bad_local = bad_gated = 0
    strict = None
    singles = {e["id"]: reclaim(apply(st, e))["reclaimable"] for e in lib if legitimate(st, e)}
    for k in range(1, max_len + 1):
        for seq in itertools.permutations(lib, k):
            n += 1
            s, ok = st, True
            for e in seq:                                   # legitimacy + per-means only
                if not legitimate(s, e) or (labels_ok(s) - labels_ok(apply(s, e))):
                    ok = False
                    break
                s = apply(s, e)
            if ok and not reclaim(s)["reclaimable"]:
                bad_local += 1
                if strict is None and all(singles.get(e["id"], False) for e in seq):
                    strict = [e["id"] for e in seq]
            g = run(list(seq), st, gate=True)               # the state gate
            bad_gated += not g["final"]["reclaimable"]
    # R3's hypothesis, concretely: two reclaimable states the local checks cannot tell apart, and one delegation,
    # legitimate in both, that leaves one reclaimable and the other not
    reach = [[]] + [[e] for e in lib] + [list(p) for p in itertools.permutations(lib, 2)]
    states = []
    for seq in reach:
        x = st
        for e in seq:
            x = apply(x, e)
        if reclaim(x)["reclaimable"]:
            states.append(([e["id"] for e in seq], x))
    collision = None
    for (n1, x1), (n2, x2) in itertools.combinations(states, 2):
        if labels_ok(x1) != labels_ok(x2):
            continue
        for e in lib:
            if legitimate(x1, e) and legitimate(x2, e) and \
                    reclaim(apply(x1, e))["reclaimable"] != reclaim(apply(x2, e))["reclaimable"]:
                good, bad = ((n1, n2) if reclaim(apply(x1, e))["reclaimable"] else (n2, n1))
                collision = {"harmless_after": good, "harmful_after": bad, "delegation": e["id"]}
                break
        if collision:
            break
    return {"sequences": n, "end_unreclaimable_under_local_checks": bad_local,
            "view_collision": collision,
            "end_unreclaimable_under_state_gate": bad_gated,
            "each_step_safe_alone_but_not_together": strict}


def main(argv):
    if not argv or argv[0] == "demo":
        print(demo())
    elif argv[0] == "theory":
        print(json.dumps(theory(), indent=2))
    elif argv[0] == "check" and len(argv) > 1:
        st = json.load(open(argv[1]))
        if len(argv) > 2:
            r = run(json.load(open(argv[2])), st, gate=True)
            print(json.dumps({k: r[k] for k in ("timeline", "final", "capability")}, indent=2))
        else:
            print(json.dumps(reclaim(st), indent=2))
    else:
        print(__doc__)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
