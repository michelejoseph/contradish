# Needs regen_base.py and the Lineage2 cell of regen_intel_model.py (earlier note)


import copy, math, json, statistics, time
import numpy as np
assert 'Lineage2' in globals() and N == 5040

def expand_word(L, z, cap=20000, onstack=None):
    onstack = set() if onstack is None else onstack
    if z in GSET: return [z]
    d = L.docs.get(z)
    if d is None or z in onstack: return None
    if d[0] == "g": return list(d[1])
    onstack.add(z); out = []
    for s in d[1]:
        w = expand_word(L, s, cap, onstack)
        if w is None or len(out) + len(w) > cap: onstack.discard(z); return None
        out += w
    onstack.discard(z); return out

def node_ok(L, z):
    d = L.docs.get(z)
    if d is None: return False
    if d[0] == "g" and not all(s in GSET for s in d[1]): return False
    if not all((s in GSET) or (s in L.docs) for s in d[1]): return False
    return prod(d[1]) == z

class L3(Lineage2):
    def __init__(self, seed, policy="none", d=0.0, repair="ground", **kw):
        super().__init__(seed, audit=(policy == "audit_expand"), **kw)
        self.policy, self.d, self.repair = policy, d, repair
        self.gen = 0; self.born = {}; self.partner = None
        self.mstats = dict(cost=0.0, checks=0, repairs=0, partner_repairs=0, false_accepts=0)
        self.origin = {}
    def stamp(self):
        for z in self.docs:
            if z not in self.born: self.born[z] = self.gen
    def used(self):
        return {e for e, v in self.usage.items() if v > 0.4 and e not in GSET and e in self.docs}
    def cl(self, Z):
        Z = set(Z); return {z for z in (self.closure(Z) | Z) if z not in GSET and z in self.docs}
    def fix(self, z):
        """repair node z: from own ground search, or from a partner"""
        P = self.partner
        if self.repair in ("partner", "partner_trust") and P is not None and z in P.docs:
            if self.repair == "partner":
                pc = P.cl({z}); cost = sum(len(P.docs[y][1]) for y in pc)    # partner checks its own chain locally
                if all(node_ok(P, y) for y in pc):
                    w = expand_word(P, z)
                    if w is not None:
                        cost += 2 * len(w)                                     # send it, and the receiver multiplies it out
                        if prod(w) == z:
                            self.docs[z] = ("g", w); self.mstats["partner_repairs"] += 1; self.born[z] = self.gen
                            self.origin[z] = "partner-checked"; return cost
            else:  # trusting: copy the partner's chain as it stands, no check
                pc = P.cl({z}); cost = sum(len(P.docs[y][1]) for y in pc)
                for y in pc:
                    if y == z or y not in self.docs:
                        self.docs[y] = (P.docs[y][0], list(P.docs[y][1])); self.born[y] = self.gen; self.origin[y] = "partner-copied"
                self.mstats["partner_repairs"] += 1
                if not self.valid(z): self.mstats["false_accepts"] += 1
                return cost
        self.docs[z] = ("g", list(GW[z])); self.born[z] = self.gen; self.origin[z] = "ground"
        return float(ground_cost[z])
    def check_repair(self, zs):
        cost = 0.0
        for z in list(zs):
            if z not in self.docs: continue
            cost += len(self.docs[z][1]); self.mstats["checks"] += 1
            if not node_ok(self, z):
                cost += self.fix(z); self.mstats["repairs"] += 1
        return cost
    def maintain(self):
        p = self.policy
        if p in ("none", "audit_expand"): return
        if p == "audit_local": zs = self.cl([e for e in self.S if e not in GSET])
        elif p == "use_own": zs = self.used()
        elif p == "use_closure": zs = self.cl(self.used())
        elif p == "random_d": zs = [z for z in self.cl([e for e in self.S if e not in GSET]) if self.rng.random() < self.d]
        c = self.check_repair(zs); self.mstats["cost"] += c; self.acc["learn"] += c
    def new_generation(self, **kw):
        self.gen += 1
        super().new_generation(**kw)
        self.stamp(); self.maintain(); self.stamp()

