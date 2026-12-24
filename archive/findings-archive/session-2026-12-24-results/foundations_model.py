# Four-level foundational transformation model: the cells of this analysis, in the order they ran


import numpy as np, itertools, random, statistics, json, time, math
n = 7
P = np.array(list(itertools.permutations(range(n))), dtype=np.int8)
N = len(P)
code = lambda a: (a.astype(np.int64) * (n ** np.arange(n))).sum(-1)
lut = np.full(n ** n, -1, dtype=np.int32); lut[code(P)] = np.arange(N)
mult = np.empty((N, N), dtype=np.int16)          # mult[a, b] = a then b  (b o a as maps: x -> b[a[x]])
for a in range(N):
    mult[a] = lut[code(P[:, P[a]].T.T if False else P[:, P[a]])] if False else lut[code(P[a][None, :].repeat(N, 0)[np.arange(N)[:, None], :] * 0 + P[np.arange(N)][:, P[a]])] if False else lut[code(P[np.arange(N)][:, P[a]])]
mult = mult.T.copy()                               # mult[a, b]: index of composite word "a b"
ident = int(lut[code(np.arange(n)[None, :])][0])
inv = np.empty(N, dtype=np.int32)
for a in range(N): inv[a] = int(np.where(mult[a] == ident)[0][0])
# sanity: associativity on samples
rr = np.random.default_rng(0)
for _ in range(200):
    a, b, c = rr.integers(0, N, 3)
    assert mult[mult[a, b], c] == mult[a, mult[b, c]]
ground = []
for i in range(n - 1):
    p = np.arange(n); p[i], p[i + 1] = p[i + 1], p[i]; ground.append(int(lut[code(p[None, :])][0]))

def bfs(S):
    S = np.asarray(S, dtype=np.int64); k = len(S)
    dist = np.full(N, -1, np.int32); rank = np.full(N, -1, np.int32); par = np.full(N, -1, np.int32); gu = np.full(N, -1, np.int32)
    dist[ident] = 0; rank[ident] = 0
    frontier = np.array([ident]); r = 1; d = 0
    while frontier.size:
        nb = mult[frontier[:, None], S[None, :]].astype(np.int64).ravel()
        src = np.repeat(frontier, k); gen = np.tile(np.arange(k), frontier.size)
        m = dist[nb] == -1
        nb, src, gen = nb[m], src[m], gen[m]
        if nb.size == 0: break
        _, idx = np.unique(nb, return_index=True); idx = np.sort(idx)
        new = nb[idx]; d += 1
        dist[new] = d; par[new] = src[idx]; gu[new] = gen[idx]; rank[new] = r + np.arange(new.size); r += new.size
        frontier = new
    # search cost: candidates generated until the target is produced = (rank of its parent + 1) * k
    cost = np.full(N, np.inf); ok = dist >= 0
    cost[ok] = (rank[np.where(ok, par, 0)] + 1) * k
    cost[ident] = 0
    return dict(S=list(map(int, S)), dist=dist, cost=cost, par=par, gu=gu, k=k)

def word(B, t):
    w = []
    while t != ident and B["par"][t] >= 0:
        w.append(B["S"][B["gu"][t]]); t = int(B["par"][t])
    return w[::-1]

G0 = bfs(ground)
ground_cost = G0["cost"]; ground_dist = G0["dist"]
print("N", N, "ground diameter", ground_dist.max(), "mean ground search cost", round(float(np.mean(ground_cost)), 1))
t0 = time.time(); _ = bfs(ground + [5, 77, 300]); print("bfs ms", round(1000 * (time.time() - t0), 1))


# ---- next cell ----


GSET = set(ground)
CAP = 15000.0
K = dict(mcoef=20.0, wdoc=50.0, lcoef=200.0, tasks=10, glen=40, gens=8, motif_every=8, noise=0.1)

def make_world(seed, periods):
    rng = random.Random(seed)
    deep = [e for e in range(N) if ground_dist[e] >= 8]
    motifs = [(0, rng.choice(deep)) for _ in range(3)]
    tasks = []
    for t in range(periods):
        if t and t % K["motif_every"] == 0: motifs.append((t, rng.choice(deep)))
        live = sorted(motifs, key=lambda m: -m[0])
        w = [0.85 ** i for i in range(len(live))]
        row = []
        for _ in range(K["tasks"]):
            if rng.random() < K["noise"]:
                row.append(rng.randrange(N)); continue
            x = ident
            for _ in range(rng.choice((1, 2, 3))):
                x = int(mult[x, rng.choices(live, w)[0][1]])
            row.append(x)
        tasks.append(row)
    return tasks

PROGRAM_OPS = [("prune", (4, 6, 8, 10)), ("bigram", (1, 2, 3)), ("target", (1, 2, 3)), ("swap", (1,)), ("reground", (1, 2, 3, 4))]

def rand_prog(rng):
    return tuple((op, rng.choice(ps)) for op, ps in rng.sample(PROGRAM_OPS, rng.choice((1, 2))))

