# SUPERSEDED: generate.py v1.0.0, the version reviewed in round 1. Kept unchanged below for the record; it is not used.
# Its flaws (probes stating tested rules; arm-named plans carrying every label) are described in ../REVIEW_round1.md.
"""Deterministic stimulus and session-plan generator for the encoding study. Standard library only.

    python3 -I generate.py --out materials/plans --n 330 --seed 20261227      # plans for n participant IDs
    python3 -I generate.py --check                                            # self-checks only

Every participant ID gets one plan per arm (A, E, N); the allocation service (allocate.py) chooses which plan runs
after the pretest. Plans are fully determined by (master seed, participant ID), so any plan can be regenerated and
audited. A manifest with SHA-256 digests of every file is written alongside.

Task: 6 binary cues; a hidden rule from R, the 120 two-cue conjunctions/disjunctions with optional negations.
Displays: raw (cues C1..C6) or encoded (features F1..F6 = M x mod 2, one fixed invertible matrix for everyone).
"""
import argparse
import hashlib
import itertools
import json
import os
import random

CUES = 6
CASES = [tuple(c) for c in itertools.product((0, 1), repeat=CUES)]
# unit upper-triangular over GF(2) with one extra mixing entry: invertible, rule-independent, the same for everyone
M = [[1, 1, 0, 0, 0, 1],
     [0, 1, 1, 0, 0, 0],
     [0, 0, 1, 1, 0, 0],
     [0, 0, 0, 1, 1, 0],
     [0, 0, 0, 0, 1, 1],
     [0, 0, 0, 0, 0, 1]]
VERSION = "1.0.0"


def encode(x):
    return tuple(sum(M[i][j] & x[j] for j in range(CUES)) % 2 for i in range(CUES))


def rules():
    """All 120 rules as (i, j, si, sj, op); distinct functions on the 64 cases."""
    out = []
    for i, j in itertools.combinations(range(CUES), 2):
        for si, sj in itertools.product((0, 1), repeat=2):
            for op in ("and", "or"):
                out.append((i, j, si, sj, op))
    return out


def apply_rule(r, x):
    i, j, si, sj, op = r
    a, b = x[i] ^ si, x[j] ^ sj
    return (a & b) if op == "and" else (a | b)


def rule_text(r):
    """Participant-facing statement of a rule (used only in rule-given feasibility probes and debriefing)."""
    i, j, si, sj, op = r
    lit = lambda k, s: "C%d is %s" % (k + 1, "OFF" if s else "ON")  # noqa: E731
    return "Approve if %s %s %s." % (lit(i, si), "AND" if op == "and" else "OR", lit(j, sj))


def encoded_support(r):
    """Number of encoded features the rule depends on (difficulty in encoded coordinates)."""
    inv = {encode(x): x for x in CASES}
    dep = 0
    for k in range(CUES):
        flips = False
        for z in inv:
            z2 = tuple(v ^ (t == k) for t, v in enumerate(z))
            if apply_rule(r, inv[z]) != apply_rule(r, inv[z2]):
                flips = True
                break
        dep += flips
    return dep


def balanced_items(rng, r, n, exclude=()):
    """n cases (n even), half approve and half deny under rule r, no repeats, avoiding `exclude`."""
    pos = [x for x in CASES if apply_rule(r, x) == 1 and x not in exclude]
    neg = [x for x in CASES if apply_rule(r, x) == 0 and x not in exclude]
    rng.shuffle(pos)
    rng.shuffle(neg)
    k = n // 2
    if len(pos) < k or len(neg) < k:
        raise ValueError("not enough cases for a balanced set")
    items = [(x, 1) for x in pos[:k]] + [(x, 0) for x in neg[:k]]
    rng.shuffle(items)
    return items


def random_items(rng, r, n):
    """n cases drawn with replacement from the uniform distribution (assisted and learning trials)."""
    return [(x, apply_rule(r, x)) for x in (rng.choice(CASES) for _ in range(n))]


def item_record(x, y, rule_id, kind, k):
    return {"id": "%s-%03d" % (kind, k), "x": list(x), "z": list(encode(x)), "label": y, "rule": rule_id,
            "kind": kind}


def pick_rules(rng, R):
    """Five distinct rules for one participant: R0 (pre-acquired), P (pretest learning), R1 and R2 (exposure),
    Q (transfer), drawn uniformly without replacement. A participant's rules and items are the same in every arm's
    plan, so randomizing the arm balances rule difficulty (including encoded support) across arms in expectation;
    encoded support is recorded for each rule and enters the analysis as a covariate check."""
    picks = rng.sample(range(len(R)), 5)
    return dict(zip(("R0", "P", "R1", "R2", "Q"), picks))