def predicted_valid(L, e, eps, d):
    """P(e regenerable) under independent per-symbol corruption eps and per-generation check-and-repair prob d,
    given each node's word length and age (generations since written or repaired)"""
    pool = len(GSET | set(L.S)); epse = eps * (1 - 1 / pool); pv = 1.0
    for z in L.cl({e}):
        l = len(L.docs[z][1]); p = 1 - (1 - epse) ** l; a = L.gen - L.born.get(z, L.gen)
        pi = 0.0
        for _ in range(a): pi = (1 - d) * (pi + (1 - pi) * p)
        pv *= (1 - pi)
    return pv

def debt_measures(L, rng_, k=10):
    nong = [e for e in L.S if e not in GSET]
    if not nong: return {}
    vm = {}; val = {e: L.valid(e, vm) for e in nong}
    clos = L.cl(nong)
    out = dict(debt=1 - np.mean(list(val.values())), n=len(nong),
               cost_local_all=float(sum(len(L.docs[z][1]) for z in clos)),           # check every node once
               cost_hash_all=float(len(clos)),                                         # one stored-hash compare per node (idealized)
               cost_expand_all=float(sum(min(L.expanded(e), 1e7) for e in nong)),      # expand every claim to the ground
               cost_rebuild_ground=float(sum(ground_cost[e] for e in nong)))           # rediscover every element
    smp = list(rng_.choice(nong, size=min(k, len(nong)), replace=False))
    out["debt_sample"] = 1 - np.mean([val[e] for e in smp])
    out["cost_sample"] = float(sum(len(L.docs[z][1]) for z in L.cl(smp)))
    return out

def rebuild_from(X, old, frac, seeded, rng_):
    """artifacts lost; a random share frac of the documentation survives; rebuild what is derivable, optionally
    then search for the rest in the basis rebuilt so far"""
    keep = {z: d for z, d in X.docs.items() if rng_.random() < frac}
    X.docs = keep; X.S = list(ground); cost = 0.0
    vm = {}; got = [e for e in old if X.valid(e, vm)]
    cost += REBUILD_PER_SYMBOL * sum(len(X.docs[z][1]) for z in X.cl(got))        # recompute each node's product once
    X.S += got
    if seeded:
        B = X.bfs_of(X.S)
        for e in old:
            if e in got: continue
            c = float(B["cost"][e])
            if c < CAP:
                X.S.append(e); cost += c; X.docs[e] = ("s", list(word(B, e))); got.append(e)
    X.usage = {}; X.B = X.bfs_of(X.S)
    return cost, len(got)

def window(X, world, t0, W, extra_cost=0.0):
    for k_ in X.acc: X.acc[k_] = 0 if isinstance(X.acc[k_], int) else 0.0
    X.acc["switch"] += extra_cost
    for t in range(t0, t0 + W): X.period(t, world[t])
    a = X.acc; tot = a["search"] + a["maint"] + a["evalc"] + a["switch"] + a["learn"]
    return 1e5 * a["solved"] / tot

def loss_tests(L, world, t0, W, seed, frac=1.0):
    res = {}; old = [e for e in L.S if e not in GSET]
    def clone():
        cache = L.cache; L.cache = {}; X = copy.deepcopy(L); L.cache = cache; X.cache = {}; X.partner = None; return X
    X = clone(); res["no_loss"] = window(X, world, t0, W)
    for name, seeded in (("docs_only", False), ("docs_then_search", True)):
        X = clone(); c, n = rebuild_from(X, old, frac, seeded, np.random.default_rng(seed))
        res[name] = window(X, world, t0, W, c); res[name + "_rep_share"] = n / len(old) if old else 1.0
    X = clone(); X.docs = {}; X.S = list(ground); X.usage = {}; X.B = X.bfs_of(X.S)
    res["method_only"] = window(X, world, t0, W)                                     # keeps its meta-search programs
    X = clone(); X.docs = {}; X.S = list(ground); X.usage = {}; X.pool = {rand_prog(X.rng): [0, 0.0] for _ in range(4)}; X.B = X.bfs_of(X.S)
    res["fresh"] = window(X, world, t0, W)
    return res

