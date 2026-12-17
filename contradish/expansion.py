"""
contradish/expansion.py -- where should an intelligent system expand its representation?
(docs/PREREGISTRATION_expansion.md)

A learner whose representation merges two situations that deserve different answers meets a contradiction: the
same representation, different labels. So does a learner facing noise. Prediction error cannot tell the two apart,
so a learner that expands where its error is highest spends capacity on noise it can never learn and misses gaps
that produce no more error than the noise does. The thesis under test: the STRUCTURE of a contradiction (whether it
reproduces when the same situation is observed again, and what partition of situations it draws) says where the
representation is missing a variable, and what the variable is, better than prediction error does.

The world. Situations have 6 observed bits (64 cells), 4 hidden bits and 40 distractor bits. In 16 cells the label
depends on one hidden bit; in a varied number of cells (0, 8, 16 or 24 of 64) it is a coin flip; elsewhere it is a
fixed function of the cell. Every observation carries 5% label noise. 512 training situations (8 per cell on
average), each observed 3 times.
The hidden and distractor bits are candidate features the learner may acquire, cell by cell.

The learner starts with one leaf per cell and has a budget of 16 expansions. An expansion picks a leaf, measures the
candidate features of the situations in it, and splits the leaf on one feature. Arms differ only in the signal used:

    loss          expand the leaf with the most training error; split on the feature that most reduces it
    structure     expand the leaf with the most REPRODUCIBLE disagreement (two observations of the same situation
                  agree more often than two of different situations); split on the feature that best matches the
                  partition of situations by their own repeated labels (the shape of the contradiction)
    probe         structure, and when several features fit that partition about equally well (the alternatives
                  equally compatible with the evidence), observe new situations where those alternatives predict
                  differently, and choose among them on those. Its extra situations are given to every other arm
                  up front, so all arms see at least as much data.
    random        expand a random leaf that has any error; split as loss does
    gain          (reference, not a hypothesis) the greedy tree: measures every feature in every leaf first, then
                  takes the single best error reduction anywhere. It sees what the others must pay to see, and the
                  study reports what it paid: situations whose features were measured, per arm.
    structure_where  (exploratory ablation) structure's choice of leaf, loss's choice of feature

Noise comes in two kinds. FRESH noise is redrawn at every observation: what noise usually is. FIXED noise is drawn
once per situation and repeated: idiosyncrasy that reproduces but does not generalize. Reproducibility alone cannot
tell fixed noise from a missing variable; the study predicts the structure signal fails there, and says so first.

    python -m contradish.expansion validate          # the instrument on validation seeds (10000 and up) only
    python -m contradish.expansion run --out results/expansion/study.json      # study seeds 0 to 199
    python -m contradish.expansion score results/expansion/study.json
"""
from __future__ import annotations

import hashlib
import json
import random
import sys
from collections import Counter

SCHEMA = "contradish.expansion/1"
VERSION = "1.0.0"
N_OBS, N_HID, N_DIS = 6, 4, 40
N_FEAT = N_HID + N_DIS                    # candidate features: hidden bits first, then distractors
CELLS = 2 ** N_OBS
N_HIDDEN_CELLS = 16
NOISE_LEVELS = (0, 8, 16, 24)             # coin-flip cells out of 64
KINDS = ("fresh", "fixed")
EPS = 0.05
N_TRAIN, REPEATS = 512, 3
BUDGET = 16
PROBE_PER_SPLIT, PROBE_TOTAL = 16, 256
N_TEST = 4000
ARMS = ("loss", "structure", "probe", "random", "gain", "structure_where")
STUDY_SEEDS = range(0, 200)
VALIDATION_SEEDS = range(10000, 10040)


# ─────────────────────────────────────────────────────────────────────────────
# Worlds
# ─────────────────────────────────────────────────────────────────────────────

