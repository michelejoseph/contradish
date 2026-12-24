"""Concept invention for finite magmas. Written after the problems were frozen; does NOT import the hidden
properties. Supplied (by me): the domain (finite magmas, one binary operation m), equality, connectives, the two
quantifiers, variables v0..v2, a size-ordered enumeration, and three production rules for new concepts:
  PRED  - name a formula with one free variable as a new unary predicate;
  OP    - name a one-variable term as a new unary operation;
  COUNT - turn a predicate into a number (how many elements satisfy it), compared to a constant or its parity.
Generated (by the system): which predicates/operations/counts to introduce, when, and the separating sentences.
Trigger and selection: when no sentence up to the current size separates the training examples, the system finds
pairs of opposite-labelled examples that every enumerated sentence fails to tell apart, and introduces the candidate
concepts whose statistics split the most such pairs.

Cost is counted in elementary evaluations: one per variable assignment per structure per formula evaluated
(n^K), for search, invention and validation alike."""
import itertools
import numpy as np

K = 3   # variables v0, v1, v2


class Lang:
    def __init__(self):
        self.preds = {}   # name -> (qs, body) ; P(v0) := Q v1 Q v2 body
        self.ops = {}     # name -> term in v0
        self.counts = []  # names of predicates usable in counting atoms
        self.cost = 0

    # ---------- evaluation (numpy, all assignments at once) ----------
    def term(self, t, T, cache):
        n = len(T)
        key = ("t", t)
        if key in cache: return cache[key]
        if t[0] == "v":
            shape = [1] * K; shape[t[1]] = n
            r = np.arange(n).reshape(shape) * np.ones((n,) * K, dtype=int)
        elif t[0] == "m":
            r = T[self.term(t[1], T, cache), self.term(t[2], T, cache)]
        else:  # invented op
            tab = self.optable(t[1], T, cache)
            r = tab[self.term(t[2], T, cache)]
        self.cost += n ** K
        cache[key] = r
        return r

    def optable(self, name, T, cache):
        key = ("op", name)
        if key not in cache:
            full = self.term(self.ops[name], T, cache)
            cache[key] = full[(slice(None),) + (0,) * (K - 1)]
        return cache[key]

    def predtable(self, name, T, cache):
        key = ("pred", name)
        if key not in cache:
            qs, body = self.preds[name]
            b = self.form(body, T, cache)
            for ax in range(K - 1, 0, -1):
                q = qs[ax - 1] if ax - 1 < len(qs) else "A"
                b = b.all(axis=ax, keepdims=True) if q == "A" else b.any(axis=ax, keepdims=True)
            cache[key] = b.reshape(len(T))
        return cache[key]

    def form(self, f, T, cache):
        n = len(T)
        key = ("f", f)
        if key in cache: return cache[key]
        k = f[0]
        if k == "eq":
            r = self.term(f[1], T, cache) == self.term(f[2], T, cache)
        elif k == "P":
            tab = self.predtable(f[1], T, cache)
            r = tab[self.term(f[2], T, cache)]
        elif k == "not":
            r = ~self.form(f[1], T, cache)
        elif k == "and":
            r = self.form(f[1], T, cache) & self.form(f[2], T, cache)
        elif k == "or":
            r = self.form(f[1], T, cache) | self.form(f[2], T, cache)
        elif k == "imp":
            r = ~self.form(f[1], T, cache) | self.form(f[2], T, cache)
        self.cost += n ** K
        cache[key] = r
        return r

    def sentence(self, s, T, cache):
        if s[0] == "Q":
            b = self.form(s[2], T, cache)
            qs = s[1]
            for ax in range(K - 1, -1, -1):
                b = b.all(axis=ax) if qs[ax] == "A" else b.any(axis=ax)
            return bool(b)
        if s[0] == "cnt":
            c = int(self.predtable(s[1], T, cache).sum())
            return c == s[3] if s[2] == "==" else (c % 2) == s[3]
        if s[0] == "sand":
            return self.sentence(s[1], T, cache) and self.sentence(s[2], T, cache)
        if s[0] == "sor":
            return self.sentence(s[1], T, cache) or self.sentence(s[2], T, cache)
        raise ValueError(s)

    # ---------- enumeration ----------
    def terms(self, depth=2):
        ts = [("v", i) for i in range(K)]
        out = list(ts)
        layer = list(ts)
        for d in range(depth):
            new = [("m", a, b) for a in out for b in out if ("m", a, b) not in out]
            new += [("f", o, a) for o in self.ops for a in out]
            # keep terms of depth <= d+1 only
            out = list(dict.fromkeys(out + new))
        return out

    def atoms(self, depth=2):
        ts = self.terms(depth)
        size = lambda t: 1 if t[0] == "v" else (1 + size(t[2]) if t[0] == "f" else 1 + size(t[1]) + size(t[2]))
        ts = [t for t in ts if size(t) <= 3]
        at = [("eq", a, b) for a, b in itertools.combinations(ts, 2)]
        at += [("P", p, ("v", i)) for p in self.preds for i in range(K)]
        return at

    def sentences(self, max_atoms=2):
        """Size-ordered: bodies of 1 or 2 atoms (with negation, and/or/imp), all quantifier prefixes; then counting
        atoms; then conjunctions/disjunctions of a counting atom with a quantified sentence."""
        at = self.atoms()
        lits = at + [("not", a) for a in at]
        prefixes = list(itertools.product("AE", repeat=K))
        for a in lits:
            for q in prefixes:
                yield ("Q", q, a)
        for p in self.counts:
            for c in range(0, 4):
                yield ("cnt", p, "==", c)
            for r in (0, 1):
                yield ("cnt", p, "%2", r)
        if max_atoms >= 2:
            for a, b in itertools.combinations(lits, 2):
                for conn in ("and", "or", "imp"):
                    for q in prefixes:
                        yield ("Q", q, (conn, a, b))
                for q in prefixes:
                    yield ("Q", q, ("imp", b, a))

    # ---------- invention candidates ----------
    def candidate_concepts(self):
        """Unary predicates from one literal with v0 free (other variables quantified), and unary operations from
        one-variable terms. Production rules only; nothing problem-specific."""
        out = []
        for a in self.atoms():
            for lit in (a, ("not", a)):
                for qs in itertools.product("AE", repeat=K - 1):
                    out.append(("pred", qs, lit))
        for t in self.terms():
            if t[0] != "v" and "v" in str(t) and all(("v", i) not in _subterms(t) for i in (1, 2)):
                out.append(("op", t))
        return out