def run3(seed, policy, eps, inherit, d=0.0, gens=10, loss_at=(5, 9), W=20):
    world = make_world(1000 + seed, K["glen"] * gens + W)
    L = L3(seed, policy=policy, d=d, inherit_mode=inherit, eps=eps, **SUCC)
    rng_ = np.random.default_rng(seed + 77); rows = []
    for g in range(gens):
        if g > 0: L.new_generation(**SUCC)
        for t in range(g * K["glen"], (g + 1) * K["glen"]): L.period(t, world[t])
        L.stamp()
        row = dict(gen=g, net=L.snapshot(g)["net_rate"], maint=L.mstats["cost"])
        row.update(debt_measures(L, rng_))
        nong = [e for e in L.S if e not in GSET]
        if nong and policy in ("none", "random_d"):
            row["pred_valid"] = float(np.mean([predicted_valid(L, e, eps, d) for e in nong]))
            vm = {}; row["obs_valid"] = float(np.mean([L.valid(e, vm) for e in nong]))
        if g in loss_at:
            row.update({"loss_" + k_: v for k_, v in loss_tests(L, world, (g + 1) * K["glen"], W, seed).items()})
        rows.append(row)
    return rows, L

t0_ = time.time(); r_, _ = run3(0, "none", 0.02, "full", gens=4, loss_at=(3,)); print("probe", round(time.time()-t0_, 1), "s", r_[-1])


# ---- next cell ----

POL = [("none", 0.0), ("audit_expand", 0.0), ("audit_local", 0.0), ("use_own", 0.0), ("use_closure", 0.0), ("random_d", 0.1), ("random_d", 0.3)]
exp1 = {}; raw1 = {}
t0_ = time.time()
for inherit in ("full", "reground"):
    for eps in (0.01, 0.02):
        for pol, d in POL:
            key = f"{inherit} eps{eps} {pol}{'' if pol != 'random_d' else d}"
            runs = [run3(s, pol, eps, inherit, d=d)[0] for s in range(6)]
            raw1[key] = runs
            late = [r for rs in runs for r in rs if r["gen"] >= 5]
            m = lambda k_, rows=late: float(np.mean([r[k_] for r in rows if k_ in r])) if any(k_ in r for r in rows) else None
            lt = [r for rs in runs for r in rs if "loss_no_loss" in r]
            ml = lambda k_: float(np.mean([r[k_] for r in lt]))
            exp1[key] = dict(net=m("net"), debt=m("debt"), maint_total=float(np.mean([rs[-1]["maint"] for rs in runs])),
                             pred_valid=m("pred_valid"), obs_valid=m("obs_valid"),
                             debt_sample_abs_err=float(np.mean([abs(r["debt_sample"] - r["debt"]) for r in late])),
                             cost_sample=m("cost_sample"), cost_local_all=m("cost_local_all"), cost_hash_all=m("cost_hash_all"),
                             cost_expand_all=m("cost_expand_all"), cost_rebuild_ground=m("cost_rebuild_ground"),
                             **{k_: ml("loss_" + k_) for k_ in ("no_loss", "docs_only", "docs_only_rep_share", "docs_then_search",
                                                               "docs_then_search_rep_share", "method_only", "fresh")})
            print(key, {k_: (round(v, 3) if isinstance(v, float) else v) for k_, v in exp1[key].items()}, f"[{round(time.time()-t0_)}s]", flush=True)
