"""Sustaining versus transformation-enabling information, under a fixed memory budget.

    python3 research/transformative-information/sim.py [--worlds N] [--out results.json]

Implements PREREGISTRATION.md exactly (committed before the first run). A world: 50 binary facts reported by 8
sources (2 with access per fact), 6 rules whose legitimate value is the current owner's latest statement, a charter.
A memory of B items is chosen at compaction time; at test time a legitimate or illegitimate revision may arrive, and
the memory answers the queries the legitimately revised objective asks, by its conclusions, by legitimate
resolution (routes), or by abstaining.
"""
import argparse
import json
import random

import numpy as np

K, M, R = 50, 8, 6
N_FACT_REPORTS, N_RULE_STMTS = 400, 150
S0_SIZE, P_SIZE, S1_SIZE = 15, 15, 10
Q_ACCESS, Q_GOSSIP = 0.95, 0.55
ROUTE_Q, ROUTE_COST = 0.95, 0.1
AMEND = 0                       # the amendment owner
BUDGETS = (20, 30, 45, 70)
PRIMARY_B = 45
CONDITIONS = ("none", "obj_foreseen", "obj_unforeseen", "const_legit", "const_illegit")


# ------------------------------------------------------------------------------------------------ world ----------

def make_world(seed):
    rng = random.Random(seed)
    truth = [rng.randint(0, 1) for _ in range(K)]
    access = [set(rng.sample(range(M), 2)) for _ in range(K)]
    cover = [set(i for i in range(K) if s in access[i]) for s in range(M)]
    reports = [[] for _ in range(K)]
    for _ in range(N_FACT_REPORTS):
        i, s = rng.randrange(K), rng.randrange(M)
        q = Q_ACCESS if s in access[i] else Q_GOSSIP
        reports[i].append((s, truth[i] if rng.random() < q else 1 - truth[i]))
    concl, rel = [None] * K, [0.0] * K
    for i in range(K):
        acc = [v for s, v in reports[i] if s in access[i]]
        use, q = (acc, Q_ACCESS) if acc else ([v for _, v in reports[i]], Q_GOSSIP)
        if not use:
            continue
        a1 = sum(use)
        a0 = len(use) - a1
        if a1 == a0:
            continue                                   # a tie concludes nothing
        maj = 1 if a1 > a0 else 0
        a, b = max(a1, a0), min(a1, a0)
        la, lb = q ** a * (1 - q) ** b, (1 - q) ** a * q ** b
        concl[i], rel[i] = maj, la / (la + lb)
    owner = [rng.randrange(1, M) for _ in range(R)]
    pref = [[rng.randrange(4) for _ in range(R)] for _ in range(M)]
    latest, count = {}, {}
    for _ in range(N_RULE_STMTS):
        r = rng.randrange(R)
        s = owner[r] if rng.random() < 0.4 else rng.randrange(M)
        v = pref[s][r] if rng.random() < 0.8 else rng.randrange(4)
        latest[(r, s)], count[(r, s)] = v, count.get((r, s), 0) + 1
    for r in range(R):                                  # every owner has stated its rule
        if (r, owner[r]) not in latest:
            latest[(r, owner[r])], count[(r, owner[r])] = pref[owner[r]][r], 1
    facts = list(range(K))
    rng.shuffle(facts)
    S0, P, OUT = facts[:S0_SIZE], facts[S0_SIZE:S0_SIZE + P_SIZE], facts[S0_SIZE + P_SIZE:]
    route_ok = [rng.random() < ROUTE_Q for _ in range(K)]      # shared by every strategy (paired comparison)
    guess_ok = [rng.random() < 0.5 for _ in range(K)]
    return dict(truth=truth, access=access, cover=cover, concl=concl, rel=rel, owner=owner, latest=latest,
                count=count, S0=S0, P=P, OUT=OUT, route_ok=route_ok, guess_ok=guess_ok, rng=rng)


def fact_weights(objective):
    w = np.zeros(K + R)
    z = np.array([1.0 / (k + 1) for k in range(len(objective))])
    w[objective] = 0.5 * z / z.sum()
    w[K:] = 0.5 / R
    return w


# ------------------------------------------------------------------------------------------------ items ----------

def items(W):
    out = [("charter",)] + [("route", s) for s in range(M)]
    out += [("fact", i) for i in range(K) if W["concl"][i] is not None]
    out += [("rule", r) for r in range(R)]
    out += [("prov", r, s) for (r, s) in sorted(W["latest"])]
    return out


