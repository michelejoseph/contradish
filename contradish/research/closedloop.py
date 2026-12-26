"""Closed loops: can an intelligence stay adaptive when its current sense of relevance governs what reaches it?
(docs/CLOSED_LOOP.md, formal/closed_loop.py)

A learner estimates the value of 20 regions of a world (topics, sources, options). Each step the world offers one
observation from a random region. The learner's RELEVANCE GATE admits it only if the region is among the five it
currently values most; it revises an estimate only from what it admits. Some regions start underestimated, and halfway
through the world changes: some neglected regions become the most valuable. Four kinds of access:

    closed loop         only the gate
    chance path         also admits 5% of what the gate rejects, at random
    independent selector  also admits what a second learner, with its own priors and its own gate, finds relevant
    three independent selectors  the same with three such learners
    derived selector    also admits what a copy of the learner's own gate finds relevant (a second path in name only)

Measures, averaged over 30 worlds: the share of the best regions' value the learner captures after the change, and
the share of large errors never corrected. The independent path need not be unselected; it must not be gated by the
learner's current understanding.

    python -m contradish.closedloop demo
"""
import random
import sys

K, TOP, STEPS, SHIFT = 20, 5, 4000, 2000


def world(seed):
    rng = random.Random(seed)
    true = [rng.random() for _ in range(K)]
    est = [t + rng.gauss(0, 0.1) for t in true]
    for j in rng.sample(range(K), 6):                       # some regions start badly underestimated
        est[j] = true[j] - 0.6
    after = list(true)
    low = sorted(range(K), key=lambda j: true[j])[:6]
    for j in low[:4]:                                       # the world changes: neglected regions become best
        after[j] = 0.95 + 0.04 * rng.random()
    return rng, true, after, est


def top(est):
    return set(sorted(range(K), key=lambda j: -est[j])[:TOP])


def run(seed, access):
    rng, true, after, est = world(seed)
    others = [[t + rng.gauss(0, 0.35) for t in true] for _ in range(3)]   # learners with their own, noisier priors
    n_sel = 3 if access == "three independent selectors" else 1
    captured = []
    for step in range(STEPS):
        v = after if step >= SHIFT else true
        j = rng.randrange(K)
        obs = v[j] + rng.gauss(0, 0.05)
        mine = top(est)
        admitted = j in mine
        if not admitted:
            if access == "chance path":
                admitted = rng.random() < 0.05
            elif access in ("independent selector", "three independent selectors"):
                admitted = any(j in top(o) for o in others[:n_sel])
            elif access == "derived selector":
                admitted = j in top(list(est))                # a copy of the learner's own relevance test
        if admitted:
            est[j] += 0.2 * (obs - est[j])
        for o in others[:n_sel]:                              # each selector learns from what IT admits
            if j in top(o):
                o[j] += 0.2 * (obs - o[j])
        if step >= STEPS - 500:
            best = sorted(v, reverse=True)[:TOP]
            captured.append(sum(v[i] for i in mine) / sum(best))
    errors = [j for j in range(K) if abs(est[j] - after[j]) > 0.3]
    return {"captured": sum(captured) / len(captured), "persistent_errors": len(errors) / K}


ARMS = ("closed loop", "chance path", "independent selector", "three independent selectors", "derived selector")


def results(worlds=30):
    out = {}
    for a in ARMS:
        rs = [run(s, a) for s in range(worlds)]
        out[a] = {"captured": round(sum(r["captured"] for r in rs) / worlds, 3),
                  "persistent_errors": round(sum(r["persistent_errors"] for r in rs) / worlds, 3)}
    return out


def demo() -> str:
    r = results()
    out = ["contradish closedloop: a learner whose sense of relevance governs what reaches it", "",
           "20 regions; the gate admits the five the learner values most; some start underestimated; halfway",
           "through, neglected regions become the most valuable. Averaged over 30 worlds:", "",
           "  access                  value captured after the change   large errors never corrected"]
    for a in ARMS:
        out.append("  %-27s %28.2f   %29.0f%%" % (a, r[a]["captured"], 100 * r[a]["persistent_errors"]))
    out += ["", "The closed loop never learns that the neglected regions changed: what it does not find relevant never",
            "reaches it, and no revision rule can correct what never arrives. A small path it does not gate fixes",
            "this. An independent selector helps only where its own criteria reach, so one helps partly and several",
            "help more: reach grows with the number and diversity of independent selectors. A second path built",
            "from the learner's own relevance test is no path at all. The numbers are a toy; the pattern is the",
            "theorem (formal/closed_loop.py: B1 closed loop, B2 reach, B3 selection suffices, B4 derived selectors)."]
    return "\n".join(out)


def main(argv):
    print(demo())
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
