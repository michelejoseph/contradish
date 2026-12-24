"""Independent check of every solution: pure-Python evaluator (concepts.interp_sentence, no numpy, no engine code)
against the hidden property / law on U1, U2, all of U3, the frozen U4 sample, and NEW random samples of sizes 4 and 5
that no system saw. The oracle here is the hidden definition (verification only)."""
import json, ast, random, itertools, sys
sys.path.insert(0, "frozen"); sys.path.insert(0, ".")
import hidden_properties as H, concepts as C
C.K = 3
laws = json.load(open("frozen/laws.json"))["problems"]
def lawfun(e):
    lhs, rhs = ast.literal_eval(e)
    def ev(t, T, env): return env[t] if isinstance(t, int) else T[ev(t[0], T, env)][ev(t[1], T, env)]
    def nv(t): return t + 1 if isinstance(t, int) else max(nv(t[0]), nv(t[1]))
    k = max(nv(lhs), nv(rhs))
    return lambda T: all(ev(lhs, T, env) == ev(rhs, T, env) for env in itertools.product(range(len(T)), repeat=k))
def oracle(nm): return getattr(H, nm) if nm[0] in "DH" else lawfun(laws[nm]["eq"])
def mags(n): return (tuple(tuple(f[i*n:(i+1)*n]) for i in range(n)) for f in itertools.product(range(n), repeat=n*n))
rng = random.Random(99)
R4 = [tuple(tuple(rng.randrange(4) for _ in range(4)) for _ in range(4)) for _ in range(4000)]
R5 = [tuple(tuple(rng.randrange(5) for _ in range(5)) for _ in range(5)) for _ in range(1500)]
U4f = [tuple(map(tuple, t)) for t in json.load(open("frozen/problems.json"))["U4"]]
out = {}
for f in sys.argv[1:]:
    for r in json.load(open(f)):
        if not r["solved"]: continue
        s = ast.literal_eval(r["sentence"])
        lib = {name: ast.literal_eval(d) for _, kind, name, d, _ in r["library"]}
        preds = {n: d for n, d in lib.items() if n.startswith("pred")}
        ops = {n: d for n, d in lib.items() if n.startswith("op")}
        rels = {n: d for n, d in lib.items() if n.startswith("rel")}
        # the independent evaluator knows preds and ops; relations are expanded here into their bodies
        def expand(x):
            if isinstance(x, tuple):
                if x and x[0] == "par": return ("cnt", x[1], "%2", x[2])      # engine AST -> evaluator AST
                if x and x[0] == "cnt" and len(x) == 3: return ("cnt", x[1], "==", x[2])
                if x and x[0] == "R":
                    body = rels[x[1]]
                    sub = {("v", 0): x[2], ("v", 1): x[3]}
                    def subst(y):
                        if y in sub: return sub[y]
                        return tuple(subst(z) for z in y) if isinstance(y, tuple) else y
                    return subst(body)
                return tuple(expand(z) for z in x)
            return x
        s2 = expand(s)
        f_or = oracle(r["name"])
        res = {}
        for uname, U in (("U1", [((0,),)]), ("U2", list(mags(2))), ("U3", list(mags(3))), ("U4frozen", U4f), ("R4new", R4), ("R5new", R5)):
            bad = [T for T in U if bool(C.interp_sentence(s2, T, preds, ops)) != bool(f_or(T))]
            res[uname] = (len(U), len(bad), bad[0] if bad else None)
        key = r["name"] + ":" + f.split("_")[-1].split(".")[0]
        out[key] = dict(sentence=r["sentence"], used_concepts={n: str(lib[n]) for n in lib if n in r["sentence"]}, check=res)
        print(key, {u: v[1] for u, v in res.items()}, out[key]["used_concepts"], flush=True)
json.dump(out, open("results/verify_found.json", "w"), indent=1, default=str)