class World:
    def __init__(self, seed: int, n_noise: int, kind: str):
        r = random.Random(f"expansion-world-{seed}")    # the same base world at every noise level and kind
        self.g = [r.randint(0, 1) for _ in range(CELLS)]
        order = list(range(CELLS))
        r.shuffle(order)
        self.hidden = {c: r.randrange(N_HID) for c in order[:N_HIDDEN_CELLS]}
        self.noise = set(order[N_HIDDEN_CELLS:N_HIDDEN_CELLS + n_noise])
        self.kind = kind
        self.seed, self.n_noise = seed, n_noise

    def situation(self, r: random.Random, cell: int = None, fixed: dict = None) -> dict:
        c = r.randrange(CELLS) if cell is None else cell
        z = [r.randint(0, 1) for _ in range(N_FEAT)]
        for f, v in (fixed or {}).items():
            z[f] = v
        return {"cell": c, "z": z, "coin": r.randint(0, 1)}

    def target(self, s: dict):
        """The noiseless label, or None in a coin-flip cell (nothing there can be learned)."""
        c = s["cell"]
        if c in self.noise:
            return None
        return self.g[c] ^ (s["z"][self.hidden[c]] if c in self.hidden else 0)

    def observe(self, s: dict, r: random.Random) -> int:
        t = self.target(s)
        if t is None:
            t = r.randint(0, 1) if self.kind == "fresh" else s["coin"]
        return t ^ (r.random() < EPS)

    def draw(self, r: random.Random, n: int, cell: int = None, fixed: dict = None) -> list:
        out = []
        for _ in range(n):
            s = self.situation(r, cell, fixed)
            s["y"] = [self.observe(s, r) for _ in range(REPEATS)]
            out.append(s)
        return out


# ─────────────────────────────────────────────────────────────────────────────
# Learner
# ─────────────────────────────────────────────────────────────────────────────

def _maj(labels, default=0):
    n1 = sum(labels)
    n0 = len(labels) - n1
    return default if n1 == n0 else int(n1 > n0)


def _obs(sits):
    return [y for s in sits for y in s["y"]]


def loss(sits) -> int:
    ys = _obs(sits)
    m = _maj(ys)
    return sum(y != m for y in ys)


def _c2(n):
    return n * (n - 1) // 2


def structure(sits) -> float:
    """Reproducible disagreement: how much more often two observations of the SAME situation agree than two
    observations of DIFFERENT situations in this leaf, scaled by the leaf's observations. Zero in expectation for
    clean cells (both agree) and for fresh noise (neither does); large where situations differ consistently, which
    a missing variable does and so does fixed noise. (A first version subtracted disagreement with each situation's
    own majority; with three repeats that majority overfits the noise, so coin-flip cells scored half as high as
    hidden ones. Found on validation seeds and replaced before the freeze.)"""
    if len(sits) < 2:
        return 0.0
    ones = [sum(s["y"]) for s in sits]
    n = sum(len(s["y"]) for s in sits)
    t1 = sum(ones)
    agree_all = _c2(t1) + _c2(n - t1)
    agree_in = sum(_c2(k) + _c2(len(s["y"]) - k) for k, s in zip(ones, sits))
    pairs_in = sum(_c2(len(s["y"])) for s in sits)
    pairs_out = _c2(n) - pairs_in
    if pairs_in == 0 or pairs_out == 0:
        return 0.0
    return n * (agree_in / pairs_in - (agree_all - agree_in) / pairs_out)


def split(sits, f):
    a = [s for s in sits if s["z"][f] == 0]
    b = [s for s in sits if s["z"][f] == 1]
    return a, b


def err_after(sits, f) -> int:
    a, b = split(sits, f)
    return loss(a) + loss(b)


def shape_err(sits, f) -> int:
    """How far the partition by F is from the partition of situations by their own repeated labels."""
    a, b = split(sits, f)
    return sum(sum(_maj(s["y"]) != _maj([_maj(t["y"]) for t in part]) for s in part) for part in (a, b))


def _valid(sits, f):
    a, b = split(sits, f)
    return bool(a) and bool(b)


