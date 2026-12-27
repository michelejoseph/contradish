"""Independent recomputation of census reliability and identification thresholds. python3 -I v_census.py"""
import json, random, math
from collections import Counter
D = "/home/claude/contradish/research/capability-discovery/"
a = json.load(open(D+"census/census.json")); b = json.load(open(D+"census/census_addendum1.json")); c = json.load(open(D+"census/coder2.json"))
c1 = {}
for u in a["units"] + b["new_units"]: c1[u["id"]] = dict(u)
for k, v in b["q3"].items(): c1[k].update({f: v[f] for f in ("rounds", "cost_discovery", "cost_verification", "cost_storage", "cost_execution", "net_reported")})
c2 = {u["id"]: u for u in c["units"]}
assert set(c1) == set(c2); ids = sorted(c1)
print("units", len(ids))

def agree_kappa_ac1(x, y, q_fixed=None):
    n = len(x); po = sum(i == j for i, j in zip(x, y))/n
    cats = set(x) | set(y); cx, cy = Counter(x), Counter(y)
    pe = sum(cx[k]*cy[k] for k in cats)/n/n
    k = (po-pe)/(1-pe) if pe < 1 else None
    q = q_fixed or len(cats)
    if q < 2: return po, k, None
    pe_g = sum(((cx[k]+cy[k])/(2*n))*(1-(cx[k]+cy[k])/(2*n)) for k in cats)/(q-1)
    return po, k, (po-pe_g)/(1-pe_g)

for f in ["level", "representation", "transformation", "reuse"]:
    x = [str(c1[i][f]) for i in ids]; y = [str(c2[i][f]) for i in ids]
    po, k, g = agree_kappa_ac1(x, y)
    qf = 4
    _, _, g4 = agree_kappa_ac1(x, y, qf)
    cats = sorted(set(x) | set(y))
    conf = [[sum(1 for i in ids if str(c1[i][f]) == r and str(c2[i][f]) == s) for s in cats] for r in cats]
    print(f"{f}: agree {po:.3f} kappa {k:.3f} AC1(q=observed {len(cats)}) {g:.3f} AC1(q=4, full scale) {g4:.3f}; cats {cats} conf {conf}")
    print("   prevalence c1", dict(Counter(x)), "c2", dict(Counter(y)))
    if "U" in cats:
        n1u, n2u, uu = x.count("U"), y.count("U"), sum(1 for i, j in zip(x, y) if i == j == "U")
        print(f"   U: both {uu}, c1 {n1u}, c2 {n2u}, positive agreement {2*uu/(n1u+n2u):.3f}, known-vs-U agreement {sum((i=='U')==(j=='U') for i,j in zip(x,y))/len(x):.3f}")

# independent cluster bootstrap (own seed), and a check of how many draws are degenerate
src = {i: i.rsplit("-", 1)[0] for i in ids}; cl = sorted(set(src.values()))
by = {s: [i for i in ids if src[i] == s] for s in cl}
print("sources", len(cl), {s: len(v) for s, v in by.items()})
rng = random.Random(99)
draws = [[i for s in (rng.choice(cl) for _ in cl) for i in by[s]] for _ in range(20000)]
def q(v, p): v = sorted(v); return v[int(p*(len(v)-1))]
for f in ["level", "representation", "transformation"]:
    ks, gs, ns = [], [], []
    for d in draws:
        x = [str(c1[i][f]) for i in d]; y = [str(c2[i][f]) for i in d]
        po, k, g = agree_kappa_ac1(x, y); ks.append(k); gs.append(g); ns.append(len(d))
    kk = [k for k in ks if k is not None]
    print(f"{f}: cluster-boot kappa 95% [{q(kk,.025):.3f},{q(kk,.975):.3f}] AC1 [{q([g for g in gs if g is not None],.025):.3f},{q([g for g in gs if g is not None],.975):.3f}] "
          f"undefined {len(ks)-len(kk)}; resample size range {min(ns)}-{max(ns)}")
# leave-one-source-out sensitivity for kappa
for f in ["representation", "transformation", "level"]:
    vals = []
    for s in cl:
        d = [i for i in ids if src[i] != s]
        vals.append((s, round(agree_kappa_ac1([str(c1[i][f]) for i in d], [str(c2[i][f]) for i in d])[1], 3)))
    print(f"{f} leave-one-source-out kappa range {min(v for _, v in vals)}..{max(v for _, v in vals)}; AE dropped: {dict(vals)['AE']}")

# frozen Q1 rule for coder 2 (PROTOCOL.md): n1 = 0 -> favourable U,J->S share decides
for name, cod in (("coder1", c1), ("coder2", c2)):
    hi = [i for i in ids if cod[i]["level"] in ("L3", "L4")]
    n1 = [i for i in hi if cod[i]["representation"] == "S"]
    fav = [i for i in hi if cod[i]["representation"] in ("S", "U", "J")]
    n2 = [i for i in hi if (cod[i]["representation"] in "SJ" or cod[i]["transformation"] in "SJ") and cod[i]["reuse"] == "measured"]
    v1 = "rejected" if n1 else ("meaningful gap" if len(fav)/len(hi) <= .25 else "indeterminate (documentation)")
    print(f"{name}: L3/L4 {hi}; n1 {n1}; favourable share {len(fav)}/{len(hi)}; Q1 verdict by frozen rule: {v1}; n2 {n2}")

# identification thresholds
r = json.load(open(D+"accounting/reanalysis_results.json"))
s = r["released_log_list_domain"]["summary"]; rows = r["released_log_list_domain"]["rows"]
lb = s["cumulative_wake_lower_bound_s"]
print("check sum of wake lb", round(sum(x["wake_search_lower_bound_s"] for x in rows), 3), "vs", round(lb, 3))
for T, sav in ((720, s["per_task_saving_at_T_s"]), (600, s["per_task_saving_at_T600_s"])):
    print("saving check", T, round(rows[0]["rmst_at_T_s" if T == 720 else "rmst_at_T600_s"] - rows[-1]["rmst_at_T_s" if T == 720 else "rmst_at_T600_s"], 4), round(sav, 4))
    for Hh in (78, 200, 1000): print(f"  T{T} H={Hh}: threshold {Hh*sav - lb:,.0f} s")
    print(f"  break-even horizon with zero missing times: {lb/sav:.2f} tasks")
te = r["text_editing"]
for cpus in (1, 10, 100):
    print(f"text editing c={cpus}: learning threshold at H=1000: {1000*te['per_task_saving_at_T_s']*cpus/86400:.3f} CPU-days")
print("text editing rmst diff", te["rmst_before_s"]-te["rmst_after_s"], "matching:", te["matching"])