def plan(pid, master_seed):
    seed = int(hashlib.sha256(("%s|%s" % (master_seed, pid)).encode()).hexdigest()[:16], 16)
    rng = random.Random(seed)
    R = rules()
    rs = pick_rules(rng, R)
    blocks = []

    def add(name, kind, rule_key, items, **kw):
        blocks.append(dict({"name": name, "type": kind, "rule": rs[rule_key] if rule_key else None,
                            "items": [item_record(x, y, rs[rule_key] if rule_key else None, name, k)
                                      for k, (x, y) in enumerate(items)]}, **kw))

    # day 0 -------------------------------------------------------------------------------------------------------
    # R0 acquisition: up to 4 blocks of 20 with feedback; criterion 18/20 in one block
    for b in range(4):
        add("d0_R0_learn_%d" % b, "learn", "R0", balanced_items(rng, R[rs["R0"]], 20), criterion=18, day=0,
            stop_on_criterion=True)
    r0_base = balanced_items(rng, R[rs["R0"]], 20)                       # fresh items: baseline B0 (not the
    add("d0_R0_baseline", "test", "R0", r0_base, day=0)                 # criterion block, to limit RTM)
    add("d0_pre_learn", "learn", "P", random_items(rng, R[rs["P"]], 16), day=0)
    add("d0_pre_test", "test", "P", balanced_items(rng, R[rs["P"]], 20), day=0, covariate=True)
    # exposure (arm-specific display), filled in per arm below
    exposure = {"R1": random_items(rng, R[rs["R1"]], 30), "R2": random_items(rng, R[rs["R2"]], 30)}
    probes = {"R1": balanced_items(rng, R[rs["R1"]], 6), "R2": balanced_items(rng, R[rs["R2"]], 6)}
    # tests: T1 (end of day 0) and T2 (day 7); each item carries the rule it was generated under
    def tag(items, key):
        return [(x, y, key) for x, y in items]
    t1 = {"Y1": tag(balanced_items(rng, R[rs["R1"]], 10), "R1") + tag(balanced_items(rng, R[rs["R2"]], 10), "R2"),
          "Y2": tag(balanced_items(rng, R[rs["R0"]], 20), "R0")}
    # no aided block on day 0: the decoder first appears after the last unaided test on day 7, so it cannot teach
    # arm E the mapping before the unaided outcome is measured
    t2 = {"Y1": tag(balanced_items(rng, R[rs["R1"]], 20), "R1") + tag(balanced_items(rng, R[rs["R2"]], 20), "R2"),
          "Y2": tag(balanced_items(rng, R[rs["R0"]], 20), "R0") + tag(balanced_items(rng, R[rs["R0"]], 20), "R0"),
          "Y3_learn": tag(random_items(rng, R[rs["Q"]], 20), "Q"),
          "Y3_test": tag(balanced_items(rng, R[rs["Q"]], 20), "Q"),
          "Y4": tag(balanced_items(rng, R[rs["R1"]], 20), "R1") + tag(balanced_items(rng, R[rs["R2"]], 20), "R2")}
    for t in (t1, t2):
        for k in t:
            if k != "Y3_learn":
                rng.shuffle(t[k])
    common_tail = [("d0_T1_unaided_Y1", "test", t1["Y1"], {"day": 0, "aid": False}),
                   ("d0_T1_unaided_Y2", "test", t1["Y2"], {"day": 0, "aid": False}),
                   ("d7_T2_unaided_Y1", "test", t2["Y1"], {"day": 7, "aid": False}),
                   ("d7_T2_unaided_Y2", "test", t2["Y2"], {"day": 7, "aid": False}),
                   ("d7_T2_Y3_learn", "learn", t2["Y3_learn"], {"day": 7, "aid": False}),
                   ("d7_T2_Y3_test", "test", t2["Y3_test"], {"day": 7, "aid": False}),
                   ("d7_T2_aided_Y4", "test", t2["Y4"], {"day": 7, "aid": True})]

    plans = {}
    for arm in ("A", "E", "N"):
        b = [dict(blk) for blk in blocks]
        if arm in ("A", "E"):
            for key in ("R1", "R2"):
                b.append({"name": "d0_probe_%s" % key, "type": "probe", "rule": rs[key], "display": arm,
                          "rule_text": rule_text(R[rs[key]]), "day": 0,
                          "items": [item_record(x, y, rs[key], "probe_" + key, k)
                                    for k, (x, y) in enumerate(probes[key])]})
                b.append({"name": "d0_assist_%s" % key, "type": "assisted", "rule": rs[key], "display": arm,
                          "day": 0, "cap_s": 60,
                          "items": [item_record(x, y, rs[key], "assist_" + key, k)
                                    for k, (x, y) in enumerate(exposure[key])]})
        else:
            # wall-clock matched to the pilot median of A/E exposure time (placeholder 10 min until the pilot)
            b.append({"name": "d0_filler", "type": "filler", "rule": None, "day": 0, "minutes": 10,
                      "items": [{"id": "filler-%03d" % k} for k in range(200)]})
        for name, kind, items, kw in common_tail:
            recs = [item_record(x, y, rs[key], name, k) for k, (x, y, key) in enumerate(items)]
            keys = {key for _, _, key in items}
            blk = dict({"name": name, "type": kind, "rule": rs[keys.pop()] if len(keys) == 1 else None,
                        "items": recs}, **kw)
            if kw.get("aid"):
                blk["aid_kind"] = "decoder" if arm == "E" else "placebo_card"
            b.append(blk)
        plans[arm] = {"schema": "encoding-study/plan-1", "version": VERSION, "pid": pid, "arm": arm,
                      "master_seed": master_seed, "rules": {k: {"id": v, "spec": R[v], "text": rule_text(R[v]),
                                                                  "encoded_support": encoded_support(R[v])}
                                                              for k, v in rs.items()},
                      "encoding_matrix": M, "blocks": b}
    return plans