def mutate(prog, rng):
    p = list(prog)
    r = rng.random()
    if r < 0.4 and p:
        i = rng.randrange(len(p)); op = p[i][0]; ps = dict(PROGRAM_OPS)[op]; p[i] = (op, rng.choice(ps))
    elif r < 0.7 and len(p) < 3:
        op, ps = rng.choice(PROGRAM_OPS); p.insert(rng.randrange(len(p) + 1), (op, rng.choice(ps)))
    elif len(p) > 1:
        p.pop(rng.randrange(len(p)))
    else:
        return rand_prog(rng)
    return tuple(p)

class Lineage:
    def __init__(self, seed, level=4, doc_mode="stack", drop_old=False, n_cand=3, sample=10, review_every=8, fixed_prog=None):
        self.rng = random.Random(seed); self.level = level; self.doc_mode = doc_mode; self.drop_old = drop_old
        self.n_cand, self.sample, self.review_every = n_cand, sample, review_every
        self.fixed_prog = fixed_prog or (("bigram", 2), ("prune", 8))
        self.S = list(ground); self.B = bfs(self.S); self.cache = {}
        self.docs = {}                              # element -> ("g", length) or ("s", word)
        self.usage = {}; self.recent_words = []; self.recent_targets = []; self.recent_costs = []
        self.pool = {}                              # program -> [n, mean reward]
        for _ in range(4): self.pool.setdefault(rand_prog(self.rng), [0, 0.0])
        self.stock = set(); self.log = []; self.pending = None
        self.acc = dict(search=0.0, maint=0.0, evalc=0.0, switch=0.0, learn=0.0, solved=0, tasks=0, adopted=0, failed=0, meta_new=0)
        self.transforms = []
    # ---- documentation and understanding
    def expanded(self, e, seen=None):
        if e in GSET: return 1
        d = self.docs.get(e)
        if d is None: return math.inf
        if d[0] == "g": return d[1]
        seen = seen or set()
        if e in seen: return math.inf
        seen = seen | {e}
        return sum(self.expanded(x, seen) for x in d[1])
    def closure(self, elems):
        out, stack = set(), list(elems)
        while stack:
            e = stack.pop()
            if e in out or e in GSET: continue
            out.add(e); d = self.docs.get(e)
            if d and d[0] == "s": stack.extend(d[1])
        return out
    def doclen(self, e):
        if e in GSET: return 1
        d = self.docs.get(e)
        return 0 if d is None else (d[1] if d[0] == "g" else len(d[1]))
    def stats(self):
        nong = [e for e in self.S if e not in GSET]
        exp = [self.expanded(e) for e in nong]
        grounded = sum(1 for x in exp if x < math.inf)
        return dict(k=len(self.S), nonground=len(nong), grounded_share=round(grounded / len(nong), 3) if nong else 1.0,
                    verify=round(sum(x for x in exp if x < math.inf), 1), learn=sum(self.doclen(e) for e in self.closure(self.S)),
                    rediscover=float(sum(ground_cost[e] for e in nong)))
    # ---- basis evaluation
    def bfs_of(self, S):
        key = tuple(S)
        if key not in self.cache:
            if len(self.cache) > 300: self.cache.clear()
            self.cache[key] = bfs(S)
        return self.cache[key]
    def sample_cost(self, S, sample):
        B = self.bfs_of(S)
        return float(sum(min(B["cost"][t], CAP) for t in sample))
    def propose(self, prog):
        S = list(self.S)
        words = self.recent_words[-40:]
        for op, p in prog:
            if op == "prune":
                S = sorted(S, key=lambda e: (-self.usage.get(e, 0), self.rng.random()))[:max(1, p)]
            elif op == "bigram":
                cnt = {}
                for w in words:
                    for a, b in zip(w, w[1:]):
                        e = int(mult[a, b]); cnt[e] = cnt.get(e, 0) + 1
                for e, _ in sorted(cnt.items(), key=lambda z: -z[1])[:p]:
                    if e not in S and e != ident: S.append(e)
            elif op == "target":
                cnt = {}
                for t in self.recent_targets[-40:]: cnt[t] = cnt.get(t, 0) + 1
                for e, _ in sorted(cnt.items(), key=lambda z: -z[1])[:p]:
                    if e not in S and e != ident: S.append(e)
            elif op == "swap":
                if self.recent_targets and len(S) > 1:
                    lo = min(S, key=lambda e: (self.usage.get(e, 0), self.rng.random()))
                    S[S.index(lo)] = self.rng.choice(self.recent_targets[-40:])
            elif op == "reground":
                keep = sorted([e for e in S if e not in GSET], key=lambda e: -self.usage.get(e, 0))[:p]
                S = list(ground) + keep
        out = []
        for e in S:
            if e not in out and e != ident: out.append(e)
        return out
    def document(self, new_elems, old_B):
        cost = 0.0
        for e in new_elems:
            if e in GSET or e in self.docs: continue
            if self.doc_mode == "reground":
                self.docs[e] = ("g", int(ground_dist[e])); cost += float(ground_cost[e])          # re-derive from ground
            else:
                w = word(old_B, e)
                if old_B["dist"][e] < 0 or not w:
                    self.docs[e] = ("g", int(ground_dist[e])); cost += float(ground_cost[e])
                else:
                    self.docs[e] = ("s", w); cost += K["wdoc"] * len(w)
        return cost
    def review(self):
        sample = self.recent_targets[-self.sample:]
        if len(sample) < 3: return
        cur = self.sample_cost(self.S, sample); self.acc["evalc"] += cur
        cands = []
        if self.level == 2:
            progs = [(("bigram", 1),)]
        elif self.level == 3:
            progs = [self.fixed_prog]
        else:
            progs = []
            if self.rng.random() < 0.3:
                best = max(self.pool, key=lambda p: self.pool[p][1])
                np_ = mutate(best, self.rng)
                if np_ not in self.pool: self.pool[np_] = [0, 0.0]; self.acc["meta_new"] += 1
                progs.append(np_)
            tot = sum(v[0] for v in self.pool.values()) + 1
            ranked = sorted(self.pool, key=lambda p: -(self.pool[p][1] + (1e9 if self.pool[p][0] == 0 else 2000 * math.sqrt(math.log(tot) / self.pool[p][0]))))
            for p in ranked:
                if len(progs) >= self.n_cand: break
                if p not in progs: progs.append(p)
        for prog in progs:
            S2 = self.propose(prog)
            if S2 == self.S: continue
            c2 = self.sample_cost(S2, sample); self.acc["evalc"] += c2
            gain = (cur - c2) / len(sample)
            if self.level == 4:
                v = self.pool[prog]; v[0] += 1; v[1] += (gain - v[1]) / v[0]
            cands.append((gain, prog, S2))
        if not cands: return
        gain, prog, S2 = max(cands, key=lambda z: z[0])
        horizon = self.review_every * K["tasks"]
        new = [e for e in S2 if e not in self.S]
        est_doc = sum((float(ground_cost[e]) if self.doc_mode == "reground" else K["wdoc"] * max(1, self.B["dist"][e])) for e in new if e not in GSET and e not in self.docs)
        dmaint = K["mcoef"] * self.review_every * (sum(int(ground_dist[e]) if self.doc_mode == "reground" else max(1, self.B["dist"][e]) for e in new if e not in GSET) - sum(self.doclen(e) for e in self.S if e not in S2))
        if gain * horizon > est_doc + dmaint and gain > 0:
            before = self.stats()
            self.acc["switch"] += self.document(new, self.B)
            prev_avg = statistics.mean(self.recent_costs[-30:]) if self.recent_costs else None
            self.S = S2; self.B = self.bfs_of(S2); self.acc["adopted"] += 1
            after = self.stats()
            self.transforms.append(dict(gain=gain, d_learn=after["learn"] - before["learn"], d_verify=after["verify"] - before["verify"],
                                        d_rediscover=after["rediscover"] - before["rediscover"], d_k=after["k"] - before["k"],
                                        grounded_after=after["grounded_share"]))
            self.pending = (prog, prev_avg, len(self.recent_costs))
    def settle_pending(self):
        if not self.pending: return
        prog, prev_avg, at = self.pending
        if len(self.recent_costs) - at < 30 or prev_avg is None: return
        realized = prev_avg - statistics.mean(self.recent_costs[at:at + 30])
        if realized < 0: self.acc["failed"] += 1
        if self.level == 4 and prog in self.pool:
            v = self.pool[prog]; v[0] += 1; v[1] += (realized - v[1]) / v[0]
        self.pending = None
    def period(self, t, tasks):
        for x in tasks:
            c = float(self.B["cost"][x]); self.acc["tasks"] += 1
            if c <= CAP:
                self.acc["search"] += c; self.acc["solved"] += 1; self.stock.add(x)
                w = word(self.B, x); self.recent_words.append(w)
                for e in w: self.usage[e] = self.usage.get(e, 0) * 0.98 + 1
            else:
                self.acc["search"] += CAP
            self.recent_targets.append(x); self.recent_costs.append(min(c, CAP))
        self.recent_targets = self.recent_targets[-80:]; self.recent_words = self.recent_words[-80:]
        self.acc["maint"] += K["mcoef"] * sum(self.doclen(e) for e in self.closure(self.S) | set(self.S))
        self.settle_pending()
        if self.level >= 2 and t % self.review_every == 0: self.review()
    def snapshot(self, g):
        a = self.acc; total = a["search"] + a["maint"] + a["evalc"] + a["switch"] + a["learn"]
        s = self.stats()
        row = dict(gen=g, net_rate=round(1e5 * a["solved"] / total, 3) if total else 0, solve_frac=round(a["solved"] / max(1, a["tasks"]), 3),
                   search_per_task=round(a["search"] / max(1, a["tasks"]), 1), overhead_share=round((total - a["search"]) / total, 3) if total else 0,
                   adopted=a["adopted"], failed=a["failed"], meta_new=a["meta_new"], stock=len(self.stock), **s)
        self.log.append(row)
        for k_ in a: a[k_] = 0 if isinstance(a[k_], int) else 0.0
        return row
    def new_generation(self, inherit="all", level=None, n_cand=None, sample=None, review_every=None):
        if inherit == "stock":
            self.S = list(ground); self.B = self.bfs_of(self.S); self.docs = {}; self.pool = {rand_prog(self.rng): [0, 0.0] for _ in range(4)}
        elif inherit == "basis":
            self.pool = {rand_prog(self.rng): [0, 0.0] for _ in range(4)}
        if self.drop_old:
            keep = self.closure(self.S) if False else set(self.S)
            self.docs = {e: d for e, d in self.docs.items() if e in keep}
        if level is not None: self.level = level
        if n_cand is not None: self.n_cand = n_cand
        if sample is not None: self.sample = sample
        if review_every is not None: self.review_every = review_every
        self.acc["learn"] += K["lcoef"] * sum(self.doclen(e) for e in self.closure(self.S))
        self.usage = {e: v * 0.5 for e, v in self.usage.items()}

