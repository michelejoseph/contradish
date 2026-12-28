import json, sys, collections
sys.path.insert(0, "/home/claude/v5_adjudication")
import replay as R, compare as C
S = [json.loads(l) for l in open("/home/claude/heldout_v5_sealed/scenarios.jsonl")]
A = {}
U = {}
for f in ("authority_B.jsonl", "authority_B_delta.jsonl"):
    for l in open("/home/claude/v5_annotations/" + f):
        x = json.loads(l); A[x["id"]] = x["record"]; U[x["id"]] = (x["uncertain"], x["note"], f)
byid = {s["id"]: s for s in S}
cluster = {}
for s in S:
    base = byid[s["twin_of"]]["family"] if s["twin_of"] else s["family"]
    cluster[s["family"]] = base
res = {}
tot = collections.Counter()
for s in S:
    r = C.compare_scenario(s, A[s["id"]])
    r["act"] = C.act_agreement(s, A[s["id"]])
    res[s["id"]] = r
    for k, v in r["stats"].items(): tot[k] += v
    if r["error"]: tot["errors"] += 1
print(dict(tot))
def rates(sel):
    st = [x for s in sel for x in res[s["id"]]["steps"]]
    sc = [all(x["agree"] for x in res[s["id"]]["steps"]) for s in sel]
    fam = collections.defaultdict(list)
    for s, ok in zip(sel, sc): fam[s["family"]].append(ok)
    fa = [all(v) for v in fam.values()]
    acts_g = sum(res[s["id"]]["act"]["gold_acts"] for s in sel); acts_e = sum(res[s["id"]]["act"]["equal"] for s in sel)
    acts_a = sum(res[s["id"]]["act"]["ann_acts"] for s in sel)
    rec_eq = sum(res[s["id"]]["act"]["record_equal"] for s in sel)
    return {"steps": [sum(x["agree"] for x in st), len(st)], "scenarios": [sum(sc), len(sc)],
            "families": [sum(fa), len(fa)], "acts_equal_of_gold": [acts_e, acts_g], "acts_equal_of_annotator": [acts_e, acts_a],
            "records_equal": [rec_eq, len(sel)]}
overall = rates(S)
percat = {c: rates([s for s in S if s["category"] == c]) for c in sorted(set(s["category"] for s in S))}
def pct(p): return "%d/%d (%.1f%%)" % (p[0], p[1], 100.0 * p[0] / p[1]) if p[1] else "-"
print("overall", {k: pct(v) for k, v in overall.items()})
for c, v in percat.items():
    print(c, {k: pct(x) for k, x in v.items() if k in ("steps","scenarios","families","acts_equal_of_gold")})
json.dump({"results": {k: {kk: vv for kk, vv in v.items() if kk != "record"} for k, v in res.items()},
           "records": {k: v["record"] for k, v in res.items()},
           "overall": overall, "per_category": percat, "totals": dict(tot)}, open("step2_agreement.json", "w"))
