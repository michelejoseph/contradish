# Accumulated versus regenerable intelligence: needs regen_base.py (written by the first cell below)


src = open("foundations_model.py").read().split("# ---- next cell ----")
base = src[0] + "\n" + src[1].split("t0 = time.time()\nL = lineage_run(0)")[0]
fix = '''
_bsrc = inspect.getsource(bfs) if False else None
'''
open("regen_base.py", "w").write(base)
exec(base)
# apply the two later fixes (search cost on incomplete bases; memoised expansion)
import inspect, math
def bfs(S):
    S = np.asarray(S, dtype=np.int64); k = len(S)
    dist = np.full(N, -1, np.int32); rank = np.full(N, -1, np.int32); par = np.full(N, -1, np.int32); gu = np.full(N, -1, np.int32)
    dist[ident] = 0; rank[ident] = 0
    frontier = np.array([ident]); r = 1; d = 0
    while frontier.size:
        nb = mult[frontier[:, None], S[None, :]].astype(np.int64).ravel()
        src_ = np.repeat(frontier, k); gen = np.tile(np.arange(k), frontier.size)
        m = dist[nb] == -1
        nb, src_, gen = nb[m], src_[m], gen[m]
        if nb.size == 0: break
        _, idx = np.unique(nb, return_index=True); idx = np.sort(idx)
        new = nb[idx]; d += 1
        dist[new] = d; par[new] = src_[idx]; gu[new] = gen[idx]; rank[new] = r + np.arange(new.size); r += new.size
        frontier = new
    cost = np.full(N, np.inf); ok = dist >= 0
    pp = np.where(par >= 0, par, 0); cost[ok] = (rank[pp[ok]] + 1) * k
    cost[ident] = 0
    return dict(S=list(map(int, S)), dist=dist, cost=cost, par=par, gu=gu, k=k)
assert np.isinf(bfs([ground[0]])["cost"]).sum() == N - 2
ORIG = dict(n_cand=12, sample=25, review_every=4); SUCC = dict(n_cand=3, sample=10, review_every=8)
chk = statistics.mean(statistics.mean(lineage_run(s, original=False, succ_level=4).log[g]["net_rate"] for g in range(4, 8)) for s in range(12)) if "lineage_run" in dir() else None
print("E4 late net rate (expected 14.95):", round(chk, 2) if chk else chk)


# ---- next cell ----


import copy
GW = {e: word(G0, e) for e in range(N)}
def prod(w):
    x = ident
    for s in w: x = int(mult[x, s])
    return x
assert all(prod(GW[e]) == e for e in range(0, N, 97))

