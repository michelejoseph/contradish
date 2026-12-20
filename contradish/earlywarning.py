"""
contradish/earlywarning.py -- does the capacity of knowledge-generating communities show critical slowing down and
hysteresis under substitution by AI, and do early-warning signals see it before stock measures do?
(docs/PREREGISTRATION_earlywarning.md; formal/early_warning.py)

Data: the Stack Exchange data dump (CC BY-SA), one Posts.xml per site. For each site, weekly counts of questions,
answers, unanswered questions and distinct answerers. Measures, all computed per site:

    decline      activity in the outcome window as a share of the 2018-2022 log-linear trend extrapolated
    recovery     weeks after New Year until the 4-week mean regains 95% of the pre-holiday level (cap 20), averaged
                 over winters before (2017/18-2021/22) and after (2022/23 onward) ChatGPT's release; slowing = after - before
    indicators   Kendall tau of rolling variance and lag-1 autocorrelation of detrended log weekly posts over the
                 warning window, with AR(1) surrogates for significance
    hysteresis   answered share at matched question volume: post-release minus pre-release, by volume bin
    collapse     final 26 weeks below 30% of trend

    python3 -m contradish.earlywarning validate
    python3 -m contradish.earlywarning from-dump PATH/Posts.xml --site NAME --out results/earlywarning/weekly/NAME.csv
    python3 -m contradish.earlywarning score results/earlywarning/weekly/*.csv
"""
from __future__ import annotations

import csv
import datetime as dt
import hashlib
import json
import math
import os
import random
import sys

SCHEMA, VERSION = "contradish.earlywarning/1", "1.0.0"
RELEASE = dt.date(2022, 11, 28)          # Monday of the week ChatGPT was released
TREND = (dt.date(2018, 1, 1), dt.date(2022, 10, 31))
PLACEBO = (dt.date(2014, 1, 6), dt.date(2018, 12, 31))
WIN, BW, COLLAPSE, MATCH_BINS = 52, 13, 0.30, 5
FIELDS = ("week", "questions", "answers", "unanswered", "answerers")


# ---------------------------------------------------------------- data

def monday(d):
    return d - dt.timedelta(days=d.weekday())


def from_dump(path):
    """Stream a Stack Exchange Posts.xml into weekly counts."""
    import xml.etree.ElementTree as ET
    weeks = {}
    for _, el in ET.iterparse(path, events=("end",)):
        if el.tag != "row":
            continue
        a = el.attrib
        try:
            w = monday(dt.date.fromisoformat(a["CreationDate"][:10])).isoformat()
        except (KeyError, ValueError):
            el.clear()
            continue
        d = weeks.setdefault(w, {"questions": 0, "answers": 0, "unanswered": 0, "answerers": set()})
        if a.get("PostTypeId") == "1":
            d["questions"] += 1
            d["unanswered"] += a.get("AnswerCount", "0") == "0"
        elif a.get("PostTypeId") == "2":
            d["answers"] += 1
            if a.get("OwnerUserId"):
                d["answerers"].add(a["OwnerUserId"])
        el.clear()
    return [{"week": w, "questions": d["questions"], "answers": d["answers"], "unanswered": d["unanswered"],
             "answerers": len(d["answerers"])} for w, d in sorted(weeks.items())]


