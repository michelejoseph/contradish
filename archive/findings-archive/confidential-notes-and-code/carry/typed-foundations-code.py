
import numpy as np, json, math, itertools
B_COMPUTE = 1e6
def make_system(seed, q_hidden=0.1):
    r = np.random.default_rng(seed); N = []
    def add(**kw): kw["id"] = len(N); kw.setdefault("parents", []); N.append(kw); return kw["id"]
    G = [add(kind="G", size=5) for _ in range(4)]
    actors = [dict(alive=r.random() < 0.6) for _ in range(5)]
    O = [add(kind="O", h=int(r.integers(4, 49)), personal=r.random() < 0.3) for _ in range(12)]
    A = [add(kind="A", h=int(r.integers(3, 61)), actor=int(r.integers(5)), scope=set(r.choice(6, size=int(r.integers(1, 5)), replace=False))) for _ in range(8)]
    D = []
    for _ in range(25):
        pool = G + O + A + D
        ps = list(r.choice(pool, size=int(r.integers(2, 4)), replace=False))
        inv = [p for p in ps if N[p]["kind"] in ("O", "A") and r.random() < 0.4]       # D determines this parent given the others
        D.append(add(kind="D", parents=ps, inv=inv, cost=float(r.lognormal(np.log(1e4), 1.0)), hidden=r.random() < q_hidden))
    F = []
    for _ in range(8):
        ps = list(r.choice(G + O + D, size=int(r.integers(1, 4)), replace=False))
        auth = list(r.choice(A, size=int(r.integers(1, 3)), replace=False))
        F.append(add(kind="F", parents=ps + auth, auth=auth, cost=float(r.lognormal(np.log(1e5), 1.0))))
    for x in N: x["store"] = int(r.integers(4))
    return dict(N=N, actors=actors, G=G, O=O, A=A, D=D, F=F)

def ancestors(S, i, kind=None):
    out, st = set(), list(S["N"][i]["parents"])
    while st:
        p = st.pop()
        if p in out: continue
        out.add(p); st += S["N"][p]["parents"]
    return {p for p in out if kind is None or S["N"][p]["kind"] == kind}

def policy_archive(S, pol, kappa_assumed=1e3, check_repro=True):
    """what each preservation policy carries forward, beyond the primary copies"""
    N = S["N"]; arch = set(); thr = math.log2(kappa_assumed * B_COMPUTE)
    for x in N:
        i, k = x["id"], x["kind"]
        if pol == "full retention":
            arch |= {("content", i), ("prov", i)}; arch |= {("sig", i)} if k == "A" else set(); arch |= {("spec", i), ("impl", i)} if k == "F" else set()
        elif pol == "ordinary provenance":
            arch |= {("prov", i)}
        elif pol == "event sourcing":
            arch |= {("prov", i)}
            if k in ("G", "O", "A"): arch |= {("content", i)}
            if k == "A": arch |= {("sig", i)}
            if k == "F": arch |= {("spec", i), ("impl", i)}
        elif pol == "proof-carrying":
            arch |= {("prov", i)}
            if k in ("G", "D"): arch |= {("content", i), ("proof", i)}
            if k == "F": arch |= {("spec", i), ("impl", i), ("proof", i)}
        elif pol == "strong recovery":
            if k == "G": arch |= {("content", i)}
            if k == "F": arch |= {("spec", i)}
        elif pol.startswith("typed"):
            arch |= {("prov", i)}
            if k == "G": arch |= {("content", i)}
            if k == "F": arch |= {("spec", i)}
            if k == "A": arch |= {("sig", i)} | ({("content", i)} if x["h"] > thr else set())
            if k == "O": arch |= {("commit", i)} | ({("content", i)} if x["h"] > thr else set())
            if k == "D" and check_repro and x["hidden"] and pol == "typed": arch |= {("content", i)}   # failed reproducibility check at compression time
    return arch
SIZE = lambda S, it: {"content": lambda x: x.get("size", 5) if x["kind"] in ("G", "D") else (x["h"] / 4 if x["kind"] in ("O", "A") else 20),
                      "prov": lambda x: 1, "sig": lambda x: 2, "commit": lambda x: 1, "spec": lambda x: 5, "impl": lambda x: 20, "proof": lambda x: 3}[it[0]](S["N"][it[1]])

