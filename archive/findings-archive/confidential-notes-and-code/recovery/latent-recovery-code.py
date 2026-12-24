
import numpy as np, json, time
from scipy.stats import spearmanr

def make_scm(seed, d=14, h=3):
    r = np.random.default_rng(seed)
    nodes = [f"H{i}" for i in range(h)] + [f"X{i}" for i in range(d)]
    ypos = h + r.integers(d // 3, 2 * d // 3)              # Y sits in the middle of the order
    nodes.insert(ypos, "Y"); n = len(nodes); idx = {v: i for i, v in enumerate(nodes)}
    B = np.zeros((n, n))                                    # B[i, j]: coefficient of parent j in node i
    for i in range(n):
        for j in range(i):
            p = 0.22
            if nodes[j].startswith("H") and nodes[i].startswith("X"): p = 0.35
            if nodes[i] == "Y" and nodes[j].startswith("H"): p = 0.0     # confounders do not enter Y directly
            if r.random() < p: B[i, j] = r.normal(0, 1) * r.choice([0.6, 1.0])
    yi = idx["Y"]; xpar = [j for j in range(yi) if nodes[j].startswith("X")]
    if (B[yi, xpar] != 0).sum() < 2:
        for j in r.choice(xpar, size=min(2, len(xpar)), replace=False): B[yi, j] = r.normal(0, 1) + np.sign(r.normal()) * 0.5
    for i in range(yi + 1, n):                              # make sure Y has some children
        if nodes[i].startswith("X") and r.random() < 0.35: B[i, yi] = r.normal(0, 1) + 0.5 * np.sign(r.normal())
    sd = r.uniform(0.5, 1.0, n); c = np.zeros(n)
    return dict(nodes=nodes, idx=idx, B=B, sd=sd, c=c, n=n, yi=yi)

def sample(M, m, r, shock=None):
    B, sd, c = M["B"].copy(), M["sd"].copy(), M["c"].copy()
    if shock is not None:
        kind, j, val = shock
        if kind == "mean": c[j] += val
        elif kind == "noise": sd[j] *= val
        elif kind == "coef":
            nz = B[j] != 0; B[j, nz] = val[: nz.sum()]
    Z = np.zeros((m, M["n"]))
    for i in range(M["n"]):
        Z[:, i] = Z @ B[i] + c[i] + sd[i] * r.normal(size=m)
    return Z

def feats(Zx, fam):
    if fam == "quad":
        cols = [Zx, Zx ** 2] + [Zx[:, [a]] * Zx[:, [b]] for a in range(Zx.shape[1]) for b in range(a + 1, Zx.shape[1])]
        return np.hstack(cols)
    return Zx

class Model:
    def __init__(self, fam, S, Ztr, M):
        self.fam, self.S = fam, list(S); X = Ztr[:, self.S]; y = Ztr[:, M["yi"]]
        self.mu, self.sg = X.mean(0), X.std(0) + 1e-9
        Xs = (X - self.mu) / self.sg
        if fam == "knn": self.Xs, self.y = Xs, y
        else:
            F = np.hstack([np.ones((len(y), 1)), feats(Xs, fam)]); lam = 1e-3 if fam == "lin" else 1.0
            self.w = np.linalg.solve(F.T @ F + lam * np.eye(F.shape[1]), F.T @ y)
    def predict(self, Z):
        Xs = (Z[:, self.S] - self.mu) / self.sg
        if self.fam == "knn":
            D = ((Xs[:, None, :] - self.Xs[None, :, :]) ** 2).sum(-1); nn = np.argpartition(D, 10, axis=1)[:, :10]
            return self.y[nn].mean(1)
        return np.hstack([np.ones((len(Xs), 1)), feats(Xs, self.fam)]) @ self.w

def ancestors(B, j):
    out, st = set(), [j]
    while st:
        k = st.pop()
        for p in np.nonzero(B[k])[0]:
            if p not in out: out.add(p); st.append(p)
    return out

def world_e1(seed, n_pool=45, ntr=300, nte=200):
    r = np.random.default_rng(seed); M = make_scm(seed); nodes, yi, n = M["nodes"], M["yi"], M["n"]
    X_ids = [i for i, v in enumerate(nodes) if v.startswith("X")]; H_ids = [i for i, v in enumerate(nodes) if v.startswith("H")]
    Ztr = sample(M, ntr, r); Zva = sample(M, nte, r)
    pool = []
    for k in range(n_pool):
        fam = ["lin", "quad", "knn"][k % 3]; S = r.choice(X_ids, size=int(r.integers(2, 6)), replace=False)
        pool.append(Model(fam, S, Ztr, M))
    yv = Zva[:, yi]; base = np.array([np.mean((m_.predict(Zva) - yv) ** 2) for m_ in pool]); vy = yv.var()
    res_va = np.array([m_.predict(Zva) - yv for m_ in pool])
    seen_vars = list(r.choice(X_ids, size=len(X_ids) // 2, replace=False)); unseen_vars = [j for j in X_ids if j not in seen_vars]
    def shocks(vars_, kinds, cnt):
        out = []
        for _ in range(cnt):
            j = int(r.choice(vars_)); kind = r.choice(kinds)
            if kind == "mean": val = float(r.choice([-1, 1]) * r.uniform(2, 4))
            elif kind == "noise": val = float(r.uniform(2.5, 4))
            else: val = r.normal(0, 1.2, size=n)
            if kind == "coef" and not (M["B"][j] != 0).any(): kind, val = "mean", 3.0
            out.append((kind, j, val))
        return out
    seen = shocks(seen_vars, ["mean"], 40)                               # history: mean shifts on half the variables
    unseen = shocks(unseen_vars, ["mean", "noise", "coef"], 30) + shocks(H_ids, ["mean", "noise", "coef"], 20) + shocks(seen_vars, ["coef", "noise"], 10)
    def fail_matrix(sh):
        F = np.zeros((len(pool), len(sh)), bool); E = np.zeros((len(pool), len(sh)))
        for s_, shk in enumerate(sh):
            Z = sample(M, nte, r, shk); y = Z[:, yi]
            for i, m_ in enumerate(pool):
                e = np.mean((m_.predict(Z) - y) ** 2); E[i, s_] = e; F[i, s_] = e > 2 * base[i]
        return F, E
    Fs, Es = fail_matrix(seen); Fu, Eu = fail_matrix(unseen)
    # partially observed graph: hidden nodes invisible, half of the other edges recorded
    Bobs = M["B"].copy(); Bobs[:, H_ids] = 0; Bobs[H_ids, :] = 0
    mask = r.random(Bobs.shape) < 0.5; Bobs[mask] = 0
    obs_dep = [set(m_.S) | set().union(*[ancestors(Bobs, j) for j in m_.S]) for m_ in pool]
    true_dep = [set(m_.S) | set().union(*[ancestors(M["B"], j) for j in m_.S]) for m_ in pool]
    parents_y = [j for j in np.nonzero(M["B"][yi])[0]]
    return dict(M=M, pool=pool, base=base, vy=vy, res_va=res_va, Fs=Fs, Fu=Fu, Es=Es, Eu=Eu, obs_dep=obs_dep, true_dep=true_dep,
                parents_y=parents_y, Ztr=Ztr, Zva=Zva, r=r, X_ids=X_ids, seen=seen, unseen=unseen, seen_vars=seen_vars)

t0 = time.time(); W = [world_e1(s) for s in range(20)]; print("built", round(time.time() - t0), "s", flush=True)
import pickle, os; os.makedirs(os.environ["CS_WORKDIR"] + "/.cache", exist_ok=True)
print("useful models per world", [int((1 - w["base"] / w["vy"] > 0.3).sum()) for w in W])
print("unseen shocks where every pool model fails", [round(float((w["Fu"].all(0)).mean()), 2) for w in W])


# ---- next cell ----

def phi(a, b):
    a = a.astype(float); b = b.astype(float)
    if a.std() == 0 or b.std() == 0: return 0.0
    return float(np.corrcoef(a, b)[0, 1])

def jacc(A, B_): return len(A & B_) / max(1, len(A | B_))

prox_rows = []
for wi, w in enumerate(W):
    use = [i for i in range(len(w["pool"])) if 1 - w["base"][i] / w["vy"] > 0.3]
    for a in range(len(use)):
        for b in range(a + 1, len(use)):
            i, j = use[a], use[b]; mi, mj = w["pool"][i], w["pool"][j]
            both_u = float((w["Fu"][i] & w["Fu"][j]).mean())
            prox_rows.append(dict(world=wi,
                form=float(mi.fam != mj.fam),
                feature_distance=1 - jacc(set(mi.S), set(mj.S)),
                functional=1 - abs(float(np.corrcoef(w["res_va"][i], w["res_va"][j])[0, 1])),
                observed_dependency=1 - jacc(w["obs_dep"][i], w["obs_dep"][j]),
                probe=1 - phi(w["Fs"][i], w["Fs"][j]),
                probe_joint=1 - float((w["Fs"][i] & w["Fs"][j]).mean()),
                true_dependency=1 - jacc(w["true_dep"][i], w["true_dep"][j]),
                both_fail_unseen=both_u, excess_unseen=both_u - float(w["Fu"][i].mean() * w["Fu"][j].mean())))
pred_e1 = {}
for k_ in ("form", "feature_distance", "functional", "observed_dependency", "probe", "probe_joint", "true_dependency"):
    rho, p = spearmanr([r_[k_] for r_ in prox_rows], [-r_["both_fail_unseen"] for r_ in prox_rows])
    rho2, p2 = spearmanr([r_[k_] for r_ in prox_rows], [-r_["excess_unseen"] for r_ in prox_rows])
    # within-world rank correlation, averaged (guards against between-world confounding)
    within = []
    for wi in range(len(W)):
        rr = [r_ for r_ in prox_rows if r_["world"] == wi]
        if len(rr) > 10: within.append(spearmanr([r_[k_] for r_ in rr], [-r_["both_fail_unseen"] for r_ in rr])[0])
    pred_e1[k_] = dict(rho_joint=round(float(rho), 3), rho_excess=round(float(rho2), 3), within_world_mean=round(float(np.nanmean(within)), 3))
print("pairs", len(prox_rows)); [print(k_, v) for k_, v in pred_e1.items()]

# ----- counterexamples: structurally different with shared fate, structurally identical with independent fate -----
ce = dict(diff_form_shared=[], same_form_independent=[])
for r_ in prox_rows:
    if r_["form"] == 1 and r_["feature_distance"] == 1 and r_["both_fail_unseen"] >= 0.25: ce["diff_form_shared"].append(r_)
    if r_["form"] == 0 and r_["both_fail_unseen"] <= 0.02 and r_["functional"] < 0.3: ce["same_form_independent"].append(r_)
print("different form, disjoint features, yet fail together on >=25% of unseen shocks:", len(ce["diff_form_shared"]),
      "| same form, functionally similar (residual corr > 0.7), yet jointly fail on <=2%:", len(ce["same_form_independent"]))

# ----- portfolios -----
def coverage(w, P, F): 
    rec = ~F.all(0)                                            # shocks some pool model survives
    return float((~F[P].all(0))[rec].mean()) if rec.any() else np.nan
def greedy(w, use, k, score):
    P = [min(use, key=lambda i: w["base"][i])]
    while len(P) < k:
        P.append(max([i for i in use if i not in P], key=lambda i: score(P, i)))
    return P
strategies = {}
def strat_all(w, k=3):
    use = [i for i in range(len(w["pool"])) if 1 - w["base"][i] / w["vy"] > 0.3]
    if len(use) < 6: return None
    pool = w["pool"]; out = {}
    out["most accurate k"] = sorted(use, key=lambda i: w["base"][i])[:k]
    out["most accurate 15"] = sorted(use, key=lambda i: w["base"][i])[:15]
    fams = {}
    for i in use: fams.setdefault(pool[i].fam, []).append(i)
    best_f = min(fams, key=lambda f: min(w["base"][i] for i in fams[f]))
    out["one family, 15 most accurate"] = sorted(fams[best_f], key=lambda i: w["base"][i])[:15]
    out["form + features diverse"] = greedy(w, use, k, lambda P, i: min((pool[i].fam != pool[j].fam) + 1 - jacc(set(pool[i].S), set(pool[j].S)) for j in P) - 0.01 * w["base"][i] / w["vy"])
    out["functionally diverse"] = greedy(w, use, k, lambda P, i: -max(abs(np.corrcoef(w["res_va"][i], w["res_va"][j])[0, 1]) for j in P))
    out["observed dependencies disjoint"] = greedy(w, use, k, lambda P, i: min(1 - jacc(w["obs_dep"][i], w["obs_dep"][j]) for j in P))
    out["robust on history (cover seen shocks)"] = greedy(w, use, k, lambda P, i: float((~w["Fs"][P + [i]].all(0)).mean()) - 0.001 * w["base"][i] / w["vy"])
    out["min failure correlation on history"] = greedy(w, use, k, lambda P, i: -max(phi(w["Fs"][i], w["Fs"][j]) for j in P))
    # oracle on unseen (upper bound)
    best = None
    import itertools
    cand = sorted(use, key=lambda i: w["base"][i])[:18]
    for P in itertools.combinations(cand, k):
        c = coverage(w, list(P), w["Fu"])
        if best is None or c > best[0]: best = (c, list(P))
    out["oracle k (unseen known)"] = best[1]
    rs = np.random.default_rng(0); out["_random"] = [list(rs.choice(use, size=k, replace=False)) for _ in range(30)]
    return out
port = {}
for wi, w in enumerate(W):
    S_ = strat_all(w)
    if S_ is None: continue
    for name, P in S_.items():
        if name == "_random":
            port.setdefault("random k", []).append(dict(unseen=float(np.nanmean([coverage(w, p, w["Fu"]) for p in P])), seen=float(np.nanmean([coverage(w, p, w["Fs"]) for p in P])),
                                                         acc=float(np.mean([1 - w["base"][p].min() / w["vy"] for p in P]))))
        else:
            port.setdefault(name, []).append(dict(unseen=coverage(w, P, w["Fu"]), seen=coverage(w, P, w["Fs"]), acc=float(1 - w["base"][P].min() / w["vy"]), size=len(P)))
port_e1 = {k_: dict(unseen=round(float(np.nanmean([x["unseen"] for x in v])), 3), seen=round(float(np.nanmean([x["seen"] for x in v])), 3),
                    best_R2=round(float(np.mean([x["acc"] for x in v])), 3), worlds=len(v)) for k_, v in port.items()}
[print(k_, v) for k_, v in port_e1.items()]

# ----- compression: from the 15 most accurate to 5 -----
def compress(w, P, k, how):
    pool = w["pool"]
    if how == "accuracy": return sorted(P, key=lambda i: w["base"][i])[:k]
    if how == "functional dedupe":   # keep the best of each cluster of near-identical behaviour
        keep = []
        for i in sorted(P, key=lambda i: w["base"][i]):
            if all(abs(np.corrcoef(w["res_va"][i], w["res_va"][j])[0, 1]) < 0.9 for j in keep): keep.append(i)
        return keep[:k]
    if how == "history coverage": return greedy(w, P, k, lambda Q, i: float((~w["Fs"][Q + [i]].all(0)).mean()) - 0.001 * w["base"][i] / w["vy"])
    if how == "form + features": return greedy(w, P, k, lambda Q, i: min((pool[i].fam != pool[j].fam) + 1 - jacc(set(pool[i].S), set(pool[j].S)) for j in Q))
comp = {}
for w in W:
    use = [i for i in range(len(w["pool"])) if 1 - w["base"][i] / w["vy"] > 0.3]
    if len(use) < 15: continue
    P15 = sorted(use, key=lambda i: w["base"][i])[:15]
    comp.setdefault("all 15 kept", []).append(coverage(w, P15, w["Fu"]))
    for how in ("accuracy", "functional dedupe", "history coverage", "form + features"):
        comp.setdefault(how, []).append(coverage(w, compress(w, P15, 5, how), w["Fu"]))
comp_e1 = {k_: round(float(np.nanmean(v)), 3) for k_, v in comp.items()}; print("compression 15 -> 5, unseen coverage", comp_e1, "worlds", len(comp["all 15 kept"]))

# ----- ordinary benefit of keeping alternatives: ensemble error in normal operation -----
ens = {}
for w in W:
    S_ = strat_all(w)
    if S_ is None: continue
    yv = w["Zva"][:, w["M"]["yi"]]
    for name in ("most accurate k", "robust on history (cover seen shocks)", "functionally diverse"):
        P = S_[name]; pr = np.mean([w["pool"][i].predict(w["Zva"]) for i in P], 0)
        ens.setdefault(name, []).append(dict(best_single=float(w["base"][P].min() / w["vy"]), average=float(np.mean((pr - yv) ** 2) / w["vy"])))
ens_e1 = {k_: dict(best_single_nmse=round(float(np.mean([x["best_single"] for x in v])), 3), ensemble_nmse=round(float(np.mean([x["average"] for x in v])), 3),
                   ensemble_better_share=round(float(np.mean([x["average"] < x["best_single"] for x in v])), 3)) for k_, v in ens.items()}
[print("ensemble", k_, v) for k_, v in ens_e1.items()]


# ---- next cell ----

def sample_multi(M, m, r, shocks_):
    B, sd, c = M["B"].copy(), M["sd"].copy(), M["c"].copy()
    for kind, j, val in shocks_:
        if kind == "mean": c[j] += val
        elif kind == "noise": sd[j] *= val
        elif kind == "coef":
            nz = B[j] != 0; B[j, nz] = val[: nz.sum()]
    Z = np.zeros((m, M["n"]))
    for i in range(M["n"]): Z[:, i] = Z @ B[i] + c[i] + sd[i] * r.normal(size=m)
    return Z

def world_e1b(seed, n_pool=45, ntr=300, nte=200, fail_ratio=1.5):
    r = np.random.default_rng(seed); M = make_scm(seed); nodes, yi, n = M["nodes"], M["yi"], M["n"]
    X_ids = [i for i, v in enumerate(nodes) if v.startswith("X")]; H_ids = [i for i, v in enumerate(nodes) if v.startswith("H")]
    Ztr = sample(M, ntr, r); Zva = sample(M, nte, r)
    pool = [Model(["lin", "quad", "knn"][k % 3], r.choice(X_ids, size=int(r.integers(2, 6)), replace=False), Ztr, M) for k in range(n_pool)]
    yv = Zva[:, yi]; base = np.array([np.mean((m_.predict(Zva) - yv) ** 2) for m_ in pool]); vy = yv.var()
    res_va = np.array([m_.predict(Zva) - yv for m_ in pool])
    seen_vars = list(r.choice(X_ids, size=len(X_ids) // 2, replace=False)); unseen_vars = [j for j in X_ids if j not in seen_vars]
    def one(vars_, kinds):
        j = int(r.choice(vars_)); kind = r.choice(kinds)
        if kind == "coef" and not (M["B"][j] != 0).any(): kind = "mean"
        val = float(r.choice([-1, 1]) * r.uniform(2, 4)) if kind == "mean" else (float(r.uniform(2.5, 4)) if kind == "noise" else r.normal(0, 1.2, size=n))
        return (kind, j, val)
    seen = [[one(seen_vars, ["mean"])] for _ in range(40)]
    unseen = [[one(unseen_vars + H_ids + seen_vars, ["mean", "noise", "coef"]) for _ in range(int(r.integers(3, 6)))] for _ in range(60)]
    def fail_matrix(sh):
        F = np.zeros((len(pool), len(sh)), bool)
        for s_, shk in enumerate(sh):
            Z = sample_multi(M, nte, r, shk); y = Z[:, yi]
            for i, m_ in enumerate(pool): F[i, s_] = np.mean((m_.predict(Z) - y) ** 2) > fail_ratio * base[i]
        return F
    Fs, Fu = fail_matrix(seen), fail_matrix(unseen)
    Bobs = M["B"].copy(); Bobs[:, H_ids] = 0; Bobs[H_ids, :] = 0; Bobs[r.random(Bobs.shape) < 0.5] = 0
    obs_dep = [set(m_.S) | set().union(*[ancestors(Bobs, j) for j in m_.S]) for m_ in pool]
    true_dep = [set(m_.S) | set().union(*[ancestors(M["B"], j) for j in m_.S]) for m_ in pool]
    return dict(M=M, pool=pool, base=base, vy=vy, res_va=res_va, Fs=Fs, Fu=Fu, obs_dep=obs_dep, true_dep=true_dep,
                parents_y=list(np.nonzero(M["B"][yi])[0]), Ztr=Ztr, Zva=Zva, r=r, X_ids=X_ids, seen=seen, unseen=unseen, H_ids=H_ids)
t0 = time.time(); W = [world_e1b(s) for s in range(1, 25)]
W = [w for w in W if (1 - w["base"] / w["vy"] > 0.3).sum() >= 15][:20]
print("worlds kept", len(W), round(time.time() - t0), "s")
print("mean unseen failure rate of useful models", round(float(np.mean([w["Fu"][1 - w["base"] / w["vy"] > 0.3].mean() for w in W])), 3),
      "| seen", round(float(np.mean([w["Fs"][1 - w["base"] / w["vy"] > 0.3].mean() for w in W])), 3),
      "| unseen shocks no useful model survives", round(float(np.mean([(w["Fu"][1 - w["base"] / w["vy"] > 0.3].all(0)).mean() for w in W])), 3), flush=True)


# ---- next cell ----

import itertools
def analyse_e1(W):
    prox_rows = []
    for wi, w in enumerate(W):
        use = [i for i in range(len(w["pool"])) if 1 - w["base"][i] / w["vy"] > 0.3]
        for a in range(len(use)):
            for b in range(a + 1, len(use)):
                i, j = use[a], use[b]; mi, mj = w["pool"][i], w["pool"][j]
                both_u = float((w["Fu"][i] & w["Fu"][j]).mean())
                prox_rows.append(dict(world=wi, i=i, j=j, form=float(mi.fam != mj.fam), feature_distance=1 - jacc(set(mi.S), set(mj.S)),
                    functional=1 - abs(float(np.corrcoef(w["res_va"][i], w["res_va"][j])[0, 1])),
                    observed_dependency=1 - jacc(w["obs_dep"][i], w["obs_dep"][j]), probe=1 - phi(w["Fs"][i], w["Fs"][j]),
                    probe_joint=1 - float((w["Fs"][i] & w["Fs"][j]).mean()), true_dependency=1 - jacc(w["true_dep"][i], w["true_dep"][j]),
                    both_fail_unseen=both_u, excess_unseen=both_u - float(w["Fu"][i].mean() * w["Fu"][j].mean())))
    pred = {}
    for k_ in ("form", "feature_distance", "functional", "observed_dependency", "probe", "probe_joint", "true_dependency"):
        within = [spearmanr([r_[k_] for r_ in prox_rows if r_["world"] == wi], [-r_["both_fail_unseen"] for r_ in prox_rows if r_["world"] == wi])[0] for wi in range(len(W))]
        within_x = [spearmanr([r_[k_] for r_ in prox_rows if r_["world"] == wi], [-r_["excess_unseen"] for r_ in prox_rows if r_["world"] == wi])[0] for wi in range(len(W))]
        pred[k_] = dict(within_world_rho_joint=round(float(np.nanmean(within)), 3), within_world_rho_excess=round(float(np.nanmean(within_x)), 3),
                        worlds_positive=int(np.sum(np.array(within) > 0)))
    ce = dict(diff_form_disjoint_features_shared=sum(1 for r_ in prox_rows if r_["form"] == 1 and r_["feature_distance"] == 1 and r_["both_fail_unseen"] >= 0.3),
              diff_form_disjoint_features=sum(1 for r_ in prox_rows if r_["form"] == 1 and r_["feature_distance"] == 1),
              same_form_similar_independent=sum(1 for r_ in prox_rows if r_["form"] == 0 and r_["functional"] < 0.3 and r_["both_fail_unseen"] <= 0.05),
              same_form_similar=sum(1 for r_ in prox_rows if r_["form"] == 0 and r_["functional"] < 0.3))
    port = {}
    for w in W:
        for k in (2, 3):
            S_ = strat_all(w, k)
            for name, P in S_.items():
                key = f"k={k} {name}" if name not in ("most accurate 15", "one family, 15 most accurate") else name
                if name == "_random": port.setdefault(f"k={k} random", []).append(float(np.nanmean([coverage(w, p, w["Fu"]) for p in P])))
                else: port.setdefault(key, []).append(coverage(w, P, w["Fu"]))
    port = {k_: round(float(np.nanmean(v)), 3) for k_, v in port.items()}
    comp = {}
    for w in W:
        use = [i for i in range(len(w["pool"])) if 1 - w["base"][i] / w["vy"] > 0.3]
        P15 = sorted(use, key=lambda i: w["base"][i])[:15]
        comp.setdefault("all 15 kept", []).append(coverage(w, P15, w["Fu"]))
        for how in ("accuracy", "functional dedupe", "history coverage", "form + features"):
            comp.setdefault(how, []).append(coverage(w, compress(w, P15, 4, how), w["Fu"]))
    comp = {k_: round(float(np.nanmean(v)), 3) for k_, v in comp.items()}
    ens = {}
    for w in W:
        S_ = strat_all(w, 3); yv = w["Zva"][:, w["M"]["yi"]]
        for name in ("most accurate k", "robust on history (cover seen shocks)", "form + features diverse"):
            P = S_[name]; pr = np.mean([w["pool"][i].predict(w["Zva"]) for i in P], 0)
            ens.setdefault(name, []).append((float(w["base"][P].min() / w["vy"]), float(np.mean((pr - yv) ** 2) / w["vy"])))
    ens = {k_: dict(best_single_nmse=round(float(np.mean([a for a, b in v])), 3), ensemble_nmse=round(float(np.mean([b for a, b in v])), 3),
                    ensemble_better_share=round(float(np.mean([b < a for a, b in v])), 3)) for k_, v in ens.items()}
    return pred, ce, port, comp, ens
pred_e1, ce_e1, port_e1, comp_e1, ens_e1 = analyse_e1(W)
for k_, v in pred_e1.items(): print("proxy", k_, v)
print("counterexamples", ce_e1)
for k_, v in port_e1.items(): print("portfolio", k_, v)
print("compression 15 -> 4", comp_e1)
for k_, v in ens_e1.items(): print("ensemble", k_, v)

# ----- capability sweep: does an independent foundation matter more as the dominant model improves? -----
def sweep(w, order):
    M = w["M"]; yi = M["yi"]; r = np.random.default_rng(7); X_ids = w["X_ids"]
    if order == "accuracy-greedy":
        chosen, cand = [], list(X_ids); seq = []
        for _ in range(8):
            best = min(cand, key=lambda j: np.mean((Model("lin", chosen + [j], w["Ztr"], M).predict(w["Zva"]) - w["Zva"][:, yi]) ** 2))
            chosen.append(best); cand.remove(best); seq.append(list(chosen))
    else:   # causal-first: parents of Y first, then accuracy-greedy among the rest
        par = [j for j in w["parents_y"] if j in X_ids]; chosen = []; seq = []
        for j in par: chosen.append(j); seq.append(list(chosen))
        cand = [j for j in X_ids if j not in chosen]
        while len(seq) < 8 and cand:
            best = min(cand, key=lambda j: np.mean((Model("lin", chosen + [j], w["Ztr"], M).predict(w["Zva"]) - w["Zva"][:, yi]) ** 2))
            chosen.append(best); cand.remove(best); seq.append(list(chosen))
    out = []
    unseen = w["unseen"]
    for S in seq:
        dom = Model("lin", S, w["Ztr"], M); bdom = np.mean((dom.predict(w["Zva"]) - w["Zva"][:, yi]) ** 2)
        fd = []; fbest_alt = []
        for shk in unseen:
            Z = sample_multi(M, 200, r, shk); y = Z[:, yi]
            fd.append(np.mean((dom.predict(Z) - y) ** 2) > 1.5 * bdom)
        fd = np.array(fd)
        use = [i for i in range(len(w["pool"])) if 1 - w["base"][i] / w["vy"] > 0.3]
        # independent foundation: the pool model whose history-failure pattern is least correlated with the dominant's (history only)
        fds = []
        for shk in w["seen"]:
            Z = sample_multi(M, 200, r, shk); y = Z[:, yi]; fds.append(np.mean((dom.predict(Z) - y) ** 2) > 1.5 * bdom)
        fds = np.array(fds)
        alt = min(use, key=lambda i: (phi(fds, w["Fs"][i]), w["base"][i]))
        out.append(dict(n_features=len(S), R2=float(1 - bdom / w["vy"]), dominant_unseen_fail=float(fd.mean()),
                        recovery_gain_from_alt=float((fd & ~w["Fu"][alt]).mean()), alt_R2=float(1 - w["base"][alt] / w["vy"])))
    return out
sw = {}
for order in ("accuracy-greedy", "causal-first"):
    rows = [sweep(w, order) for w in W[:12]]
    agg = []
    for step in range(8):
        rs_ = [r_[step] for r_ in rows if len(r_) > step]
        agg.append({k_: round(float(np.mean([x[k_] for x in rs_])), 3) for k_ in rs_[0]})
    sw[order] = agg
    for a in agg: print(order, a)
    print("Spearman over steps and worlds (R2 vs recovery gain):", round(float(spearmanr([x["R2"] for r_ in rows for x in r_], [x["recovery_gain_from_alt"] for r_ in rows for x in r_])[0]), 3), flush=True)
json.dump(dict(proxy=pred_e1, counterexamples=ce_e1, portfolios=port_e1, compression=comp_e1, ensemble=ens_e1, sweep=sw), open("recovery_causal_world.json", "w"), indent=1, default=float)


# ---- next cell ----

def world_e2(seed, nF=40, nC=60, nA=6, nfam=4, T_hist=150, T_fut=150):
    r = np.random.default_rng(seed)
    # authority tree: 2 roots, 3 offices each, 2 units each -> 12 units; chain = (root, office, unit)
    units = [(ro, ro * 3 + of, (ro * 3 + of) * 2 + u) for ro in range(2) for of in range(3) for u in range(2)]
    fam_private = {f: list(range(f * 8, f * 8 + 8)) for f in range(nfam)}          # components 0..31 family-specific
    shared = list(range(32, nC)); pop = 1 / np.arange(1, len(shared) + 1) ** 1.2; pop /= pop.sum()
    silent = r.random(nC) < 0.4                                                      # silent components make no operational noise
    fam_assume = {f: int(r.integers(nA)) for f in range(nfam)}
    F = []
    for i in range(nF):
        fam = int(r.integers(nfam)) if i >= 12 else 0                                 # family 0 is the incumbent, most numerous
        comps = set(r.choice(fam_private[fam], 2, replace=False)) | set(r.choice(shared, 2, replace=False, p=pop))
        assm = {fam_assume[fam]} | ({int(r.integers(nA))} if r.random() < 0.3 else set())
        chain = units[int(r.integers(len(units)))] if i >= 12 else units[int(r.integers(4))]   # incumbent units sit under root 0
        eff = (1.3 if fam == 0 else 1.0) * r.uniform(0.8, 1.2)
        F.append(dict(fam=fam, comps=comps, assm=assm, chain=chain, eff=eff))
    obs_comps = [{c for c in f["comps"] if r.random() < 0.6} for f in F]
    obs_chain = [(f["chain"][0] if r.random() < 0.3 else None, f["chain"][1] if r.random() < 0.5 else None, f["chain"][2]) for f in F]
    # ordinary operation: error signals driven by non-silent components plus own noise
    T_op = 200; noise = r.normal(size=(nC, T_op)); own = r.normal(size=(nF, T_op))
    op = np.array([sum(noise[c] for c in f["comps"] if not silent[c]) + own[i] for i, f in enumerate(F)])
    # failure catalogue: rarer types hit more foundations
    types = [("comp", c) for c in range(nC)] + [("assume", a) for a in range(nA)] + [("root", k) for k in range(2)] + \
            [("office", k) for k in range(6)] + [("unit", k) for k in range(12)]
    def hits(t):
        kind, k = t
        return np.array([(k in f["comps"]) if kind == "comp" else (k in f["assm"]) if kind == "assume" else
                         (f["chain"][0] == k) if kind == "root" else (f["chain"][1] == k) if kind == "office" else (f["chain"][2] == k) for f in F])
    H = np.array([hits(t) for t in types]); impact = H.sum(1)
    rate = 1 / (1 + impact) ** 1.6 * r.lognormal(0, 0.5, len(types)); rate /= rate.sum()
    ev = r.choice(len(types), size=T_hist + T_fut, p=rate)
    hist, fut = ev[:T_hist], ev[T_hist:]
    seen_types = set(hist); fut_unseen = np.array([e not in seen_types for e in fut])
    # Good-Turing estimate of the chance that the next event is of an unseen type
    cnt = np.bincount(hist, minlength=len(types)); gt = float((cnt == 1).sum() / T_hist)
    Fh = H[hist].T; Ff = H[fut].T                          # foundation x event failure indicators
    return dict(F=F, obs_comps=obs_comps, obs_chain=obs_chain, op=op, Fh=Fh, Ff=Ff, fut_unseen=fut_unseen, gt=gt,
                true_unseen_share=float(fut_unseen.mean()), unseen_mass=float(rate[[t for t in range(len(types)) if t not in seen_types]].sum()),
                types=types, hist=hist, fut=fut, r=r, silent=silent)

W2 = [world_e2(s) for s in range(40)]
print("Good-Turing estimate of unseen-type probability vs true unseen mass vs realised unseen share in next 150 events:")
print(round(float(np.mean([w["gt"] for w in W2])), 3), round(float(np.mean([w["unseen_mass"] for w in W2])), 3), round(float(np.mean([w["true_unseen_share"] for w in W2])), 3),
      "| per-world abs error", round(float(np.mean([abs(w["gt"] - w["unseen_mass"]) for w in W2])), 3))
print("mean foundations hit per unseen future event", round(float(np.mean([w["Ff"][:, w["fut_unseen"]].sum(0).mean() for w in W2 if w["fut_unseen"].any()])), 2),
      "per seen-type future event", round(float(np.mean([w["Ff"][:, ~w["fut_unseen"]].sum(0).mean() for w in W2])), 2))

def proxies_e2(w, i, j):
    fi, fj = w["F"][i], w["F"][j]; oc = w["obs_chain"]
    shared_ctrl = sum(1 for a, b in zip(oc[i], oc[j]) if a is not None and a == b)
    return dict(form=float(fi["fam"] != fj["fam"]), functional=1 - abs(float(np.corrcoef(w["op"][i], w["op"][j])[0, 1])),
                observed_dependency=1 - jacc(w["obs_comps"][i], w["obs_comps"][j]), control=1 - shared_ctrl / 3,
                history=1 - float((w["Fh"][i] & w["Fh"][j]).mean()),
                true_control=1 - sum(1 for a, b in zip(fi["chain"], fj["chain"]) if a == b) / 3,
                true_dependency=1 - jacc(fi["comps"], fj["comps"]))
rows2 = []
for wi, w in enumerate(W2):
    U = w["fut_unseen"]
    if U.sum() < 5: continue
    for i in range(len(w["F"])):
        for j in range(i + 1, len(w["F"])):
            p_ = proxies_e2(w, i, j); p_["both_fail_unseen"] = float((w["Ff"][i, U] & w["Ff"][j, U]).mean()); p_["world"] = wi; rows2.append(p_)
pred_e2 = {}
for k_ in ("form", "functional", "observed_dependency", "control", "history", "true_dependency", "true_control"):
    within = [spearmanr([r_[k_] for r_ in rows2 if r_["world"] == wi], [-r_["both_fail_unseen"] for r_ in rows2 if r_["world"] == wi])[0] for wi in set(r_["world"] for r_ in rows2)]
    pred_e2[k_] = dict(within_world_rho=round(float(np.nanmean(within)), 3), worlds=len(within))
    print("proxy", k_, pred_e2[k_])
ce_e2 = dict(diff_form_shared=sum(1 for r_ in rows2 if r_["form"] == 1 and r_["both_fail_unseen"] >= 0.2), diff_form=sum(1 for r_ in rows2 if r_["form"] == 1),
             same_form_independent=sum(1 for r_ in rows2 if r_["form"] == 0 and r_["both_fail_unseen"] == 0), same_form=sum(1 for r_ in rows2 if r_["form"] == 0))
print("counterexamples", ce_e2, flush=True)


# ---- next cell ----

def cov2(w, P, mask):
    Ff = w["Ff"][:, mask]
    return float((~Ff[P].all(0)).mean()) if mask.sum() else np.nan
def greedy2(w, k, score, start=None):
    P = [start if start is not None else max(range(len(w["F"])), key=lambda i: w["F"][i]["eff"])]
    while len(P) < k: P.append(max([i for i in range(len(w["F"])) if i not in P], key=lambda i: score(P, i)))
    return P
def prox_score(w, P, i, k_): return min(proxies_e2(w, i, j)[k_] for j in P)
port2, comp2 = {}, {}
for w in W2:
    U = w["fut_unseen"]; Sn = ~U
    if U.sum() < 5: continue
    nF = len(w["F"]); eff = np.array([f["eff"] for f in w["F"]])
    inc = [i for i in range(nF) if w["F"][i]["fam"] == 0 and w["F"][i]["chain"][0] == 0]
    for k in (2, 3):
        S_ = {"most efficient": list(np.argsort(-eff)[:k])}
        for name, key in (("different form", "form"), ("functionally diverse", "functional"), ("observed dependencies disjoint", "observed_dependency"),
                          ("independent control (observed)", "control"), ("robust on history", "history")):
            S_[name] = greedy2(w, k, lambda P, i, key=key: prox_score(w, P, i, key) + 0.01 * eff[i])
        S_["combined observable"] = greedy2(w, k, lambda P, i: sum(prox_score(w, P, i, kk) for kk in ("functional", "observed_dependency", "control", "history")) + 0.01 * eff[i])
        best = max(itertools.combinations(range(nF), k), key=lambda P: cov2(w, list(P), U)); S_["oracle (unseen known)"] = list(best)
        for name, P in S_.items():
            port2.setdefault(f"k={k} {name}", []).append((cov2(w, P, U), cov2(w, P, Sn)))
        rs = np.random.default_rng(1); port2.setdefault(f"k={k} random", []).append((float(np.mean([cov2(w, list(rs.choice(nF, k, replace=False)), U) for _ in range(30)])), np.nan))
    big = sorted(inc, key=lambda i: -eff[i])[:12]
    port2.setdefault("12 incumbents (same family, same root)", []).append((cov2(w, big, U), cov2(w, big, Sn)))
    port2.setdefault("12 most efficient", []).append((cov2(w, list(np.argsort(-eff)[:12]), U), cov2(w, list(np.argsort(-eff)[:12]), Sn)))
    P20 = list(np.argsort(-eff)[:20])
    comp2.setdefault("all 20 kept", []).append(cov2(w, P20, U))
    comp2.setdefault("efficiency", []).append(cov2(w, P20[:4], U))
    keep = []
    for i in P20:
        if all(abs(np.corrcoef(w["op"][i], w["op"][j])[0, 1]) < 0.5 for j in keep): keep.append(i)
    comp2.setdefault("functional dedupe", []).append(cov2(w, keep[:4], U))
    def gsub(score):
        P = [P20[0]]
        while len(P) < 4: P.append(max([i for i in P20 if i not in P], key=lambda i: score(P, i)))
        return P
    comp2.setdefault("history coverage", []).append(cov2(w, gsub(lambda P, i: float((~w["Fh"][P + [i]].all(0)).mean())), U))
    comp2.setdefault("combined observable", []).append(cov2(w, gsub(lambda P, i: sum(prox_score(w, P, i, kk) for kk in ("functional", "observed_dependency", "control", "history"))), U))
port_e2 = {k_: dict(unseen=round(float(np.nanmean([a for a, b in v])), 3), seen_types=round(float(np.nanmean([b for a, b in v])), 3) if not all(np.isnan(b) for a, b in v) else None, worlds=len(v)) for k_, v in port2.items()}
comp_e2 = {k_: round(float(np.nanmean(v)), 3) for k_, v in comp2.items()}
for k_, v in port_e2.items(): print("portfolio", k_, v)
print("compression 20 -> 4", comp_e2)

# ----- exercising an alternative during ordinary work: when does it pay without counting future failures? -----
# per period: Q queries; dominant errs with prob e per query; cross-checking a share rho on the alternative costs
# c per query and catches an error unless the alternative errs too (probability e + corr*(1-e)); a caught error is worth v.
# idle alternatives fail silently with prob lam per period; exercising them detects this (repair cost R).
pairs = []
for w in W2:
    U = w["fut_unseen"]
    if U.sum() < 5: continue
    eff = np.array([f["eff"] for f in w["F"]]); d = int(np.argmax(eff))
    for a in range(len(w["F"])):
        if a == d: continue
        corr = abs(float(np.corrcoef(w["op"][d], w["op"][a])[0, 1]))
        rec = float((w["Ff"][d] & ~w["Ff"][a]).mean())               # future events the alternative survives and the dominant does not
        pairs.append((corr, rec, eff[a] / eff[d]))
pairs = np.array(pairs)
print("op-error correlation with the dominant: median", round(float(np.median(pairs[:, 0])), 3), "| recovery share median", round(float(np.median(pairs[:, 1])), 3),
      "| Spearman(op correlation, recovery share)", round(float(spearmanr(pairs[:, 0], -pairs[:, 1])[0]), 3))
econ = []
for e in (0.01, 0.05, 0.1):
    for v_over_c in (1, 5, 20, 100):
        catch = e * (1 - (e + pairs[:, 0] * (1 - e)))                    # caught errors per checked query
        gain = catch * v_over_c - 1.0 / pairs[:, 2]                      # value minus cost (cost relative to dominant's per-query cost)
        econ.append(dict(error_rate=e, value_over_cost=v_over_c, share_pairs_paying_ordinarily=round(float((gain > 0).mean()), 3)))
for x in econ: print("checking pays without any failure:", x)
json.dump(dict(proxy=pred_e2, counterexamples=ce_e2, portfolios=port_e2, compression=comp_e2, economics=econ,
               good_turing=dict(estimate=float(np.mean([w["gt"] for w in W2])), true_unseen_mass=float(np.mean([w["unseen_mass"] for w in W2])),
                                realised_unseen_share=float(np.mean([w["true_unseen_share"] for w in W2])), abs_err=float(np.mean([abs(w["gt"] - w["unseen_mass"]) for w in W2])))),
          open("recovery_institutional_world.json", "w"), indent=1, default=float)


# ---- next cell ----

def type_hits(w):
    F = w["F"]; out = []
    for kind, k in w["types"]:
        out.append(np.array([(k in f["comps"]) if kind == "comp" else (k in f["assm"]) if kind == "assume" else (f["chain"][0] == k) if kind == "root"
                             else (f["chain"][1] == k) if kind == "office" else (f["chain"][2] == k) for f in F]))
    return np.array(out)
port3 = {}; impact_by_kind = {}
for w in W2:
    Ht = type_hits(w); seen_t = set(w["hist"]); imp = Ht.sum(1)
    stress = np.array([t not in seen_t and imp[t] >= 5 for t in range(len(w["types"]))])
    for t in np.nonzero(stress)[0]: impact_by_kind.setdefault(w["types"][t][0], []).append(int(imp[t]))
    if stress.sum() == 0: continue
    Fst = Ht[stress].T                                  # foundation x stress type
    def c3(P): return float((~Fst[P].all(0)).mean())
    nF = len(w["F"]); eff = np.array([f["eff"] for f in w["F"]])
    inc = [i for i in range(nF) if w["F"][i]["fam"] == 0 and w["F"][i]["chain"][0] == 0]
    for k in (2, 3):
        S_ = {"most efficient": list(np.argsort(-eff)[:k])}
        for name, key in (("different form", "form"), ("functionally diverse", "functional"), ("observed dependencies disjoint", "observed_dependency"),
                          ("independent control (observed)", "control"), ("robust on history", "history")):
            S_[name] = greedy2(w, k, lambda P, i, key=key: prox_score(w, P, i, key) + 0.01 * eff[i])
        S_["combined observable"] = greedy2(w, k, lambda P, i: sum(prox_score(w, P, i, kk) for kk in ("functional", "observed_dependency", "control", "history")) + 0.01 * eff[i])
        S_["oracle"] = list(max(itertools.combinations(range(nF), k), key=lambda P: c3(list(P))))
        for name, P in S_.items(): port3.setdefault(f"k={k} {name}", []).append(c3(P))
        rs = np.random.default_rng(2); port3.setdefault(f"k={k} random", []).append(float(np.mean([c3(list(rs.choice(nF, k, replace=False))) for _ in range(30)])))
    port3.setdefault("12 incumbents (same family, same root)", []).append(c3(sorted(inc, key=lambda i: -eff[i])[:12]))
    port3.setdefault("12 most efficient", []).append(c3(list(np.argsort(-eff)[:12])))
    port3.setdefault("_stress types", []).append(int(stress.sum()))
port_stress = {k_: round(float(np.mean(v)), 3) for k_, v in port3.items()}
for k_, v in port_stress.items(): print(k_, v)
print("unseen high-impact types by kind (mean impact):", {k_: (len(v), round(float(np.mean(v)), 1)) for k_, v in impact_by_kind.items()})
d_ = json.load(open("recovery_institutional_world.json")); d_["portfolios_stress_set"] = port_stress
d_["stress_types_by_kind"] = {k_: dict(n=len(v), mean_impact=float(np.mean(v))) for k_, v in impact_by_kind.items()}
json.dump(d_, open("recovery_institutional_world.json", "w"), indent=1, default=float)