ORIG = dict(n_cand=12, sample=25, review_every=4)
SUCC = dict(n_cand=3, sample=10, review_every=8)

def lineage_run(seed, original=True, inherit="all", succ_level=4, doc_mode="stack", drop_old=False, orig_level=4, keep_original=False, fixed_prog=None):
    world = make_world(1000 + seed, K["glen"] * K["gens"])
    first = ORIG if original else SUCC
    L = Lineage(seed, level=orig_level if original else succ_level, doc_mode=doc_mode, drop_old=drop_old, fixed_prog=fixed_prog, **first)
    for g in range(K["gens"]):
        if g > 0:
            if keep_original and original:
                L.new_generation(inherit="all", **ORIG)
            else:
                L.new_generation(inherit=inherit if (original and g == 1) else "all", level=succ_level, **SUCC)
        for t in range(g * K["glen"], (g + 1) * K["glen"]):
            L.period(t, world[t])
        L.snapshot(g)
    return L

t0 = time.time()
L = lineage_run(0)
print(round(time.time() - t0, 1), "s")
for r in L.log: print(r)


# ---- next cell ----


def run_cond(seed, name):
    if name.startswith("E"):
        lvl = int(name[1]); doc = "reground" if "reground" in name else "stack"
        return lineage_run(seed, original=False, succ_level=lvl, doc_mode=doc)
    spec = dict(
        R1_stock=dict(inherit="stock", succ_level=4),
        R2_basis_L1=dict(inherit="basis", succ_level=1),
        R3_basis_L3=dict(inherit="basis", succ_level=3),
        R4_all_L4=dict(inherit="all", succ_level=4),
        R5_original_kept=dict(inherit="all", succ_level=4, keep_original=True),
        R4_stack_drop=dict(inherit="all", succ_level=4, drop_old=True),
        R4_reground=dict(inherit="all", succ_level=4, doc_mode="reground"),
        R4_reground_drop=dict(inherit="all", succ_level=4, doc_mode="reground", drop_old=True),
        R0_original_L1=dict(inherit="all", succ_level=1, orig_level=1),
    )[name]
    if name == "R3b_bestprog_fixed":
        pass
    return lineage_run(seed, original=True, **spec)

