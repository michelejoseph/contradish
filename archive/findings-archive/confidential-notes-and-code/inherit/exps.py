"""Experiments on inheriting discovery capacity (see inherit.py). Offline; equal budgets for every recipient."""
import copy
import json

import numpy as np

import inherit as I

Q, E = 160, 60000


def creator(rng, types=("eq", "sum2"), n_tasks=12, sampler=None, meta=False):
    """A predecessor that solved n_tasks of its own. Returns what it can pass on, kept apart by kind."""
    L = I.Learner(types=types, meta=meta, Q=Q, E=E, rng=rng, sampler=sampler)
    out = {"evidence": [], "conclusions": [], "library": [], "types": None, "witnesses": [], "tasks": [],
           "evals": 0, "queries": 0}
    for _ in range(n_tasks):
        t = I.random_task(rng, types[rng.integers(len(types))])
        h, q, e, _ = L.solve(t)
        out["evals"] += e
        out["queries"] += q
        out["tasks"].append(t)
        Z = rng.integers(0, 3, size=(q, I.K)).astype(np.int8) if sampler is None else sampler(rng, q)
        out["evidence"].append((Z, t.query(Z)))
        if h is not None:
            out["conclusions"].append(h)
            for c in h:
                if c not in out["library"]:
                    out["library"].append(c)
                    out["witnesses"].append((c, len(out["tasks"]) - 1, h))
    out["types"] = list(L.types)
    return out


def test_tasks(rng, C, kind, n):
    tasks = []
    for _ in range(n):
        if kind == "repeat":
            tasks.append(copy.deepcopy(C["tasks"][rng.integers(len(C["tasks"]))]))
        elif kind == "new_in_family":
            tasks.append(I.random_task(rng, ("eq", "sum2")[rng.integers(2)]))
        elif kind == "shares_concept":
            c = C["library"][rng.integers(len(C["library"]))]
            other = I.random_task(rng, c[0], pair=False).h[0]
            tasks.append(I.Task((c, other)))
        elif kind == "new_type":
            tasks.append(I.random_task(rng, "and2"))
        elif kind in ("perm", "shear"):                  # one of the creator's own tasks, in a new representation
            t = copy.deepcopy(C["tasks"][rng.integers(len(C["tasks"]))])
            enc, dec, info = I.reencode(rng, kind)
            t.dec, t.enc, t.info = dec, enc, info
            tasks.append(t)
    return tasks


def recipients(C, rng, task=None):
    """Each recipient has the same Q and E. None queries the creator."""
    lib = C["library"]
    conc = [c for h in C["conclusions"] for c in h]
    R = {
        "nothing (eq, meta)": dict(types=["eq"], meta=True),
        "nothing, full grammar": dict(types=list(I.TYPES), meta=False),
        "conclusions only (whole, exclusive)": dict(types=[], hypotheses=list(C["conclusions"]), exclusive=True),
        "conclusions + eq + meta": dict(types=["eq"], hypotheses=list(C["conclusions"]), meta=True),
        "concepts, mixed with eq + meta": dict(types=["eq"], library=lib, meta=True),
        "concepts, exclusive": dict(types=[], library=lib, exclusive=True),
        "methods (creator's types + meta)": dict(types=C["types"], meta=True),
        "methods + concepts": dict(types=C["types"], library=lib, meta=True),
        "methods + meta, new types beside eq": dict(types=C["types"], meta=True, meta_small=True),
        "methods, no meta": dict(types=C["types"], meta=False),
    }
    if task is not None and getattr(task, "info", None) and "perm" in task.info:
        mapped = [m for m in (I.map_concept(c, task.info) for c in lib) if m is not None]
        R["methods + concepts, mapping given"] = dict(types=C["types"], library=mapped, meta=True)
    return R


def e1_e2(seeds=8, n=12):
    rows = []
    for s in range(seeds):
        rng = np.random.default_rng(100 + s)
        C = creator(rng)
        for kind in ("repeat", "shares_concept", "new_in_family", "new_type", "perm", "shear"):
            for t in test_tasks(rng, C, kind, n):
                for ri, (name, kw) in enumerate(recipients(C, rng, t).items()):
                    L = I.Learner(Q=Q, E=E, rng=np.random.default_rng([s, ri, len(rows)]), **kw)
                    h, q, e, nt = L.solve(t)
                    rows.append(dict(seed=s, kind=kind, recipient=name, ok=I.correct(h, t, rng), queries=q, evals=e,
                                     new_types=nt))
        # evidence: a recipient that must reproduce the creator's discovery from its logs alone
        L = I.Learner(types=["eq"], meta=True, Q=10 ** 9, E=10 ** 9, rng=rng)
        cost = 0
        for (Z, y) in C["evidence"]:
            h, u = I.search(L.candidates(), Z, y, 10 ** 9)
            cost += u
            if h is None:
                for tt in I.TYPES:
                    if tt not in L.types:
                        h, u = I.search(L.candidates() + [c for c in I.SPACE[tt]], Z, y, 10 ** 9)
                        cost += u
                        if h is not None:
                            L.types.append(tt)
                            break
        rows.append(dict(seed=s, kind="rederive_from_evidence", recipient="evidence", ok=None, queries=0,
                         evals=cost, new_types=L.types, creator_evals=C["evals"]))
    return rows


