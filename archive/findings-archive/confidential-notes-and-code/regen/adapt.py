"""Item 6: can preserving independent regenerability improve long-term performance, discovery and adaptation?
CONFIDENTIAL, offline. Synthetic; the assumptions below do the work and are stated, not discovered.

A world of N conditions. Each period a random condition is demanded; the demand is met if some live lineage has a
working rule for it. Lineages: the system's own, and L independent ones.
  shocks       with probability h per period the world changes: each lineage, independently, loses its rules for a
               random half of the conditions (a lineage's rules share a common origin, so they fail together)
  relearning   each lineage rebuilds each lost rule with probability r per period
  discovery    a new condition appears every D periods; each lineage finds a rule for it with probability q per period
  upkeep       each independent lineage costs u per period
Policies:
  monoculture  everything absorbed into the system (L = 0): cheapest
  preserved    the system plus L independent lineages kept regenerable
Score per period: share of demands met (and of new conditions covered), minus upkeep.
"""
import json
import random


def simulate(L, h, periods=4000, N=20, r=0.05, q=0.02, D=50, u=0.01, seed=0):
    rng = random.Random(seed)
    lineages = [set(range(N)) for _ in range(L + 1)]       # index 0: the system
    conds = N
    met = 0
    disc_wait = []
    pending = {}                                            # new condition -> period it appeared
    for t in range(periods):
        if t and t % D == 0:
            pending[conds] = t
            conds += 1
        if rng.random() < h:
            for lin in lineages:
                lost = set(rng.sample(range(conds), conds // 2))
                lin -= lost
        for lin in lineages:
            for c in range(conds):
                if c not in lin and c not in pending and rng.random() < r:
                    lin.add(c)
        for c in list(pending):
            for lin in lineages:
                if rng.random() < q:
                    lin.add(c)
            if any(c in lin for lin in lineages):
                disc_wait.append(t - pending.pop(c))
        c = rng.randrange(conds)
        met += any(c in lin for lin in lineages)
    return dict(L=L, h=h, met=met / periods, upkeep=u * L, net=met / periods - u * L,
                mean_discovery_wait=sum(disc_wait) / len(disc_wait) if disc_wait else None,
                undiscovered=len(pending))


def main():
    rows = []
    for h in (0.0, 0.005, 0.02, 0.05):
        for L in (0, 1, 3):
            rs = [simulate(L, h, seed=s) for s in range(8)]
            avg = {k: round(sum(x[k] for x in rs if x[k] is not None) / max(1, sum(1 for x in rs if x[k] is not None)), 4)
                   for k in ("met", "net", "mean_discovery_wait", "undiscovered")}
            rows.append(dict(h=h, L=L, **avg))
            print(dict(h=h, L=L, **avg))
    json.dump(rows, open("adapt.json", "w"), indent=1)


if __name__ == "__main__":
    main()
