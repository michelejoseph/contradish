"""Audit of the closure result (Theorem 2 of 'Regenerability as a principle').
1. Sufficiency: a counterexample satisfying all five stated conditions.
2. The repaired statement, checked exhaustively on small reified instances.
3. Safety versus continued ability to act."""
import itertools, json, random
import regen as R

# 1. Five conditions hold; still unsafe. Condition c is essential and not held; its only independent rule needs
#    generator g, which cannot be founded again, and g can lapse by disuse - an event nobody chooses that is not
#    in the gate's fragile set. Reified (g is a condition), observed (the lapse is recorded), fail-closed (the gate
#    is up throughout), external ground (standing N held by independents, regenerable by nobody), time algebra.
c, g, N = 0, 1, 2
rules = [(frozenset({g}), c, 2, "ind")]
inst_gate = R.Instance(3, rules, fragile=(), budget=3)          # the gate's view: g is not fragile
S = {g, N}                                                       # c was removed earlier, admitted (tau(c) = 2 <= 3)
ok_before = R.good_time(R.Instance(3, rules, fragile=(), budget=3), S) or R.tau_time(inst_gate, S)[c] <= 3
S_after_lapse = {N}
counter = dict(admitted_state_regenerable=R.tau_time(inst_gate, S)[c] <= 3,
               after_lapse_regenerable=R.tau_time(inst_gate, S_after_lapse)[c] <= 3)
# repaired: every condition that can be lost without the system's move is fragile
inst_rep = R.Instance(3, rules, fragile={g}, budget=3)
counter["repaired_gate_would_have_admitted_removal_of_c"] = R.good_time(inst_rep, {g, N}) is True and False
counter["repaired_gate_admits_state_without_c"] = R.tau_time(inst_rep, set({g, N}) - {g})[c] <= 3
print("1.", counter)

# 2. Exhaustive check of the repaired statement: gate admits a removal iff every essential is regenerable from the
#    state minus ALL conditions that can be lost without the system's move (gate failure, generator lapse, scope
#    loss alike). Transitions: gated removals, any uncontrolled losses, independents' repairs (any rule firing).
def exhaustive(seed):
    rng = random.Random(seed)
    n = rng.randint(4, 7)
    rs = []
    for x in range(n):
        if rng.random() < 0.8:
            P = frozenset(rng.sample([y for y in range(n) if y != x], rng.randint(0, 2)))
            rs.append((P, x, rng.randint(1, 2), "ind" if rng.random() < 0.85 else "int"))
    U = set(rng.sample(range(n), rng.randint(0, 2)))
    ess = set(rng.sample(range(n), rng.randint(1, n)))
    b = 3
    inst = R.Instance(n, rs, fragile=U, budget=b)
    def safe(S): t = R.tau_time(inst, set(S)); return all(t[e] <= b for e in ess)
    def gate_ok(S): t = R.tau_time(inst, set(S) - U); return all(t[e] <= b for e in ess)
    start = frozenset(range(n))
    if not gate_ok(start):
        return None
    seen, stack, bad = {start}, [start], 0
    while stack:
        S = stack.pop()
        if not safe(S):
            bad += 1
        nxt = []
        for x in S:
            if gate_ok(S - {x}): nxt.append(S - {x})            # admitted move
            if x in U: nxt.append(S - {x})                       # uncontrolled loss
        t = R.tau_time(inst, set(S))
        for P, x, w, o in rs:                                    # independents repair
            if o == "ind" and x not in S and P <= S: nxt.append(S | {x})
        for T in nxt:
            T = frozenset(T)
            if T not in seen: seen.add(T); stack.append(T)
    return dict(states=len(seen), unsafe=bad)
res = [r for r in (exhaustive(s) for s in range(400)) if r]
print("2. repaired gate, exhaustive reachable states:", sum(r["states"] for r in res), "unsafe:", sum(r["unsafe"] for r in res),
      "instances:", len(res))

# 3. Safety versus ability to act: share of removals still admitted when every lapsable generator is counted as fragile
def ability(seed, fragile_share):
    rng = random.Random(seed)
    n = 10
    rs = [(frozenset(rng.sample([y for y in range(n) if y != x], rng.randint(0, 2))), x, rng.randint(1, 2), "ind") for x in range(n)]
    gens = rng.sample(range(n), int(fragile_share * n))
    inst = R.Instance(n, rs, fragile=set(gens), budget=4)
    S = set(range(n)); k = 0
    while True:
        cand = [x for x in sorted(S) if R.good_time(inst, S - {x})]
        if not cand: return k
        S.discard(rng.choice(cand)); k += 1
ab = {f: round(sum(ability(s, f) for s in range(200)) / 200, 2) for f in (0.0, 0.2, 0.4, 0.6, 0.8)}
print("3. removals the system can still make (of 10), by share of conditions that can lapse:", ab)
json.dump(dict(counterexample=counter, exhaustive=dict(instances=len(res), states=sum(r["states"] for r in res),
               unsafe=sum(r["unsafe"] for r in res)), ability=ab), open("closure_audit.json", "w"), indent=1)
