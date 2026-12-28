"""Deterministic stimulus and session-plan generator for the encoding study. Standard library only.

    python3 -I generate.py --out materials/plans --n 330 --seed SEED     # keys + client plans for n participant IDs
    python3 -I generate.py --check                                       # self-checks (5 IDs)
    python3 -I generate.py --check-ids 600                               # label/encoding audit of every planned ID

Version 1.1 (after independent review). Each participant ID gets:
  - a KEY plan per arm (keys/PID_ARM.json): every item with its label, rule, encoded vector and whether the case was
    seen during exposure. Keys stay on the study server: the scorer and the allocation service use them, the
    participant never receives them.
  - CLIENT plans the runner loads: one pre-allocation session (identical for every arm: R0 learning, R0 baseline,
    pretest) and, per arm, a day-0 session and a day-7 session. Client files are named by unguessable tokens derived
    from the secret master seed, carry no arm name, and contain labels only where the participant is shown them
    anyway (learning feedback and the assistant's suggestion); every test item is unlabelled.

Task: 6 binary cues; a hidden rule from R, the 120 two-cue conjunctions/disjunctions with optional negations.
Displays: raw (cues C1..C6) or encoded (features F1..F6 = M x mod 2, one fixed invertible matrix for everyone).
Feasibility probes state a rule, but only practice rules PR1 and PR2, which are never tested; no tested rule's text
is ever shown (checked).
"""
import argparse
import hashlib
import hmac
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
VERSION = "1.2.0"
EXAMPLE_SEED = "example-seed-not-for-use-with-participants"
ROLES = ("R0", "P", "PR1", "PR2", "R1", "R2", "Q")
TESTED = ("R0", "P", "R1", "R2", "Q")
WORDS = ["river", "stone", "lantern", "meadow", "candle", "harbor", "pepper", "window", "violin", "marble", "garden",
         "pencil", "cloud", "basket", "copper", "island", "ladder", "orchard", "saddle", "tunnel"]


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
    """Participant-facing statement of a rule: shown only for practice rules PR1/PR2 and in the debriefing."""
    i, j, si, sj, op = r
    lit = lambda k, s: "C%d is %s" % (k + 1, "OFF" if s else "ON")  # noqa: E731
    return "Approve if %s %s %s." % (lit(i, si), "AND" if op == "and" else "OR", lit(j, sj))


def encoded_support(r):
    """Number of encoded features the rule depends on (difficulty in encoded coordinates)."""
    inv = {encode(x): x for x in CASES}
    dep = 0
    for k in range(CUES):
        for z in inv:
            z2 = tuple(v ^ (t == k) for t, v in enumerate(z))
            if apply_rule(r, inv[z]) != apply_rule(r, inv[z2]):
                dep += 1
                break
    return dep


def random_items(rng, r, n):
    """n cases drawn with replacement from the uniform distribution (assisted and learning trials)."""
    return [(x, apply_rule(r, x)) for x in (rng.choice(CASES) for _ in range(n))]


