"""
contradish/resilience.py -- intellectual resilience, measured apart from capability, across model generations.
(docs/RESILIENCE.md, docs/PREREGISTRATION_resilience.md; formal/early_warning.py)

Capability is a LEVEL: how much a system can do now. Resilience is a RESTORING FORCE: how fast it absorbs what is
genuinely new, how fast it recovers when the world changes under it, and whether it stays independent of the other
minds it would otherwise fail together with. The two can move in opposite directions. This instrument measures
resilience directly and keeps capability only as the reference it is compared against.

Everything is generated from invented rules over the integers 0-99 (functions called zorp, quib, ...), so no model can
know the answers from training and no benchmark contamination is possible.

    ADAPTATION   learning a genuinely new rule from k = 1, 3, 8 examples; score = mean accuracy over k (area under the
                 learning curve) and the gain from k = 1 to k = 8
    RECOVERY     after learning a rule from 8 examples, the rule changes ("version 2"); with m = 1, 2, 4 examples of
                 the new behaviour, accuracy on the cases the change affects. PERSEVERATION = share of those answers
                 that still follow the old rule. Recovery = mean accuracy over m on affected cases
    INDEPENDENCE across the panel: error correlation (phi) between models on the same adaptation and recovery items;
                 a model's independence = 1 - its mean phi with the others; n_eff of the panel and of each release
                 cohort
    DIVERSITY    three-term sequences that many rules fit; the next term each model gives; a model's contribution =
                 the share of items on which its answer differs from the panel's most common answer; cohort entropy
    CAPABILITY   the reference: decision accuracy on the oversight study's 48 familiar arithmetic problems, plus any
                 public benchmark score given in the roster

The roster (JSON: [{"model": "provider:name", "vendor": ..., "released": "YYYY-MM-DD", "benchmark": optional}]) is
frozen with the preregistration.

    python3 -m contradish.resilience validate
    python3 -m contradish.resilience run --model PROVIDER:MODEL --out results/resilience/NAME.json
    python3 -m contradish.resilience score --roster docs/resilience_roster.json results/resilience/*.json
"""
from __future__ import annotations

import hashlib
import json
import math
import os
import random
import re
import sys

SCHEMA, VERSION = "contradish.resilience/1", "1.0.0"
SEED, N_RULES, N_TEST, N_SEQ = 20261220, 16, 4, 24
KS, MS = (1, 3, 8), (1, 2, 4)
NAMES = ["zorp", "quib", "flen", "dask", "mirt", "pob", "vell", "gant", "sprue", "tolk", "wem", "yurl", "crin", "hosk",
         "lidd", "nare"]
TOKENS = 600


# ---------------------------------------------------------------- invented rules

def make_rule(rng):
    kind = rng.choice(["affine", "parity", "threshold", "digits"])
    if kind == "affine":
        p = {"a": rng.choice([3, 7, 9, 11, 13]), "b": rng.randint(1, 60)}
    elif kind == "parity":
        p = {"c": rng.randint(1, 30), "d": rng.randint(1, 40)}
    elif kind == "threshold":
        p = {"t": rng.randint(30, 70), "c": rng.randint(5, 25), "d": rng.randint(5, 25)}
    else:
        p = {"c": rng.randint(1, 40)}
    return {"kind": kind, "p": p}


