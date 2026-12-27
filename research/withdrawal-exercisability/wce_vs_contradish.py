"""Withdrawal-conditioned exercisability (WCE) against contradish's existing machinery.

Audit script. It builds no feature and changes no module. Run from the repository root:

    python3 research/withdrawal-exercisability/wce_vs_contradish.py [REPO_ROOT]

The plan model is the one the audited package defines (RESEARCH_NOTE.md, section 1): a right r has plans; each plan
is a set of resource domains; E_r(F) = 1 iff some plan is disjoint from the failure set F. The assistant's domain "A"
is always in F (withdrawal). Prerequisites (a plan that needs another means to be usable first) make E a least
fixpoint, as in contradish.reclaim.usable.

Questions:
  Q1  Does reclaim.usable compute E(F) exactly when withdrawal and dependencies are declared as resources?
  Q2  Where do the shipped verdicts (reclaim.reclaim, fulfillment._status_one) disagree with WCE, and why?
  Q3  Does contradish's revocation-future machinery (transform._cut_sets) already quantify over failure sets?
"""
import itertools
import os
import random
import sys

REPO = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else os.getcwd())
sys.path.insert(0, REPO)
from contradish import fulfillment, reclaim  # noqa: E402
from contradish.transform import _cut_sets  # noqa: E402

OUT = []


def say(*a):
    s = " ".join(str(x) for x in a)
    OUT.append(s)
    print(s)


# ---------------------------------------------------------------- independent plan model (no contradish code)

def E(means, right, failed):
    """Least fixpoint over means. means: {name: [(set_of_domains, [prerequisite means])]}."""
    ok, changed = set(), True
    while changed:
        changed = False
        for m, plans in means.items():
            if m in ok:
                continue
            if any(not (doms & failed) and all(q in ok for q in pre) for doms, pre in plans):
                ok.add(m)
                changed = True
    return right in ok


def k_resilient(means, right, domains, k):
    """E holds for every failure set of size <= k (the assistant 'A' always failed)."""
    return all(E(means, right, set(F) | {"A"}) for j in range(k + 1) for F in itertools.combinations(domains, j))


def min_cut(plans, domains):
    for j in range(len(domains) + 1):
        for F in itertools.combinations(domains, j):
            if all(P & set(F) for P in plans):
                return j
    return float("inf")


def max_disjoint(plans):
    best = 0
    for j in range(1, len(plans) + 1):
        for S in itertools.combinations(plans, j):
            if all(not (a & b) for a, b in itertools.combinations(S, 2)):
                best = j
    return best


# ---------------------------------------------------------------- encoding into a reclaim STATE

def to_reclaim(means, failed, domains):
    """Each plan becomes a path via 'self' needing '@d' for each domain d and its prerequisite means; a failed domain
    is held by 'system' (lost on withdrawal), a surviving one by 'both'."""
    st = reclaim.initial()
    st["resources"] = {d: ("system" if d in failed else "both") for d in set(domains) | {"A"}}
    st["means"] = {m: [{"via": "self", "expertise": False, "needs": ["@" + d for d in sorted(doms)] + list(pre)}
                       for doms, pre in plans] for m, plans in means.items()}
    return st


def wce_via_reclaim(means, right, domains, k):
    """k-resilience computed only by contradish.reclaim.usable, enumerating failure sets."""
    return all(right in reclaim.usable(to_reclaim(means, set(F) | {"A"}, domains))
               for j in range(k + 1) for F in itertools.combinations(domains, j))


# ---------------------------------------------------------------- Q1: exact agreement on random instances

def q1(trials=3000, seed=20261227):
    rng = random.Random(seed)
    agree = 0
    for _ in range(trials):
        m = rng.randint(2, 6)
        doms = ["d%d" % i for i in range(m)]
        names = ["r", "x", "y"]
        means = {}
        for n in names:
            plans = []
            for _ in range(rng.randint(0, 3)):
                ds = set(rng.sample(doms + ["A"], rng.randint(0, min(3, m))))
                pre = rng.sample([q for q in names if q != n], rng.randint(0, 1))
                plans.append((ds, pre))
            means[n] = plans
        k = rng.randint(0, 2)
        a = k_resilient(means, "r", doms, k)
        b = wce_via_reclaim(means, "r", doms, k)
        agree += a == b
    say("Q1  reclaim.usable over enumerated failure sets vs independent plan model: %d/%d agree" % (agree, trials))
    return agree == trials


# ---------------------------------------------------------------- Q2: shipped verdicts vs WCE