def balanced_items(rng, r, n, seen=frozenset(), used=None):
    """n cases (n even), half approve and half deny under rule r, no repeat within the block. Cases not seen during
    exposure, and cases used least often in earlier tests, are taken first; conjunctions have only 16 approve cases,
    so some reuse is unavoidable and is recorded."""
    used = used if used is not None else {}
    out = []
    for y in (1, 0):
        pool = [x for x in CASES if apply_rule(r, x) == y]
        rng.shuffle(pool)
        pool.sort(key=lambda x: (x in seen, used.get(x, 0)))
        if len(pool) < n // 2:
            raise ValueError("not enough cases")
        out += [(x, y) for x in pool[:n // 2]]
    for x, _ in out:
        used[x] = used.get(x, 0) + 1
    rng.shuffle(out)
    return out


def item_record(x, y, rule_id, kind, k, seen=None):
    rec = {"id": "%s-%03d" % (kind, k), "x": list(x), "z": list(encode(x)), "label": y, "rule": rule_id,
           "kind": kind}
    if seen is not None:
        rec["seen_in_exposure"] = bool(x in seen)
    return rec


def _mac(master_seed, *parts):
    return hmac.new(str(master_seed).encode(), "|".join(str(p) for p in parts).encode(), hashlib.sha256).hexdigest()


def token(master_seed, *parts):
    """Session credential: HMAC of the participant and session under the secret master seed. Unguessable without the
    seed; knowing one's own token reveals nothing about the seed (it must be a high-entropy random string)."""
    return _mac(master_seed, "token", *parts)[:32]


def plan(pid, master_seed):
    """Key plans for one participant ID: {arm: key plan}. Blocks carry `session` in {pre, d0, d7}."""
    rng = random.Random(int(_mac(master_seed, "stimuli", pid)[:16], 16))
    R = rules()
    # tested rules first; practice rules then use cue pairs that no tested rule uses (so no practice rule is a tested
    # rule, its complement, or any rule on the same pair of cues)
    tested = rng.sample(range(len(R)), len(TESTED))
    pairs = {R[k][:2] for k in tested}
    pool = [k for k in range(len(R)) if R[k][:2] not in pairs]
    practice = rng.sample(pool, 2)
    rs = dict(zip(TESTED, tested))
    rs.update({"PR1": practice[0], "PR2": practice[1]})
    pre = []

    def blk(name, kind, role, items, session, day, seen=None, **kw):
        rid = rs[role] if role else None
        return dict({"name": name, "type": kind, "rule": rid, "session": session, "day": day,
                     "items": [item_record(x, y, rid, name, k, seen) for k, (x, y) in enumerate(items)]}, **kw)

    # pre-allocation session (identical in every arm) ------------------------------------------------------------
    r0_used = {}
    for b in range(4):
        pre.append(blk("d0_R0_learn_%d" % b, "learn", "R0", balanced_items(rng, R[rs["R0"]], 20, used=r0_used), "pre",
                       0, criterion=18, stop_on_criterion=True))
    # B0: fresh trials (not the criterion block), on the cases least used during learning; with 64 cases some overlap
    # with learning is unavoidable and is recorded per item (seen_in_learning)
    r0_learn_cases = frozenset(r0_used)
    b0_items = balanced_items(rng, R[rs["R0"]], 20, used=dict(r0_used))
    b0 = blk("d0_R0_baseline", "test", "R0", b0_items, "pre", 0)
    for it in b0["items"]:
        it["seen_in_learning"] = tuple(it["x"]) in r0_learn_cases
    pre.append(b0)
    pre.append(blk("d0_pre_learn", "learn", "P", random_items(rng, R[rs["P"]], 16), "pre", 0))
    pre.append(blk("d0_pre_test", "test", "P", balanced_items(rng, R[rs["P"]], 20), "pre", 0, covariate=True))
    # exposure material (A and E) ------------------------------------------------------------------------------
    exposure = {k: random_items(rng, R[rs[k]], 30) for k in ("R1", "R2")}
    seen = {k: frozenset(x for x, _ in exposure[k]) for k in ("R1", "R2")}
    probes = {k: balanced_items(rng, R[rs[k]], 6) for k in ("PR1", "PR2")}
    filler = [(rng.choice(WORDS), rng.choice(WORDS)) for _ in range(400)]
    # tests: unseen and least-used cases first; every item carries its rule and a seen flag -------------------------
    used = {k: {} for k in ("R0", "R1", "R2")}

    def rule_items(n_each):
        out = []
        for k in ("R1", "R2"):
            out += [(x, y, k) for x, y in balanced_items(rng, R[rs[k]], n_each, seen[k], used[k])]
        rng.shuffle(out)
        return out

    t1_y1 = rule_items(10)
    t1_y2 = [(x, y, "R0") for x, y in balanced_items(rng, R[rs["R0"]], 20, used=used["R0"])]
    t2_y1 = rule_items(20)
    t2_y2 = [(x, y, "R0") for x, y in balanced_items(rng, R[rs["R0"]], 20, used=used["R0"])]
    t2_y2 += [(x, y, "R0") for x, y in balanced_items(rng, R[rs["R0"]], 20, used=used["R0"])]
    rng.shuffle(t2_y2)
    y3_learn = [(x, y, "Q") for x, y in random_items(rng, R[rs["Q"]], 20)]
    y3_test = [(x, y, "Q") for x, y in balanced_items(rng, R[rs["Q"]], 20)]
    t2_y4 = rule_items(20)

    def tail_block(name, kind, items, session, day, display=None, reveal=False):
        recs = [item_record(x, y, rs[k], name, i, seen.get(k)) for i, (x, y, k) in enumerate(items)]
        keys = {k for _, _, k in items}
        b = {"name": name, "type": kind, "rule": rs[keys.pop()] if len(keys) == 1 else None, "session": session,
             "day": day, "items": recs}
        if display:
            b["display"] = display
        if reveal:
            b["reveal"] = True
        return b

    plans = {}
    for arm in ("A", "E", "N"):
        d0, d7 = [], []
        if arm in ("A", "E"):
            for pk, ek in (("PR1", "R1"), ("PR2", "R2")):
                d0.append({"name": "d0_probe_%s" % pk, "type": "probe", "rule": rs[pk], "display": arm,
                           "reveal": arm == "E", "rule_text": rule_text(R[rs[pk]]), "session": "d0", "day": 0,
                           "cap_s": 60,
                           "items": [item_record(x, y, rs[pk], "probe_" + pk, i) for i, (x, y) in
                                     enumerate(probes[pk])]})
                d0.append({"name": "d0_assist_%s" % ek, "type": "assisted", "rule": rs[ek], "display": arm,
                           "reveal": arm == "E", "session": "d0", "day": 0, "cap_s": 60,
                           "items": [item_record(x, y, rs[ek], "assist_" + ek, i) for i, (x, y) in
                                     enumerate(exposure[ek])]})
        else:
            # wall-clock matched to the pilot median of A/E exposure time (placeholder 10 min until the pilot)
            d0.append({"name": "d0_filler", "type": "filler", "rule": None, "session": "d0", "day": 0, "minutes": 10,
                       "items": [{"id": "filler-%03d" % i, "w1": w1, "w2": w2} for i, (w1, w2) in enumerate(filler)]})
        d0.append(tail_block("d0_T1_unaided_Y1", "test", t1_y1, "d0", 0))
        d0.append(tail_block("d0_T1_unaided_Y2", "test", t1_y2, "d0", 0))
        d7.append(tail_block("d7_T2_unaided_Y1", "test", t2_y1, "d7", 7))
        d7.append(tail_block("d7_T2_unaided_Y2", "test", t2_y2, "d7", 7))
        d7.append(tail_block("d7_T2_Y3_learn", "learn", y3_learn, "d7", 7))
        d7.append(tail_block("d7_T2_Y3_test", "test", y3_test, "d7", 7))
        # last: the same exposed rules shown exactly as each arm practised them, without the suggestion: features with
        # the raw reveal for E (as in exposure), raw cues for A and N; no lookup table to operate
        d7.append(tail_block("d7_T2_format_Y4", "test", t2_y4, "d7", 7, display="E" if arm == "E" else "A",
                             reveal=arm == "E"))
        plans[arm] = {"schema": "encoding-study/key-1", "version": VERSION, "pid": pid, "arm": arm,
                      "rules": {k: {"id": v, "spec": R[v], "text": rule_text(R[v]),
                                    "encoded_support": encoded_support(R[v])} for k, v in rs.items()},
                      "encoding_matrix": M, "blocks": pre + d0 + d7,
                      "tokens": {"pre": token(master_seed, pid, "pre"), "d0": token(master_seed, pid, arm, "d0"),
                                 "d7": token(master_seed, pid, arm, "d7")}}
    return plans


def client_view(key, session):
    """What the runner receives for one session: no arm name, no rule identity, no labels on test or probe items."""
    out = []
    for b in key["blocks"]:
        if b["session"] != session:
            continue
        c = {k: v for k, v in b.items() if k in ("name", "type", "display", "reveal", "rule_text", "cap_s",
                                                   "minutes", "criterion", "stop_on_criterion", "day")}
        items = []
        for it in b["items"]:
            ci = {k: v for k, v in it.items() if k in ("id", "x", "w1", "w2")}
            if b.get("display") == "E":
                ci["z"] = it["z"]
            if b["type"] in ("learn", "assisted"):
                ci["label"] = it["label"]             # shown anyway: feedback, or the assistant's suggestion
            items.append(ci)
        c["items"] = items
        out.append(c)
    return {"schema": "encoding-study/client-1", "version": VERSION, "pid": key["pid"], "session": session,
            "token": key["tokens"][session], "blocks": out}


def audit(pids, seed):
    """Recompute every label and encoded vector, and check what clients can see. Returns the number of plans."""
    R = rules()
    n = 0
    for pid in pids:
        q = plan(pid, seed)
        tested_texts = {q["A"]["rules"][k]["text"] for k in TESTED}
        tested_pairs = {tuple(q["A"]["rules"][k]["spec"][:2]) for k in TESTED}
        for k in ("PR1", "PR2"):
            assert tuple(q["A"]["rules"][k]["spec"][:2]) not in tested_pairs, ("practice rule shares cues", pid)
        for arm in ("A", "E", "N"):
            key = q[arm]
            n += 1
            for b in key["blocks"]:
                for it in b["items"]:
                    if "x" in it:
                        assert it["label"] == apply_rule(R[it["rule"]], tuple(it["x"])), ("label", pid, it["id"])
                        assert tuple(it["z"]) == encode(tuple(it["x"])), ("encoding", pid, it["id"])
            for s in ("pre", "d0", "d7"):
                cv = client_view(key, s)
                txt = json.dumps(cv)
                for b in cv["blocks"]:
                    assert b.get("rule_text") not in tested_texts, ("tested rule text shown", pid, b["name"])
                    if b["type"] in ("test", "probe"):
                        assert all("label" not in it for it in b["items"]), ("label leaked", pid, b["name"])
                assert '"arm"' not in txt and '"rule"' not in txt, ("arm or rule id leaked", pid, s)
    return n


def self_check():
    R = rules()
    funcs = {tuple(apply_rule(r, x) for x in CASES) for r in R}
    assert len(R) == 120 and len(funcs) == 120, "rule class"
    assert len({encode(x) for x in CASES}) == 64, "encoding is a bijection"
    p = plan("P0001", 20261227)
    for arm in ("A", "E", "N"):
        for b in p[arm]["blocks"]:
            if b["type"] == "test":
                ys = [it["label"] for it in b["items"]]
                assert sum(ys) * 2 == len(ys), ("balanced", b["name"])
    ba, be, bn = p["A"]["blocks"], p["E"]["blocks"], p["N"]["blocks"]
    assert [b["name"] for b in ba] == [b["name"] for b in be]
    for x, y in zip(ba, be):
        assert [(i["x"], i["label"]) for i in x["items"]] == [(i["x"], i["label"]) for i in y["items"]]
    # the pre-allocation session is identical in every arm (so allocation can follow it)
    assert client_view(p["A"], "pre") == client_view(p["E"], "pre") == client_view(p["N"], "pre")
    for arm in ("A", "E", "N"):
        blocks = p[arm]["blocks"]
        assert not any(b["day"] == 0 and b.get("display") and b["type"] == "test" for b in blocks), "no aid on day 0"
        d7 = [b for b in blocks if b["day"] == 7]
        fmt = [i for i, b in enumerate(d7) if b["name"] == "d7_T2_format_Y4"]
        un = [i for i, b in enumerate(d7) if b["type"] == "test" and b["name"] != "d7_T2_format_Y4"]
        assert fmt and min(fmt) > max(un), "format-matched block only after the last unaided test"
        if arm == "N":
            ex = {p[arm]["rules"][k]["id"] for k in ("R1", "R2", "PR1", "PR2")}
            assert not any(b["type"] in ("probe", "assisted", "learn") and b.get("rule") in ex for b in blocks)
    for arm in ("A", "E", "N"):
        for b in p[arm]["blocks"]:
            if b["type"] == "test" and b["name"] != "d7_T2_format_Y4":
                assert not b.get("reveal") and b.get("display") in (None, "A"), ("unaided test is raw", b["name"])
    n = audit(["P%04d" % k for k in range(1, 6)], 20261227)
    assert json.dumps(plan("P0001", 20261227), sort_keys=True) == json.dumps(p, sort_keys=True), "determinism"
    seen_share = [it["seen_in_exposure"] for b in p["A"]["blocks"] if b["name"] == "d7_T2_unaided_Y1"
                  for it in b["items"]]
    return ("generator self-checks passed (v%s): 120 distinct rules; encoding bijective; balanced tests; A and E "
            "identical in cases and labels; pre-allocation session identical in all arms; %d plans audited (labels, "
            "encodings, no tested rule text, no test labels, no arm or rule id in client files); format-matched "
            "block last; arm N unexposed; deterministic. Day-7 Y1 items seen during exposure in P0001: %d of %d"
            % (VERSION, n, sum(seen_share), len(seen_share)))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out")
    ap.add_argument("--n", type=int, default=0)
    ap.add_argument("--seed", default=None, help="master seed: a random string of at least 32 hex characters")
    ap.add_argument("--example", action="store_true", help="write example plans with the public example seed")
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--check-ids", type=int, default=0)
    a = ap.parse_args()
    print(self_check())
    if a.example:
        a.seed = EXAMPLE_SEED
    elif a.out:
        if not a.seed or len(a.seed) < 32 or any(ch not in "0123456789abcdef" for ch in a.seed.lower()):
            raise SystemExit("refusing to write participant plans: --seed must be at least 32 hex characters from a "
                             "cryptographic random source (e.g. python3 -c 'import secrets; print(secrets.token_hex(32))');"
                             " use --example for public example plans")
    if a.check_ids:
        n = audit(["P%04d" % k for k in range(1, a.check_ids + 1)], a.seed or EXAMPLE_SEED)
        print("audit passed for %d participant IDs (%d key plans): every label and encoded vector recomputed; no "
              "tested rule text, test label, arm or rule id in any client file" % (a.check_ids, n))
    if a.check or not a.out:
        return
    for sub in ("keys", "client"):
        os.makedirs(os.path.join(a.out, sub), exist_ok=True)
    manifest = {}

    def write(rel, obj):
        data = json.dumps(obj, sort_keys=True, indent=0).encode()
        with open(os.path.join(a.out, rel), "wb") as fh:
            fh.write(data)
        manifest[rel] = hashlib.sha256(data).hexdigest()

    index = {}
    for k in range(1, a.n + 1):
        pid = "P%04d" % k
        q = plan(pid, a.seed)
        write("client/%s.json" % q["A"]["tokens"]["pre"], client_view(q["A"], "pre"))
        index[pid] = {"pre": q["A"]["tokens"]["pre"]}
        for arm, key in q.items():
            write("keys/%s_%s.json" % (pid, arm), key)
            for s in ("d0", "d7"):
                write("client/%s.json" % key["tokens"][s], client_view(key, s))
            index[pid][arm] = {"d0": key["tokens"]["d0"], "d7": key["tokens"]["d7"]}
    write("keys/TOKEN_INDEX.json", index)            # server only: pid -> session tokens
    with open(os.path.join(a.out, "MANIFEST.json"), "w") as fh:
        json.dump({"version": VERSION, "seed": a.seed, "n": a.n, "sha256": manifest}, fh, indent=1, sort_keys=True)
    print("wrote keys and client plans for %d participant IDs to %s" % (a.n, a.out))


if __name__ == "__main__":
    main()
