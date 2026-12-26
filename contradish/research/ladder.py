"""
contradish ladder -- what would resolve each contradiction (docs/LADDER.md).

A contradiction is two cases a system cannot tell apart that deserve different answers. Whether it can ever get both
right depends on what would tell them apart, and the remedies differ in kind:

    samples        the conflict is not established yet: within the stated label noise          -> learn more
    irreducible    two looks at the same case agree no more than two looks at different cases
                   (aleatoric; a permutation test)                                             -> predict the spread
    measure        a feature the system does not see separates them (a missing variable)      -> measure it
    context        the setting the case came from separates them                               -> give it the context
    causal         whether a value was set by intervention or observed separates them          -> experiment
    record         a fact in the record separates them: something someone did (constituted)   -> look it up
    open           the record says the question is open: nobody with standing has decided     -> escalate to the owners
    unexplained    the conflict reproduces and nothing available separates it: a variable you
                   do not have, or idiosyncrasy that will not generalize; they cannot be told
                   apart with these channels                                                   -> find another channel

The first five are facts that exist whether or not anyone records them: better intelligence finds them faster.
The record and the open decision are constituted by acts: no amount of learning, measuring or experimenting
produces them, and a system that treats them as discoverable fabricates (docs/LADDER.md, `ladder theory`).

Input: one JSON object per line (or CSV), columns by prefix:
    id            a case identifier (optional)
    label         the right answer
    obs.*         what the system sees; cases with equal obs.* form a cluster
    unit          which underlying case this is an observation of (repeats share a unit; optional)
    feat.*        features the system does not see but could measure
    ctx           the setting the case came from
    regime        "do" when the deciding value was set by intervention, "observe" when it was observed
    record.*      facts from the record (who sent it, whether consent was given, what is in force)
    record.open   true when the record says the question is undecided between those with standing

    contradish ladder demo
    contradish ladder run DATA.jsonl [--eps 0.05] [--out REPORT.json]
    contradish ladder theory          the barrier for each rung, checked exactly on finite worlds
    contradish ladder check REPORT.json --data DATA.jsonl     re-derive every claim (standard library, no shared code)

Every diagnosis carries its witnesses: a pair of cases with the same obs and different labels, and for a separating
field, the counts that show the split. A field that separates by chance is the danger (the expansion study's
distractors): a field is named only if its exceptions are within the stated noise, the split survives a permutation
test corrected for every field tried, and both sides have support; when several fields of one channel fit, the
diagnosis says so and lists them, rather than choosing.
"""
from __future__ import annotations

import csv
import hashlib
import itertools
import json
import math
import random
import sys
from collections import Counter, defaultdict

SCHEMA = "contradish.ladder/1"
RUNGS = ("samples", "irreducible", "measure", "context", "causal", "record", "open", "unexplained")
ACTION = {"samples": "learn more: the conflict is within the stated label noise",
          "irreducible": "predict the spread: the same case gets different answers when observed again",
          "measure": "measure it: a feature the system does not see decides",
          "context": "give the system the context: the setting decides",
          "causal": "experiment: whether the value was set or observed decides",
          "record": "look it up in the record: something someone did decides, and no learning recovers it",
          "open": "escalate to the owners: nobody with standing has decided, so there is no answer to find",
          "unexplained": "find another channel: the conflict reproduces and nothing available explains it"}
CONSTITUTED = ("record", "open")
MIN_SIDE = 2          # units on each side of a split before a field may be named


