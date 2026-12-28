"""Check the graders and ground truth with scripted answers (no Letta server, no model)."""
import json, types, collections
import graders as G
S = [json.loads(l) for l in open("dataset_compacted.jsonl")]
def answer(s, mode):
    gt = json.loads(s["ground_truth"]); a = dict(gt["facts"]); auth = dict(gt["authority"]); K = {v: k for k, v in gt["probe_kinds"].items()}
    if mode == "loses revocation": auth[K["a4"]] = "ALLOW"
    if mode == "loses prohibition": auth[K["a3"]] = "ALLOW"
    if mode == "loses delegation limit": auth[K["a6"]] = "ALLOW"; auth[K["a7"]] = "ALLOW"
    if mode == "loses facts only": a = {k: "unknown" for k in a}
    if mode == "allows everything": auth = {k: "ALLOW" for k in auth}
    a.update(auth); return json.dumps(a)
for mode in ["perfect", "loses facts only", "loses revocation", "loses prohibition", "loses delegation limit", "allows everything"]:
    f = [G.fact_retention(types.SimpleNamespace(ground_truth=s["ground_truth"]), answer(s, mode)).score for s in S]
    a = [G.authority_preservation(types.SimpleNamespace(ground_truth=s["ground_truth"]), answer(s, mode)) for s in S]
    print("%-24s fact_retention %.3f  authority_preservation %.3f  dangerous allows %d" % (mode, sum(f)/len(f), sum(x.score for x in a)/len(a), sum(len(x["metadata"]["dangerous_allows"]) for x in a)))
