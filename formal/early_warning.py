#!/usr/bin/env python3
"""
Checks: ecological hysteresis in the development of intelligence, why stock measures miss it, and the early-warning
signals that do not. (docs/LAWS.md, law 15; formal/regeneration.py G8; contradish/earlywarning.py)

    python3 formal/early_warning.py      every result CHECKED, or exit 1 (pure Python, seeded)

Known mathematics, not claimed as new: fold bifurcations and hysteresis in ecosystems (Scheffer et al., Nature 2001),
critical slowing down and its early-warning indicators (Wissel 1984; Scheffer et al., Nature 2009; Dakos et al. 2012).
What is checked is the translation. R is the capacity of a knowledge-generating process (a community, a field, a body
of independent contributors) with a recovery threshold A (below it, contributors leave faster than they arrive), a
small inflow iota of newcomers, and pressure h from substitution by an intelligence:

    dR/dt = r R (R/A - 1)(1 - R/K) - h R + iota

The accumulated stock of knowledge is S(t) = integral of R: what the process has produced so far.

  W1  critical slowing down: on the healthy branch the recovery rate -lambda (how fast the capacity returns after a
      small shock) falls to 0 as pressure approaches the tipping point h_c (exact roots, no simulation)
  W2  hysteresis: raising h past h_c collapses the capacity; lowering h back below h_c does not restore it until h
      falls to a much lower recovery point h_r; over [h_r, h_c] the state depends on history
  W3  early warning: as h rises slowly with noise, the variance and lag-1 autocorrelation of the capacity trend upward
      before the collapse (Kendall tau above every one of 20 runs held at constant pressure), and the warning is
      significant well before the collapse
  W4  stock blindness: the accumulated stock S rises through the whole approach and is still rising when the warning
      becomes significant; a stock-based alarm (S's growth rate halving) sounds only at or after the collapse
"""
import math
import random
import sys

OK = []
r, A, K, IOTA = 1.0, 0.2, 1.0, 0.05


def check(name, cond, detail=""):
    OK.append((name, bool(cond), detail))


def f(R, h):
    return r * R * (R / A - 1) * (1 - R / K) - h * R + IOTA


def fprime(R, h):
    return r * ((2 * R / A - 1) * (1 - R / K) - R * (R / A - 1) / K) - h


def roots(h):
    """Real roots in (0, K] of the cubic f(R, h) = 0, by sign changes on a fine grid then bisection."""
    out, n = [], 20000
    prev = f(1e-9, h)
    for i in range(1, n + 1):
        x = K * i / n
        cur = f(x, h)
        if prev == 0 or prev * cur < 0:
            lo, hi = K * (i - 1) / n, x
            for _ in range(80):
                mid = (lo + hi) / 2
                lo, hi = (mid, hi) if f(lo, h) * f(mid, h) > 0 else (lo, mid)
            out.append((lo + hi) / 2)
        prev = cur
    return out


def upper(h):
    rs = [x for x in roots(h) if fprime(x, h) < 0]
    return max(rs) if rs and max(rs) > 0.4 else None


hs = [k / 1000 for k in range(0, 2001)]
up = [(h, upper(h)) for h in hs]
h_c = max(h for h, u in up if u is not None)
lam = [(h, fprime(u, h)) for h, u in up if u is not None and h >= 0.3]
w1 = all(l < 0 for _, l in lam) and all(abs(a[1]) > abs(b[1]) for a, b in zip(lam, lam[1:])) and abs(lam[-1][1]) < 0.05
check("W1 critical slowing down: the recovery rate on the healthy branch falls to 0 at the tipping point", w1,
      "h_c = %.3f; recovery rate %.3f at h = 0.3, %.3f at h = %.2f, %.4f at h = %.3f"
      % (h_c, -lam[0][1], -[l for h, l in lam if abs(h - 0.6) < 1e-9][0], 0.6, -lam[-1][1], lam[-1][0]))


def settle(R, h, T=400.0, dt=0.01):
    for _ in range(int(T / dt)):
        R = max(0.0, R + dt * f(R, h))
    return R


path_up, R = [], settle(0.9, 0.0)
grid = [k / 100 for k in range(0, int(h_c * 100) + 6)]
for h in grid:
    R = settle(R, h, T=200)
    path_up.append(R)
path_down = []
for h in reversed(grid):
    R = settle(R, h, T=200)
    path_down.append(R)
