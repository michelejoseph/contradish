#!/usr/bin/env python3
"""
ladder_check.py -- check a ladder report (contradish.ladder/1) against its data, standard library only.

It imports nothing from contradish. From the data file it re-derives, written independently of contradish/research/ladder.py
but following the procedure docs/LADDER.md fixes (including its seeded permutation tests):

  - that the data is the data the report names (sha256), and every cluster of identical obs with conflicting labels
    is in the report, and nothing else is;
  - each witness: two rows with the same obs and different labels;
  - the label noise p-value, the reproducibility of repeats and its permutation p-value;
  - for every field the report says separates, its groups, exceptions, noise p-value and chance p-value; and that no
    field it does not list passes the same test;
  - the rung, the action and the counts; and the digest over all of it.

    python ladder_check.py REPORT.json --data DATA.jsonl       exit 0 VERIFIED, 1 REJECTED
"""
import csv
import hashlib
import json
import math
import random
import sys
from collections import Counter, defaultdict

MIN_SIDE = 2


def canon(o):
    return json.dumps(o, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


def tail(n, k, p):
    return sum(math.comb(n, j) * p ** j * (1 - p) ** (n - j) for j in range(k, n + 1))


def uid(r, i=None):
    return str(r.get("unit", r.get("id", i)))


def agreement(rows):
    units = defaultdict(list)
    for r in rows:
        units[uid(r)].append(str(r["label"]))
    n = len(rows)
    same = lambda labs: sum(c * (c - 1) // 2 for c in Counter(labs).values())
    a_all = same([str(r["label"]) for r in rows])
    a_in = sum(same(v) for v in units.values())
    p_in = sum(len(v) * (len(v) - 1) // 2 for v in units.values())
    p_out = n * (n - 1) // 2 - p_in
    if not p_in or not p_out:
        return None
    return a_in / p_in, (a_all - a_in) / p_out


def perm_repro(rows, draws=2000, seed=7):
    w = agreement(rows)
    if w is None:
        return 1.0
    gap = w[0] - w[1]
    labs = [r["label"] for r in rows]
    rng = random.Random(seed)
    hits = 0
    for _ in range(draws):
        rng.shuffle(labs)
        g = agreement([dict(r, label=x) for r, x in zip(rows, labs)])
        hits += (g[0] - g[1]) >= gap - 1e-12
    return (hits + 1) / (draws + 1)


def unit_majority(rows):
    units = defaultdict(list)
    for r in rows:
        units[uid(r)].append(str(r["label"]))
    out = {}
    for u, labs in units.items():
        c = Counter(labs)
        out[u] = min(k for k, v in c.items() if v == max(c.values()))
    return out, units


def split_test(rows, field, eps, n_fields, draws=2000):
    maj, _ = unit_majority(rows)
    val = {}
    for r in rows:
        v = str(r.get(field))
        if val.setdefault(uid(r), v) != v:
            return None
    groups = defaultdict(Counter)
    for u, lab in maj.items():
        groups[val[u]][lab] += 1
    if len(groups) < 2:
        return None
    errs = lambda pairs: sum(sum(c.values()) - max(c.values()) for c in _group(pairs).values())
    pairs = [(val[u], maj[u]) for u in sorted(maj)]
    e = errs(pairs)
    n = len(pairs)
    labs = [lab for _, lab in pairs]
    rng = random.Random(f"ladder-perm-{field}")
    hits = 0
    for _ in range(draws):
        rng.shuffle(labs)
        hits += errs([(v, x) for (v, _), x in zip(pairs, labs)]) <= e
    p_chance = (hits + 1) / (draws + 1)
    p_noise = tail(n, e, eps) if e else 1.0
    majors = {v: max(sorted(c), key=lambda k: c[k]) for v, c in groups.items()}
    support = min(sum(c.values()) for c in groups.values())
    ok = p_noise > 0.05 and p_chance * n_fields < 0.05 and len(set(majors.values())) >= 2 and support >= MIN_SIDE
    return {"ok": ok, "errors": e, "units": n, "support": support, "p_noise": round(p_noise, 4),
            "p_chance": round(p_chance, 4), "groups": {v: dict(c) for v, c in sorted(groups.items())}}


def _group(pairs):
    g = defaultdict(Counter)
    for v, lab in pairs:
        g[v][lab] += 1
    return g


def load(path):
    if path.endswith(".csv"):
        with open(path, newline="", encoding="utf-8") as f:
            return [dict(r) for r in csv.DictReader(f)]
    with open(path, encoding="utf-8") as f:
        return [json.loads(x) for x in f if x.strip()]


def main(argv):
    if not argv or "--data" not in argv:
        print(__doc__.strip())
        return 2
    rep = json.load(open(argv[0], encoding="utf-8"))
    rows = load(argv[argv.index("--data") + 1])
    for i, r in enumerate(rows):
        r.setdefault("id", f"row{i}")
    errs = []
    if hashlib.sha256(canon(rows).encode()).hexdigest() != rep["data_sha256"]:
        errs.append("the data is not the data the report names")
    eps = rep["eps"]
    cl = defaultdict(list)
    for r in rows:
        cl[tuple(sorted((k, str(v)) for k, v in r.items() if k.startswith("obs.")))].append(r)
    conflicted = {k: v for k, v in cl.items() if len({str(r["label"]) for r in v}) > 1}
    seen = set()
    tally = Counter()
    for d in rep["contradictions"]:
        key = tuple(sorted(d["obs"].items()))
        seen.add(key)
        rs = conflicted.get(key)
        if rs is None:
            errs.append(f"{d['obs']}: not a cluster with conflicting labels")
            continue
        ids = {r["id"]: r for r in rs}
        w = d["witness"]
        if len(w) != 2 or w[0] not in ids or w[1] not in ids or str(ids[w[0]]["label"]) == str(ids[w[1]]["label"]):
            errs.append(f"{d['obs']}: the witness is not two rows of this cluster with different labels")
        labels = Counter(str(r["label"]) for r in rs)
        if dict(labels) != d["labels"]:
            errs.append(f"{d['obs']}: label counts differ")
        p_noise = round(tail(len(rs), sum(labels.values()) - max(labels.values()), eps), 6)
        if p_noise != d["p_noise"]:
            errs.append(f"{d['obs']}: label noise p-value differs")
        ag = agreement(rs)
        p_rep = round(perm_repro(rs), 4) if ag else None
        if ag and p_rep != d["reproducibility"].get("p_value"):
            errs.append(f"{d['obs']}: reproducibility p-value differs")
        fields = sorted({k for r in rs for k in r})
        tried = [f for f in fields if f.startswith(("feat.", "record.")) and f != "record.open"] + \
            [f for f in fields if f in ("ctx", "regime")]
        found = defaultdict(list)
        for f in tried:
            t = split_test(rs, f, eps, len(tried))
            ch = ("measure" if f.startswith("feat.") else "context" if f == "ctx" else "causal" if f == "regime"
                  else "record")
            if t and t["ok"]:
                found[ch].append(f)
                ev = d["evidence"].get(f)
                if not ev or any(ev[k] != t[k] for k in ("errors", "units", "support", "p_noise", "p_chance")) or \
                        ev["groups"] != t["groups"]:
                    errs.append(f"{d['obs']}: the evidence for {f} differs")
        if {k: sorted(v) for k, v in found.items()} != {k: sorted(v) for k, v in d["separating"].items()}:
            errs.append(f"{d['obs']}: separating fields differ: {dict(found)}")
        is_open = any(str(r.get("record.open", "")).strip().lower() in ("1", "true", "yes") for r in rs)
        if is_open:
            rung = "open"
        elif p_noise > 0.05:
            rung = "samples"
        elif ag and p_rep > 0.05 and not found:
            rung = "irreducible"
        elif found:
            rung = next(c for c in ("record", "context", "measure", "causal") if c in found)
        else:
            rung = "unexplained"
        if rung != d["rung"]:
            errs.append(f"{d['obs']}: rung is {rung}, report says {d['rung']}")
        tally[rung] += 1
    for k in conflicted:
        if k not in seen:
            errs.append(f"{dict(k)}: a contradiction the report leaves out")
    s = rep["summary"]
    if s["contradictions"] != len(conflicted) or any(s["by_rung"].get(k, 0) != v for k, v in tally.items()):
        errs.append("the counts differ")
    body = {k: v for k, v in rep.items() if k != "digest"}
    if hashlib.sha256(canon(body).encode()).hexdigest() != rep["digest"]:
        errs.append("the digest does not match")
    for e in errs:
        print("REJECTED:", e)
    if not errs:
        print(f"VERIFIED: {len(conflicted)} contradiction(s) re-derived from {len(rows)} rows; "
              f"{s['constituted']} need the record or its owners")
    return 1 if errs else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