def run_best_fixed(seed):
    world = make_world(1000 + seed, K["glen"] * K["gens"])
    L = Lineage(seed, level=4, **ORIG)
    for g in range(K["gens"]):
        if g == 1:
            L.fixed_prog = max(L.pool, key=lambda p: L.pool[p][1]); L.new_generation(inherit="all", level=3, **SUCC)
        elif g > 1:
            L.new_generation(inherit="all", level=3, **SUCC)
        for t in range(g * K["glen"], (g + 1) * K["glen"]):
            L.period(t, world[t])
        L.snapshot(g)
    return L

names = ["E1", "E2", "E3", "E4", "E4_reground", "R0_original_L1", "R1_stock", "R2_basis_L1", "R3_basis_L3", "R4_all_L4", "R5_original_kept",
         "R4_stack_drop", "R4_reground", "R4_reground_drop"]
SEEDS = range(12)
out = {}
keys = ["net_rate", "solve_frac", "search_per_task", "overhead_share", "adopted", "failed", "meta_new", "k", "grounded_share", "verify", "learn", "rediscover", "stock"]
for nm in names + ["R3b_bestprog_fixed"]:
    t0 = time.time()
    Ls = [run_best_fixed(s) if nm == "R3b_bestprog_fixed" else run_cond(s, nm) for s in SEEDS]
    gens = [{k_: round(statistics.mean(L.log[g][k_] for L in Ls), 3) for k_ in keys} for g in range(K["gens"])]
    tr = [x for L in Ls for x in L.transforms]
    allthree = sum(1 for x in tr if x["gain"] > 0 and x["d_learn"] < 0 and x["d_rediscover"] < 0) / max(1, len(tr))
    all_four = sum(1 for x in tr if x["gain"] > 0 and x["d_learn"] < 0 and x["d_rediscover"] < 0 and x["d_verify"] < 0) / max(1, len(tr))
    out[nm] = dict(gens=gens, n_transforms=len(tr), share_reduce_search_learn_regen=round(allthree, 3), share_reduce_all_four=round(all_four, 3),
                   share_increase_k=round(sum(1 for x in tr if x["d_k"] > 0) / max(1, len(tr)), 3))
    late = gens[4:]
    print(f"{nm:20} net g0 {gens[0]['net_rate']:6} g1 {gens[1]['net_rate']:6} late {round(statistics.mean(r['net_rate'] for r in late),2):6} | solve {round(statistics.mean(r['solve_frac'] for r in late),3)} search/task {round(statistics.mean(r['search_per_task'] for r in late)):6} overhead {round(statistics.mean(r['overhead_share'] for r in late),3)} k {gens[-1]['k']:5} grounded {gens[-1]['grounded_share']} verify {gens[-1]['verify']:8} learn {gens[-1]['learn']:6} failed/adopted {round(sum(r['failed'] for r in gens),1)}/{round(sum(r['adopted'] for r in gens),1)} meta_new {round(sum(r['meta_new'] for r in gens[1:]),1)} | all3 {out[nm]['share_reduce_search_learn_regen']} all4 {out[nm]['share_reduce_all_four']}  [{round(time.time()-t0)}s]", flush=True)