def decoder_table():
    return [{"raw": list(x), "encoded": list(encode(x))} for x in CASES]


def self_check():
    R = rules()
    funcs = {tuple(apply_rule(r, x) for x in CASES) for r in R}
    assert len(R) == 120 and len(funcs) == 120, "rule class"
    assert len({encode(x) for x in CASES}) == 64, "encoding is a bijection"
    p = plan("P0001", 20261227)
    for arm in ("A", "E", "N"):
        for blk in p[arm]["blocks"]:
            if blk["type"] == "test" and blk["name"] != "d0_pre_test":
                ys = [it["label"] for it in blk["items"]]
                assert sum(ys) * 2 == len(ys), ("balanced", blk["name"])
    # A and E show identical labels on identical cases in every block; only the display differs
    ba = [blk for blk in p["A"]["blocks"]]
    be = [blk for blk in p["E"]["blocks"]]
    assert [b["name"] for b in ba] == [b["name"] for b in be]
    for x, y in zip(ba, be):
        assert [(i["x"], i["label"]) for i in x["items"]] == [(i["x"], i["label"]) for i in y["items"]]
    # label audit (pilot criterion G4): every label recomputed from its rule, every encoded vector from M
    for pid in ("P0001", "P0002", "P0003", "P0004", "P0005"):
        q = plan(pid, 20261227)
        for arm in ("A", "E", "N"):
            blocks = q[arm]["blocks"]
            for blk in blocks:
                for it in blk["items"]:
                    if "x" in it:
                        assert it["label"] == apply_rule(R[it["rule"]], tuple(it["x"])), ("label", pid, it["id"])
                        assert tuple(it["z"]) == encode(tuple(it["x"])), ("encoding", pid, it["id"])
            # the aid appears only after the last unaided test of its day
            for day in (0, 7):
                names = [(b["name"], b.get("aid", False), b["type"]) for b in blocks if b["day"] == day]
                aided = [i for i, (_, a, _) in enumerate(names) if a]
                unaided = [i for i, (_, a, t) in enumerate(names) if not a and t == "test"]
                assert not aided or not unaided or min(aided) > max(unaided), ("aid order", day)
            assert not any(b.get("aid") and b["day"] == 0 for b in blocks), "no aid on day 0"
            if arm == "N":
                ex = {q[arm]["rules"]["R1"]["id"], q[arm]["rules"]["R2"]["id"]}
                assert not any(b["type"] in ("probe", "assisted", "learn") and b.get("rule") in ex for b in blocks), \
                    "arm N has no exposure to R1/R2"
    # determinism
    assert json.dumps(plan("P0001", 20261227), sort_keys=True) == json.dumps(p, sort_keys=True)
    return "generator self-checks passed: 120 distinct rules; encoding bijective; balanced tests; A and E identical " \
           "in cases and labels; every label and encoded vector recomputed; aid only after the last unaided test; " \
           "arm N unexposed to R1/R2; deterministic"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out")
    ap.add_argument("--n", type=int, default=0)
    ap.add_argument("--seed", type=int, default=20261227)
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args()
    print(self_check())
    if a.check or not a.out:
        return
    os.makedirs(a.out, exist_ok=True)
    manifest = {}
    for k in range(1, a.n + 1):
        pid = "P%04d" % k
        for arm, pl in plan(pid, a.seed).items():
            path = os.path.join(a.out, "%s_%s.json" % (pid, arm))
            data = json.dumps(pl, sort_keys=True, indent=0).encode()
            with open(path, "wb") as fh:
                fh.write(data)
            manifest[os.path.basename(path)] = hashlib.sha256(data).hexdigest()
    dt = json.dumps(decoder_table(), indent=0).encode()
    with open(os.path.join(a.out, "decoder_table.json"), "wb") as fh:
        fh.write(dt)
    manifest["decoder_table.json"] = hashlib.sha256(dt).hexdigest()
    with open(os.path.join(a.out, "MANIFEST.json"), "w") as fh:
        json.dump({"version": VERSION, "seed": a.seed, "n": a.n, "sha256": manifest}, fh, indent=1, sort_keys=True)
    print("wrote %d plans and a manifest to %s" % (3 * a.n, a.out))


if __name__ == "__main__":
    main()