class Lineage2(Lineage):
    def __init__(self, seed, inherit_mode="full", eps=0.0, audit=False, **kw):
        doc_mode = "reground" if inherit_mode == "reground" else "stack"
        super().__init__(seed, level=4, doc_mode=doc_mode, **kw)
        self.inherit_mode, self.eps, self.audit = inherit_mode, eps, audit
        self.audits = dict(cost=0.0, found=0, repaired=0)
    def document(self, new_elems, old_B):
        cost = 0.0
        for e in new_elems:
            if e in GSET or e in self.docs: continue
            w = word(old_B, e) if self.doc_mode == "stack" and old_B["dist"][e] > 0 else None
            if w:
                self.docs[e] = ("s", list(w)); cost += K["wdoc"] * len(w)
            else:
                self.docs[e] = ("g", list(GW[e])); cost += float(ground_cost[e])
        return cost
    def expanded(self, e, memo=None, onstack=None):
        memo = {} if memo is None else memo; onstack = set() if onstack is None else onstack
        if e in GSET: return 1
        if e in memo: return memo[e]
        d = self.docs.get(e)
        if d is None: memo[e] = math.inf; return math.inf
        if d[0] == "g": memo[e] = len(d[1]); return memo[e]
        if e in onstack: return math.inf
        onstack.add(e); v = 0
        for x in d[1]:
            v += self.expanded(x, memo, onstack)
            if v == math.inf: break
        onstack.discard(e); memo[e] = v; return v
    def valid(self, e, memo=None, onstack=None):
        memo = {} if memo is None else memo; onstack = set() if onstack is None else onstack
        if e in GSET: return True
        if e in memo: return memo[e]
        d = self.docs.get(e)
        if d is None or e in onstack: memo[e] = False; return False
        onstack.add(e)
        ok = (all(s in GSET for s in d[1]) if d[0] == "g" else all(self.valid(x, memo, onstack) for x in d[1])) and prod(d[1]) == e
        onstack.discard(e); memo[e] = ok; return ok
    def doclen(self, e):
        if e in GSET: return 1
        d = self.docs.get(e)
        return 0 if d is None else len(d[1])
    def stats(self):
        nong = [e for e in self.S if e not in GSET]; memo = {}; vm = {}
        exp = [self.expanded(e, memo) for e in nong]
        val = [self.valid(e, vm) for e in nong]
        return dict(k=len(self.S), nonground=len(nong),
                    grounded_share=round(sum(1 for x in exp if x < math.inf) / len(nong), 3) if nong else 1.0,
                    valid_share=round(sum(val) / len(nong), 3) if nong else 1.0,
                    verify=round(sum(x for x in exp if x < math.inf), 1), learn=sum(self.doclen(e) for e in self.closure(self.S)),
                    rediscover=float(sum(ground_cost[e] for e in nong)))
    def new_generation(self, **kw):
        if self.inherit_mode == "distill":
            self.docs = {}
        elif self.inherit_mode in ("compress", "reground"):
            self.docs = {e: d for e, d in self.docs.items() if e in set(self.S)}
        if self.eps > 0:
            pool = list(GSET | set(self.S))
            for e, (kind, w) in list(self.docs.items()):
                self.docs[e] = (kind, [(self.rng.choice(pool) if self.rng.random() < self.eps else s) for s in w])
        if self.audit:
            memo = {}
            for e in [x for x in self.S if x not in GSET]:
                ex = self.expanded(e, memo)
                c = ex if ex < math.inf else 0
                self.audits["cost"] += c; self.acc["learn"] += c
                if not self.valid(e):
                    self.audits["found"] += 1
                    self.docs[e] = ("g", list(GW[e])); self.acc["switch"] += float(ground_cost[e]); self.audits["repaired"] += 1
                    memo = {}
        super().new_generation(inherit="all", level=4, **kw)

REBUILD_PER_SYMBOL = 5.0
def recover(L, world, t0, W, loss):
    cache = L.cache; L.cache = {}
    X = copy.deepcopy(L); L.cache = cache; X.cache = {}
    for k_ in X.acc: X.acc[k_] = 0 if isinstance(X.acc[k_], int) else 0.0
    old = [e for e in X.S if e not in GSET]
    rebuilt = len(old)
    if loss != "none":
        X.S = list(ground)
        keep_docs = loss in ("artifacts", "artifacts+method")
        keep_method = loss in ("artifacts", "artifacts+docs")
        if keep_docs:
            vm = {}
            for e in old:
                if X.valid(e, vm):
                    X.S.append(e); X.acc["switch"] += REBUILD_PER_SYMBOL * X.expanded(e)
        else:
            X.docs = {}
        if not keep_method:
            X.pool = {rand_prog(X.rng): [0, 0.0] for _ in range(4)}
        X.usage = {}
        X.B = X.bfs_of(X.S)
        rebuilt = len(X.S) - len(ground)
    for t in range(t0, t0 + W): X.period(t, world[t])
    a = X.acc; total = a["search"] + a["maint"] + a["evalc"] + a["switch"] + a["learn"]
    return 1e5 * a["solved"] / total, rebuilt, len(old)

LOSSES = ["none", "artifacts", "artifacts+method", "artifacts+docs", "everything"]
def regen_run(seed, inherit_mode="full", eps=0.0, audit=False, W=20, gens=8):
    world = make_world(1000 + seed, K["glen"] * gens + W)
    L = Lineage2(seed, inherit_mode=inherit_mode, eps=eps, audit=audit, **SUCC)
    rows = []
    for g in range(gens):
        if g > 0: L.new_generation(**SUCC)
        for t in range(g * K["glen"], (g + 1) * K["glen"]): L.period(t, world[t])
        row = L.snapshot(g)
        t0 = (g + 1) * K["glen"]
        for loss in LOSSES:
            r, rb, ol = recover(L, world, t0, W, loss)
            row["rec_" + loss] = round(r, 3)
            if loss == "artifacts": row["rebuilt_share"] = round(rb / ol, 3) if ol else 1.0
        row["audit_cost"] = L.audits["cost"]; row["audit_found"] = L.audits["found"]
        rows.append(row)
    return rows, L