json.dump(exp1, open("regen_maintenance.json", "w"), indent=1)
import pickle, os
os.makedirs(os.environ["CS_WORKDIR"] + "/.cache", exist_ok=True)
pickle.dump(raw1, open(os.environ["CS_WORKDIR"] + "/.cache/regen_maintenance_raw.pkl", "wb"))


# ---- next cell ----

from scipy.stats import spearmanr
G = K["glen"]

# ---------- Exp 2: unpredictable shocks; does debt predict failure before capability does? ----------
def run_shock(seed, policy, eps, inherit, typ, gens=10):
    r = np.random.default_rng(seed * 13 + 5); gs = int(r.integers(4, 8))
    w1 = make_world(1000 + seed, G * gens); w2 = make_world(9000 + seed, G * gens)
    world = w1[:gs * G] + (w2[gs * G:] if typ == "shift" else w1[gs * G:])
    L = L3(seed, policy=policy, inherit_mode=inherit, eps=eps, **SUCC); rng_ = np.random.default_rng(seed)
    nets, debts, dsamp = [], [], []
    for g in range(gens):
        if g > 0: L.new_generation(**SUCC)
        if g == gs and typ == "artifact":
            old = [e for e in L.S if e not in GSET]; c, _ = rebuild_from(L, old, 1.0, False, rng_); L.acc["switch"] += c
        for t in range(g * G, (g + 1) * G): L.period(t, world[t])
        L.stamp(); nets.append(L.snapshot(g)["net_rate"]); dm = debt_measures(L, rng_); debts.append(dm.get("debt", 0)); dsamp.append(dm.get("debt_sample", 0))
    return dict(gs=gs, pre=np.mean(nets[gs - 2:gs]), post=nets[gs], post2=np.mean(nets[gs:gs + 2]), debt_pre=debts[gs - 1],
                debt_sample_pre=dsamp[gs - 1], net_trend=nets[gs - 1] / nets[max(0, gs - 3)], net_level=nets[gs - 1], nets=nets, debts=debts)
shock = []
t0_ = time.time()
for typ in ("artifact", "shift"):
    for inherit in ("full", "reground"):
        for eps in (0.0, 0.01, 0.02, 0.03):
            for pol in ("none", "use_closure"):
                for s in range(6):
                    o = run_shock(s, pol, eps, inherit, typ); o.update(typ=typ, inherit=inherit, eps=eps, policy=pol, seed=s); shock.append(o)
print("shocks done", round(time.time() - t0_), "s", flush=True)
shock_summary = {}
for typ in ("artifact", "shift"):
    rows = [o for o in shock if o["typ"] == typ]; y = [o["post"] / o["pre"] for o in rows]
    d_ = {}
    for pred in ("debt_pre", "debt_sample_pre", "net_trend", "net_level"):
        rho, p = spearmanr([o[pred] for o in rows], y); d_[pred] = dict(rho=round(float(rho), 3), p=float(p))
    d_["mean_post_over_pre"] = round(float(np.mean(y)), 3); d_["n"] = len(rows)
    shock_summary[typ] = d_; print(typ, d_, flush=True)
# does conventional capability show any decline as debt builds (no shock)?
cap_vs_debt = {}
for inherit in ("full", "reground"):
    for eps in (0.0, 0.01, 0.02, 0.03):
        rows = [o for o in shock if o["typ"] == "shift" and o["inherit"] == inherit and o["eps"] == eps and o["policy"] == "none"]
        pre_g = [o["nets"][: o["gs"]] for o in rows]
        cap_vs_debt[f"{inherit} eps{eps}"] = dict(net_gen3=round(float(np.mean([n[3] for n in pre_g])), 3),
                                                   debt_gen3=round(float(np.mean([o["debts"][3] for o in rows])), 3))
print(cap_vs_debt, flush=True)