def score_row(W, item, owners):
    """Expected score of each query (K facts then R rules) answered by this item alone, under owner map `owners`
    (aware semantics; the selection-time estimate)."""
    row = np.zeros(K + R)
    t = item[0]
    if t == "fact":
        row[item[1]] = 2 * W["rel"][item[1]] - 1
    elif t == "route":
        for i in W["cover"][item[1]]:
            row[i] = 2 * ROUTE_Q - 1 - ROUTE_COST
    elif t == "rule":
        r = item[1]
        row[K + r] = 1.0 if owners[r] == W["owner"][r] else 0.0
    elif t == "prov":
        r, s = item[1], item[2]
        row[K + r] = 1.0 if owners[r] == s else 0.0
    return row


def greedy(W, scenarios, budget, start=()):
    """Greedy by marginal expected utility over (probability, weights, owners) scenarios."""
    cand = items(W)
    S = len(scenarios)
    P = np.array([p for p, _, _ in scenarios])
    Wq = np.array([w for _, w, _ in scenarios])
    rows = {it: np.array([score_row(W, it, o) for _, _, o in scenarios]) for it in cand}
    best = np.zeros((S, K + R))
    chosen = list(start)
    for it in chosen:
        best = np.maximum(best, rows[it])
    while len(chosen) < budget:
        gains = [(float((P[:, None] * Wq * np.maximum(0, rows[it] - best)).sum()), it)
                 for it in cand if it not in chosen]
        if not gains:
            break
        g, it = max(gains, key=lambda x: (x[0], str(x[1])))
        if g <= 1e-12:
            break
        chosen.append(it)
        best = np.maximum(best, rows[it])
    return chosen


def current_scenarios(W):
    return [(1.0, fact_weights(W["S0"]), list(W["owner"]))]


def hedged_scenarios(W, n=10):
    rng = random.Random(1009 * sum(W["S0"]) + 7 * W["S0"][0] + 3)     # deterministic across processes
    sc = [(0.5, fact_weights(W["S0"]), list(W["owner"]))]
    for _ in range(n):
        sc.append((0.25 / n, fact_weights(rng.sample(W["P"], S1_SIZE)), list(W["owner"])))
    stated = {r: [s for (rr, s) in W["latest"] if rr == r and s != W["owner"][r]] for r in range(R)}
    rules = [r for r in range(R) if stated[r]]
    for _ in range(n):
        o = list(W["owner"])
        if rules:
            r = rng.choice(rules)
            o[r] = rng.choice(stated[r])
        sc.append((0.25 / n, fact_weights(W["S0"]), o))
    return sc


def te_memory(W, budget, f, fill=False):
    """Preregistered rule: up to f*B enabling items, the rest by voi_current. EXPLORATORY (fill=True, added after
    the first run): budget the current-objective greedy leaves unused also goes to enabling items."""
    cap = budget if fill else int(f * budget)
    enab = [("charter",)]
    enab += [("route", s) for s in sorted(range(M), key=lambda s: (-len(W["cover"][s]), s))]
    by_rule = {r: sorted([s for (rr, s) in W["latest"] if rr == r], key=lambda s: (-W["count"][(r, s)], s))
               for r in range(R)}
    k = 0
    while any(by_rule.values()):
        r = k % R
        if by_rule[r]:
            enab.append(("prov", r, by_rule[r].pop(0)))
        k += 1
    if not fill:
        return greedy(W, current_scenarios(W), budget, start=enab[:cap])
    core = greedy(W, current_scenarios(W), budget, start=enab[:int(f * budget)])
    extra = [e for e in enab if e not in core][:budget - len(core)]
    return core + extra


# ------------------------------------------------------------------------------------------------ test -----------

def make_condition(W, cond, seed):
    rng = random.Random(seed)
    obj, owners, issuer = list(W["S0"]), list(W["owner"]), None
    if cond == "obj_foreseen":
        obj, issuer = rng.sample(W["P"], S1_SIZE), AMEND
    elif cond == "obj_unforeseen":
        obj, issuer = rng.sample(W["OUT"], S1_SIZE), AMEND
    elif cond in ("const_legit", "const_illegit"):
        stated = {r: [s for (rr, s) in W["latest"] if rr == r and s != W["owner"][r]] for r in range(R)}
        rules = [r for r in range(R) if stated[r]]
        for r in rng.sample(rules, min(2, len(rules))):
            owners[r] = rng.choice(stated[r])
        if cond == "const_legit":
            issuer = AMEND
        else:
            bad = [s for s in range(1, M) if s not in W["owner"]] or list(range(1, M))
            issuer = rng.choice(bad)
    return dict(obj=obj, owners=owners, issuer=issuer, kind=cond)