t0 = time.time()
rows, L = regen_run(0)
print(round(time.time() - t0, 1), "s")
for r in rows: print({k_: r[k_] for k_ in ("gen", "net_rate", "k", "valid_share", "verify", "rebuilt_share", "rec_none", "rec_artifacts", "rec_artifacts+method", "rec_artifacts+docs", "rec_everything")})


# ---- next cell ----


GENS = 12
conds = []
for mode in ("full", "compress", "distill", "reground"):
    conds.append((mode, 0.0, False))
    conds.append((mode, 0.03, False))
    if mode != "distill": conds.append((mode, 0.03, True))
res = {}
fields = ["net_rate", "k", "valid_share", "grounded_share", "verify", "rebuilt_share", "rec_none", "rec_artifacts", "rec_artifacts+method", "rec_artifacts+docs", "rec_everything", "audit_cost", "overhead_share"]
for mode, eps, audit in conds:
    t0 = time.time()
    runs = [regen_run(s, inherit_mode=mode, eps=eps, audit=audit, gens=GENS)[0] for s in range(12)]
    gens = [{f: round(statistics.mean(r[g][f] for r in runs), 3) for f in fields} for g in range(GENS)]
    name = f"{mode} eps{eps}{' audit' if audit else ''}"
    res[name] = dict(gens=gens, per_seed=[[{f: r[g][f] for f in fields} for g in range(GENS)] for r in runs])
    def late(f): return round(statistics.mean(gens[g][f] for g in range(8, 12)), 2)
    print(f"{name:22} capability {late('net_rate'):6} | after losing artifacts {late('rec_artifacts'):6} artifacts+method {late('rec_artifacts+method'):6} artifacts+docs {late('rec_artifacts+docs'):6} everything {late('rec_everything'):6} | rebuilt {late('rebuilt_share'):5} valid {late('valid_share'):5} verify {late('verify'):9} k {late('k'):5} audit {gens[-1]['audit_cost']}  [{round(time.time()-t0)}s]", flush=True)
json.dump(res, open("regen_intel_results.json", "w"), indent=1)


# ---- next cell ----


def certificates(L):
    """expand every basis element's documentation into a ground word, if the chain is intact"""
    out = {}
    def expand(e, depth=0):
        if e in GSET: return [e]
        d = L.docs.get(e)
        if d is None or depth > 60: return None
        if d[0] == "g": return list(d[1])
        w = []
        for x in d[1]:
            sub = expand(x, depth + 1)
            if sub is None: return None
            w += sub
            if len(w) > 200000: return None
        return w
    for e in L.S:
        if e in GSET: continue
        w = expand(e)
        if w is not None and prod(w) == e: out[e] = w
    return out
# a different ground: star transpositions (0 i)
star = []
for i in range(1, n):
    p = np.arange(n); p[0], p[i] = p[i], p[0]; star.append(int(lut[code(p[None, :])][0]))
SB = bfs(star)
trans = {g: word(SB, g) for g in ground}                       # each old primitive as a word in the new ground
cert_res = {}
for mode in ("full", "reground"):
    agg = dict(n=0, new_ground_valid=0, len_factor=[], reversed_valid=0, involutions=0, minimal=0, reversed_detected=0)
    for s in range(6):
        _, Lf = regen_run(s, inherit_mode=mode, eps=0.0, gens=8)
        C = certificates(Lf)
        for e, w in C.items():
            agg["n"] += 1
            w2 = [x for g in w for x in trans[g]]
            agg["new_ground_valid"] += prod(w2) == e; agg["len_factor"].append(len(w2) / len(w))
            rv = prod(list(reversed(w)))                        # the same word read under the opposite composition convention
            agg["reversed_valid"] += rv == e; agg["involutions"] += int(mult[e, e]) == ident
            agg["reversed_detected"] += rv != e                  # a checker told the claimed element notices the mismatch
            agg["minimal"] += len(w) == ground_dist[e]
    nn = max(1, agg["n"])
    cert_res[mode] = dict(certificates=agg["n"], valid_after_new_ground=round(agg["new_ground_valid"] / nn, 3),
                          mean_length_factor=round(statistics.mean(agg["len_factor"]), 2) if agg["len_factor"] else None,
                          valid_under_reversed_convention=round(agg["reversed_valid"] / nn, 3), involution_share=round(agg["involutions"] / nn, 3),
                          mismatch_detected_if_claim_stated=round(agg["reversed_detected"] / nn, 3), minimal_share=round(agg["minimal"] / nn, 3))
    print(mode, cert_res[mode], flush=True)