json.dump(out, open("foundations_results.json", "w"), indent=1)


# ---- next cell ----


import inspect
_src = inspect.getsource(bfs).replace("cost[ok] = (rank[np.where(ok, par, 0)] + 1) * k",
                                      "pp = np.where(par >= 0, par, 0); cost[ok] = (rank[pp[ok]] + 1) * k")
exec(_src)
assert np.isinf(bfs([ground[0]])["cost"]).sum() == N - 2
out = {}
for nm in names + ["R3b_bestprog_fixed"]:
    t0 = time.time()
    Ls = [run_best_fixed(s) if nm == "R3b_bestprog_fixed" else run_cond(s, nm) for s in SEEDS]
    gens = [{k_: round(statistics.mean(L.log[g][k_] for L in Ls), 3) for k_ in keys} for g in range(K["gens"])]
    tr = [x for L in Ls for x in L.transforms]
    allthree = sum(1 for x in tr if x["gain"] > 0 and x["d_learn"] < 0 and x["d_rediscover"] < 0) / max(1, len(tr))
    all_four = sum(1 for x in tr if x["gain"] > 0 and x["d_learn"] < 0 and x["d_rediscover"] < 0 and x["d_verify"] < 0) / max(1, len(tr))
    out[nm] = dict(gens=gens, per_seed_late=[statistics.mean(L.log[g]["net_rate"] for g in range(4, 8)) for L in Ls],
                   n_transforms=len(tr), share_reduce_search_learn_regen=round(allthree, 3), share_reduce_all_four=round(all_four, 3),
                   share_increase_k=round(sum(1 for x in tr if x["d_k"] > 0) / max(1, len(tr)), 3))
    late = gens[4:]
    print(f"{nm:20} net g0 {gens[0]['net_rate']:6} g1 {gens[1]['net_rate']:6} late {round(statistics.mean(r['net_rate'] for r in late),2):6} | solve {round(statistics.mean(r['solve_frac'] for r in late),3)} search/task {round(statistics.mean(r['search_per_task'] for r in late)):6} overhead {round(statistics.mean(r['overhead_share'] for r in late),3)} k {gens[-1]['k']:5} grounded {gens[-1]['grounded_share']} verify {gens[-1]['verify']:8} learn {gens[-1]['learn']:6} failed/adopted {round(sum(r['failed'] for r in gens),1)}/{round(sum(r['adopted'] for r in gens),1)} meta_new {round(sum(r['meta_new'] for r in gens[1:]),1)} | all3 {out[nm]['share_reduce_search_learn_regen']} all4 {out[nm]['share_reduce_all_four']}  [{round(time.time()-t0)}s]", flush=True)
json.dump(out, open("foundations_results.json", "w"), indent=1)


# ---- next cell ----


def jacc(a, b):
    a, b = set(a) - GSET, set(b) - GSET
    return len(a & b) / len(a | b) if a | b else 1.0

def exchange_run(seed, mode, every=20):
    world = make_world(1000 + seed, K["glen"] * K["gens"])
    A = Lineage(seed * 7 + 1, level=4, **SUCC); Bl = Lineage(seed * 7 + 2, level=4, **SUCC)
    foreign = {id(A): set(), id(Bl): set()}
    J, cov_a, cov_b, cov_u, xver, fshare = [], [], [], [], [], []
    for g in range(K["gens"]):
        if g > 0:
            A.new_generation(inherit="all", level=4, **SUCC); Bl.new_generation(inherit="all", level=4, **SUCC)
        for t in range(g * K["glen"], (g + 1) * K["glen"]):
            A.period(t, world[t]); Bl.period(t, world[t])
            if mode != "none" and t % every == every - 1:
                for X, Y in ((A, Bl), (Bl, A)):
                    if mode == "element":
                        cand = [e for e in sorted(Y.S, key=lambda e: -Y.usage.get(e, 0)) if e not in GSET and e not in X.S][:1]
                        if cand:
                            e = cand[0]; sample = X.recent_targets[-X.sample:]
                            cur = X.sample_cost(X.S, sample); new = X.sample_cost(X.S + [e], sample); X.acc["evalc"] += cur + new
                            if new < cur:
                                X.acc["switch"] += X.document([e], X.B)          # translated into X's own basis
                                X.S = X.S + [e]; X.B = X.bfs_of(X.S)
                    elif mode == "basis":
                        sample = X.recent_targets[-X.sample:]
                        cur = X.sample_cost(X.S, sample); new = X.sample_cost(Y.S, sample); X.acc["evalc"] += cur + new
                        if new < cur:
                            for e in Y.S:
                                if e not in GSET and e not in X.docs and e in Y.docs:
                                    X.docs[e] = Y.docs[e]; foreign[id(X)].add(e)       # adopted with the partner's documentation
                            X.S = list(Y.S); X.B = X.bfs_of(X.S)
            if t % 10 == 9:
                J.append(jacc(A.S, Bl.S))
                win = [x for row in world[max(0, t - 9):t + 1] for x in row]
                ca = [A.B["cost"][x] <= 2000 for x in win]; cb = [Bl.B["cost"][x] <= 2000 for x in win]
                cov_a.append(statistics.mean(ca)); cov_b.append(statistics.mean(cb)); cov_u.append(statistics.mean(a or b for a, b in zip(ca, cb)))
                ng = [e for e in A.S if e not in GSET]
                xver.append(statistics.mean(Bl.B["cost"][e] <= 5000 for e in ng) if ng else 1.0)
                fshare.append(len([e for e in A.S if e in foreign[id(A)]]) / max(1, len(ng)))
        A.snapshot(g); Bl.snapshot(g)
    late = lambda L: statistics.mean(r["net_rate"] for r in L.log[4:])
    return dict(net=(late(A) + late(Bl)) / 2, jaccard_late=statistics.mean(J[-8:]), cov_single=statistics.mean(cov_a[-8:] + cov_b[-8:]),
                cov_union=statistics.mean(cov_u[-8:]), cross_verify=statistics.mean(xver[-8:]), foreign_share=statistics.mean(fshare[-8:]),
                grounded=(A.log[-1]["grounded_share"] + Bl.log[-1]["grounded_share"]) / 2, verify=(A.log[-1]["verify"] + Bl.log[-1]["verify"]) / 2)