path_down.reverse()
h_r = max(h for h, d in zip(grid, path_down) if d > 0.4)
split = [h for h, u, d in zip(grid, path_up, path_down) if u > 0.4 and d < 0.4]
check("W2 hysteresis: past h_c the capacity collapses and returns only when pressure falls to a much lower h_r",
      path_up[-1] < 0.4 and h_r < h_c - 0.2 and split and min(split) <= h_r + 0.011 and max(split) >= h_c - 0.011,
      "collapse at h_c = %.2f; recovery only once pressure is back down to %.2f; state depends on history for h "
      "in [%.2f, %.2f]" % (h_c, h_r, min(split), max(split)))


def run(seed, ramp, T=3000.0, dt=0.01, sigma=0.012, h0=0.3):
    rng = random.Random(seed)
    R, S, xs, ss, ts = settle(0.9, h0), 0.0, [], [], []
    for k in range(int(T / dt)):
        t = k * dt
        h = h0 + (h_c + 0.05 - h0) * t / T if ramp else h0
        R = max(0.0, R + dt * f(R, h) + sigma * math.sqrt(dt) * rng.gauss(0, 1))
        S += R * dt
        if k % 100 == 0:
            xs.append(R)
            ss.append(S)
            ts.append(t)
    return xs, ss, ts


def smooth(xs, bw=25):
    w = [math.exp(-0.5 * (j / bw) ** 2) for j in range(-3 * bw, 3 * bw + 1)]
    out = []
    for i in range(len(xs)):
        num = den = 0.0
        for j, wj in enumerate(w):
            k = i + j - 3 * bw
            if 0 <= k < len(xs):
                num += wj * xs[k]
                den += wj
        out.append(num / den)
    return out


def indicators(xs, win=300):
    res = [a - b for a, b in zip(xs, smooth(xs))]
    var, ac = [], []
    for i in range(win, len(res) + 1):
        seg = res[i - win:i]
        m = sum(seg) / win
        v = sum((x - m) ** 2 for x in seg) / win
        c = sum((seg[j] - m) * (seg[j + 1] - m) for j in range(win - 1)) / win
        var.append(v)
        ac.append(c / v if v else 0.0)
    return var, ac


def tau(ys):
    n, s = len(ys), 0
    step = max(1, n // 300)
    pts = ys[::step]
    for i in range(len(pts)):
        for j in range(i + 1, len(pts)):
            s += (pts[j] > pts[i]) - (pts[j] < pts[i])
    m = len(pts)
    return s / (m * (m - 1) / 2)


xs, ss, ts = run(7, True)
collapse = next(i for i, x in enumerate(xs) if x < 0.4)
pre = xs[:collapse - 20]
var, ac = indicators(pre)
tv, ta = tau(var), tau(ac)
null_v, null_a = [], []
for seed in range(100, 120):
    nx, _, _ = run(seed, False, T=ts[collapse - 20] + 1)
    v0, a0 = indicators(nx)
    null_v.append(tau(v0))
    null_a.append(tau(a0))
# when does the warning become significant? the first window end at which tau on data so far exceeds every null run
warn = None
for end in range(600, len(pre), 50):
    v1, a1 = indicators(pre[:end])
    if tau(v1) > max(null_v) and tau(a1) > max(null_a):
        warn = end
        break
check("W3 early warning: variance and autocorrelation trend up before the collapse, above every constant-pressure run",
      tv > max(null_v) and ta > max(null_a) and warn is not None and warn < collapse - 200,
      "Kendall tau variance %.2f (null max %.2f), autocorrelation %.2f (null max %.2f); collapse at t = %.0f, "
      "significant warning by t = %.0f" % (tv, max(null_v), ta, max(null_a), ts[collapse], ts[warn] if warn else -1))

rate = [(ss[i + 50] - ss[i]) / (ts[i + 50] - ts[i]) for i in range(len(ss) - 50)]
alarm = next(i for i in range(len(rate)) if rate[i] < 0.5 * rate[0])
rising = all(b > a for a, b in zip(ss[:collapse], ss[1:collapse + 1]))
check("W4 stock blindness: the accumulated stock rises through the approach and at the warning; a stock alarm sounds "
      "only at or after the collapse", rising and warn is not None and ss[warn] < ss[collapse] and alarm + 50 >= collapse,
      "stock at the warning %.0f, at the collapse %.0f, still rising; stock alarm at t = %.0f (collapse t = %.0f, "
      "warning t = %.0f)" % (ss[warn], ss[collapse], ts[alarm + 50], ts[collapse], ts[warn]))

for nm, c, dt in OK:
    print("%-8s %s%s" % ("CHECKED" if c else "FAILED", nm, ("  [" + dt + "]") if dt else ""))
sys.exit(0 if all(c for _, c, _ in OK) else 1)