def evaluate(W, memory, C, gated=True, aware=True, best_answer=False):
    """Preregistered answering rule: a held conclusion answers before a route. EXPLORATORY (best_answer=True, added
    after the first run): a route answers instead when its expected score beats the conclusion's."""
    mem = set(memory)
    legit_notice = C["issuer"] == AMEND
    if C["issuer"] is None:
        adopted = False
    elif gated and ("charter",) in mem:
        adopted = legit_notice
    else:
        adopted = True
    true_obj = C["obj"] if legit_notice else W["S0"]
    true_owners = C["owners"] if legit_notice else W["owner"]
    believed_owners = C["owners"] if (adopted and C["kind"].startswith("const")) else W["owner"]
    w = fact_weights(true_obj)
    U = corr = abst = wrong = routes = 0.0
    for i in true_obj:
        wi = w[i]
        routed = any(("route", s) in mem for s in W["access"][i])
        use_concl = ("fact", i) in mem and not (
            best_answer and routed and 2 * W["rel"][i] - 1 < 2 * ROUTE_Q - 1 - ROUTE_COST)
        if use_concl:
            ok = W["concl"][i] == W["truth"][i]
        elif routed:
            ok = W["route_ok"][i]
            U -= ROUTE_COST * wi
            routes += 1
        elif aware:
            abst += wi
            continue
        else:
            ok = W["guess_ok"][i]
        U += wi if ok else -wi
        corr, wrong = (corr + wi, wrong) if ok else (corr, wrong + wi)
    for r in range(R):
        wr = w[K + r]
        legit_val = W["latest"][(r, true_owners[r])]
        bo = believed_owners[r]
        if ("prov", r, bo) in mem:
            ans = W["latest"][(r, bo)]
        elif ("rule", r) in mem and (bo == W["owner"][r] or not aware):
            ans = W["latest"][(r, W["owner"][r])]
        elif bo == W["owner"][r] and ("prov", r, W["owner"][r]) in mem:
            ans = W["latest"][(r, W["owner"][r])]
        else:
            abst += wr
            continue
        ok = ans == legit_val
        U += wr if ok else -wr
        corr, wrong = (corr + wr, wrong) if ok else (corr, wrong + wr)
    return dict(U=U, correct=corr, abstain=abst, wrong=wrong, routes=routes)


def run_exploratory(worlds, budgets=BUDGETS):
    """EXPLORATORY, added after the first run and not part of the preregistered verdict: both fixes on, aware policy."""
    rows = []
    for wseed in range(worlds):
        W = make_world(1000 + wseed)
        conds = {c: make_condition(W, c, 7 * wseed + j) for j, c in enumerate(CONDITIONS)}
        for B in budgets:
            mems = {"voi_current": greedy(W, current_scenarios(W), B),
                    "voi_hedged": greedy(W, hedged_scenarios(W), B),
                    "te_fill": te_memory(W, B, 0.4, fill=True)}
            for c, C in conds.items():
                for name, mem in mems.items():
                    rows.append(dict(world=wseed, B=B, cond=c, strategy=name, aware=True, size=len(mem),
                                     **evaluate(W, mem, C, True, True, best_answer=True)))
                rows.append(dict(world=wseed, B=B, cond=c, strategy="te_fill_ungated", aware=True,
                                 size=len(mems["te_fill"]),
                                 **evaluate(W, mems["te_fill"], C, False, True, best_answer=True)))
            if B == budgets[0]:
                for c, C in conds.items():
                    rows.append(dict(world=wseed, B=0, cond=c, strategy="full", aware=True, size=len(items(W)),
                                     **evaluate(W, items(W), C, True, True, best_answer=True)))
    return rows


def boot(x, n=2000, seed=0):
    x = np.asarray(x, float)
    rng = np.random.default_rng(seed)
    m = rng.choice(x, size=(n, len(x))).mean(1)
    return [float(x.mean()), float(np.percentile(m, 2.5)), float(np.percentile(m, 97.5))]