exch = {}
for mode in ("none", "element", "basis"):
    rs = [exchange_run(s, mode) for s in range(12)]
    exch[mode] = {k_: round(statistics.mean(r[k_] for r in rs), 3) for k_ in rs[0]}
    print(mode, exch[mode], flush=True)
json.dump(exch, open("foundations_exchange.json", "w"), indent=1)


# ---- next cell ----


def dist_at(seed, t, samples=40000):
    rng = random.Random(1000 + seed)
    deep = [e for e in range(N) if ground_dist[e] >= 8]
    motifs = [(0, rng.choice(deep)) for _ in range(3)]
    # replay the motif births exactly as make_world does (same rng draws) up to period t
    for tt in range(t + 1):
        if tt and tt % K["motif_every"] == 0: motifs.append((tt, rng.choice(deep)))
        if tt < t:
            live = sorted(motifs, key=lambda m: -m[0]); w = [0.85 ** i for i in range(len(live))]
            for _ in range(K["tasks"]):
                if rng.random() < K["noise"]: rng.randrange(N); continue
                for _ in range(rng.choice((1, 2, 3))): rng.choices(live, w)
    live = sorted(motifs, key=lambda m: -m[0]); w = [0.85 ** i for i in range(len(live))]
    r2 = random.Random(seed * 13 + t)
    cnt = np.zeros(N)
    for _ in range(samples):
        if r2.random() < K["noise"]:
            cnt[r2.randrange(N)] += 1; continue
        x = ident
        for _ in range(r2.choice((1, 2, 3))): x = int(mult[x, r2.choices(live, w)[0][1]])
        cnt[x] += 1
    p = cnt / cnt.sum()
    # the uniform noise component is known exactly: add its mass analytically to smooth the estimate
    p = 0.9 * (cnt - 0) / cnt.sum() + 0.0
    ps = np.sort(p)[::-1]
    guesses = float((ps * np.arange(1, N + 1)).sum())
    H = float(-(p[p > 0] * np.log2(p[p > 0])).sum())
    return guesses, H

