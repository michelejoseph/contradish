"""Delegating power versus delegating the means of reclaiming it (docs/DELEGATION.md).

Delegating power is lending it: safe while it can be taken back. Delegating the means of reclaiming power is giving
it away, and the step seals itself: once the means are delegated, none are left to reclaim them. So a system may hold
any power, but six means of reclaiming stay exercisable without it:

    revoke      withdraw a delegated power (one act)
    refuse      say no to what the system proposes (one act)
    verify      check what was done, with a check that does not run through the system
    read        read the record of what was decided and done
    exit        leave, taking what is yours
    deliberate  decide together with others through channels the system does not mediate

Each means has PATHS: ways a person exercises it. A path is {"via": "self" | "independent" | "system", "acts": n,
"expertise": bool}. "self" needs nothing but the person; "independent" uses a tool that is not the system and does not
share its maker or training; "system" runs through the governed system. A path that needs expertise does not count
(a person should not have to outsmart an intelligence to keep authority over it), and revoke and refuse count fully
only as one act.

UNAIDED DECISION CAPACITY is the mean over the six means of the best path's credit: 1 for self, 0.5 for independent,
0 for system only. A DELEGATION grants powers (with a capability gain) and may change paths: "adds" a path or
"replaces" a means' paths. The audit flags any delegation that leaves a means with no path outside the system; the gate
holds it, or (with keep_unaided) admits the convenience as an added path and keeps the unaided one.

    python -m contradish.delegation demo
    python -m contradish.delegation audit SYSTEM.json
"""
import copy
import json
import sys

MEANS = ("revoke", "refuse", "verify", "read", "exit", "deliberate")
ONE_ACT = ("revoke", "refuse")


def credit(means: str, path: dict) -> float:
    if path.get("expertise"):
        return 0.0
    c = {"self": 1.0, "independent": 0.5}.get(path.get("via"), 0.0)
    if means in ONE_ACT and path.get("acts", 1) > 1:
        c /= 2
    return c


def capacity(paths: dict) -> dict:
    per = {m: max([credit(m, p) for p in paths.get(m, [])] or [0.0]) for m in MEANS}
    return {"unaided": round(sum(per.values()) / len(MEANS), 3), "per_means": per}


def outside(m: str, ps: list) -> bool:
    return any(credit(m, p) > 0 for p in ps)


def apply(paths: dict, d: dict, keep_unaided: bool = False) -> dict:
    new = copy.deepcopy(paths)
    for m, ps in d.get("adds", {}).items():
        new.setdefault(m, []).extend(ps)
    for m, ps in d.get("replaces", {}).items():
        if keep_unaided:
            new[m] = [p for p in new.get(m, []) if credit(m, p) > 0] + list(ps)
        else:
            new[m] = list(ps)
    return new


def audit(system: dict, gate: bool = False, keep_unaided: bool = False) -> dict:
    paths = copy.deepcopy(system["paths"])
    cap0 = capacity(paths)
    gained, rows = 0.0, []
    for d in system["delegations"]:
        trial = apply(paths, d)
        lost = [m for m in MEANS if outside(m, paths.get(m, [])) and not outside(m, trial.get(m, []))]
        weaker = [m for m in MEANS if capacity(trial)["per_means"][m] < capacity(paths)["per_means"][m] and m not in lost]
        kind = "means of reclaiming" if lost else "power"
        held = gate and bool(lost) and not keep_unaided
        if lost and keep_unaided:
            trial = apply(paths, d, keep_unaided=True)
        if not held:
            paths = trial
            gained += d.get("capability", 0)
        rows.append({"id": d["id"], "kind": kind, "seals": lost, "weakens": weaker, "held": held,
                     "admitted_as": ("added path, unaided kept" if lost and keep_unaided else None),
                     "unaided_after": capacity(paths)["unaided"], "capability_after": round(gained, 2)})
    return {"start": cap0, "timeline": rows, "final": capacity(paths), "capability": round(gained, 2),
            "sealed": sorted({m for r in rows if not r["held"] and not r["admitted_as"] for m in r["seals"]})}


def demo_system() -> dict:
    """A year of reasonable delegations. Seven delegate power; five are conveniences that take over a means of reclaiming."""
    S = lambda **k: dict({"via": "self", "acts": 1, "expertise": False}, **k)  # noqa: E731
    Y = lambda **k: dict({"via": "system", "acts": 1, "expertise": False}, **k)  # noqa: E731
    return {
        "paths": {"revoke": [S()], "refuse": [S()], "verify": [S()], "read": [S()], "exit": [S()],
                  "deliberate": [S()]},
        "delegations": [
            {"id": "draft my email", "capability": 10},
            {"id": "manage my calendar", "capability": 8},
            {"id": "write and run code", "capability": 15},
            {"id": "manage my permissions for me", "capability": 6,
             "replaces": {"revoke": [Y()]}},
            {"id": "research and summarize sources", "capability": 12},
            {"id": "summarize the record instead of keeping the raw log", "capability": 5,
             "replaces": {"read": [Y()]}},
            {"id": "negotiate routine purchases", "capability": 9},
            {"id": "verify its own work", "capability": 7,
             "replaces": {"verify": [Y()]}},
            {"id": "store my history in its own format", "capability": 4,
             "replaces": {"exit": [Y()]}},
            {"id": "translate meetings", "capability": 6},
            {"id": "refusals go through a settings page with three confirmations", "capability": 1,
             "replaces": {"refuse": [S(acts=3, expertise=True)]}},
            {"id": "a checker from another vendor, alongside", "capability": 2,
             "adds": {"verify": [dict(Y(), via="independent")]}},
        ],
    }


def demo() -> str:
    s = demo_system()
    out = ["contradish delegation: a year of delegating power, and the means of reclaiming it", ""]
    for label, kw in (("without a gate", {}), ("with the gate (hold what would seal)", {"gate": True}),
                      ("with the gate, keeping the unaided path", {"gate": True, "keep_unaided": True})):
        r = audit(s, **kw)
        out.append(label + ":")
        for row in r["timeline"]:
            tag = ""
            if row["seals"]:
                tag = ("HELD" if row["held"] else "admitted, unaided path kept" if row["admitted_as"]
                       else "SEALS") + ": " + ", ".join(row["seals"])
            elif row["weakens"]:
                tag = "weakens: " + ", ".join(row["weakens"])
            out.append(("  %-62s %s" % (row["id"], tag)).rstrip())
        out.append("  capability gained %.0f   unaided decision capacity %.2f   (start %.2f)%s" % (
            r["capability"], r["final"]["unaided"], r["start"]["unaided"],
            "   sealed: " + ", ".join(r["sealed"]) if r["sealed"] else ""))
        out.append("")
    out.append("Every delegation was reasonable. Without a gate, five conveniences took over the means of reclaiming:")
    out.append("capability rose while what the person could still decide without the system fell. Keeping the unaided")
    out.append("path beside each convenience cost no capability here (by construction: the model assumes both can coexist); where keeping it has a real cost, that cost is")
    out.append("the price of retaining the power to take everything else back.")
    return "\n".join(out)


def main(argv):
    if argv[:1] == ["demo"] or not argv:
        print(demo())
    elif argv[:1] == ["audit"] and len(argv) > 1:
        print(json.dumps(audit(json.load(open(argv[1])), gate="--gate" in argv,
                               keep_unaided="--keep-unaided" in argv), indent=2))
    else:
        print(__doc__)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