def recover(S, pol, lost_stores, kappa, arch_reps, erased):
    N = S["N"]
    def held(it):
        i = it[1]
        if it[0] == "content" and i in erased: return False
        primary = (it[0] in ("content", "sig", "impl", "spec", "prov")) and N[i]["store"] not in lost_stores
        return primary or (it in arch_reps and any(s not in lost_stores for s in arch_reps[it]))
    thr = math.log2(kappa * B_COMPUTE)
    val = {}                     # node -> 'exact' value known (True) or not
    auth = {}                    # A -> authenticated
    cost = 0.0; know_deps = pol != "strong recovery"
    for x in N:
        i, k = x["id"], x["kind"]
        if k == "G": val[i] = held(("content", i))
    changed = True
    while changed:
        changed = False
        for x in N:
            i, k = x["id"], x["kind"]
            if val.get(i): continue
            v = False
            if held(("content", i)) and k != "F": v = True
            elif k == "D" and know_deps or (k == "D" and pol == "strong recovery"):
                if all(val.get(p) for p in x["parents"]) and not x["hidden"]: v = True; cost += x["cost"] / kappa
            elif k in ("O", "A"):
                for d in N:   # invertible child with its other parents known
                    if d["kind"] == "D" and i in d.get("inv", []) and val.get(d["id"]) and all(val.get(p) for p in d["parents"] if p != i):
                        v = True; cost += d["cost"] / kappa; break
                if not v and (held(("commit", i)) or held(("sig", i))) and x["h"] <= thr and i not in erased:
                    v = True; cost += 2 ** x["h"] / kappa      # search the content, check it against the commitment or signature
            if v: val[i] = True; changed = True
    for i in S["A"]:
        auth[i] = bool(val.get(i)) and held(("sig", i))
    out = dict(cost=cost)
    Fs = S["F"]
    def fun_ok(f):
        x = N[f]; impl = held(("impl", f)); spec = held(("spec", f))
        data_ok = all(val.get(p) for p in x["parents"] if N[p]["kind"] != "A")
        return (impl or spec) and data_ok
    out["representation"] = np.mean([held(("impl", f)) and all(held(("content", p)) for p in ancestors(S, f) if N[p]["kind"] != "G") for f in Fs])
    out["function"] = np.mean([fun_ok(f) for f in Fs])
    out["justification"] = np.mean([fun_ok(f) and know_deps and all(val.get(p) for p in ancestors(S, f)) and all(auth[a] for a in ancestors(S, f, "A")) for f in Fs])
    hist = [i for i in S["O"] + S["A"] if i not in erased]
    out["history"] = np.mean([val.get(i, False) and (auth[i] if N[i]["kind"] == "A" else (held(("commit", i)) or held(("content", i)) or True)) for i in hist])
    leg = [fun_ok(f) and all(auth[a] for a in ancestors(S, f, "A")) for f in Fs]
    out["legitimacy"] = np.mean(leg)
    rerat = [fun_ok(f) and all(auth[a] or (know_deps and S["actors"][N[a]["actor"]]["alive"]) for a in ancestors(S, f, "A")) for f in Fs]
    out["legitimacy_after_reratification"] = np.mean(rerat)
    out["silent_legitimacy_loss"] = np.mean([fun_ok(f) and not l and not know_deps for f, l in zip(Fs, leg)])
    # scope: a capability used across all 6 contexts; scope known only if its authorising acts' contents are known
    sc = []
    for f in Fs:
        if not fun_ok(f): continue
        acts = ancestors(S, f, "A"); true_scope = set.intersection(*[N[a]["scope"] for a in acts]) if acts else set(range(6))
        known = all(val.get(a) for a in acts) and know_deps
        sc.append(0.0 if known else len(set(range(6)) - true_scope) / 6)
    out["out_of_scope_use"] = float(np.mean(sc)) if sc else 0.0
    out["erasure_violation"] = float(any((("content", i) in arch_reps or ("commit", i) in arch_reps and N[i]["h"] <= thr) for i in erased))
    return out