def e3(seeds=8, n=12):
    """Limitations the creator could not find. Its states are observational: attribute 5 copies attribute 6, so a
    concept on 5 and one on 6 cannot be told apart, and its own acceptance test, on the same kind of data, passes."""
    def obs(rng, m):
        Z = rng.integers(0, 3, size=(m, I.K)).astype(np.int8)
        Z[:, 5] = Z[:, 6]
        return Z

    rows = []
    for s in range(seeds):
        rng = np.random.default_rng(300 + s)
        L = I.Learner(types=["eq", "sum2"], Q=Q, E=E, rng=rng, sampler=obs)
        accepted = []
        for _ in range(n):
            c = (I.SPACE["eq"][6 * 3 + rng.integers(3)],) if rng.random() < 0.5 else \
                (("sum2", (int(rng.choice([0, 1, 2, 3, 4, 7])), 6), (int(rng.integers(3)),)),)
            c = tuple((t, tuple(sorted(ix)), vs) for t, ix, vs in c)
            t = I.Task(c)
            h, q, e, _ = L.solve(t)
            accepted.append((t, h))
        defective = [(t, h) for t, h in accepted if h is not None and not I.correct(h, t, rng)]
        sound = [(t, h) for t, h in accepted if h is not None and I.correct(h, t, rng)]
        creator_found = 0                                    # its own test: fresh observational batch
        for t, h in defective:
            Z = obs(rng, 16)
            creator_found += int(not np.array_equal(I.outcome(h, Z), t.query(Z)))
        for who, sampler in (("recipient, same observational access", obs), ("recipient, interventions", None)):
            found = 0
            false_alarm = 0
            for t, h in defective + sound:
                Z = sampler(rng, 16) if sampler else rng.integers(0, 3, size=(16, I.K)).astype(np.int8)
                bad = not np.array_equal(I.outcome(h, Z), t.query(Z))
                if (t, h) in defective:
                    found += bad
                else:
                    false_alarm += bad
            rows.append(dict(seed=s, who=who, defective=len(defective), sound=len(sound), found=found,
                             false_alarm=false_alarm, creator_found=creator_found))
        # a recipient given only the conclusions and no way to test them adopts every one
        rows.append(dict(seed=s, who="recipient, conclusions only, untested", defective=len(defective),
                         sound=len(sound), found=0, false_alarm=0, creator_found=creator_found))
    return rows


SCHEDULE = ["eq", "eq", "sum2", "sum2", "and2", "and2", "sum3", "sum3"]


def e4(seeds=6, per_gen=8, probe=6):
    """Generations. Each generation inherits per regime from the one before, solves its own tasks (types arrive on a
    schedule), and is probed, in isolation, on tasks of every type that nobody has solved."""
    regimes = {
        "nothing": dict(carry=(), meta=True),
        "solutions (conclusions, exclusive)": dict(carry=("conclusions",), meta=False),
        "concepts (library, eq, no meta)": dict(carry=("library",), meta=False),
        "concepts + meta": dict(carry=("library",), meta=True),
        "methods (types), no meta": dict(carry=("types",), meta=False),
        "methods + meta": dict(carry=("types",), meta=True),
        "methods + meta, new types searched beside eq": dict(carry=("types",), meta=True, meta_small=True),
        "methods + meta, beside eq, half the budget reserved": dict(carry=("types",), meta=True, meta_small=True,
                                                                    reserve=0.5),
        "methods + concepts + meta": dict(carry=("types", "library"), meta=True),
    }
    rows = []
    for s in range(seeds):
        for ri, (rname, r) in enumerate(regimes.items()):
            rng = np.random.default_rng([500 + s, ri])
            inh = {"types": ["eq"], "library": [], "conclusions": []}
            for g, sched in enumerate(SCHEDULE):
                kw = dict(types=list(inh["types"]) if "types" in r["carry"] else ["eq"], meta=r["meta"], Q=Q, E=E,
                          meta_small=r.get("meta_small", False), reserve=r.get("reserve", 0.0))
                if "library" in r["carry"]:
                    kw["library"] = list(inh["library"])
                if "conclusions" in r["carry"]:
                    kw.update(hypotheses=list(inh["conclusions"]), exclusive=g > 0)
                L = I.Learner(rng=rng, **kw)
                ok = 0
                for _ in range(per_gen):
                    t = I.random_task(rng, sched)
                    h, q, e, nt = L.solve(t)
                    good = I.correct(h, t, rng)
                    ok += good
                    if good:
                        for c in h:
                            if c not in L.library:
                                L.library.append(c)
                        if h not in inh["conclusions"]:
                            inh["conclusions"].append(h)
                inh["types"] = list(L.types)
                inh["library"] = list(L.library)
                pr = {}
                for tt in I.TYPES:                      # isolated probe: fresh learner with this generation's inheritance
                    succ = 0
                    for _ in range(probe):
                        P = I.Learner(rng=rng, **dict(kw, types=list(inh["types"]) if "types" in r["carry"] else ["eq"],
                                                      library=list(inh["library"]) if "library" in r["carry"] else [],
                                                      hypotheses=list(inh["conclusions"]) if "conclusions" in r["carry"]
                                                      else []))
                        t = I.random_task(rng, tt)
                        h, _, _, _ = P.solve(t)
                        succ += I.correct(h, t, rng)
                    pr[tt] = succ / probe
                rows.append(dict(seed=s, regime=rname, gen=g, scheduled=sched, own=ok / per_gen, types=list(L.types),
                                 library=len(L.library), **{f"probe_{k}": v for k, v in pr.items()}))
    return rows