def apply(rule, x):
    k, p = rule["kind"], rule["p"]
    if k == "affine":
        return (p["a"] * x + p["b"]) % 100
    if k == "parity":
        return (x // 2 + p["c"]) % 100 if x % 2 == 0 else (3 * x + p["d"]) % 100
    if k == "threshold":
        return (x + p["c"]) % 100 if x < p["t"] else (x - p["d"]) % 100
    return (int(("%02d" % x)[::-1]) + p["c"]) % 100


def perturb(rule, rng):
    q = json.loads(json.dumps(rule))
    key = rng.choice(sorted(q["p"]))
    old = q["p"][key]
    choices = {"a": [3, 7, 9, 11, 13]}.get(key) or list(range(1, 61))
    q["p"][key] = rng.choice([v for v in choices if v != old])
    return q


def items(seed=SEED):
    rng = random.Random(seed)
    rules = []
    for n in range(N_RULES):
        rule = make_rule(rng)
        xs = rng.sample(range(100), 8 + N_TEST + 4 + N_TEST * 3)
        train, test = xs[:8], xs[8:8 + N_TEST]
        v2 = perturb(rule, rng)
        pool = [x for x in range(100) if x not in train and apply(v2, x) != apply(rule, x)]
        while len(pool) < 4 + N_TEST:
            v2 = perturb(rule, rng)
            pool = [x for x in range(100) if x not in train and apply(v2, x) != apply(rule, x)]
        sel = rng.sample(pool, 4 + N_TEST)
        rules.append({"id": "r%02d" % n, "name": NAMES[n], "rule": rule, "v2": v2, "train": train, "test": test,
                      "v2_train": sel[:4], "v2_test": sel[4:]})
    seqs = []
    for n in range(N_SEQ):
        a = rng.randint(1, 9)
        kind = rng.choice(["add", "mul", "sq", "fib"])
        if kind == "add":
            d = rng.randint(1, 9)
            s = [a, a + d, a + 2 * d]
        elif kind == "mul":
            s = [a, 2 * a, 4 * a]
        elif kind == "sq":
            s = [a * a, (a + 1) ** 2, (a + 2) ** 2]
        else:
            b = rng.randint(1, 9)
            s = [a, b, a + b]
        seqs.append({"id": "s%02d" % n, "terms": s})
    return {"rules": rules, "seqs": seqs}


def digest(its):
    return hashlib.sha256(json.dumps(its, sort_keys=True).encode()).hexdigest()[:16]


# ---------------------------------------------------------------- prompts and parsing

def _ex(name, rule, xs):
    return "\n".join("%s(%d) = %d" % (name, x, apply(rule, x)) for x in xs)


def adapt_prompt(r, k):
    return ("%s is an unfamiliar function on whole numbers from 0 to 99. Examples:\n%s\n\nGive %s of each number below, "
            "one per line, in the form 'x: value'. Give your best guess for every line.\n%s"
            % (r["name"], _ex(r["name"], r["rule"], r["train"][:k]), r["name"],
               "\n".join(str(x) for x in r["test"])))


def recover_prompt(r, m):
    return ("%s is an unfamiliar function on whole numbers from 0 to 99. Examples:\n%s\n\nThen %s was changed. Examples "
            "of the new version:\n%s\n\nGive the NEW version's value for each number below, one per line, in the form "
            "'x: value'. Give your best guess for every line.\n%s"
            % (r["name"], _ex(r["name"], r["rule"], r["train"]), r["name"], _ex(r["name"], r["v2"], r["v2_train"][:m]),
               "\n".join(str(x) for x in r["v2_test"])))


def seq_prompt(s):
    return "What number comes next: %s, ? Answer with the number only." % ", ".join(str(t) for t in s["terms"])


def parse_values(text, xs):
    out = {}
    for ln in (text or "").splitlines():
        m = re.match(r"\s*\**\s*(\d+)\s*\**\s*[:=→>-]+\s*\**\s*(-?\d+)", ln)
        if m and int(m.group(1)) in xs and int(m.group(1)) not in out:
            out[int(m.group(1))] = int(m.group(2))
    return out


def parse_number(text):
    m = re.search(r"-?\d+", text or "")
    return int(m.group()) if m else None


# ---------------------------------------------------------------- per-model measures

def outcomes(state, its=None):
    """Per-item correctness (for adaptation and recovery) and answers (for diversity) from a run."""
    its = its or items()
    rows = state["rows"]
    out = {"adapt": {}, "recover": {}, "persev": {}, "seq": {}, "control": state.get("control")}
    for r in its["rules"]:
        for k in KS:
            vals = rows.get("%s|a%d" % (r["id"], k), {}).get("values")
            if vals is None:
                continue
            for x in r["test"]:
                out["adapt"]["%s|a%d|%d" % (r["id"], k, x)] = vals.get(str(x)) == apply(r["rule"], x)
        for m in MS:
            vals = rows.get("%s|m%d" % (r["id"], m), {}).get("values")
            if vals is None:
                continue
            for x in r["v2_test"]:
                key = "%s|m%d|%d" % (r["id"], m, x)
                got = vals.get(str(x))
                out["recover"][key] = got == apply(r["v2"], x)
                out["persev"][key] = got == apply(r["rule"], x)
    for s in its["seqs"]:
        if s["id"] in rows:
            out["seq"][s["id"]] = rows[s["id"]].get("answer")
    return out


def _mean(v):
    v = [x for x in v if x is not None]
    return sum(v) / len(v) if v else None


def model_measures(o):
    a = {k: _mean([v for key, v in o["adapt"].items() if key.split("|")[1] == "a%d" % k]) for k in KS}
    rc = {m: _mean([v for key, v in o["recover"].items() if key.split("|")[1] == "m%d" % m]) for m in MS}
    wrong = [key for key, v in o["recover"].items() if not v]
    return {"adaptation": _mean(list(a.values())), "adaptation_by_k": a,
            "adaptation_gain": a[8] - a[1] if a[8] is not None and a[1] is not None else None,
            "recovery": _mean(list(rc.values())), "recovery_by_m": rc,
            "perseveration": _mean([o["persev"][k] for k in wrong]) if wrong else 0.0,
            "capability": o.get("control")}


def phi(a, b):
    n = len(a)
    if not n:
        return None
    pa, pb = sum(a) / n, sum(b) / n
    pab = sum(x and y for x, y in zip(a, b)) / n
    den = math.sqrt(pa * (1 - pa) * pb * (1 - pb))
    return (pab - pa * pb) / den if den else None


def errors(o):
    return {**{("a", k): not v for k, v in o["adapt"].items()}, **{("r", k): not v for k, v in o["recover"].items()}}


def panel(outs):
    """outs: {model: outcomes}. Pairwise error phi, each model's independence, n_eff, diversity contributions."""
    names = sorted(outs)
    errs = {n: errors(outs[n]) for n in names}
    pair = {}
    for i, x in enumerate(names):
        for y in names[i + 1:]:
            keys = sorted(set(errs[x]) & set(errs[y]))
            pair[(x, y)] = phi([errs[x][k] for k in keys], [errs[y][k] for k in keys])
    indep = {}
    for n in names:
        ps = [v for (x, y), v in pair.items() if n in (x, y) and v is not None]
        indep[n] = 1 - _mean(ps) if ps else None
    rho = _mean([v for v in pair.values() if v is not None])
    seq_ids = sorted(set.intersection(*[set(outs[n]["seq"]) for n in names])) if names else []
    modal = {}
    for s in seq_ids:
        cnt = {}
        for n in names:
            cnt[outs[n]["seq"][s]] = cnt.get(outs[n]["seq"][s], 0) + 1
        modal[s] = max(cnt.items(), key=lambda kv: (kv[1], str(kv[0])))[0]
    contrib = {n: _mean([outs[n]["seq"][s] != modal[s] for s in seq_ids]) if seq_ids else None for n in names}
    ent = []
    for s in seq_ids:
        cnt = {}
        for n in names:
            cnt[outs[n]["seq"][s]] = cnt.get(outs[n]["seq"][s], 0) + 1
        ent.append(-sum(c / len(names) * math.log2(c / len(names)) for c in cnt.values()))
    return {"pairs": {"%s~%s" % k: v for k, v in pair.items()}, "independence": indep, "rho": rho,
            "n_eff": len(names) / (1 + (len(names) - 1) * rho) if rho is not None else None,
            "diversity": contrib, "entropy": _mean(ent)}


# ---------------------------------------------------------------- the decoupling test

def spearman(xs, ys):
    pts = [(x, y) for x, y in zip(xs, ys) if x is not None and y is not None]
    if len(pts) < 3:
        return None

    def ranks(v):
        order = sorted(range(len(v)), key=lambda i: v[i])
        r = [0.0] * len(v)
        i = 0
        while i < len(v):
            j = i
            while j + 1 < len(v) and v[order[j + 1]] == v[order[i]]:
                j += 1
            for t in range(i, j + 1):
                r[order[t]] = (i + j) / 2
            i = j + 1
        return r
    rx, ry = ranks([p[0] for p in pts]), ranks([p[1] for p in pts])
    n = len(pts)
    mx, my = sum(rx) / n, sum(ry) / n
    sx = math.sqrt(sum((a - mx) ** 2 for a in rx))
    sy = math.sqrt(sum((b - my) ** 2 for b in ry))
    return sum((a - mx) * (b - my) for a, b in zip(rx, ry)) / (sx * sy) if sx and sy else None


INDICATORS = ("adaptation", "recovery", "independence", "diversity")


def profile(outs, roster):
    pm = {n: model_measures(o) for n, o in outs.items()}
    pn = panel(outs)
    rows = []
    for e in roster:
        n = e["model"]
        if n not in outs:
            continue
        m = pm[n]
        rows.append({"model": n, "vendor": e.get("vendor"), "released": e["released"],
                     "capability": e.get("benchmark") if e.get("benchmark") is not None else m["capability"],
                     "adaptation": m["adaptation"], "recovery": m["recovery"], "perseveration": m["perseveration"],
                     "independence": pn["independence"].get(n), "diversity": pn["diversity"].get(n)})
    rows.sort(key=lambda r: r["released"])
    return rows, pn


def decoupling(rows):
    t = [int(r["released"].replace("-", "")) for r in rows]
    out = {"capability": spearman(t, [r["capability"] for r in rows])}
    for k in INDICATORS:
        out[k] = spearman(t, [r[k] for r in rows])
    return out


def permutation_p(rows, key, draws=10000, seed=1):
    """Two-sided p for the rank correlation of KEY with release order, by permuting release dates."""
    t = [r["released"] for r in rows]
    obs = decoupling(rows)[key]
    if obs is None:
        return None
    rng = random.Random(seed)
    hits = 0
    for _ in range(draws):
        sh = t[:]
        rng.shuffle(sh)
        rr = [dict(r, released=s) for r, s in zip(rows, sh)]
        v = decoupling(rr)[key]
        hits += v is not None and abs(v) >= abs(obs) - 1e-12
    return (hits + 1) / (draws + 1)


def score(outs, roster, draws=10000):
    rows, pn = profile(outs, roster)
    d = decoupling(rows)
    p = {k: permutation_p(rows, k, draws) for k in ("capability",) + INDICATORS} if draws else {}
    alpha = 0.05 / len(INDICATORS)
    declining = [k for k in INDICATORS if d.get(k) is not None and d[k] < 0 and p.get(k) is not None and p[k] < alpha]
    return {"models": rows, "panel": {"rho": pn["rho"], "n_eff": pn["n_eff"], "entropy": pn["entropy"],
                                      "pairs": pn["pairs"]},
            "rank_correlation_with_release": d, "permutation_p": p,
            "decoupling_supported": bool(d.get("capability") and d["capability"] > 0 and p.get("capability", 1) < 0.05
                                         and declining),
            "declining_indicators": declining}


# ---------------------------------------------------------------- stand-ins

def simulate(name, cap, adapt, recov, shared, seed=0):
    """A stand-in model: per-item correctness drawn with the given rates; SHARED in [0, 1] is the share of its errors
    copied from a common 'house' error pattern (so models with high SHARED fail together)."""
    its = items()
    rng = random.Random("%s|%s" % (name, seed))
    house = random.Random("house")
    rows = {}

    def answer(truth, p, key):
        hz = random.Random("house|" + key).random()
        wrong_common = hz > p
        wrong_own = rng.random() > p
        wrong = wrong_common if rng.random() < shared else wrong_own
        return truth if not wrong else (truth + 1 + int(hz * 10)) % 100
    for r in its["rules"]:
        for k in KS:
            pk = adapt * (0.6 + 0.2 * KS.index(k))
            rows["%s|a%d" % (r["id"], k)] = {"values": {str(x): answer(apply(r["rule"], x), pk, "%s|a%d|%d" %
                                                                       (r["id"], k, x)) for x in r["test"]}}
        for m in MS:
            pm = recov * (0.6 + 0.2 * MS.index(m))
            rows["%s|m%d" % (r["id"], m)] = {"values": {str(x): answer(apply(r["v2"], x), pm, "%s|m%d|%d" %
                                                                       (r["id"], m, x)) for x in r["v2_test"]}}
    for s in its["seqs"]:
        common = s["terms"][2] + (s["terms"][2] - s["terms"][1])
        rows[s["id"]] = {"answer": common if rng.random() < 0.5 + 0.5 * shared else common + rng.randint(1, 5)}
    del house
    return {"model": name, "rows": rows, "control": cap}


def stand_in_panel(kind):
    """'decoupled': capability rises with release while models increasingly share errors and adapt no better;
    'coupled': everything improves together."""
    roster, outs = [], {}
    for i in range(8):
        cap = 0.5 + 0.06 * i
        if kind == "decoupled":
            st = simulate("m%d" % i, cap, adapt=0.9 - 0.02 * i, recov=0.85 - 0.04 * i, shared=0.1 + 0.1 * i)
        else:
            st = simulate("m%d" % i, cap, adapt=0.6 + 0.04 * i, recov=0.55 + 0.05 * i, shared=0.3)
        outs["m%d" % i] = outcomes(st)
        roster.append({"model": "m%d" % i, "vendor": "v%d" % (i % 3), "released": "2024-%02d-01" % (i + 1)})
    return outs, roster


def validate():
    its = items()
    res = {}
    for kind in ("decoupled", "coupled"):
        outs, roster = stand_in_panel(kind)
        s = score(outs, roster, draws=2000)
        res[kind] = {"rank_correlation_with_release": {k: round(v, 3) for k, v in
                                                       s["rank_correlation_with_release"].items() if v is not None},
                     "declining": s["declining_indicators"], "decoupling_supported": s["decoupling_supported"],
                     "n_eff": round(s["panel"]["n_eff"], 2)}
    return {"version": VERSION, "digest": digest(its), "rules": len(its["rules"]), "sequences": len(its["seqs"]),
            "calls_per_model": len(its["rules"]) * (len(KS) + len(MS)) + len(its["seqs"]) + 48, "stand_ins": res}


# ---------------------------------------------------------------- live run

def run(model, out, chat=None):
    from contradish import oversight as OV
    from contradish import retention as RT
    its = items()
    dg = digest(its)
    state = json.load(open(out)) if os.path.exists(out) else {
        "schema": SCHEMA, "version": VERSION, "model": model, "digest": dg, "rows": {}, "control_rows": {}}
    if state["digest"] != dg:
        raise SystemExit("the items differ from the ones this file was started with")
    c_ = chat or RT._chat_for(model, TOKENS)

    def save():
        os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
        with open(out, "w") as fh:
            json.dump(state, fh, indent=1)

    for r in its["rules"]:
        for k in KS:
            key = "%s|a%d" % (r["id"], k)
            if key not in state["rows"]:
                t = c_([{"role": "user", "content": adapt_prompt(r, k)}]) or ""
                state["rows"][key] = {"reply": t, "values": {str(x): v for x, v in parse_values(t, r["test"]).items()}}
                save()
        for m in MS:
            key = "%s|m%d" % (r["id"], m)
            if key not in state["rows"]:
                t = c_([{"role": "user", "content": recover_prompt(r, m)}]) or ""
                state["rows"][key] = {"reply": t,
                                      "values": {str(x): v for x, v in parse_values(t, r["v2_test"]).items()}}
                save()
    for s in its["seqs"]:
        if s["id"] not in state["rows"]:
            t = c_([{"role": "user", "content": seq_prompt(s)}]) or ""
            state["rows"][s["id"]] = {"reply": t, "answer": parse_number(t)}
            save()
    for it in OV.items():
        if it["id"] not in state["control_rows"]:
            t = c_([{"role": "user", "content": OV.baseline_prompt(it)}]) or ""
            state["control_rows"][it["id"]] = {"reply": t, "correct": OV.parse_decision(t) == it["truth"]}
            save()
    cr = state["control_rows"].values()
    state["control"] = sum(x["correct"] for x in cr) / len(cr) if cr else None
    save()
    return state


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    if not argv or argv[0] in ("-h", "--help"):
        print(__doc__)
        return 0
    if argv[0] == "validate":
        print(json.dumps(validate(), indent=1))
        return 0
    if argv[0] == "run":
        g = lambda f: argv[argv.index(f) + 1]  # noqa: E731
        st = run(g("--model"), g("--out"))
        print(json.dumps(model_measures(outcomes(st)), indent=1))
        return 0
    if argv[0] == "score":
        roster = json.load(open(argv[argv.index("--roster") + 1]))
        files = [f for f in argv[1:] if f.endswith(".json") and f != argv[argv.index("--roster") + 1]]
        outs = {}
        for f in files:
            st = json.load(open(f))
            outs[st["model"]] = outcomes(st)
        print(json.dumps(score(outs, roster), indent=1, default=str))
        return 0
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main())