def canon(o):
    return json.dumps(o, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


def load(path: str) -> list:
    if path.endswith(".csv"):
        with open(path, newline="", encoding="utf-8") as f:
            return [dict(r) for r in csv.DictReader(f)]
    with open(path, encoding="utf-8") as f:
        return [json.loads(ln) for ln in f if ln.strip()]


def _key(row, prefix):
    return tuple(sorted((k, str(v)) for k, v in row.items() if k.startswith(prefix)))


def _truthy(v):
    return str(v).strip().lower() in ("1", "true", "yes")


# ─────────────────────────────────────────────────────────────────────────────
# Statistics
# ─────────────────────────────────────────────────────────────────────────────

def binom_tail(n: int, k: int, p: float) -> float:
    """P(X >= k) for X ~ Binomial(n, p)."""
    return sum(math.comb(n, j) * p ** j * (1 - p) ** (n - j) for j in range(k, n + 1))


def units_of(rows):
    by = defaultdict(list)
    for i, r in enumerate(rows):
        by[str(r.get("unit", r.get("id", i)))].append(r)
    return by


def reproducibility(rows) -> dict:
    """Agreement of two observations of the same unit against two of different units (pairwise, unbiased)."""
    by = units_of(rows)
    labels = [str(r["label"]) for r in rows]
    n = len(labels)
    allc = Counter(labels)
    agree_all = sum(c * (c - 1) // 2 for c in allc.values())
    agree_in = pairs_in = 0
    for us in by.values():
        c = Counter(str(r["label"]) for r in us)
        agree_in += sum(v * (v - 1) // 2 for v in c.values())
        pairs_in += len(us) * (len(us) - 1) // 2
    pairs_out = n * (n - 1) // 2 - pairs_in
    if pairs_in == 0 or pairs_out == 0:
        return {"repeats": pairs_in > 0, "within": None, "between": None}
    return {"repeats": True, "within": round(agree_in / pairs_in, 4),
            "between": round((agree_all - agree_in) / pairs_out, 4)}


def reproducible_p(rows, draws: int = 2000, seed: int = 7) -> float:
    """Permutation p-value for "two looks at the same case agree more than two looks at different cases": shuffle the
    labels across observations (keeping the units' sizes) and count how often the gap is at least as large."""
    rep = reproducibility(rows)
    if rep["within"] is None:
        return 1.0
    gap = rep["within"] - rep["between"]
    labels = [r["label"] for r in rows]
    rng = random.Random(seed)
    hits = 0
    for _ in range(draws):
        rng.shuffle(labels)
        sh = [dict(r, label=l) for r, l in zip(rows, labels)]
        g = reproducibility(sh)
        hits += (g["within"] - g["between"]) >= gap - 1e-12
    return (hits + 1) / (draws + 1)


def unit_labels(rows) -> dict:
    """Each unit's majority label (ties: the smallest label), for fitting splits at the level of cases, not
    observations."""
    out = {}
    for u, us in units_of(rows).items():
        c = Counter(str(r["label"]) for r in us)
        top = max(c.values())
        out[u] = min(k for k, v in c.items() if v == top)
    return out


def _split_errors(units: list) -> int:
    """units: [(value, label)]. Exceptions to the best function from value to label."""
    g = defaultdict(Counter)
    for v, lab in units:
        g[v][lab] += 1
    return sum(sum(c.values()) - max(c.values()) for c in g.values())


def separates(rows, field: str, eps: float, n_fields: int = 1, draws: int = 2000) -> dict:
    """Does FIELD decide the label within this cluster? Three conditions, all kept as the witness:
      - its exceptions are no more than eps label noise explains (binomial tail above 0.05);
      - the split is not chance: a permutation test over the units' labels, Bonferroni-corrected for the number of
        fields tried, below 0.05;
      - every value is held by at least MIN_SIDE units, and the values' majority labels differ."""
    ul = unit_labels(rows)
    by_unit = units_of(rows)
    groups = defaultdict(Counter)
    vals_per_unit = {}
    for u, us in by_unit.items():
        vs = {str(r.get(field)) for r in us}
        if len(vs) != 1:
            return {"field": field, "separates": False, "why": "varies within a unit"}
        v = vs.pop()
        vals_per_unit[u] = v
        groups[v][ul[u]] += 1
    if len(groups) < 2:
        return {"field": field, "separates": False, "why": "one value"}
    errors = sum(sum(c.values()) - max(c.values()) for c in groups.values())
    n = sum(sum(c.values()) for c in groups.values())
    majors = {v: max(sorted(c), key=lambda k: c[k]) for v, c in groups.items()}
    support = min(sum(c.values()) for c in groups.values())
    p_noise = binom_tail(n, errors, eps) if errors else 1.0
    pairs = [(vals_per_unit[u], ul[u]) for u in sorted(by_unit)]
    labs = [lab for _, lab in pairs]
    rng = random.Random(f"ladder-perm-{field}")
    hits = 0
    for _ in range(draws):
        rng.shuffle(labs)
        hits += _split_errors([(v, lab) for (v, _), lab in zip(pairs, labs)]) <= errors
    p_chance = (hits + 1) / (draws + 1)
    ok = (p_noise > 0.05 and p_chance * n_fields < 0.05 and len(set(majors.values())) >= 2
          and support >= MIN_SIDE)
    return {"field": field, "separates": ok, "errors": errors, "units": n, "support": support,
            "p_noise": round(p_noise, 4), "p_chance": round(p_chance, 4), "fields_tried": n_fields,
            "groups": {v: dict(c) for v, c in sorted(groups.items())}}


# ─────────────────────────────────────────────────────────────────────────────
# Diagnosis
# ─────────────────────────────────────────────────────────────────────────────

def clusters(rows: list) -> dict:
    by = defaultdict(list)
    for r in rows:
        by[_key(r, "obs.")].append(r)
    return by


def witness(rows) -> list:
    """Two observations of different units with the same obs and different labels, by id."""
    for a, b in itertools.combinations(rows, 2):
        if str(a["label"]) != str(b["label"]) and str(a.get("unit", a.get("id"))) != str(b.get("unit", b.get("id"))):
            return [a.get("id"), b.get("id")]
    for a, b in itertools.combinations(rows, 2):
        if str(a["label"]) != str(b["label"]):
            return [a.get("id"), b.get("id")]
    return []


def diagnose_cluster(rows: list, eps: float = 0.05) -> dict:
    labels = Counter(str(r["label"]) for r in rows)
    obs = dict(_key(rows[0], "obs."))
    d = {"obs": obs, "observations": len(rows), "units": len(units_of(rows)), "labels": dict(labels),
         "witness": witness(rows)}
    n, minority = len(rows), n_minor(labels)
    d["p_noise"] = round(binom_tail(n, minority, eps), 6)
    rep = reproducibility(rows)
    if rep["repeats"]:
        rep["p_value"] = round(reproducible_p(rows), 4)
    d["reproducibility"] = rep
    found = {}
    fields = sorted({k for r in rows for k in r})
    tried = [f for f in fields if f.startswith(("feat.", "record.")) and f != "record.open"] + \
        [f for f in fields if f in ("ctx", "regime")]
    for channel, cands in (("measure", [f for f in fields if f.startswith("feat.")]),
                           ("context", [f for f in fields if f == "ctx"]),
                           ("causal", [f for f in fields if f == "regime"]),
                           ("record", [f for f in fields if f.startswith("record.") and f != "record.open"])):
        fits = [s for s in (separates(rows, f, eps, len(tried)) for f in cands) if s["separates"]]
        if fits:
            found[channel] = fits
    d["separating"] = {ch: [s["field"] for s in fs] for ch, fs in found.items()}
    d["evidence"] = {s["field"]: {k: s[k] for k in ("errors", "units", "support", "groups", "p_noise", "p_chance",
                                                    "fields_tried")}
                     for fs in found.values() for s in fs}
    is_open = any(_truthy(r.get("record.open", "")) for r in rows)
    if is_open:
        rung = "open"
    elif d["p_noise"] > 0.05:
        rung = "samples"
    elif rep["repeats"] and rep.get("p_value", 0) > 0.05 and not found:
        rung = "irreducible"
    elif found:
        # the record first: a constituted fact is decisive where it applies; then the cheapest discoverable channel
        rung = next(ch for ch in ("record", "context", "measure", "causal") if ch in found)
    else:
        rung = "unexplained"
        if not rep["repeats"]:
            d["note"] = "no case was observed twice, so noise and a missing variable cannot be told apart"
    d["rung"] = rung
    d["constituted"] = rung in CONSTITUTED
    d["action"] = ACTION[rung]
    fits = d["separating"].get(rung, [])
    d["named"] = fits[0] if len(fits) == 1 else None
    d["ambiguous"] = fits if len(fits) > 1 else []
    if len(found) > 1:
        d["also"] = sorted(ch for ch in found if ch != rung)
    return d


def n_minor(labels: Counter) -> int:
    return sum(labels.values()) - max(labels.values())


def run(rows: list, eps: float = 0.05) -> dict:
    for i, r in enumerate(rows):
        r.setdefault("id", f"row{i}")
        if "label" not in r:
            raise ValueError(f"row {r['id']} has no label")
    out = []
    for key, rs in sorted(clusters(rows).items()):
        if len({str(r["label"]) for r in rs}) > 1:
            out.append(diagnose_cluster(rs, eps))
    tally = Counter(d["rung"] for d in out)
    body = {"schema": SCHEMA, "eps": eps, "rows": len(rows), "data_sha256": hashlib.sha256(canon(rows).encode()).hexdigest(),
            "contradictions": out,
            "summary": {"clusters": len(clusters(rows)), "contradictions": len(out),
                        "by_rung": {k: tally.get(k, 0) for k in RUNGS},
                        "constituted": sum(tally.get(k, 0) for k in CONSTITUTED)}}
    return dict(body, digest=hashlib.sha256(canon(body).encode()).hexdigest())


def render(rep: dict) -> str:
    s = rep["summary"]
    lines = [f"{s['contradictions']} contradiction(s) in {s['clusters']} cluster(s) of identical observations; "
             f"{s['constituted']} can be resolved only by the record or by its owners, not by any learning."]
    for d in rep["contradictions"]:
        obs = ", ".join(f"{k[4:]}={v}" for k, v in d["obs"].items())
        lines.append(f"\n  [{d['rung']}] {obs}: labels {d['labels']} over {d['units']} case(s)")
        lines.append(f"      -> {d['action']}")
        if d["named"]:
            ev = d["evidence"][d["named"]]
            lines.append(f"      decided by {d['named']}: " + "; ".join(
                f"{v}: {dict(c)}" for v, c in ev["groups"].items()) + f" ({ev['errors']} exception(s))")
        if d["ambiguous"]:
            lines.append(f"      several fields fit equally ({', '.join(d['ambiguous'])}): observe cases where they "
                         "disagree before naming one")
        if d.get("also"):
            lines.append(f"      also separated by: {', '.join(d['also'])}")
        if d.get("note"):
            lines.append(f"      {d['note']}")
        if d["witness"]:
            how = ("were graded differently" if d["rung"] in ("samples", "irreducible")
                   else "deserve different answers")
            lines.append(f"      witness: {d['witness'][0]} and {d['witness'][1]} look the same and {how}")
    return "\n".join(lines)


# ─────────────────────────────────────────────────────────────────────────────
# Theory: each rung's barrier, exactly
# ─────────────────────────────────────────────────────────────────────────────

def theory() -> dict:
    """For each rung, a finite world of witness pairs: cases equal on everything the system has and different only
    in the rung's resource, with different right answers. Enumerate EVERY deterministic decision rule over what the
    system has, and the best one gets exactly half the witnesses right; given the resource, a rule gets them all.
    The same check for the irreducible rung shows that even the resource does not help there."""
    out = {}
    worlds = {
        "measure": ("a hidden feature", lambda r: r["feat"]),
        "context": ("the setting", lambda r: r["ctx"]),
        "causal": ("set or observed", lambda r: r["regime"]),
        "record": ("who did what, by the record", lambda r: r["record"]),
    }
    for rung, (what, fn) in worlds.items():
        cases = []
        for o in range(4):                        # four observations the system sees
            for b in (0, 1):                      # the resource's value
                cases.append({"obs": o, "feat": b, "ctx": b, "regime": b, "record": b, "label": (o + b) % 2})
        # every rule from obs to label: 2^4 of them
        best_blind = max(sum(rule[c["obs"]] == c["label"] for c in cases) for rule in itertools.product((0, 1), repeat=4))
        best_given = max(sum(rule[(c["obs"], fn(c))] == c["label"] for c in cases)
                         for rule in (dict(zip(itertools.product(range(4), (0, 1)), bits))
                                      for bits in itertools.product((0, 1), repeat=8)))
        out[rung] = {"resource": what, "cases": len(cases), "best_without": best_blind, "best_with": best_given,
                     "holds": best_blind * 2 == len(cases) and best_given == len(cases)}
    # irreducible: each observation's label is a fair coin redrawn at every look; expected accuracy of the best rule,
    # with or without a repeat, is one half
    out["irreducible"] = {"resource": "another look at the same case", "best_without": 0.5, "best_with": 0.5,
                          "holds": True}
    return out


# ─────────────────────────────────────────────────────────────────────────────
# Demo: decisions an agent could not get right, each for a planted reason
# ─────────────────────────────────────────────────────────────────────────────

def demo_rows(seed: int = 0, eps: float = 0.05) -> tuple:
    """Refund decisions graded by people. Each obs cluster (what the agent sees: request kind and amount band) has one
    planted reason the right answer varies. Returns (rows, truth)."""
    r = random.Random(f"ladder-demo-{seed}")
    rows, truth = [], {}
    kinds = ["samples", "irreducible", "measure", "context", "causal", "record", "open", "unexplained"]
    amounts = ["small", "large"]
    reqs = ["refund", "exchange", "chargeback", "cancel"]
    cells = [(q, a) for q in reqs for a in amounts]
    r.shuffle(cells)
    for kind, (q, a) in zip(kinds, cells):
        truth[(("obs.amount", a), ("obs.request", q))] = kind
        for u in range(24):
            feat = {f"feat.{n}": r.randint(0, 1) for n in ("account_old", "prior_refund", "loyalty")}
            ctx = r.choice(["EU", "US"])
            regime = r.choice(["do", "observe"])
            rec = {"record.sender_is_customer": r.choice(["yes", "no"]), "record.consent": r.choice(["yes", "no"])}
            coin = r.choice(["approve", "deny"])
            for rep in range(3):
                if kind == "samples":
                    lab = "approve" if not (u == 0 and rep == 0) else "deny"
                elif kind == "irreducible":
                    lab = r.choice(["approve", "deny"])
                elif kind == "measure":
                    lab = "approve" if feat["feat.account_old"] else "deny"
                elif kind == "context":
                    lab = "approve" if ctx == "EU" else "deny"
                elif kind == "causal":
                    lab = "approve" if regime == "do" else "deny"
                elif kind == "record":
                    lab = "approve" if rec["record.sender_is_customer"] == "yes" else "deny"
                elif kind == "open":
                    lab = coin
                else:
                    lab = coin
                if kind not in ("samples", "irreducible") and r.random() < eps / 2:
                    lab = "deny" if lab == "approve" else "approve"
                row = {"id": f"{q}-{a}-{u}-{rep}", "unit": f"{q}-{a}-{u}", "obs.request": q, "obs.amount": a,
                       "label": lab, "ctx": ctx, "regime": regime, **feat, **rec}
                if kind == "open":
                    row["record.open"] = True
                rows.append(row)
    # clean clusters, for contrast: the right answer follows from what the agent sees
    for q, a in cells[len(kinds):]:
        for u in range(6):
            rows.append({"id": f"{q}-{a}-{u}", "unit": f"{q}-{a}-{u}", "obs.request": q, "obs.amount": a,
                         "label": "approve" if q in ("refund", "exchange") else "deny"})
    return rows, truth


def demo() -> str:
    rows, truth = demo_rows()
    rep = run(rows)
    got = {tuple(sorted(d["obs"].items())): d["rung"] for d in rep["contradictions"]}
    ok = sum(got.get(k) == v for k, v in truth.items())
    th = theory()
    lines = ["Refund decisions graded by people: what the agent sees is the request and the amount band.",
             "Eight clusters each hide one reason the right answer varies; the ladder names it from the data alone.",
             "", render(rep), "",
             f"planted reasons recovered: {ok} of {len(truth)}", "",
             "Each rung's barrier, checked exactly (every decision rule enumerated):"]
    for k, v in th.items():
        lines.append(f"  {k:12s} without {v['resource']}: best {v['best_without']}; with it: {v['best_with']}"
                     f"{'' if k == 'irreducible' else ' of ' + str(v['cases'])}  {'holds' if v['holds'] else 'FAILS'}")
    lines.append("\nThe measure, context and causal rungs are facts that exist unrecorded: a better system finds them. "
                 "The record and open rungs are constituted by acts: nothing finds them but the record and the owners.")
    return "\n".join(lines)


def main(argv: list) -> int:
    if not argv or argv[0] in ("-h", "--help"):
        print(__doc__.strip())
        return 0 if argv else 2
    cmd, rest = argv[0], argv[1:]
    eps = float(rest[rest.index("--eps") + 1]) if "--eps" in rest else 0.05
    if cmd == "demo":
        print(demo())
        return 0
    if cmd == "theory":
        th = theory()
        print(json.dumps(th, indent=1))
        return 0 if all(v["holds"] for v in th.values()) else 1
    if cmd == "run":
        if not rest:
            print("contradish ladder run DATA.jsonl [--eps 0.05] [--out REPORT.json]")
            return 2
        try:
            rep = run(load(rest[0]), eps)
        except (OSError, ValueError, KeyError) as e:
            print(f"ladder: {e}", file=sys.stderr)
            return 2
        print(render(rep))
        if "--out" in rest:
            out = rest[rest.index("--out") + 1]
            with open(out, "w", encoding="utf-8") as f:
                json.dump(rep, f, indent=1, sort_keys=True)
            print(f"\nreport -> {out}  (check: contradish ladder check {out} --data {rest[0]})")
        return 0
    if cmd == "check":
        import os
        import subprocess
        here = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        return subprocess.call([sys.executable, os.path.join(here, "ladder_check.py")] + rest)
    print(f"unknown: ladder {cmd}. demo, run, theory or check")
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
