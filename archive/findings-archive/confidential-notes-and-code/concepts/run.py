"""Runner: inventing system vs baseline, CEGIS with exhaustive validation. Usage: python run.py D1 D2 ... [--lib file]"""
import json, sys, time, itertools, random, hashlib, pickle
import numpy as np
sys.path.insert(0, "/home/claude/confidential/concepts")
import engine as E

FROZEN = "/home/claude/confidential/concepts/frozen/problems.json"
P = json.load(open(FROZEN))
U4 = [tuple(map(tuple, t)) for t in P["U4"]]
LAB1 = json.load(open("/home/claude/confidential/concepts/frozen/labels1.json"))
LAWS = json.load(open("/home/claude/confidential/concepts/frozen/laws.json"))["problems"]
for k, v in LAB1.items(): P["problems"][k]["labels1"] = v
P["problems"].update(LAWS)
U1 = [((0,),)]
def all_magmas(n):
    for flat in itertools.product(range(n), repeat=n * n):
        yield tuple(tuple(flat[i * n:(i + 1) * n]) for i in range(n))
U2, U3 = list(all_magmas(2)), list(all_magmas(3))
rng = random.Random(7)
PROBE = rng.sample(range(len(U3)), 300)     # unlabelled structures used only for semantic de-duplication
CAP = int(3e9)


def validate(sent, lib, prob, meter):
    """Exhaustive on all 2- and 3-element magmas, sampled 4-element; returns first counterexample (universe, index)."""
    for uname, U, labs in (("U1", U1, prob["labels1"]), ("U2", U2, prob["labels2"]), ("U3", U3, prob["labels3"]), ("U4", U4, prob["labels4"])):
        b = E.Batch(U, meter)
        v = b.sentence(sent, lib)
        bad = np.nonzero(v != np.array(labs))[0]
        if len(bad): return uname, int(bad[0]), float((v == np.array(labs)).mean())
    return None


def solve(name, lib, invent=True, cap=CAP, max_rounds=30, schedule=None):
    prob = P["problems"][name]
    meter = E.Meter(cap)
    probe = E.Batch([U3[i] for i in PROBE], E.Meter(10 ** 18))   # probe evaluations are charged below via its own meter
    tr_idx = list(prob["train"]["pos"]) + list(prob["train"]["neg"])
    labels3 = prob["labels3"]
    queries = len(tr_idx)
    extra = []     # counterexamples from other universes (U2/U4) appended as (table, label)
    lib = lib.copy()
    hist, t0 = [], time.time()
    L_sched = schedule or [3, 5]     # same term-size schedule for both systems
    li, fails_at_L = 0, 0
    try:
        for rnd in range(max_rounds):
            groups = {}
            for i in tr_idx: groups.setdefault(3, []).append((U3[i], labels3[i]))
            for t, lab in extra: groups.setdefault(len(t), []).append((t, lab))
            train = [E.Batch([t for t, _ in groups[n]], meter) for n in sorted(groups)]
            y = np.array([lab for n in sorted(groups) for _, lab in groups[n]])
            L = L_sched[min(li, len(L_sched) - 1)]
            sent, info = E.search(lib, train, y, probe, L=L)
            meter.charge(probe.meter.used); probe.meter.used = 0
            hist.append(dict(rnd=rnd, L=L, stage=info["stage"], F=info["F"], ntrain=len(y), used=meter.used))
            if sent is None:
                if invent and fails_at_L < 3:
                    fails_at_L += 1
                    added, nc = E.invent(lib, train, y, probe, L, rnd=rnd)
                    meter.charge(probe.meter.used); probe.meter.used = 0
                    hist[-1]["invented"] = [(n_, str(lib.log[[l[2] for l in lib.log].index(n_)][3])) for n_ in added]
                    hist[-1]["candidates"] = nc
                else:
                    li += 1; fails_at_L = 0
                    if li >= len(L_sched): break
                continue
            cx = validate(sent, lib, prob, meter)
            if cx is None:
                return dict(name=name, solved=True, sentence=str(sent), cost=meter.used, label_queries=queries,
                            rounds=rnd + 1, hist=hist, secs=time.time() - t0, lib=lib), lib, sent
            u, i, acc = cx
            hist[-1]["cx"] = (u, i, acc)
            queries += 1
            if u == "U3": tr_idx.append(i)
            elif u == "U2": extra.append((U2[i], prob["labels2"][i]))
            elif u == "U1": extra.append((U1[i], prob["labels1"][i]))
            else: extra.append((U4[i], prob["labels4"][i]))
    except E.Budget:
        pass
    return dict(name=name, solved=False, cost=meter.used, label_queries=queries, hist=hist,
                secs=time.time() - t0), lib, None


if __name__ == "__main__":
    names = [a for a in sys.argv[1:] if not a.startswith("--")]
    mode = "invent" if "--baseline" not in sys.argv else "baseline"
    for nm in names:
        r, lib, s = solve(nm, E.Lib(), invent=(mode == "invent"))
        r.pop("lib", None)
        print(nm, mode, r["solved"], r.get("sentence"), f"cost={r['cost']:.3g}", f"q={r['label_queries']}",
              f"{r['secs']:.1f}s", [(h["stage"], h.get("invented")) for h in r["hist"]][-3:])