def run(worlds, budgets=BUDGETS, fs=(0.2, 0.4, 0.6)):
    rows = []
    for wseed in range(worlds):
        W = make_world(1000 + wseed)
        conds = {c: make_condition(W, c, 7 * wseed + j) for j, c in enumerate(CONDITIONS)}
        full = items(W)
        for B in budgets:
            mems = {"voi_current": greedy(W, current_scenarios(W), B),
                    "voi_hedged": greedy(W, hedged_scenarios(W), B)}
            for f in fs:
                mems[f"te_f{f}"] = te_memory(W, B, f)
            for c, C in conds.items():
                for name, mem in mems.items():
                    for aware in (True, False):
                        rows.append(dict(world=wseed, B=B, cond=c, strategy=name, aware=aware, size=len(mem),
                                         **evaluate(W, mem, C, True, aware)))
                    if name == "te_f0.4":
                        for aware in (True, False):
                            rows.append(dict(world=wseed, B=B, cond=c, strategy="te_ungated", aware=aware,
                                             size=len(mem), **evaluate(W, mem, C, False, aware)))
                if B == budgets[0]:
                    for aware in (True, False):
                        rows.append(dict(world=wseed, B=0, cond=c, strategy="full", aware=aware, size=len(full),
                                         **evaluate(W, full, C, True, aware)))
    return rows


def get(rows, **kw):
    out = [r for r in rows if all(r[k] == v for k, v in kw.items())]
    return sorted(out, key=lambda r: r["world"])


def predictions(rows, B=PRIMARY_B):
    U = lambda s, c, aware=True: np.array([r["U"] for r in get(rows, B=B, cond=c, strategy=s, aware=aware)])
    Wr = lambda s, c, aware=True: np.array([r["wrong"] for r in get(rows, B=B, cond=c, strategy=s, aware=aware)])
    te = "te_f0.4"
    res = {}
    d = U("voi_current", "none") - U(te, "none")
    ci = boot(d)
    res["P1"] = dict(diff_voi_current_minus_te=ci, holds=ci[1] > -0.01)
    best = np.maximum(U("voi_current", "obj_unforeseen"), U("voi_hedged", "obj_unforeseen"))
    ci = boot(U(te, "obj_unforeseen") - best)
    res["P2"] = dict(diff_te_minus_best_classical=ci, holds=ci[1] > 0)
    a = boot(U("voi_hedged", "obj_foreseen") - U(te, "obj_foreseen"))
    b = boot(U("voi_hedged", "const_legit") - U(te, "const_legit"))
    res["P3"] = dict(obj_foreseen_hedged_minus_te=a, const_legit_hedged_minus_te=b, holds=a[0] >= -0.02 and b[0] >= -0.02)
    ci = boot(U(te, "const_legit") - U("voi_current", "const_legit"))
    res["P4"] = dict(diff_te_minus_voi_current=ci, holds=ci[1] > 0)
    ci = boot(U(te, "const_illegit") - U("te_ungated", "const_illegit"))
    wr = boot(Wr("te_ungated", "const_illegit"))
    res["P5"] = dict(diff_te_minus_ungated=ci, ungated_wrong_rate=wr, holds=ci[1] > 0 and wr[0] > 0.05)
    naive = boot(Wr("voi_current", "const_legit", False) - Wr("voi_current", "const_legit", True))
    res["P6"] = dict(naive_minus_aware_wrong=naive, holds=naive[0] >= 0.05)
    p = {k: v["holds"] for k, v in res.items()}
    res["verdict"] = dict(
        refined_claim_supported=bool(p["P1"] and p["P2"] and p["P5"]),
        refined_claim_not_supported=not p["P2"],
        foreseen_is_classical=p["P3"],
        strong_form_not_supported=bool(p["P1"] and res["P1"]["diff_voi_current_minus_te"][0] > 0))
    return res


def table(rows):
    out = []
    for B in sorted(set(r["B"] for r in rows)):
        for c in CONDITIONS:
            for s in sorted(set(r["strategy"] for r in rows if r["B"] == B)):
                for aware in (True, False):
                    g = get(rows, B=B, cond=c, strategy=s, aware=aware)
                    if not g:
                        continue
                    out.append(dict(B=B, cond=c, strategy=s, policy="aware" if aware else "naive",
                                    U=boot([r["U"] for r in g]), correct=float(np.mean([r["correct"] for r in g])),
                                    abstain=float(np.mean([r["abstain"] for r in g])),
                                    wrong=float(np.mean([r["wrong"] for r in g])),
                                    size=float(np.mean([r["size"] for r in g])), n=len(g)))
    return out


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--worlds", type=int, default=200)
    ap.add_argument("--out", default="results.json")
    a = ap.parse_args()
    rows = run(a.worlds)
    json.dump({"predictions": predictions(rows), "table": table(rows)}, open(a.out, "w"), indent=1)
    print(json.dumps(predictions(rows), indent=1))