def _subterms(t):
    yield t
    if t[0] == "m":
        yield from _subterms(t[1]); yield from _subterms(t[2])
    if t[0] == "f":
        yield from _subterms(t[2])


# ---------- independent evaluator (pure Python recursion on the AST) ----------
def interp_sentence(s, T, preds, ops):
    n = len(T)
    def term(t, env):
        if t[0] == "v": return env[t[1]]
        if t[0] == "m": return T[term(t[1], env)][term(t[2], env)]
        return term(ops[t[1]], {0: term(t[2], env), 1: 0, 2: 0})
    def pred(name, x):
        qs, body = preds[name]
        def rec(i, env):
            if i == K: return form(body, env)
            q = qs[i - 1] if i - 1 < len(qs) else "A"
            vals = (rec(i + 1, {**env, i: v}) for v in range(n))
            return all(vals) if q == "A" else any(vals)
        return rec(1, {0: x})
    def form(f, env):
        k = f[0]
        if k == "eq": return term(f[1], env) == term(f[2], env)
        if k == "P": return pred(f[1], term(f[2], env))
        if k == "not": return not form(f[1], env)
        if k == "and": return form(f[1], env) and form(f[2], env)
        if k == "or": return form(f[1], env) or form(f[2], env)
        if k == "imp": return (not form(f[1], env)) or form(f[2], env)
    if s[0] == "Q":
        def rec(i, env):
            if i == K: return form(s[2], env)
            vals = (rec(i + 1, {**env, i: v}) for v in range(n))
            return all(vals) if s[1][i] == "A" else any(vals)
        return rec(0, {})
    if s[0] == "cnt":
        c = sum(pred(s[1], x) for x in range(n))
        return c == s[3] if s[2] == "==" else c % 2 == s[3]
    if s[0] == "sand": return interp_sentence(s[1], T, preds, ops) and interp_sentence(s[2], T, preds, ops)
    if s[0] == "sor": return interp_sentence(s[1], T, preds, ops) or interp_sentence(s[2], T, preds, ops)