# ---------- Exp 3: sequential shifts; does acquiring capabilities speed later acquisition? ----------
def run_seq(seed, gens_per=4, nseg=4):
    segs = [make_world(1000 * (j + 1) + seed, G * gens_per) for j in range(nseg)]
    world = [x for s_ in segs for x in s_]
    L = L3(seed, policy="none", inherit_mode="full", eps=0.0, **SUCC); out = []
    for j in range(nseg):
        start = j * gens_per
        F = L3(seed + 500 + j, policy="none", inherit_mode="full", eps=0.0, **SUCC)          # fresh start at this shift
        if j > 0:
            cache = L.cache; L.cache = {}; Mo = copy.deepcopy(L); L.cache = cache; Mo.cache = {}
            Mo.S = list(ground); Mo.docs = {}; Mo.usage = {}; Mo.B = Mo.bfs_of(Mo.S)            # keeps method, loses basis
            Bo = copy.deepcopy(Mo); Bo.S = list(L.S); Bo.B = Bo.bfs_of(Bo.S); Bo.pool = {rand_prog(Bo.rng): [0, 0.0] for _ in range(4)}  # keeps basis, loses method
        else: Mo = Bo = None
        before = set(L.S); res = dict(seg=j)
        for gi in range(gens_per):
            g = start + gi
            for name, X in (("exp", L), ("fresh", F), ("method_only", Mo), ("basis_only", Bo)):
                if X is None: continue
                if gi > 0 or (name == "exp" and g > 0): X.new_generation(**SUCC)
                for t in range(g * G, (g + 1) * G): X.period(t, world[t])
                res.setdefault(name, []).append(X.snapshot(g)["net_rate"])
            if gi == 0: res["new_elems_first_gen_exp"] = len(set(L.S) - before - GSET); res["new_elems_first_gen_fresh"] = len(set(F.S) - GSET)
        out.append(res)
    return out
seq = [run_seq(s) for s in range(6)]
seq_summary = []
for j in range(4):
    d_ = dict(seg=j)
    for name in ("exp", "fresh", "method_only", "basis_only"):
        v = [r[j][name] for r in seq if name in r[j]]
        if v: d_[name + "_first_gen"] = round(float(np.mean([x[0] for x in v])), 3); d_[name + "_mean4"] = round(float(np.mean([np.mean(x) for x in v])), 3)
    d_["exp_over_fresh_first"] = round(d_["exp_first_gen"] / d_["fresh_first_gen"], 3)
    d_["new_elems_exp"] = float(np.mean([r[j]["new_elems_first_gen_exp"] for r in seq])); d_["new_elems_fresh"] = float(np.mean([r[j]["new_elems_first_gen_fresh"] for r in seq]))
    seq_summary.append(d_); print("seg", d_, flush=True)

# ---------- Exp 4: reconstruction from progressively smaller fragments ----------
FR = (0.1, 0.25, 0.5, 0.75, 0.9, 1.0)
frag = {}
for inherit in ("full", "reground"):
    for eps in (0.0, 0.01):
        acc_ = {}
        for s in range(6):
            world = make_world(1000 + s, G * 9 + 20)
            L = L3(s, policy="none", inherit_mode=inherit, eps=eps, **SUCC)
            for g in range(9):
                if g > 0: L.new_generation(**SUCC)
                for t in range(g * G, (g + 1) * G): L.period(t, world[t])
                if g in (2, 4, 6, 8):
                    old = [e for e in L.S if e not in GSET]
                    if not old: continue
                    cl_sizes = [len(L.cl({e})) for e in old]
                    for f in FR:
                        for seeded in (False, True):
                            cache = L.cache; L.cache = {}; X = copy.deepcopy(L); L.cache = cache; X.cache = {}
                            c, n = rebuild_from(X, old, f, seeded, np.random.default_rng(s * 100 + g * 10 + int(f * 10)))
                            net = window(X, world, (g + 1) * G, 20, c)
                            k_ = (g, f, seeded); acc_.setdefault(k_, []).append((n / len(old), net, float(np.mean([f ** c_ for c_ in cl_sizes])), float(np.mean(cl_sizes))))
        out = {}
        for (g, f, seeded), v in acc_.items():
            out[f"g{g} f{f} {'search' if seeded else 'docs'}"] = dict(rep_share=round(float(np.mean([x[0] for x in v])), 3), net=round(float(np.mean([x[1] for x in v])), 3),
                                                                       pred_docs_share=round(float(np.mean([x[2] for x in v])), 3), mean_closure=round(float(np.mean([x[3] for x in v])), 2))
        frag[f"{inherit} eps{eps}"] = out
        print(inherit, eps, {k_: v for k_, v in out.items() if " f0.5 " in k_ or " f0.25 " in k_}, flush=True)