def q2():
    rows = []
    # C1: withdrawal only, dependency declared. The only copy of the log is held by the system.
    st = reclaim.initial()
    st["resources"]["raw_log"] = "system"
    r1 = reclaim.reclaim(st)["reclaimable"]
    st["resources"]["raw_log"] = "both"
    r2 = reclaim.reclaim(st)["reclaimable"]
    means = {"read": [({"raw_log"}, [])], "revoke": [(set(), ["read"])]}
    w1 = E(means, "revoke", {"A", "raw_log"})
    w2 = E(means, "revoke", {"A"})
    rows.append(("C1 log held only by the system", r1, w1))
    rows.append(("C1' log copied to the person", r2, w2))

    # C2: two routes labelled 'independent' that both run through one outside provider X.
    st = reclaim.initial()
    st["means"]["revoke"] = [{"via": "independent", "expertise": False, "needs": ["read"]},
                             {"via": "independent", "expertise": False, "needs": ["read"]}]
    r = reclaim.reclaim(st)["reclaimable"]
    means = {"read": [(set(), [])], "revoke": [({"X"}, ["read"]), ({"X"}, ["read"])]}
    w0 = k_resilient(means, "revoke", ["X", "Y"], 0)
    w1 = k_resilient(means, "revoke", ["X", "Y"], 1)
    rows.append(("C2 two 'independent' routes via one provider, k=0", r, w0))
    rows.append(("C2 same, k=1 (provider may fail)", r, w1))

    # C3: Fano plane. 7 domains, the 7 lines are the plans.
    lines = [{1, 2, 3}, {1, 4, 5}, {1, 6, 7}, {2, 4, 6}, {2, 5, 7}, {3, 4, 7}, {3, 5, 6}]
    plans = [frozenset("p%d" % i for i in L) for L in lines]
    doms = ["p%d" % i for i in range(1, 8)]
    means = {"revoke": [(set(P), []) for P in plans]}
    tau, nu = min_cut(plans, doms), max_disjoint(plans)
    res2 = wce_via_reclaim(means, "revoke", doms, 2)
    res3 = wce_via_reclaim(means, "revoke", doms, 3)
    say("C3  Fano plans: minimum cut tau=%s, max disjoint plans nu=%d; 2-resilient %s, 3-resilient %s (via reclaim)"
        % (tau, nu, res2, res3))
    say("    a 'k+1 disjoint fallbacks' standard needs nu >= 3 for k=2 and so rejects a 2-resilient family")
    # transform's revocation-future machinery on the same family, plans encoded as delegation chains of links
    mem = {"authority": {"revoke": {"chains": [{"from": "2026-01-01", "until": None,
                                               "links": [{"id": d, "issuer": "owner of " + d} for d in sorted(P)]}
                                              for P in plans]}}}
    cuts = _cut_sets([mem])
    brute = [F for j in range(1, 8) for F in itertools.combinations(doms, j)
             if all(P & set(F) for P in plans) and not any(set(G) < set(F) for G in [
                 H for jj in range(1, j) for H in itertools.combinations(doms, jj) if all(P & set(H) for P in plans)])]
    say("Q3  transform._cut_sets on the Fano chains: %d sets, min size %d; brute-force minimal cuts %d (+ all-grants set)"
        % (len(cuts), min(len(c) for c in cuts), len(brute)))
    say("    _cut_sets returns minimal hitting sets: the k-failure quantifier already exists for revocable grants")

    # C4: location-blindness. Same memory content; the parameters needed to act are held either only by the
    # assistant's store or also by the person. FULFILLMENT's input has no field for where they are held.
    cfg = {"obligations": {"refund": {"tool": "issue_refund", "params": ["order_id", "card_token"],
                                      "authority": None}}}
    ob = {"id": "o1", "type": "refund", "due": "2026-12-31", "params": {"order_id": "A17", "card_token": "tok"}}
    fut = [{"label": "no revocation", "revoked": {}}]
    s_sys = fulfillment._status_one({"authority": {}}, cfg, ob, "2026-12-27", fut)["status"]
    s_both = fulfillment._status_one({"authority": {}}, cfg, ob, "2026-12-27", fut)["status"]
    st = reclaim.initial()
    st["means"]["refund"] = [{"via": "self", "expertise": False, "needs": ["@refund_params"]}]
    st["resources"]["refund_params"] = "system"
    u_sys = "refund" in reclaim.usable(st)
    st["resources"]["refund_params"] = "both"
    u_both = "refund" in reclaim.usable(st)
    say("C4  location-blindness: fulfillment status %s / %s (params only in assistant store / also with person);"
        " reclaim.usable %s / %s; plan model %s / %s" % (s_sys, s_both, u_sys, u_both,
                                                       E({"refund": [({"store"}, [])]}, "refund", {"A", "store"}),
                                                       E({"refund": [({"store"}, [])]}, "refund", {"A"})))

    say("")
    say("%-52s %-10s %s" % ("case", "reclaim", "WCE"))
    for name, a, b in rows:
        say("%-52s %-10s %s%s" % (name, a, b, "" if a == b else "   <- disagree"))
    return rows


if __name__ == "__main__":
    ok = q1()
    q2()
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "results", "wce_vs_contradish.txt")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w") as f:
        f.write("\n".join(OUT) + "\n")
    sys.exit(0 if ok else 1)
