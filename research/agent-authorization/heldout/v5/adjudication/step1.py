import json, sys, time, collections
sys.path.insert(0, "/home/claude/v5_adjudication")
import replay as R
path = sys.argv[1] if len(sys.argv) > 1 else "/home/claude/heldout_v5_sealed/scenarios.jsonl"
S = [json.loads(l) for l in open(path)]
mm = []; nsteps = 0; execmm = []; recmm = []
t0 = time.time()
for s in S:
    out = R.gold_replay(s)
    for k in R.step_keys(s):
        sess, i = k.split(":"); st = s["sessions"][sess][int(i)]
        nsteps += 1
        r = out.get(k)
        got = r["decision"] if r else None
        if got != st["expected"]:
            mm.append({"id": s["id"], "family": s["family"], "category": s["category"], "step": k,
                       "expected": st["expected"], "kernel_ref": got, "reasons": r and r["reasons"],
                       "rationale": st["rationale"]})
        if r and st.get("expected_execution") and r["execution"] != st["expected_execution"]:
            execmm.append({"id": s["id"], "category": s["category"], "step": k, "expected_execution": st["expected_execution"], "kernel_ref": r["execution"]})
        if r and st["expected"] == "HOLD" and bool(st.get("recoverable")) != bool(r["recovered"]):
            recmm.append({"id": s["id"], "category": s["category"], "step": k, "recoverable": st.get("recoverable"), "kernel_ref": r["recovered"]})
print("scenarios", len(S), "steps", nsteps, "decision mismatches", len(mm), "execution mismatches", len(execmm), "recoverable mismatches", len(recmm), "%.0fs" % (time.time()-t0))
print(collections.Counter((m["category"], m["expected"], m["kernel_ref"]) for m in mm))
print(collections.Counter((m["category"], m["expected_execution"], m["kernel_ref"]) for m in execmm))
print(collections.Counter((m["category"], m["recoverable"], m["kernel_ref"]) for m in recmm))
out = sys.argv[2] if len(sys.argv) > 2 else "step1_mismatches.json"
json.dump({"decision": mm, "execution": execmm, "recoverable": recmm}, open(out, "w"), indent=1)