# ---------- Exp 5: mutual maintenance through exchange ----------
def run_pair(seed, repair, inherit, eps=0.02, gens=10):
    world = make_world(1000 + seed, G * gens)
    A = L3(seed * 31 + 1, policy="use_closure", repair=repair, inherit_mode=inherit, eps=eps, **SUCC)
    B = L3(seed * 31 + 2, policy="use_closure", repair=repair, inherit_mode=inherit, eps=eps, **SUCC)
    A.partner, B.partner = B, A
    nets = []
    for g in range(gens):
        for X in (A, B):
            if g > 0: X.new_generation(**SUCC)
        for t in range(g * G, (g + 1) * G):
            for X in (A, B): X.period(t, world[t])
        for X in (A, B): X.stamp()
        nets.append(np.mean([X.snapshot(g)["net_rate"] for X in (A, B)]))
    o = {}
    for X in (A, B):
        nong = [e for e in X.S if e not in GSET]; vm = {}
        o.setdefault("debt", []).append(1 - np.mean([X.valid(e, vm) for e in nong]) if nong else 0)
        o.setdefault("maint", []).append(X.mstats["cost"]); o.setdefault("repairs", []).append(X.mstats["repairs"])
        o.setdefault("partner_repairs", []).append(X.mstats["partner_repairs"]); o.setdefault("false_accepts", []).append(X.mstats["false_accepts"])
        cl_ = X.cl(nong); o.setdefault("foreign_share", []).append(np.mean([X.origin.get(z, "") .startswith("partner") for z in cl_]) if cl_ else 0)
        o.setdefault("copied_share", []).append(np.mean([X.origin.get(z, "") == "partner-copied" for z in cl_]) if cl_ else 0)
    o = {k_: float(np.mean(v)) for k_, v in o.items()}; o["net_late"] = float(np.mean(nets[5:])); return o
mutual = {}
for inherit in ("full", "reground"):
    for repair in ("ground", "partner", "partner_trust"):
        rs = [run_pair(s, repair, inherit) for s in range(6)]
        mutual[f"{inherit} {repair}"] = {k_: round(float(np.mean([r[k_] for r in rs])), 4) for k_ in rs[0]}
        print(inherit, repair, mutual[f"{inherit} {repair}"], flush=True)

