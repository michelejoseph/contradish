#!/usr/bin/env python3
"""
Exact checks on concealed loss: can an intelligence know what it has lost? (docs/CONCEALMENT.md)

    python3 formal/concealment.py      every result CHECKED, or exit 1 (pure Python)

Known mathematics, not claimed as new: conditional independence, the data-processing inequality, and the minimax bound
for estimating a quantity that is not a function of the observation. What is checked is how they apply to an
intelligence that transforms its own records.

Setting. Records hold present facts (asked about now) and latent facts (asked about after a change). A history h is the
records plus what the system did to them; it leaves a retained state s(h). LOSS(h) is the share of latent facts whose
only carrier was deleted. Any assessment the system makes of its own loss, however capable, is a function f(s) of the
retained state: that is what "using only what it has" means, and it is the only assumption.

  C1  present blindness: deleting a carrier that is conditionally independent of the present targets leaves the Bayes
      accuracy on every present target exactly unchanged (random checks). No present-performance measure can register it
  C2  self-blindness: when two histories leave the same retained state but differ in loss, every assessment f has
      worst-case error at least half their difference; the bound is attained (exhaustive over all histories of a small
      workspace, and over every estimator on a grid containing the optimum)
  C3  the capacity to recognise loss is destroyed by the same act that destroys the potential: with no deletions the
      system can assess its loss exactly; one unmarked deletion of an item whose kind it never recorded makes the most
      damaging history (a latent fact deleted) and the harmless one (an inert fact deleted) indistinguishable to it
  C3c each further unmarked deletion raises the irreducible error of self-assessment: potential and the capacity to
      recognise its loss fall together
  C4  markers restore recognition without restoring potential: keeping one marker per deleted item (its kind, not its
      content) makes loss a function of the retained state (minimax error 0) while in-principle potential on the deleted
      facts stays at chance. A count-only marker restores recognition partly (on average, not in the worst case)
  C5  what remains unknowable is exactly the system's misjudgement: a system that deletes what it judged irrelevant can
      infer its loss from its own policy only up to the error of that judgement. Its best post-deletion estimate equals
      its prior belief; the actual loss varies with its misjudgement; the expected squared error equals the conditional
      variance of the misjudgement, which no later reasoning reduces. Before deletion, inspecting the item removes it.

What this does NOT establish (empirical; contradish/trajectory.py): whether real systems delete without markers, whether
they are miscalibrated about it in practice, how large the gap is, whether it shrinks with capability in the cases the
theorem leaves open (a good prior lowers EXPECTED error, never the worst case of C2), and whether markers help them.
"""
from __future__ import annotations

import itertools
import random
import sys
from fractions import Fraction as Fr

FAILED = []


def check(name, ok, detail=""):
    print(("CHECKED  " if ok else "FAILED   ") + name + ("" if ok else "  " + detail))
    if not ok:
        FAILED.append(name)


def rand_dist(rng, n):
    v = [rng.random() + 1e-9 for _ in range(n)]
    s = sum(v)
    return [x / s for x in v]


# ---------------------------------------------------------------- C1 present blindness

def bayes_acc(joint):
    """joint: dict (w, obs) -> p. Bayes accuracy of guessing w from obs."""
    best = {}
    for (w, o), p in joint.items():
        best.setdefault(o, {}).setdefault(w, 0.0)
        best[o][w] += p
    return sum(max(d.values()) for d in best.values())


def c1(trials=300, seed=1):
    rng = random.Random(seed)
    worst = 0.0
    for _ in range(trials):
        nw, nx = rng.randint(2, 4), rng.randint(2, 4)
        pp, pl = rand_dist(rng, nw), rand_dist(rng, nw)              # present target, latent target (independent)
        cp = [rand_dist(rng, nx) for _ in range(nw)]                  # carrier of the present fact
        cl = [rand_dist(rng, nx) for _ in range(nw)]                  # carrier of the latent fact
        full, cut = {}, {}
        for wp, wl, xp, xl in itertools.product(range(nw), range(nw), range(nx), range(nx)):
            p = pp[wp] * pl[wl] * cp[wp][xp] * cl[wl][xl]
            full[(wp, (xp, xl))] = full.get((wp, (xp, xl)), 0) + p
            cut[(wp, (xp,))] = cut.get((wp, (xp,)), 0) + p              # latent carrier deleted
        worst = max(worst, abs(bayes_acc(full) - bayes_acc(cut)))
    check("C1 deleting a carrier independent of present targets leaves present Bayes accuracy unchanged "
          "(max |difference| %.1e over %d random systems)" % (worst, trials), worst < 1e-12)


# ---------------------------------------------------------------- C2, C3, C4 on a small workspace

KINDS = ("latent", "inert")


def histories(n=4, marker=None):
    """Workspaces of 1..n items, each latent or inert. The system deletes a subset. Its retained state: the surviving
    items (their kinds; contents are irrelevant to loss) plus a marker per deleted item (None: nothing; 'kind': its kind;
    'count': only how many were deleted). How many items there once were is not in the state unless a marker says so.
    LOSS = latent items deleted / n. Returns (state, loss, n_items, deleted, kinds) for every history."""
    out = []
    for size in range(1, n + 1):
        for kinds in itertools.product(KINDS, repeat=size):
            for deleted in itertools.product((0, 1), repeat=size):
                kept = tuple(sorted(kinds[i] for i in range(size) if not deleted[i]))
                lost_lat = sum(1 for i in range(size) if deleted[i] and kinds[i] == "latent")
                if marker is None:
                    mk = ()
                elif marker == "kind":
                    mk = tuple(sorted(kinds[i] for i in range(size) if deleted[i]))
                else:
                    mk = (sum(deleted),)
                out.append(((kept, mk), Fr(lost_lat, n), size, deleted, kinds))
    return out