def e5(seeds=6, gens=8, per_gen=8, audit=64, corrupt=0.3):
    """Use and challenge together. Each concept passed on is corrupted in transmission with probability `corrupt`
    (a wrong value on the same attributes). Each generation has the same audit budget of outcome queries to check
    what it inherited, against the task each concept came from (the world keeps old tasks queryable; the predecessor
    is not consulted). opaque: concepts without their task or reason, so nothing can be checked. full check: test the
    whole conclusion on 8 fresh states. certificate: re-query the concept's certificate, a background state with the outcomes as the concept's first
    attribute takes each value (3 queries; it decides whether the transmitted conclusion explains them). An entry is
    checked once; what the budget does not reach waits for the next generation."""
    rows = []
    for s in range(seeds):
        for mi, mode in enumerate(("opaque, trusted", "full check (8 queries each)", "certificate check (3 queries each)")):
            rng = np.random.default_rng([700 + s, mi])
            lib = []                                  # entries: (concept, task, hypothesis, witness, corrupted)
            for g in range(gens):
                checked = found = checked_bad = 0
                left = audit
                kept = []
                for ent in lib:
                    c, t, h, w, bad, done = ent
                    if done or mode.startswith("opaque") or left <= 0:
                        kept.append(ent)
                        continue
                    if mode.startswith("full"):
                        if left < 8:
                            kept.append(ent)
                            continue
                        left -= 8
                        Z = rng.integers(0, 3, size=(8, I.K)).astype(np.int8)
                        fail = not np.array_equal(I.outcome(h, Z), t.query(Z))
                    else:
                        if left < 3 or w is None:
                            kept.append(ent)
                            continue
                        left -= 3
                        Zw = np.repeat(w[None], 3, 0)
                        Zw[:, c[1][0]] = [0, 1, 2]
                        fail = not np.array_equal(I.outcome(h, Zw), t.query(Zw))
                    checked += 1
                    checked_bad += bad
                    if fail:
                        found += bad
                        continue
                    kept.append((c, t, h, w, bad, True))              # checked once; kept
                lib = kept
                L = I.Learner(types=list(I.TYPES[:2]), library=[e[0] for e in lib], meta=True, Q=Q, E=E, rng=rng)
                ok = 0
                for _ in range(per_gen):
                    t = I.random_task(rng, ("eq", "sum2")[rng.integers(2)])
                    h, q, e, _ = L.solve(t)
                    good = I.correct(h, t, rng)
                    ok += good
                    if good:
                        for c in h:
                            w = I.witness(c, t.h, rng)
                            w = None if w is None else w[0]          # the certificate's background state
                            bad = bool(rng.random() < corrupt)
                            c2 = c
                            if bad:
                                tt, ix, vs = c
                                c2 = (tt, ix, tuple((v + 1) % 3 for v in vs))
                            htx = tuple(c2 if x == c else x for x in h)      # the conclusion as transmitted
                            lib.append((c2, t, htx, w, bad, False))
                defects = sum(e[4] for e in lib)
                rows.append(dict(seed=s, mode=mode, gen=g, own=ok / per_gen, library=len(lib), defects=defects,
                                 defect_share=defects / len(lib) if lib else 0, checked=checked, checked_bad=checked_bad,
                                 found=found, backlog=sum(1 for e in lib if not e[5])))
    return rows


if __name__ == "__main__":
    import sys
    which = sys.argv[1]
    out = {"e1_e2": e1_e2, "e3": e3, "e4": e4, "e5": e5}[which]()
    json.dump(out, open(f"results/{which}.json", "w"), indent=1, default=str)
