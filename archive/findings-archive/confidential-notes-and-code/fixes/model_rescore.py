"""Re-score the 24 December finite model (stx/model.py, unchanged) with Contradish's vector after the fixes.
The original results files are not touched."""
import copy, json, sys, time
sys.path.insert(0, "/home/claude/confidential/stx")
import model as M
base = copy.deepcopy(M.SYSTEMS)
c = base["contradish (register, gate, seal, memory with history)"]
M.SYSTEMS = {
    "conventional composition": base["conventional composition"],
    "contradish (register, gate, seal, memory with history)": c,   # before the fixes
    "contradish after fixes (rotate, amend; ratification in memory only)": dict(c, rotate=True, amend=True),
    "contradish after fixes, crediting ratification": dict(c, rotate=True, amend=True, ratify=True),
    "contradish after fixes plus vocabulary mapping and replica (not built)": dict(c, rotate=True, amend=True,
                                                                                   ratify=True, vocab="map", replica=True),
}
t = time.time()
r = M.run(5)
r["seconds"] = round(time.time() - t, 1)
r["vectors"] = M.SYSTEMS
json.dump(r, open("model_rescore_len5.json", "w"), indent=1)
print(r["sequences"], r["seconds"]); print(json.dumps(r["violations"], indent=1))