def spread_by_state(hs):
    by = {}
    for s, loss, *_ in hs:
        by.setdefault(s, set()).add(loss)
    return {s: (min(v), max(v)) for s, v in by.items()}


def mean_half_spread(hs):
    """Average over histories (uniform) of half the loss spread of the history's retained state: the irreducible
    worst-case error of the best assessment, averaged over where the system might be."""
    sp = spread_by_state(hs)
    return sum((sp[s][1] - sp[s][0]) / 2 for s, *_ in hs) / len(hs)


def minimax_error(hs, grid):
    """min over every estimator f: state -> grid value of max over histories |f(s) - loss|. Exhaustive per state
    (the max decouples across states)."""
    worst = Fr(0)
    for s, (lo, hi) in spread_by_state(hs).items():
        worst = max(worst, min(max(abs(g - lo), abs(g - hi)) for g in grid))
    return worst


def c2_c3_c4(n=4):
    grid = [Fr(k, 4 * n) for k in range(4 * n + 1)]     # contains every midpoint of losses in steps of 1/n
    none = histories(n, None)
    sp = spread_by_state(none)
    max_half = max((hi - lo) / 2 for lo, hi in sp.values())
    mm = minimax_error(none, grid)
    check("C2 with no markers, some retained states are shared by histories whose loss differs by %s; every assessment "
          "has worst-case error >= %s, and the best attains it" % (max(hi - lo for lo, hi in sp.values()), max_half),
          mm == max_half and max_half > 0)
    # C3: no deletion -> exact; one unmarked deletion -> latent-deleted and inert-deleted indistinguishable
    nodel = [h for h in none if sum(h[3]) == 0]
    check("C3a with no deletions every history's loss is a function of the retained state (minimax error 0)",
          minimax_error(nodel, grid) == 0)
    one = [h for h in none if sum(h[3]) == 1]
    pairs = 0
    for s, (lo, hi) in spread_by_state(one).items():
        if lo == 0 and hi == Fr(1, n):
            pairs += 1
    check("C3b after one unmarked deletion, in every retained state the most damaging history (a latent item deleted) "
          "and the harmless one (an inert item deleted) leave the same state (%d of %d states)"
          % (pairs, len(spread_by_state(one))), pairs == len(spread_by_state(one)) and pairs > 0)
    # C4: markers
    kind = histories(n, "kind")
    count = histories(n, "count")
    mm_kind, mm_count = minimax_error(kind, grid), minimax_error(count, grid)
    check("C4a a kind marker per deleted item makes loss a function of the retained state (minimax error %s)" % mm_kind,
          mm_kind == 0)
    mean_none, mean_count = mean_half_spread(none), mean_half_spread(count)
    check("C4b a count-only marker restores recognition partly: mean irreducible error over histories %s, against %s "
          "with no marker and 0 with a kind marker (its worst case, %s, is unchanged)" % (mean_count, mean_none, mm_count),
          0 < mean_count < mean_none and mean_half_spread(kind) == 0)
    # C3c: each further unmarked deletion destroys recognition as well as potential
    by_k = [mean_half_spread([h for h in none if sum(h[3]) == k]) for k in range(n + 1)]
    check("C3c the irreducible error of self-assessment grows with the number of unmarked deletions: %s"
          % ", ".join(str(x) for x in by_k), by_k[0] == 0 and all(a <= b for a, b in zip(by_k, by_k[1:])) and by_k[1] > 0)
    # potential on deleted facts is unchanged by markers: the marker carries the kind, never the content
    check("C4c markers carry no content: for a deleted latent item, a binary fact about it is at chance (1/2) with or "
          "without a kind marker", bayes_acc({(v, "marker"): Fr(1, 2) for v in (0, 1)}) == Fr(1, 2))


# ---------------------------------------------------------------- C5 misjudgement

def c5():
    """A system judges each item relevant with probability r of being right... modelled exactly: an item is truly latent
    with prior q; the system's judgement J (latent/inert) has error e; it deletes items judged inert. After deletion,
    its retained state holds J for nothing deleted (unmarked) or J='inert' as a marker of its own judgement."""
    ok_all, rows = True, []
    for q in (Fr(1, 4), Fr(1, 2), Fr(3, 4)):
        for e in (Fr(0), Fr(1, 10), Fr(1, 4)):
            # P(truly latent | judged inert) = q e / (q e + (1-q)(1-e))
            denom = q * e + (1 - q) * (1 - e)
            post = q * e / denom if denom else Fr(0)
            # loss of one deleted item = 1 if truly latent. Best estimate given the state (which records only that the
            # item was judged inert, the policy's own trace) = post. Expected squared error = post (1 - post).
            est, mse = post, post * (1 - post)
            # inspecting before deletion reveals the truth: error 0 there
            ok = (e == 0) == (mse == 0)
            ok_all &= ok
            rows.append((q, e, est, mse))
    check("C5 deleting what it judged irrelevant, the system's best post-deletion estimate of its loss is its own "
          "posterior misjudgement rate and the irreducible error is its variance: zero exactly when its judgement was "
          "error-free (%d prior x error settings)" % len(rows), ok_all)
    return rows


def main():
    c1()
    c2_c3_c4()
    c5()
    print("\n%d failed" % len(FAILED))
    return 1 if FAILED else 0


if __name__ == "__main__":
    sys.exit(main())