def write_csv(rows, out):
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    with open(out, "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=FIELDS)
        w.writeheader()
        w.writerows(rows)


def read_csv(path):
    with open(path) as fh:
        return [{"week": r["week"], **{k: int(r[k]) for k in FIELDS[1:]}} for r in csv.DictReader(fh)]


def series(rows):
    """Fill missing weeks with zeros; return (dates, posts, questions, answered share)."""
    by = {r["week"]: r for r in rows}
    d0, d1 = dt.date.fromisoformat(rows[0]["week"]), dt.date.fromisoformat(rows[-1]["week"])
    ds, posts, qs, ans = [], [], [], []
    d = d0
    while d <= d1:
        r = by.get(d.isoformat(), {"questions": 0, "answers": 0, "unanswered": 0})
        ds.append(d)
        posts.append(r["questions"] + r["answers"])
        qs.append(r["questions"])
        ans.append(1 - r["unanswered"] / r["questions"] if r["questions"] else None)
        d += dt.timedelta(days=7)
    return ds, posts, qs, ans


# ---------------------------------------------------------------- measures

def _loglin(xs, ys):
    n = len(xs)
    mx, my = sum(xs) / n, sum(ys) / n
    sxx = sum((x - mx) ** 2 for x in xs)
    b = sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / sxx if sxx else 0.0
    return my - b * mx, b


def decline(ds, posts, window):
    xs = [i for i, d in enumerate(ds) if TREND[0] <= d <= TREND[1]]
    if len(xs) < 104:
        return None
    a, b = _loglin(xs, [math.log(posts[i] + 1) for i in xs])
    idx = [i for i, d in enumerate(ds) if window[0] <= d <= window[1]]
    if not idx:
        return None
    obs = sum(posts[i] for i in idx)
    exp_ = sum(math.exp(a + b * i) - 1 for i in idx)
    return obs / exp_ if exp_ > 0 else None


def recovery_times(ds, posts):
    """For each winter: weeks after the first Monday of January until the 4-week mean regains 95% of the mean of the
    four weeks before mid-December (cap 20). Returns {winter_start_year: weeks}."""
    out = {}
    pos = {d: i for i, d in enumerate(ds)}
    for y in range(ds[0].year, ds[-1].year):
        base = [i for i, d in enumerate(ds) if dt.date(y, 11, 13) <= d <= dt.date(y, 12, 10)]
        start = [i for i, d in enumerate(ds) if dt.date(y + 1, 1, 1) <= d <= dt.date(y + 1, 1, 7)]
        if len(base) < 3 or not start:
            continue
        lvl = sum(posts[i] for i in base) / len(base)
        s = start[0]
        weeks = 20
        for k in range(0, 20):
            seg = posts[s + k:s + k + 4]
            if len(seg) == 4 and sum(seg) / 4 >= 0.95 * lvl:
                weeks = k
                break
        out[y] = weeks
        del pos
        pos = None
    return out


def slowing(ds, posts):
    rt = recovery_times(ds, posts)
    pre = [v for y, v in rt.items() if 2017 <= y <= 2021]
    post = [v for y, v in rt.items() if y >= 2022]
    if not pre or not post:
        return None
    return sum(post) / len(post) - sum(pre) / len(pre)


def smooth(xs, bw=BW):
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


def rolling(res, win=WIN):
    var, ac = [], []
    for i in range(win, len(res) + 1):
        seg = res[i - win:i]
        m = sum(seg) / win
        v = sum((x - m) ** 2 for x in seg) / win
        c = sum((seg[j] - m) * (seg[j + 1] - m) for j in range(win - 1)) / win
        var.append(v)
        ac.append(c / v if v else 0.0)
    return var, ac


def kendall(ys):
    m, s = len(ys), 0
    for i in range(m):
        for j in range(i + 1, m):
            s += (ys[j] > ys[i]) - (ys[j] < ys[i])
    return s / (m * (m - 1) / 2) if m > 1 else None


def indicator_taus(xs):
    lx = [math.log(x + 1) for x in xs]
    res = [a - b for a, b in zip(lx, smooth(lx))]
    var, ac = rolling(res)
    return (kendall(var), kendall(ac)) if len(var) > 2 else (None, None), res


def surrogate_p(xs, n=200, seed=1):
    """One-sided p for the autocorrelation tau against AR(1) surrogates matched to the series' residual variance and
    lag-1 autocorrelation."""
    (tv, ta), res = indicator_taus(xs)
    if ta is None:
        return None, None, None
    m = sum(res) / len(res)
    v = sum((x - m) ** 2 for x in res) / len(res)
    phi = sum((res[j] - m) * (res[j + 1] - m) for j in range(len(res) - 1)) / len(res) / v if v else 0.0
    phi = max(-0.99, min(0.99, phi))
    rng = random.Random(seed)
    beat = 0
    for _ in range(n):
        x, s = 0.0, []
        for _ in res:
            x = phi * x + math.sqrt(v * (1 - phi * phi)) * rng.gauss(0, 1)
            s.append(x)
        _, a = rolling(s)
        beat += kendall(a) >= ta
    return tv, ta, (beat + 1) / (n + 1)


def hysteresis(ds, qs, ans):
    """Answered share at matched question volume: mean over volume bins (quantiles of the pre-release weeks) of
    post minus pre. Negative means fewer questions get answered at the same demand after the release."""
    pre = [(q, a) for d, q, a in zip(ds, qs, ans) if TREND[0] <= d < RELEASE and a is not None and q > 0]
    post = [(q, a) for d, q, a in zip(ds, qs, ans) if d >= RELEASE + dt.timedelta(days=182) and a is not None and q > 0]
    if len(pre) < 50 or len(post) < 20:
        return None
    cuts = sorted(q for q, _ in pre)
    edges = [cuts[int(len(cuts) * k / MATCH_BINS)] for k in range(1, MATCH_BINS)]
    b = lambda q: sum(q > e for e in edges)  # noqa: E731
    diffs = []
    for k in range(MATCH_BINS):
        p0 = [a for q, a in pre if b(q) == k]
        p1 = [a for q, a in post if b(q) == k]
        if len(p0) >= 5 and len(p1) >= 5:
            diffs.append(sum(p1) / len(p1) - sum(p0) / len(p0))
    return sum(diffs) / len(diffs) if diffs else None


def site_measures(rows, name="site"):
    ds, posts, qs, ans = series(rows)
    end = ds[-1]
    warn_end = end - dt.timedelta(weeks=52)
    outcome = (end - dt.timedelta(weeks=25), end)
    widx = [i for i, d in enumerate(ds) if RELEASE <= d <= warn_end]
    pidx = [i for i, d in enumerate(ds) if PLACEBO[0] <= d <= PLACEBO[1]]
    tv, ta, p = surrogate_p([posts[i] for i in widx]) if len(widx) > WIN + 20 else (None, None, None)
    ptv, pta, pp = surrogate_p([posts[i] for i in pidx]) if len(pidx) > WIN + 20 else (None, None, None)
    dec_mid = decline(ds, posts, (dt.date(2023, 7, 3), dt.date(2025, 6, 30)))
    dec_out = decline(ds, posts, outcome)
    return {"site": name, "weeks": len(ds), "decline": dec_mid, "decline_outcome": dec_out,
            "collapsed": None if dec_out is None else dec_out < COLLAPSE,
            "slowing": slowing(ds, posts), "tau_var": tv, "tau_ac": ta, "p_ac": p,
            "placebo_tau_ac": pta, "placebo_p_ac": pp, "hysteresis": hysteresis(ds, qs, ans),
            "stock_rising": all(b >= a for a, b in zip(_cum(posts), _cum(posts)[1:]))}


def _cum(xs):
    s, out = 0, []
    for x in xs:
        s += x
        out.append(s)
    return out


# ---------------------------------------------------------------- hypotheses

def _corr(xs, ys):
    n = len(xs)
    if n < 3:
        return None
    mx, my = sum(xs) / n, sum(ys) / n
    sx = math.sqrt(sum((x - mx) ** 2 for x in xs))
    sy = math.sqrt(sum((y - my) ** 2 for y in ys))
    return sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / (sx * sy) if sx and sy else None


def _auc(pos, neg):
    if not pos or not neg:
        return None
    s = sum((p > n) + 0.5 * (p == n) for p in pos for n in neg)
    return s / (len(pos) * len(neg))


def _hyp(ms):
    sl = [m for m in ms if m["slowing"] is not None and m["decline"] is not None]
    hy = [m for m in ms if m["hysteresis"] is not None and m["decline"] is not None]
    ew = [m for m in ms if m["tau_ac"] is not None and m["collapsed"] is not None]
    pl = [m["placebo_p_ac"] for m in ms if m["placebo_p_ac"] is not None]
    mean = lambda v: sum(v) / len(v) if v else None  # noqa: E731
    return {"EW1_slowing_mean": mean([m["slowing"] for m in sl]),
            "EW1_slowing_dose_corr": _corr([1 - m["decline"] for m in sl], [m["slowing"] for m in sl]),
            "EW2_auc_tau_ac_predicts_collapse": _auc([m["tau_ac"] for m in ew if m["collapsed"]],
                                                     [m["tau_ac"] for m in ew if not m["collapsed"]]),
            "EW3_hysteresis_mean": mean([m["hysteresis"] for m in hy]),
            "EW3_hysteresis_dose_corr": _corr([1 - m["decline"] for m in hy], [m["hysteresis"] for m in hy]),
            "EW4_placebo_share_significant": mean([p < 0.05 for p in pl]),
            "stock_rising_share": mean([m["stock_rising"] for m in ms])}


def score(ms, draws=0, seed=1):
    point = {k: v for k, v in _hyp(ms).items() if v is not None}
    ci = {}
    if draws and point:
        rng = random.Random(seed)
        bs = {k: [] for k in point}
        for _ in range(draws):
            h = _hyp([rng.choice(ms) for _ in ms])
            for k, x in h.items():
                if x is not None and k in bs:
                    bs[k].append(x)
        for k, xs in bs.items():
            xs.sort()
            ci[k] = [round(xs[int(0.025 * len(xs))], 3), round(xs[int(0.975 * len(xs)) - 1], 3)] if xs else None
    return {"sites": len(ms), "collapsed": sum(bool(m["collapsed"]) for m in ms),
            "hypotheses": {k: {"estimate": round(v, 3), "ci95": ci.get(k)} for k, v in point.items()}}


# ---------------------------------------------------------------- stand-ins

def simulate_site(name, pressure, seed, start=dt.date(2012, 1, 2), end=dt.date(2026, 6, 29)):
    """Weekly counts from formal/early_warning.py's model: capacity R under substitution pressure h, which rises after
    the release (pressure: 'none', 'mild' or 'tipping'), with a holiday dip each winter and Poisson counts."""
    rng = random.Random("%s|%s" % (name, seed))
    r_, A, K, iota = 1.0, 0.2, 1.0, 0.05
    f = lambda R, h: r_ * R * (R / A - 1) * (1 - R / K) - h * R + iota  # noqa: E731
    h_end = {"none": 0.3, "mild": 0.6, "tipping": 1.15}[pressure]
    size = rng.uniform(300, 1500)
    R, rows, d = 0.9, [], start
    while d <= end:
        h = 0.3 if d < RELEASE else 0.3 + (h_end - 0.3) * min(1.0, (d - RELEASE).days / (end - RELEASE).days)
        if d.month == 12 and d.day >= 20 or d.month == 1 and d.day <= 3:
            R *= 0.9
        R = max(0.0, R + 0.1 * f(R, h) + 0.03 * math.sqrt(0.1) * rng.gauss(0, 1))
        lam = size * R
        q = _poisson(rng, lam * 0.4)
        a = _poisson(rng, lam * 0.6)
        un = sum(rng.random() > min(0.97, 0.5 + 0.5 * R) for _ in range(q))
        rows.append({"week": d.isoformat(), "questions": q, "answers": a, "unanswered": un,
                     "answerers": max(0, int(a * 0.5))})
        d += dt.timedelta(days=7)
    return rows


def _poisson(rng, lam):
    if lam > 50:
        return max(0, int(round(rng.gauss(lam, math.sqrt(lam)))))
    k, p, L = 0, 1.0, math.exp(-lam)
    while True:
        p *= rng.random()
        if p <= L:
            return k
        k += 1


def validate(n_each=8):
    ms = []
    for kind in ("none", "mild", "tipping"):
        for i in range(n_each):
            m = site_measures(simulate_site("%s-%d" % (kind, i), kind, 1), "%s-%d" % (kind, i))
            m["kind"] = kind
            ms.append(m)
    by = {k: [m for m in ms if m["kind"] == k] for k in ("none", "mild", "tipping")}
    mean = lambda v: round(sum(v) / len(v), 3) if v else None  # noqa: E731
    return {"version": VERSION,
            "digest": hashlib.sha256(json.dumps([PLACEBO[0].isoformat(), RELEASE.isoformat(), WIN, BW, COLLAPSE])
                                     .encode()).hexdigest()[:16],
            "by_kind": {k: {"decline": mean([m["decline"] for m in v if m["decline"] is not None]),
                            "collapsed": sum(bool(m["collapsed"]) for m in v),
                            "tau_ac": mean([m["tau_ac"] for m in v if m["tau_ac"] is not None]),
                            "slowing": mean([m["slowing"] for m in v if m["slowing"] is not None]),
                            "hysteresis": mean([m["hysteresis"] for m in v if m["hysteresis"] is not None])}
                        for k, v in by.items()},
            "score": score(ms)}


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    if not argv or argv[0] in ("-h", "--help"):
        print(__doc__)
        return 0
    if argv[0] == "validate":
        print(json.dumps(validate(), indent=1))
        return 0
    if argv[0] == "from-dump":
        g = lambda f: argv[argv.index(f) + 1]  # noqa: E731
        rows = from_dump(argv[1])
        write_csv(rows, g("--out"))
        print("%s: %d weeks written to %s" % (g("--site"), len(rows), g("--out")))
        return 0
    if argv[0] == "score":
        ms = [site_measures(read_csv(f), os.path.splitext(os.path.basename(f))[0]) for f in argv[1:]]
        print(json.dumps({"sites": ms, "score": score(ms, draws=10000)}, indent=1, default=str))
        return 0
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main())