json.dump(cert_res, open("regen_intel_certificates.json", "w"), indent=1)


# ---- next cell ----


thr = {}
for mode in ("full", "reground"):
    for eps in (0.002, 0.005, 0.01, 0.02):
        rows_ = []
        for s in range(6):
            rr_, Lf = regen_run(s, inherit_mode=mode, eps=eps, gens=8, W=1)
            vm = {}; memo = {}
            for e in [x for x in Lf.S if x not in GSET]:
                # chain size: number of document symbols read when checking e all the way down
                def symbols(x, seen=None):
                    seen = seen or set()
                    if x in GSET: return 0
                    d = Lf.docs.get(x)
                    if d is None or x in seen: return 0
                    seen = seen | {x}
                    return len(d[1]) + (0 if d[0] == "g" else sum(symbols(y, seen) for y in set(d[1])))
                rows_.append((symbols(e), Lf.valid(e, vm)))
        bins = {}
        for sym, ok in rows_:
            b = 0 if sym <= 20 else 1 if sym <= 60 else 2 if sym <= 200 else 3
            bins.setdefault(b, []).append(ok)
        thr[f"{mode} eps{eps}"] = {["<=20", "21-60", "61-200", ">200"][b]: (round(float(np.mean(v)), 3), len(v)) for b, v in sorted(bins.items())}
        print(mode, eps, thr[f"{mode} eps{eps}"], "overall valid", round(float(np.mean([ok for _, ok in rows_])), 3) if rows_ else None, flush=True)
json.dump(thr, open("regen_intel_threshold.json", "w"), indent=1)


# ---- next cell ----


def ci(xs):
    m = statistics.mean(xs); s = statistics.stdev(xs) / math.sqrt(len(xs)); return round(m, 2), round(m - 2.2 * s, 2), round(m + 2.2 * s, 2)
def per_seed(name, f, gens):
    return [statistics.mean(ps[g][f] for g in gens) for ps in res[name]["per_seed"]]
early, late = range(0, 4), range(8, 12)
summary = {}
for name in res:
    cap_e, cap_l = per_seed(name, "net_rate", early), per_seed(name, "net_rate", late)
    rec_l = per_seed(name, "rec_artifacts", late); none_l = per_seed(name, "rec_none", late)
    meth = [a - b for a, b in zip(per_seed(name, "rec_artifacts+docs", late), per_seed(name, "rec_everything", late))]
    meth_e = [a - b for a, b in zip(per_seed(name, "rec_artifacts+docs", early), per_seed(name, "rec_everything", early))]
    docs_ = [a - b for a, b in zip(per_seed(name, "rec_artifacts+method", late), per_seed(name, "rec_everything", late))]
    docs_e = [a - b for a, b in zip(per_seed(name, "rec_artifacts+method", early), per_seed(name, "rec_everything", early))]
    ratio_e = [r / c for r, c in zip(per_seed(name, "rec_artifacts", early), per_seed(name, "rec_none", early))]
    ratio_l = [r / c for r, c in zip(rec_l, none_l)]
    summary[name] = dict(capability_early=ci(cap_e), capability_late=ci(cap_l), capability_growth=ci([b - a for a, b in zip(cap_e, cap_l)]),
                         regenerable_ratio_early=ci(ratio_e), regenerable_ratio_late=ci(ratio_l),
                         method_only_minus_fresh_early=ci(meth_e), method_only_minus_fresh_late=ci(meth),
                         docs_only_minus_fresh_early=ci(docs_e), docs_only_minus_fresh_late=ci(docs_))
    print(name, summary[name], flush=True)
base = "full eps0.0"
for name in res:
    if name == base: continue
    d = [a - b for a, b in zip(per_seed(name, "net_rate", late), per_seed(base, "net_rate", late))]
    d2 = [a - b for a, b in zip(per_seed(name, "rec_artifacts", late), per_seed(base, "rec_artifacts", late))]
    summary[name]["capability_minus_full"] = ci(d); summary[name]["after_loss_minus_full"] = ci(d2)
    print(f"{name:24} capability minus full {ci(d)}   after artifact loss minus full {ci(d2)}")
json.dump(summary, open("regen_intel_summary.json", "w"), indent=1)
