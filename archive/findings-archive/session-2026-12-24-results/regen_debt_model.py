import random, math, statistics

C = {'B': 40.0, 'c_build': 2.0, 'c_create': 1.0, 'm_doc': 0.5, 'c_teach': 0.3, 'c_tr': 2.0, 'c_rev': 3.0, 'c_abs': 3.0, 'c_drill': 0.2, 'eps': 0.01, 'delta': 0.02, 'eta': 0.1, 'alive': 0.2, 'f_maint': 0.45, 'f_teach': 0.1, 'f_tr': 0.1, 'lam0': 4.0, 'p_abs': 0.02, 'p_meta': 0.01, 'u': 0.005, 'tool_every': 25, 'h_fast': 0.02, 'h_slow': 0.002, 'h_tool': 0.01, 'h_method': 0.03, 'grace': 10}

def run(seed=0, T=400, policy=(), abstractions=True, methods=False, gamma=0.0, gamma_c=0.0, cfg=None, record=20):
    P = dict(C); P.update(cfg or {})
    pol = set(policy)               # 'bootstrap', 'drills', 'translate', 'teach'
    rng = random.Random(seed)
    caps, recipes, docs, conc, fams = {}, {}, {}, {}, {}
    nid = [0]
    def new(d):
        nid[0] += 1; d[nid[0]] = None; return nid[0]
    def concept():
        c = new(conc); conc[c] = 1.0; return c
    def doc(vocab):
        d = new(docs); docs[d] = dict(q=1.0, vocab=frozenset(vocab)); return d
    def recipe(cap, inputs, d):
        r = new(recipes); recipes[r] = dict(cap=cap, inputs=frozenset(inputs), doc=d); caps[cap]["recipes"].append(r); return r
    def cap(fam, h, prereqs, kind="cap"):
        c = new(caps)
        caps[c] = dict(fam=fam, h=h, working=True, lost=False, broken_since=None, recipes=[], prereqs=list(prereqs), t=t, kind=kind)
        if fam is not None: fams[fam]["members"].add(c)
        return c
    def alive(v): return conc.get(v, 0) > P["alive"]
    def readable(d): return docs[d]["q"] > 0.5 and all(alive(v) for v in docs[d]["vocab"])
    def use(d):
        for v in docs[d]["vocab"]: conc[v] = min(1.0, conc[v] + P["eta"])
    t = 0
    base_concepts = [concept() for _ in range(4)]
    def newfam():
        f = new(fams); fams[f] = dict(members=set(), abs=None, shared=None); return f
    F0 = [newfam() for _ in range(3)]
    # ground: base capabilities and the first toolchain, buildable from nothing
    base = []
    for i in range(6):
        c = cap(F0[i % 3], P["h_slow"], [], "base"); recipe(c, [], doc(rng.sample(base_concepts, 2))); base.append(c)
    tool = cap(None, P["h_tool"], [], "tool"); recipe(tool, [], doc(rng.sample(base_concepts, 2)))
    tools = [tool]
    method_caps = []
    stats = dict(lost_slow=0, lost_fast=0, created=0, lost=0, lost_vocab=0, revived=0, rev_fail=0, translations=0, abstractions=0, methods=0,
                 creation_hist=[], spend_hist=[])
    series = []
    G_last = set()
    def glob():
        G = set(); just = {}
        changed = True
        while changed:
            changed = False
            for c, x in caps.items():
                if c in G or x["lost"]: continue
                for r in x["recipes"]:
                    R = recipes[r]
                    if R["inputs"] <= G and readable(R["doc"]):
                        G.add(c); just[c] = r; changed = True; break
        return G, just
    for t in range(1, T + 1):
        budget = P["B"]; spend = dict(rebuild=0.0, maint=0.0, teach=0.0, tr=0.0, drill=0.0, create=0.0, abs=0.0)
        for v in conc: conc[v] *= (1 - P["delta"])
        for d in docs.values(): d["q"] = max(0.0, d["q"] - P["eps"])
        working = [c for c, x in caps.items() if x["working"] and not x["lost"]]
        # dependents (importance)
        dep = {}
        for c in working:
            for r in caps[c]["recipes"][-1:]:
                for i in recipes[r]["inputs"]:
                    dep[i] = dep.get(i, 0) + 1
        # obsolescence
        for c in working:
            if rng.random() < caps[c]["h"]:
                caps[c]["working"] = False; caps[c]["broken_since"] = t
        # rebuild broken, most depended-on first
        broken = sorted([c for c, x in caps.items() if not x["working"] and not x["lost"]], key=lambda c: -dep.get(c, 0))
        for c in broken:
            x = caps[c]
            if budget < P["c_build"]: break
            ok = None
            for r in reversed(x["recipes"]):
                R = recipes[r]
                if readable(R["doc"]) and all(caps[i]["working"] and not caps[i]["lost"] for i in R["inputs"]):
                    ok = r; break
            if ok is None:
                # try to revive a dead concept from bilingual documents
                dead = set()
                for r in x["recipes"]:
                    R = recipes[r]
                    if docs[R["doc"]]["q"] > 0.5 and all(caps[i]["working"] for i in R["inputs"]):
                        dead |= {v for v in docs[R["doc"]]["vocab"] if not alive(v)}
                if dead and budget >= P["c_rev"]:
                    v = next(iter(dead)); budget -= P["c_rev"]; spend["rebuild"] += P["c_rev"]
                    nbi = sum(1 for d in docs.values() if v in d["vocab"] and d["q"] > 0.5 and any(alive(w) for w in d["vocab"] if w != v))
                    if rng.random() < 1 - math.exp(-0.15 * nbi):
                        conc[v] = 0.5; stats["revived"] += 1
                    else:
                        stats["rev_fail"] += 1
                if t - x["broken_since"] > P["grace"]:
                    x["lost"] = True; stats["lost"] += 1; stats["lost_slow" if x["h"] <= P["h_slow"] else "lost_fast"] += 1
                    if any(docs[recipes[r]["doc"]]["q"] > 0.5 and not all(alive(v) for v in docs[recipes[r]["doc"]]["vocab"]) for r in x["recipes"]):
                        stats["lost_vocab"] += 1
                continue
            budget -= P["c_build"]; spend["rebuild"] += P["c_build"]
            x["working"] = True; x["broken_since"] = None; use(recipes[ok]["doc"]); docs[recipes[ok]["doc"]]["q"] = 1.0
        working = [c for c, x in caps.items() if x["working"] and not x["lost"]]
        # maintenance of documents
        cap_m = P["f_maint"] * P["B"]
        targets = []
        for c in working:
            rs = caps[c]["recipes"]
            if not rs: continue
            targets.append((dep.get(c, 0) + 1, rs[-1]))
            if "bootstrap" in pol and len(rs) > 1: targets.append((dep.get(c, 0) + 1, rs[0]))
        seen = set()
        for imp, r in sorted(targets, key=lambda z: -z[0]):
            d = recipes[r]["doc"]
            if d in seen: continue
            seen.add(d)
            if spend["maint"] + P["m_doc"] > cap_m or budget < P["m_doc"]: break
            if docs[d]["q"] < 0.95 and docs[d]["q"] > 0.3 and all(alive(v) for v in docs[d]["vocab"]):
                budget -= P["m_doc"]; spend["maint"] += P["m_doc"]; docs[d]["q"] = 1.0; use(d)
        # teaching of the vocabulary that maintained documents need
        if "teach" in pol:
            need = {}
            for d in seen:
                for v in docs[d]["vocab"]:
                    need[v] = need.get(v, 0) + 1
            for v in sorted(need, key=lambda v: conc[v]):
                if conc[v] > 0.5 or spend["teach"] + P["c_teach"] > P["f_teach"] * P["B"] or budget < P["c_teach"]: continue
                if alive(v): conc[v] = min(1.0, conc[v] + 0.2); budget -= P["c_teach"]; spend["teach"] += P["c_teach"]
        # re-expression of documents whose vocabulary is fading
        if "translate" in pol:
            live = sorted([v for v in conc if conc[v] > 0.6], key=lambda v: -v)[:5]
            cand = []
            for c in working:
                for r in caps[c]["recipes"]:
                    cand.append((dep.get(c, 0), recipes[r]["doc"]))
            done_tr = set()
            for _, d in sorted(cand, key=lambda z: -z[0]):
                if d in done_tr: continue
                done_tr.add(d)
                if spend["tr"] + P["c_tr"] > P["f_tr"] * P["B"] or budget < P["c_tr"]: break
                if live and any(conc[v] < 0.4 for v in docs[d]["vocab"]) and all(alive(v) for v in docs[d]["vocab"]):
                    docs[d]["vocab"] = frozenset(rng.sample(live, min(2, len(live)))); docs[d]["q"] = 1.0
                    budget -= P["c_tr"]; spend["tr"] += P["c_tr"]; stats["translations"] += 1
        # drills: rebuild a few bootstrap paths from ground, exercising their vocabulary
        if "drills" in pol and t % 10 == 0:
            G, just = glob()
            for c in rng.sample(sorted(G), min(5, len(G))):
                stack = [c]; vis = set()
                while stack and budget >= P["c_drill"]:
                    y = stack.pop()
                    if y in vis or y not in just: continue
                    vis.add(y); r = just[y]; use(recipes[r]["doc"]); budget -= P["c_drill"]; spend["drill"] += P["c_drill"]
                    stack.extend(recipes[r]["inputs"])
        # upgrades: re-made with the current toolchain; the old recipe is dropped unless 'bootstrap'
        cur_tool = tools[-1]
        for c in working:
            if rng.random() < P["u"]:
                x = caps[c]
                ins = ({fams[x["fam"]]["abs"]} if x["fam"] is not None and fams[x["fam"]]["abs"] and x["kind"] == "cap" else set(x["prereqs"])) | {cur_tool}
                live = sorted([v for v in conc if alive(v)], key=lambda v: -v)[:5]
                r = recipe(c, ins, doc(rng.sample(live, min(2, len(live)))))
                if "bootstrap" not in pol:
                    x["recipes"] = x["recipes"][-1:]
                else:
                    x["recipes"] = [x["recipes"][0], x["recipes"][-1]]
        if t % P["tool_every"] == 0:
            live = sorted([v for v in conc if alive(v)], key=lambda v: -v)[:5]
            nt = cap(None, P["h_tool"], [cur_tool], "tool"); recipe(nt, [cur_tool], doc(rng.sample(live, min(2, len(live))))); tools.append(nt)
        # abstractions (compress knowledge) and methods (compress the generating process)
        nmeth = sum(1 for m in method_caps if caps[m]["working"] and not caps[m]["lost"] and all(alive(v) for v in docs[recipes[caps[m]["recipes"][-1]]["doc"]]["vocab"]))
        if abstractions:
            for f, fd in fams.items():
                wm = [m for m in fd["members"] if caps[m]["working"] and not caps[m]["lost"] and caps[m]["kind"] in ("cap", "base")]
                if fd["abs"] is None and len(wm) >= 4 and budget >= P["c_abs"] and rng.random() < P["p_abs"] * (1 + gamma * nmeth):
                    budget -= P["c_abs"]; spend["abs"] += P["c_abs"]; stats["abstractions"] += 1
                    old_vocab = set()
                    for m in wm: old_vocab |= docs[recipes[caps[m]["recipes"][-1]]["doc"]]["vocab"]
                    a = concept()
                    A = cap(f, P["h_slow"], [], "abs")
                    recipe(A, [tools[-1]], doc(rng.sample(sorted(old_vocab), min(3, len(old_vocab)))))   # the abstraction is defined in the old words
                    fd["abs"] = A; fd["shared"] = doc([a])
                    for m in wm:
                        x = caps[m]
                        r = new(recipes); recipes[r] = dict(cap=m, inputs=frozenset({A, tools[-1]}), doc=fd["shared"])
                        x["recipes"] = ([x["recipes"][0]] if "bootstrap" in pol else []) + [r]
        if methods and rng.random() < P["p_meta"] * (1 + gamma * nmeth):
            live = sorted([v for v in conc if alive(v)], key=lambda v: -v)[:5]
            m = cap(None, P["h_method"], [], "method"); recipe(m, [tools[-1]], doc(rng.sample(live, min(2, len(live))))); method_caps.append(m)
            stats["methods"] += 1
        # creation with whatever budget is left
        if t % 5 == 1 or "bootstrap" in pol and t % 5 == 1:
            G_last, _ = glob()
        lam = P["lam0"] * (1 + gamma_c * nmeth)
        made = 0
        pool = sorted([c for c in working if caps[c]["kind"] in ("cap", "base", "abs")])[-50:]
        for _ in range(int(lam) + (rng.random() < lam - int(lam))):
            if len(pool) < 2: break
            f = rng.choice(list(fams)) if rng.random() > 0.15 else newfam()
            fd = fams[f]
            cost = P["c_create"] * (0.5 if fd["abs"] else 1.0)
            if budget < cost: break
            pre = rng.sample(pool, 2)
            ins = ({fd["abs"]} if fd["abs"] else set(pre)) | {tools[-1]}
            if "bootstrap" in pol and not ins <= G_last: continue
            budget -= cost; spend["create"] += cost
            c = cap(f, P["h_fast"] if rng.random() < 0.5 else P["h_slow"], pre)
            if fd["abs"]:
                r = new(recipes); recipes[r] = dict(cap=c, inputs=frozenset(ins), doc=fd["shared"]); caps[c]["recipes"].append(r)
            else:
                live = sorted([v for v in conc if alive(v)], key=lambda v: -v)[:5]
                recipe(c, ins, doc(rng.sample(live, min(2, len(live)))))
            made += 1; stats["created"] += 1
        stats["creation_hist"].append(made)
        stats["spend_hist"].append(P["B"] - budget - spend["create"])
        if t % record == 0:
            working = [c for c, x in caps.items() if x["working"] and not x["lost"]]
            G, just = glob()
            loc = set()
            for c in working:
                for r in caps[c]["recipes"]:
                    R = recipes[r]
                    if readable(R["doc"]) and all(caps[i]["working"] and not caps[i]["lost"] for i in R["inputs"]):
                        loc.add(c); break
            W = set(working)
            front = sorted(W, key=lambda c: -caps[c]["t"])[:30]
            floors = []
            for c in front:
                if c not in G: continue
                stack, vis = [c], set()
                while stack:
                    y = stack.pop()
                    if y in vis: continue
                    vis.add(y); stack.extend(recipes[just[y]]["inputs"])
                floors.append(len(vis) * P["c_build"])
            series.append(dict(t=t, working=len(W), local=len(loc & W), glob=len(G & W), hidden_debt=len((loc & W) - G),
                               dark=len(W - loc), lost=stats["lost"], lost_vocab=stats["lost_vocab"], lost_slow=stats["lost_slow"], lost_fast=stats["lost_fast"],
                               creation_rate=round(statistics.mean(stats["creation_hist"][-record:]), 2),
                               burden=round(statistics.mean(stats["spend_hist"][-record:]), 2),
                               burden_per_cap=round(statistics.mean(stats["spend_hist"][-record:]) / max(1, len(W)), 4),
                               concepts_alive=sum(1 for v in conc if alive(v)), concepts_dead=sum(1 for v in conc if not alive(v)),
                               front_glob=round(len([c for c in front if c in G]) / max(1, len(front)), 3),
                               floor=round(statistics.mean(floors), 1) if floors else None,
                               abstractions=stats["abstractions"], methods_active=nmeth, revived=stats["revived"],
                               rev_fail=stats["rev_fail"], translations=stats["translations"], tools=len(tools)))
    return series


def summ(seeds=8, **kw):
    ss = [run(seed=s, **kw) for s in range(seeds)]
    out = []
    for i in range(len(ss[0])):
        row = {}
        for k in ss[0][i]:
            vals = [s[i][k] for s in ss if s[i][k] is not None]
            row[k] = round(statistics.mean(vals), 2) if vals else None
        out.append(row)
    return out