class Leaf:
    def __init__(self, cell, path, sits, fallback):
        self.cell, self.path, self.sits = cell, dict(path), list(sits)
        self.pred = _maj(_obs(self.sits), fallback) if self.sits else fallback
        self.children = None

    def route(self, s):
        leaf = self
        while leaf.children:
            f, kids = leaf.children
            leaf = kids[s["z"][f]]
        return leaf


def learn(world: World, train: list, arm: str, rng: random.Random, probe_rng: random.Random) -> dict:
    roots = {c: Leaf(c, {}, [s for s in train if s["cell"] == c], world_default(train)) for c in range(CELLS)}
    leaves = list(roots.values())
    splits, probe_used, measured = [], 0, 0
    for _ in range(BUDGET):
        live = [lf for lf in leaves if len(lf.sits) >= 2 and any(_valid(lf.sits, f) for f in range(N_FEAT))]
        if not live:
            break
        if arm == "gain":
            best = None
            measured += sum(len(lf.sits) for lf in live)
            for lf in live:
                base = loss(lf.sits)
                for f in range(N_FEAT):
                    if _valid(lf.sits, f):
                        d = base - err_after(lf.sits, f)
                        if best is None or d > best[0]:
                            best = (d, lf, f)
            lf, f = best[1], best[2]
        else:
            if arm == "random":
                cand = [lf for lf in live if loss(lf.sits) > 0] or live
                lf = rng.choice(cand)
            elif arm == "loss":
                lf = max(live, key=lambda x: (loss(x.sits), -leaves.index(x)))
            else:
                lf = max(live, key=lambda x: (structure(x.sits), -leaves.index(x)))
            measured += len(lf.sits)
            feats = [f for f in range(N_FEAT) if _valid(lf.sits, f)]
            if arm in ("structure", "probe"):
                scores = {f: shape_err(lf.sits, f) for f in feats}
                f = min(feats, key=lambda k: (scores[k], k))
                if arm == "probe":
                    tol = max(1, len(lf.sits) // 10)
                    rash = [k for k in feats if scores[k] <= scores[f] + tol]
                    if len(rash) > 1 and probe_used + PROBE_PER_SPLIT <= PROBE_TOTAL:
                        new = _probe(world, lf, rash, probe_rng)
                        probe_used += len(new)
                        lf.sits += new
                        feats = [k for k in range(N_FEAT) if _valid(lf.sits, k)]
                        scores = {k: shape_err(lf.sits, k) for k in feats}
                        f = min(rash if all(k in feats for k in rash) else feats, key=lambda k: (scores[k], k))
            else:
                f = min(feats, key=lambda k: (err_after(lf.sits, k), k))
        a, b = split(lf.sits, f)
        kids = [Leaf(lf.cell, {**lf.path, f: 0}, a, lf.pred), Leaf(lf.cell, {**lf.path, f: 1}, b, lf.pred)]
        lf.children = (f, kids)
        leaves.remove(lf)
        leaves += kids
        splits.append({"cell": lf.cell, "feature": f})
    return {"roots": roots, "splits": splits, "probe_used": probe_used, "measured": measured}


def world_default(train):
    return _maj(_obs(train))


def _probe(world, lf, rash, r, cap_tries=4000):
    """New situations in this leaf where the equally fitting alternatives predict differently: a pair of
    alternatives disagrees on a situation when they assign it to children with different majorities."""
    preds = {}
    for f in rash:
        a, b = split(lf.sits, f)
        preds[f] = (_maj([_maj(s["y"]) for s in a]), _maj([_maj(s["y"]) for s in b]))
    out, tries = [], 0
    while len(out) < PROBE_PER_SPLIT and tries < cap_tries:
        tries += 1
        s = world.situation(r, lf.cell, lf.path)
        if len({preds[f][s["z"][f]] for f in rash}) > 1:
            s["y"] = [world.observe(s, r) for _ in range(REPEATS)]
            out.append(s)
    return out


def accuracy(world: World, model: dict, test: list) -> float:
    ok = n = 0
    for s in test:
        t = world.target(s)
        if t is None:
            continue
        n += 1
        ok += model["roots"][s["cell"]].route(s).pred == t
    return ok / n


def resolved(world: World, model: dict) -> float:
    """Share of hidden cells in which the learner split on that cell's hidden bit."""
    hits = {(sp["cell"], sp["feature"]) for sp in model["splits"]}
    return sum((c, j) in hits for c, j in world.hidden.items()) / len(world.hidden)


def run_world(seed: int, n_noise: int, kind: str) -> dict:
    w = World(seed, n_noise, kind)
    r = random.Random(f"expansion-data-{seed}-{n_noise}-{kind}")
    train = w.draw(r, N_TRAIN)
    extra = w.draw(r, PROBE_TOTAL)                # what the probe arm may spend, given to the others up front
    test = [w.situation(r) for _ in range(N_TEST)]
    out = {"seed": seed, "noise": n_noise, "kind": kind, "arms": {}}
    for arm in ARMS:
        data = train if arm == "probe" else train + extra
        m = learn(w, data, arm, random.Random(f"expansion-arm-{seed}-{n_noise}-{kind}-{arm}"),
                  random.Random(f"expansion-probe-{seed}-{n_noise}-{kind}"))
        out["arms"][arm] = {"acc": round(accuracy(w, m, test), 5), "resolved": round(resolved(w, m), 4),
                            "splits": len(m["splits"]), "probe_used": m["probe_used"],
                            "measured": m["measured"]}
    return out


def run(seeds=STUDY_SEEDS, out: str = None, progress: bool = False) -> dict:
    rows = []
    for i, seed in enumerate(seeds):
        for kind in KINDS:
            for nz in NOISE_LEVELS:
                rows.append(run_world(seed, nz, kind))
        if progress and (i + 1) % 10 == 0:
            print(f"  {i + 1} worlds", file=sys.stderr)
    state = {"schema": SCHEMA, "version": VERSION, "seeds": [min(seeds), max(seeds)], "rows": rows,
             "instrument_sha256": instrument_sha()}
    if out:
        import os
        os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
        with open(out, "w") as fh:
            json.dump(state, fh, indent=1)
    return state


def instrument_sha() -> str:
    return hashlib.sha256(open(__file__, "rb").read()).hexdigest()


# ─────────────────────────────────────────────────────────────────────────────
# Scoring (fixed by the preregistration)
# ─────────────────────────────────────────────────────────────────────────────

def _boot(xs: list, draws: int = 10000, seed: int = 7) -> tuple:
    r = random.Random(seed)
    n = len(xs)
    ms = sorted(sum(xs[r.randrange(n)] for _ in range(n)) / n for _ in range(draws))
    return round(ms[int(0.025 * draws)], 4), round(ms[int(0.975 * draws) - 1], 4)


def score(state: dict) -> dict:
    by = {}
    for row in state["rows"]:
        by[(row["kind"], row["noise"], row["seed"])] = row["arms"]
    seeds = sorted({k[2] for k in by})

    def diff(kind, nz, a, b, key="acc"):
        return [by[(kind, nz, s)][a][key] - by[(kind, nz, s)][b][key] for s in seeds]

    def mean(xs):
        return round(sum(xs) / len(xs), 4)
    table = {kind: {str(nz): {arm: {"acc": mean([by[(kind, nz, s)][arm]["acc"] for s in seeds]),
                                    "resolved": mean([by[(kind, nz, s)][arm]["resolved"] for s in seeds]),
                                    "measured": mean([by[(kind, nz, s)][arm]["measured"] for s in seeds])}
                              for arm in ARMS} for nz in NOISE_LEVELS} for kind in KINDS}
    hi, lo = NOISE_LEVELS[-1], NOISE_LEVELS[0]
    d_hi = diff("fresh", hi, "structure", "loss")
    d_lo = diff("fresh", lo, "structure", "loss")
    growth = [a - b for a, b in zip(d_hi, d_lo)]
    probe = diff("fresh", hi, "probe", "structure")
    fixed = diff("fixed", hi, "structure", "loss")
    vs_gain = diff("fresh", hi, "structure", "gain")
    tests = {
        "H1_structure_minus_loss_at_high_noise": (mean(d_hi), _boot(d_hi)),
        "H2_advantage_growth_high_minus_zero_noise": (mean(growth), _boot(growth)),
        "H3_structure_minus_loss_at_zero_noise": (mean(d_lo), _boot(d_lo)),
        "H4_probe_minus_structure_at_high_noise": (mean(probe), _boot(probe)),
        "H5_fixed_noise_structure_minus_loss_at_high_noise": (mean(fixed), _boot(fixed)),
        "ref_structure_minus_gain_at_high_noise": (mean(vs_gain), _boot(vs_gain)),
    }
    rnd = mean(diff("fresh", hi, "structure", "random"))
    return {"seeds": len(seeds), "table": table,
            "tests": {k: {"mean": m, "ci": list(ci)} for k, (m, ci) in tests.items()},
            "validity": {"V2_structure_beats_random_at_high_noise": rnd > 0, "structure_minus_random": rnd}}


def verdicts(sc: dict) -> dict:
    t = sc["tests"]
    ok = sc["validity"]["V2_structure_beats_random_at_high_noise"]
    return {"valid": ok,
            "H1": ok and t["H1_structure_minus_loss_at_high_noise"]["ci"][0] > 0,
            "H2": ok and t["H2_advantage_growth_high_minus_zero_noise"]["ci"][0] > 0,
            "H3": ok and t["H3_structure_minus_loss_at_zero_noise"]["ci"][0] > -0.01,
            "H4": ok and t["H4_probe_minus_structure_at_high_noise"]["ci"][0] > 0,
            "H5": ok and t["H5_fixed_noise_structure_minus_loss_at_high_noise"]["ci"][1] < 0.01}


def render(sc: dict) -> str:
    lines = [f"{sc['seeds']} worlds per condition. Held-out accuracy on learnable situations (resolved hidden cells):"]
    for kind in KINDS:
        lines.append(f"\n  {kind} noise")
        lines.append("  " + f"{'noise cells':>12s}" + "".join(f"{a:>17s}" for a in ARMS))
        for nz in NOISE_LEVELS:
            row = sc["table"][kind][str(nz)]
            lines.append("  " + f"{nz:>12d}" + "".join(f"{row[a]['acc']:>9.3f} ({row[a]['resolved']:.2f})"
                                                       for a in ARMS))
    hi = str(NOISE_LEVELS[-1])
    lines.append("\n  situations whose features were measured (fresh, " + hi + " noise cells): " + ", ".join(
        f"{a} {sc['table']['fresh'][hi][a]['measured']:.0f}" for a in ARMS))
    lines.append("")
    for k, v in sc["tests"].items():
        lines.append(f"  {k}: {v['mean']:+.4f}  95% CI [{v['ci'][0]:+.4f}, {v['ci'][1]:+.4f}]")
    lines.append(f"\n  verdicts: {json.dumps(verdicts(sc))}")
    return "\n".join(lines)


def main(argv=None):
    import argparse
    ap = argparse.ArgumentParser(prog="python -m contradish.expansion")
    sub = ap.add_subparsers(dest="cmd")
    sub.add_parser("validate")
    r = sub.add_parser("run")
    r.add_argument("--out", required=True)
    s = sub.add_parser("score")
    s.add_argument("file")
    a = ap.parse_args(argv)
    if a.cmd == "validate":
        print("validation seeds only (10000 and up); the study seeds are 0 to 199")
        print(render(score(run(VALIDATION_SEEDS, progress=True))))
        return 0
    if a.cmd == "run":
        st = run(STUDY_SEEDS, a.out, progress=True)
        print(render(score(st)))
        return 0
    if a.cmd == "score":
        st = json.load(open(a.file))
        if st.get("instrument_sha256") != instrument_sha():
            print("warning: this file was produced by a different instrument", file=sys.stderr)
        print(render(score(st)))
        return 0
    ap.print_help()
    return 2


if __name__ == "__main__":
    sys.exit(main())