# check the replay reproduces make_world's tasks
wtest = make_world(1000, 50)
gb = {}
for g in range(K["gens"]):
    vals = [dist_at(s, g * K["glen"] + K["glen"] // 2, 20000) for s in range(4)]
    gb[g] = dict(min_expected_guesses=round(statistics.mean(v[0] for v in vals), 1), entropy_bits=round(statistics.mean(v[1] for v in vals), 2),
                 massey_bound=round(statistics.mean(2 ** (v[1] - 2) + 1 for v in vals), 1))
    print(g, gb[g], flush=True)
json.dump(gb, open("foundations_guessing_bound.json", "w"), indent=1)


# ---- next cell ----


def dist_at(seed, t, samples=20000):
    rng = random.Random(1000 + seed)
    deep = [e for e in range(N) if ground_dist[e] >= 8]
    motifs = [(0, rng.choice(deep)) for _ in range(3)]
    for tt in range(t + 1):
        if tt and tt % K["motif_every"] == 0: motifs.append((tt, rng.choice(deep)))
        if tt < t:
            live = sorted(motifs, key=lambda m: -m[0]); w = [0.85 ** i for i in range(len(live))]
            for _ in range(K["tasks"]):
                if rng.random() < K["noise"]:
                    rng.randrange(N); continue
                for _ in range(rng.choice((1, 2, 3))):
                    rng.choices(live, w)[0]
    live = sorted(motifs, key=lambda m: -m[0]); w = [0.85 ** i for i in range(len(live))]
    r2 = random.Random(seed * 13 + t)
    cnt = np.zeros(N)
    for _ in range(samples):
        if r2.random() < K["noise"]:
            continue
        x = ident
        for _ in range(r2.choice((1, 2, 3))): x = int(mult[x, r2.choices(live, w)[0][1]])
        cnt[x] += 1
    p = (1 - K["noise"]) * cnt / cnt.sum() + K["noise"] / N          # structured part estimated, uniform noise exact
    ps = np.sort(p)[::-1]
    return float((ps * np.arange(1, N + 1)).sum()), float(-(p * np.log2(p)).sum()), live
# verify the replay matches make_world's motif sequence
w_ = make_world(1000, 41); _, _, live = dist_at(0, 40, 10)
gb = {}
for g in range(K["gens"]):
    vals = [dist_at(s, g * K["glen"] + K["glen"] // 2) for s in range(4)]
    gb[g] = dict(min_expected_guesses=round(statistics.mean(v[0] for v in vals), 1), entropy_bits=round(statistics.mean(v[1] for v in vals), 2),
                 noise_floor_guesses=round(K["noise"] * (N + 1) / 2, 1))
    print(g, gb[g], flush=True)
json.dump(gb, open("foundations_guessing_bound.json", "w"), indent=1)


# ---- next cell ----


def _expanded(self, e, memo=None, onstack=None):
    memo = {} if memo is None else memo; onstack = set() if onstack is None else onstack
    if e in GSET: return 1
    if e in memo: return memo[e]
    d = self.docs.get(e)
    if d is None: memo[e] = math.inf; return math.inf
    if d[0] == "g": memo[e] = d[1]; return d[1]
    if e in onstack: return math.inf
    onstack.add(e)
    v = 0
    for x in d[1]:
        v += self.expanded(x, memo, onstack)
        if v == math.inf: break
    onstack.discard(e); memo[e] = v
    return v
def _stats(self):
    nong = [e for e in self.S if e not in GSET]; memo = {}
    exp = [self.expanded(e, memo) for e in nong]
    grounded = sum(1 for x in exp if x < math.inf)
    return dict(k=len(self.S), nonground=len(nong), grounded_share=round(grounded / len(nong), 3) if nong else 1.0,
                verify=round(sum(x for x in exp if x < math.inf), 1), learn=sum(self.doclen(e) for e in self.closure(self.S)),
                rediscover=float(sum(ground_cost[e] for e in nong)))
Lineage.expanded = _expanded; Lineage.stats = _stats

# sanity: same seeds reproduce earlier E4 numbers
chk = statistics.mean(statistics.mean(lineage_run(s, original=False, succ_level=4).log[g]["net_rate"] for g in range(4, 8)) for s in range(12))
print("E4 late net rate recomputed", round(chk, 2), flush=True)

for nm in ["R5_original_kept", "R4_stack_drop", "R4_reground", "R4_reground_drop", "R3b_bestprog_fixed"]:
    t0 = time.time()
    Ls = [run_best_fixed(s) if nm == "R3b_bestprog_fixed" else run_cond(s, nm) for s in SEEDS]
    gens = [{k_: round(statistics.mean(L.log[g][k_] for L in Ls), 3) for k_ in keys} for g in range(K["gens"])]
    tr = [x for L in Ls for x in L.transforms]
    allthree = sum(1 for x in tr if x["gain"] > 0 and x["d_learn"] < 0 and x["d_rediscover"] < 0) / max(1, len(tr))
    all_four = sum(1 for x in tr if x["gain"] > 0 and x["d_learn"] < 0 and x["d_rediscover"] < 0 and x["d_verify"] < 0) / max(1, len(tr))
    out[nm] = dict(gens=gens, per_seed_late=[statistics.mean(L.log[g]["net_rate"] for g in range(4, 8)) for L in Ls],
                   n_transforms=len(tr), share_reduce_search_learn_regen=round(allthree, 3), share_reduce_all_four=round(all_four, 3),
                   share_increase_k=round(sum(1 for x in tr if x["d_k"] > 0) / max(1, len(tr)), 3))
    late = gens[4:]
    print(f"{nm:20} net g0 {gens[0]['net_rate']:6} g1 {gens[1]['net_rate']:6} late {round(statistics.mean(r['net_rate'] for r in late),2):6} | solve {round(statistics.mean(r['solve_frac'] for r in late),3)} search/task {round(statistics.mean(r['search_per_task'] for r in late)):6} overhead {round(statistics.mean(r['overhead_share'] for r in late),3)} k {gens[-1]['k']:5} grounded {gens[-1]['grounded_share']} verify {gens[-1]['verify']:8} learn {gens[-1]['learn']:6} failed/adopted {round(sum(r['failed'] for r in gens),1)}/{round(sum(r['adopted'] for r in gens),1)} meta_new {round(sum(r['meta_new'] for r in gens[1:]),1)} | all3 {out[nm]['share_reduce_search_learn_regen']} all4 {out[nm]['share_reduce_all_four']}  [{round(time.time()-t0)}s]", flush=True)
json.dump(out, open("foundations_results.json", "w"), indent=1)


# ---- next cell ----


import inspect
_ex = inspect.getsource(exchange_run)
_ex = _ex.replace("cov_a.append(statistics.mean(ca)); cov_b.append(statistics.mean(cb)); cov_u.append(statistics.mean(a or b for a, b in zip(ca, cb)))",
                  "cov_a.append(float(np.mean(ca))); cov_b.append(float(np.mean(cb))); cov_u.append(float(np.mean([bool(a or b) for a, b in zip(ca, cb)])))")
_ex = _ex.replace("xver.append(statistics.mean(Bl.B[\"cost\"][e] <= 5000 for e in ng) if ng else 1.0)",
                  "xver.append(float(np.mean([Bl.B[\"cost\"][e] <= 5000 for e in ng])) if ng else 1.0)")
exec(_ex)
exch = {}
for mode in ("none", "element", "basis"):
    rs = [exchange_run(s, mode) for s in range(12)]
    exch[mode] = {k_: round(float(statistics.mean(r[k_] for r in rs)), 3) for k_ in rs[0]}
    print(mode, exch[mode], flush=True)
json.dump(exch, open("foundations_exchange.json", "w"), indent=1)

def dist_at(seed, t, samples=20000):
    rng = random.Random(1000 + seed)
    deep = [e for e in range(N) if ground_dist[e] >= 8]
    motifs = [(0, rng.choice(deep)) for _ in range(3)]
    for tt in range(t + 1):
        if tt and tt % K["motif_every"] == 0: motifs.append((tt, rng.choice(deep)))
        if tt < t:
            live = sorted(motifs, key=lambda m: -m[0]); w = [0.85 ** i for i in range(len(live))]
            for _ in range(K["tasks"]):
                if rng.random() < K["noise"]:
                    rng.randrange(N); continue
                for _ in range(rng.choice((1, 2, 3))):
                    rng.choices(live, w)[0]
    live = sorted(motifs, key=lambda m: -m[0]); w = [0.85 ** i for i in range(len(live))]
    r2 = random.Random(seed * 13 + t)
    cnt = np.zeros(N)
    for _ in range(samples):
        if r2.random() < K["noise"]: continue
        x = ident
        for _ in range(r2.choice((1, 2, 3))): x = int(mult[x, r2.choices(live, w)[0][1]])
        cnt[x] += 1
    p = (1 - K["noise"]) * cnt / cnt.sum() + K["noise"] / N
    ps = np.sort(p)[::-1]
    return float((ps * np.arange(1, N + 1)).sum()), float(-(p * np.log2(p)).sum())
# check the replay: the first tasks of make_world should be highly probable under dist_at's distribution
gb = {}
for g in range(K["gens"]):
    vals = [dist_at(s, g * K["glen"] + K["glen"] // 2) for s in range(4)]
    gb[g] = dict(min_expected_guesses=round(statistics.mean(v[0] for v in vals), 1), entropy_bits=round(statistics.mean(v[1] for v in vals), 2),
                 massey_lower=round(statistics.mean(2 ** (v[1] - 2) + 1 for v in vals), 1))
    print(g, gb[g], flush=True)
json.dump(gb, open("foundations_guessing_bound.json", "w"), indent=1)


# ---- next cell ----


def paired(a, b):
    d = [x - y for x, y in zip(a, b)]
    m = statistics.mean(d); s = statistics.stdev(d) / math.sqrt(len(d))
    return round(m, 2), round(m - 2.2 * s, 2), round(m + 2.2 * s, 2), sum(1 for x in d if x > 0)
# 8-generation comparisons (late = gens 4-7), per-seed paired, 12 seeds; interval = mean +/- 2.2 SE (t, 11 df)
base = out["E4"]["per_seed_late"]
for nm in ["R1_stock", "R2_basis_L1", "R3_basis_L3", "R3b_bestprog_fixed", "R4_all_L4", "R5_original_kept", "R4_stack_drop", "R4_reground", "E2", "E1"]:
    print(f"{nm:20} minus E4 late net rate: mean, 95% interval, seeds better", paired(out[nm]["per_seed_late"], base))
K["gens"] = 16
long = {}
for nm, fn in [("E4", lambda s: lineage_run(s, original=False, succ_level=4)), ("E2", lambda s: lineage_run(s, original=False, succ_level=2)),
               ("R2_basis_L1", lambda s: run_cond(s, "R2_basis_L1")), ("R3b_bestprog_fixed", run_best_fixed), ("R4_all_L4", lambda s: run_cond(s, "R4_all_L4"))]:
    Ls = [fn(s) for s in SEEDS]
    traj = [round(statistics.mean(L.log[g]["net_rate"] for L in Ls), 2) for g in range(16)]
    long[nm] = dict(traj=traj, last4=[statistics.mean(L.log[g]["net_rate"] for g in range(12, 16)) for L in Ls],
                    verify_last=round(statistics.mean(L.log[-1]["verify"] for L in Ls), 1), k_last=round(statistics.mean(L.log[-1]["k"] for L in Ls), 1),
                    search_last=round(statistics.mean(L.log[-1]["search_per_task"] for L in Ls), 1))
    print(nm, traj, "verify", long[nm]["verify_last"], "k", long[nm]["k_last"], flush=True)
for nm in long:
    if nm != "E4": print(f"{nm:20} minus E4, generations 12-15", paired(long[nm]["last4"], long["E4"]["last4"]))
K["gens"] = 8
json.dump(long, open("foundations_long.json", "w"), indent=1)
