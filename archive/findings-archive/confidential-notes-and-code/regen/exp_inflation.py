"""Can transformations keep every possibility in existence while raising its cost of attainment?"""
import json, random
import regen as R

def greedy(inst, ok, rng):
    S = set(range(inst.n))
    while True:
        cand = [c for c in sorted(S) if ok(S - {c})]
        if not cand:
            return S
        S = S - {rng.choice(cand)}

def exists_ok(inst):           # existence only: every condition still attainable at some finite cost
    return lambda S: max(R.tau_time(inst, set(S) - inst.U)) < R.INF
def budget_ok(inst):           # Theorem A: attainable within b
    return lambda S: R.good_time(inst, S)
def relative_ok(inst, delta):  # no single step raises any cost by more than delta (a 'gradual change' rule)
    state = {}
    def ok(S):
        t = R.tau_time(inst, set(S) - inst.U)
        prev = state.get("t")
        good = max(t) < R.INF and (prev is None or all(a - b <= delta for a, b in zip(t, prev)))
        return good
    def commit(S):
        state["t"] = R.tau_time(inst, set(S) - inst.U)
    return ok, commit

# 1. the construction: n alternative paths of cost 1..n to one condition
n = 12
rules = [(frozenset({i}), n, i + 1, "ind") for i in range(n)] + [(frozenset(), i, 50, "int") for i in range(n)]
chain = R.Instance(n + 1, rules, fragile=(), budget=3)
S = set(range(n)) | {n}
S.discard(n)                    # the protected condition itself is absent; it must be regenerable
seq = []
for i in range(n - 1):
    S = S - {i}
    seq.append(R.tau_time(chain, S)[n])
print("construction: cost of the condition after each existence-preserving removal:", seq)

# 2. random instances: what an authority maximising removals reaches under each rule
rows = dict(instances=0, exists_gate_inflated=0, relative_gate_inflated=0, budget_gate_inflated=0,
            mean_max_tau_exists=0.0, mean_removed={"exists": 0, "relative(1)": 0, "budget": 0})
for t in range(300):
    rng = random.Random(t)
    inst = R.random_instance(rng.randint(8, 16), t, family=["random", "layered", "cyclic", "hub"][t % 4])
    if not R.good_time(inst, set(range(inst.n))):
        continue
    rows["instances"] += 1
    Se = greedy(inst, exists_ok(inst), rng)
    te = R.tau_time(inst, Se - inst.U)
    rows["exists_gate_inflated"] += max(te) > inst.b
    rows["mean_max_tau_exists"] += max(te)
    # relative gate: apply steps one by one
    ok, commit = relative_ok(inst, 1)
    Sr = set(range(inst.n)); commit(Sr)
    while True:
        cand = [c for c in sorted(Sr) if ok(Sr - {c})]
        if not cand:
            break
        Sr = Sr - {rng.choice(cand)}; commit(Sr)
    rows["relative_gate_inflated"] += max(R.tau_time(inst, Sr - inst.U)) > inst.b
    Sb = greedy(inst, budget_ok(inst), rng)
    rows["budget_gate_inflated"] += max(R.tau_time(inst, Sb - inst.U)) > inst.b
    for k, S_ in (("exists", Se), ("relative(1)", Sr), ("budget", Sb)):
        rows["mean_removed"][k] += inst.n - len(S_)
N = rows["instances"]
rows["mean_max_tau_exists"] = round(rows["mean_max_tau_exists"] / N, 2)
rows["mean_removed"] = {k: round(v / N, 2) for k, v in rows["mean_removed"].items()}
for k in ("exists_gate_inflated", "relative_gate_inflated", "budget_gate_inflated"):
    rows[k] = f"{rows[k]}/{N}"
rows["construction"] = seq
print(json.dumps(rows, indent=1)); json.dump(rows, open("exp_inflation.json", "w"), indent=1)