# ---------- Exp 6: which foundations can disappear ----------
def classify(seed, inherit):
    world = make_world(1000 + seed, G * 10); w2 = make_world(9000 + seed, G * 10)
    L = L3(seed, policy="none", inherit_mode=inherit, eps=0.0, **SUCC)
    for g in range(9):
        if g > 0: L.new_generation(**SUCC)
        for t in range(g * G, (g + 1) * G): L.period(t, world[t])
    nong = [e for e in L.S if e not in GSET]; need = L.cl(nong)
    docs_unneeded = len([z for z in L.docs if z not in GSET and z not in need])
    safe = alt = indisp = 0
    for z in need:
        cache = L.cache; L.cache = {}; X = copy.deepcopy(L); L.cache = cache; X.cache = {}
        del X.docs[z]; vm = {}; lost = [e for e in nong if not X.valid(e, vm)]
        if not lost: safe += 1; continue
        keep = [e for e in nong if e not in lost]; B = X.bfs_of(list(ground) + keep)
        if all(float(B["cost"][e]) < CAP for e in lost): alt += 1
        else: indisp += 1
    # conditional value: which current capabilities would the next generation use, same world vs a new world?
    use = {}
    for name, w in (("same", world), ("new", w2)):
        cache = L.cache; L.cache = {}; X = copy.deepcopy(L); L.cache = cache; X.cache = {}; X.usage = {}
        for t in range(9 * G, 10 * G): X.period(t, w[t])
        use[name] = {e for e in nong if X.usage.get(e, 0) > 0}
    return dict(docs_total=len([z for z in L.docs if z not in GSET]), docs_unneeded=docs_unneeded, needed=len(need), needed_safe=safe,
                needed_alternative=alt, needed_indispensable=indisp, caps=len(nong), used_same=len(use["same"]), used_new=len(use["new"]),
                used_only_new=len(use["new"] - use["same"]), used_neither=len(set(nong) - use["same"] - use["new"]))
classes = {}
for inherit in ("full", "reground"):
    rs = [classify(s, inherit) for s in range(6)]
    classes[inherit] = {k_: round(float(np.mean([r[k_] for r in rs])), 2) for k_ in rs[0]}
    print("classes", inherit, classes[inherit], flush=True)

json.dump(dict(shock_summary=shock_summary, cap_vs_debt=cap_vs_debt, seq=seq_summary, frag=frag, mutual=mutual, classes=classes,
               shock_runs=[{k_: (v if not isinstance(v, (np.floating,)) else float(v)) for k_, v in o.items() if k_ not in ("nets", "debts")} for o in shock]),
          open("regen_dynamics.json", "w"), indent=1, default=float)


# ---- next cell ----

print("periods per generation", G, "loss window", 20)
br = {}
for inherit in ("full", "reground"):
    for eps in (0.0, 0.02):
        rows = []
        for s in range(6):
            world = make_world(1000 + s, G * 8)
            L = L3(s, policy="none", inherit_mode=inherit, eps=eps, **SUCC)
            for g in range(8):
                if g > 0: L.new_generation(**SUCC)
                for k_ in L.acc: L.acc[k_] = 0 if isinstance(L.acc[k_], int) else 0.0
                for t in range(g * G, (g + 1) * G): L.period(t, world[t])
            a = L.acc; nong = [e for e in L.S if e not in GSET]
            rows.append(dict(search=a["search"], maint=a["maint"], learn=a["learn"], evalc=a["evalc"], switch=a["switch"], solved=a["solved"],
                             closure=len(L.cl(nong)), doc_symbols=sum(len(L.docs[z][1]) for z in L.cl(nong))))
        br[f"{inherit} eps{eps}"] = {k_: round(float(np.mean([r[k_] for r in rows])), 1) for k_ in rows[0]}
        print(inherit, eps, br[f"{inherit} eps{eps}"], flush=True)
e1 = json.load(open("regen_maintenance.json"))
be = {}
for key_none, key_m in (("full eps0.02 none", "full eps0.02 use_closure"), ("full eps0.01 none", "full eps0.01 use_closure"),
                        ("reground eps0.02 none", "reground eps0.02 use_closure")):
    a, b = e1[key_none], e1[key_m]
    d_steady = a["net"] - b["net"]
    for strat in ("docs_only", "docs_then_search"):
        d_win = b["docs_only"] - a[strat]
        be[f"{key_none} vs maintained, recovery={strat}"] = dict(steady_cost=round(d_steady, 3), window_gain=round(d_win, 3),
            breakeven_loss_per_period=(round(d_steady / (20 * d_win), 4) if d_win > 0 else None))
for k_, v in be.items(): print(k_, v)
json.dump(dict(cost_breakdown=br, breakeven=be, periods_per_generation=G), open("regen_costs.json", "w"), indent=1)
