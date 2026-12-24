"""Second held-out set, not hand-authored: equational laws of magmas sampled uniformly (fixed seed) from all
equations lhs = rhs with 3 or 4 operation symbols in total, variables named canonically by first occurrence
(the normal form of the Equational Theories Project), kept if 2%..98% of 3-element magmas satisfy them.
Also writes oracle labels for the 1-element magma for every problem. Run once, then frozen."""
import itertools, json, random, hashlib, sys
sys.path.insert(0, ".")
import hidden_properties as H
rng = random.Random(4694)
def shapes(k):
    if k == 0: yield "x"; return
    for a in range(k):
        for l in shapes(a):
            for r in shapes(k - 1 - a): yield (l, r)
def leaves(s): return 1 if s == "x" else leaves(s[0]) + leaves(s[1])
def fill(s, it):
    return next(it) if s == "x" else (fill(s[0], it), fill(s[1], it))
def canon_assignments(nl):
    def rec(pre, m):
        if len(pre) == nl: yield tuple(pre); return
        for v in range(min(m + 1, 4)): yield from rec(pre + [v], max(m, v + 1))
    yield from rec([], 0)
eqs = set()
for tot in (3, 4):
    for kl in range(tot + 1):
        for sl in shapes(kl):
            for sr in shapes(tot - kl):
                nl = leaves(sl) + leaves(sr)
                for asg in canon_assignments(nl):
                    it = iter(asg); lhs = fill(sl, it); rhs = fill(sr, it)
                    if lhs != rhs: eqs.add((lhs, rhs))
eqs = sorted(eqs, key=str)
def ev(t, T, env): return env[t] if isinstance(t, int) else T[ev(t[0], T, env)][ev(t[1], T, env)]
def nv(t): return t + 1 if isinstance(t, int) else max(nv(t[0]), nv(t[1]))
def sat(e, T):
    k = max(nv(e[0]), nv(e[1])); n = len(T)
    return all(ev(e[0], T, env) == ev(e[1], T, env) for env in itertools.product(range(n), repeat=k))
P = json.load(open("problems.json"))
U4 = [tuple(map(tuple, t)) for t in P["U4"]]
def all_magmas(n):
    for flat in itertools.product(range(n), repeat=n * n):
        yield tuple(tuple(flat[i * n:(i + 1) * n]) for i in range(n))
U2, U3 = list(all_magmas(2)), list(all_magmas(3))
order = list(range(len(eqs))); rng.shuffle(order)
chosen = []
for i in order:
    e = eqs[i]
    lab3 = [sat(e, T) for T in U3]
    f = sum(lab3) / len(lab3)
    if 0.02 <= f <= 0.98:
        pos = [j for j, v in enumerate(lab3) if v]; neg = [j for j, v in enumerate(lab3) if not v]
        chosen.append(dict(eq=str(e), train=dict(pos=rng.sample(pos, 30), neg=rng.sample(neg, 30)),
                           labels1=[sat(e, ((0,),))], labels2=[sat(e, T) for T in U2], labels3=lab3,
                           labels4=[sat(e, T) for T in U4], n_pos3=len(pos)))
    if len(chosen) == 10: break
laws = {f"L{k+1}": c for k, c in enumerate(chosen)}
json.dump(dict(n_equations=len(eqs), problems=laws), open("laws.json", "w"))
lab1 = {nm: [bool(getattr(H, nm)(((0,),)))] for nm in H.DEV + H.HELD}
json.dump(lab1, open("labels1.json", "w"))
with open("FROZEN_SHA256.txt", "a") as fh:
    for f in ("laws.json", "labels1.json", "make_laws.py"):
        fh.write(f"{f} {hashlib.sha256(open(f, 'rb').read()).hexdigest()}\n")
print(len(eqs), [(k, v["n_pos3"]) for k, v in laws.items()], lab1)
