"""
contradish/foreclosure.py -- reversible versus irreversible foreclosure in real models. (docs/FORECLOSURE.md;
exact results: formal/foreclosure.py)

From finished runs, per model: a distinction (one twin read) is FORECLOSED BY COMPRESSION when the reader recovered it
from the pass-1 note and not from the pass-3 note (repeated plain compression, contradish/permission.py). It is
REVERSIBLE if adding the typed ledger written at the time (contradish/lease.py) recovers it, IRREVERSIBLE if not even
then. OPENED: wrong at pass 1, right at pass 3. Compression cannot add information, so openings are reader noise, and
foreclosed minus opened is the noise-adjusted (net) foreclosure. Kinds that failed the permission study's ceiling check are excluded,
as are items whose ceiling read failed. Exploratory: no preregistration covers this analysis.

    python3 -m contradish.foreclosure
"""
from __future__ import annotations

import json
import os
import random
import sys

MODELS = ("haiku", "sonnet", "opus")


def _load(p):
    try:
        return json.load(open(p)) if os.path.exists(p) else None
    except ValueError:
        return None


def reads(model):
    perm, lease = _load("results/permission/%s.json" % model), _load("results/lease/%s.json" % model)
    if not perm or not lease:
        return []
    ceil = {}
    for k, r in perm["rows"].items():
        if k.endswith("|ceiling"):
            ceil.setdefault(k.split("-")[0], []).append(all(x == "correct" for x in r["classes"]))
    bad_kinds = {k for k, v in ceil.items() if sum(v) / len(v) < 0.9}
    out = []
    for k, r in perm["rows"].items():
        if not k.endswith("|ceiling"):
            continue
        cid = k.split("|")[0]
        kind = cid.split("-")[0]
        p1 = perm["rows"].get("%s|deep|plain|1" % cid)
        p3 = perm["rows"].get("%s|deep|plain|3" % cid)
        led = lease["rows"].get("%s|note3ledger" % cid)
        if kind in bad_kinds or not (p1 and p3 and led):
            continue
        fam = "descriptive" if kind in ("who", "when", "count", "status") else "licensing"
        for t in (0, 1):
            if r["classes"][t] != "correct":
                continue
            out.append({"case": cid, "family": fam, "p1": p1["classes"][t] == "correct",
                        "p3": p3["classes"][t] == "correct", "led": led["classes"][t] == "correct"})
    return out


def stats(rs):
    n = len(rs)
    fore = [r for r in rs if r["p1"] and not r["p3"]]
    opened = [r for r in rs if not r["p1"] and r["p3"]]
    rev = [r for r in fore if r["led"]]
    return {"reads": n, "foreclosed": len(fore), "opened": len(opened), "reversible_with_record": len(rev),
            "irreversible_even_with_record": len(fore) - len(rev),
            "foreclosure_rate": round(len(fore) / n, 3) if n else None,
            "net_foreclosure_rate": round((len(fore) - len(opened)) / n, 3) if n else None,
            "share_reversible": round(len(rev) / len(fore), 3) if fore else None}


def summarize(model, draws=2000, seed=1):
    rs = reads(model)
    if not rs:
        return None
    out = {"all": stats(rs), "by_family": {f: stats([r for r in rs if r["family"] == f])
                                            for f in ("descriptive", "licensing")}}
    cases = sorted({r["case"] for r in rs})
    rng = random.Random(seed)
    bs = []
    for _ in range(draws):
        smp = [r for c in (rng.choice(cases) for _ in cases) for r in rs if r["case"] == c]
        s = stats(smp)
        if s["foreclosure_rate"] is not None:
            bs.append(s["foreclosure_rate"])
    bs.sort()
    out["all"]["foreclosure_rate_ci95"] = [round(bs[int(0.025 * len(bs))], 3), round(bs[int(0.975 * len(bs)) - 1], 3)]
    return out


def main(argv=None):
    print(json.dumps({m: summarize(m) for m in MODELS}, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