POLS = ["full retention", "ordinary provenance", "event sourcing", "proof-carrying", "strong recovery", "typed", "typed (no reproducibility check)"]
def run(nsys=300, kappas=(1.0, 1e3, 1e6), q_hidden=0.1):
    res = {}
    for s in range(nsys):
        S = make_system(s, q_hidden); r = np.random.default_rng(10_000 + s)
        lost_sets = {"one store": [int(r.integers(4))], "two stores (correlated)": list(r.choice(4, 2, replace=False))}
        erased = {i for i in S["O"] if S["N"][i]["personal"] and r.random() < 0.5}
        for pol in POLS:
            for kappa in kappas:
                arch = policy_archive(S, "typed" if pol == "typed" else pol, kappa_assumed=kappa)
                if pol == "typed (no reproducibility check)": arch = policy_archive(S, "typed-nocheck", kappa_assumed=kappa)
                reps = {it: set(r.choice(4, 2, replace=False)) for it in arch}
                storage = 2 * sum(SIZE(S, it) for it in arch)
                for dname, L in lost_sets.items():
                    o = recover(S, pol, L, kappa, reps, erased if True else set()); o["storage"] = storage
                    res.setdefault((pol, kappa, dname), []).append(o)
    return {f"{p} | kappa={k:g} | {d}": {m: round(float(np.mean([o[m] for o in v])), 3) for m in v[0]} for (p, k, d), v in res.items()}
R = run()
for k_, v in R.items():
    if "two stores" in k_ or "kappa=1000" in k_: print(k_, v)
json.dump(R, open("typed_foundations.json", "w"), indent=1)


# ---- next cell ----

import numpy as np, json
extra = {}
# (a) typed policy that assumes more intelligence than it will have at recovery time
for assumed, actual in ((1e6, 1.0), (1e3, 1.0), (1.0, 1.0)):
    rows = []
    for s in range(300):
        S = make_system(s); r = np.random.default_rng(10_000 + s)
        erased = {i for i in S["O"] if S["N"][i]["personal"] and r.random() < 0.5}
        arch = policy_archive(S, "typed", kappa_assumed=assumed); reps = {it: set(r.choice(4, 2, replace=False)) for it in arch}
        o = recover(S, "typed", [int(r.integers(4))], actual, reps, erased); o["storage"] = 2 * sum(SIZE(S, it) for it in arch); rows.append(o)
    extra[f"typed assumes kappa={assumed:g}, has {actual:g}"] = {m: round(float(np.mean([o[m] for o in rows])), 3) for m in ("function", "history", "legitimacy", "storage", "cost")}
    print(list(extra)[-1], extra[list(extra)[-1]])
# (b) how often is functional recovery complete while legitimacy is nil?
cnt = dict(systems=0, function_full_legit_zero=0, function_full_history_low=0)
for s in range(300):
    S = make_system(s); r = np.random.default_rng(10_000 + s)
    erased = {i for i in S["O"] if S["N"][i]["personal"] and r.random() < 0.5}
    arch = policy_archive(S, "strong recovery"); reps = {it: set(r.choice(4, 2, replace=False)) for it in arch}
    o = recover(S, "strong recovery", [int(r.integers(4))], 1e6, reps, erased); cnt["systems"] += 1
    if o["function"] == 1.0 and o["legitimacy"] == 0.0: cnt["function_full_legit_zero"] += 1
    if o["function"] == 1.0 and o["history"] < 0.5: cnt["function_full_history_low"] += 1
extra["strong recovery, kappa 1e6, one store lost"] = cnt; print(cnt)
# (c) hidden external dependencies: share of derived results that are not reproducible from their recorded inputs
for q in (0.0, 0.1, 0.3):
    out = {}
    for pol in ("typed", "typed (no reproducibility check)", "full retention"):
        rows = []
        for s in range(200):
            S = make_system(s, q_hidden=q); r = np.random.default_rng(10_000 + s)
            arch = policy_archive(S, "typed" if pol == "typed" else ("typed-nocheck" if pol.startswith("typed") else pol), kappa_assumed=1e3)
            reps = {it: set(r.choice(4, 2, replace=False)) for it in arch}
            rows.append(recover(S, pol, [int(r.integers(4))], 1e3, reps, set()))
        out[pol] = round(float(np.mean([o["function"] for o in rows])), 3)
    extra[f"function, one store lost, hidden dependency rate {q}"] = out; print(q, out)
d_ = json.load(open("typed_foundations.json")); d_["_extra"] = extra
json.dump(d_, open("typed_foundations.json", "w"), indent=1)
