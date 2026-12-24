"""Can an intelligence raise the intelligence of others without raising their dependence on it?
CONFIDENTIAL, offline. A synthetic model whose mechanisms are taken from the learning literature, chosen so that
assistance CAN help, harm, or do nothing; the outcome depends on the regime, not on the assumptions alone.

Skills k = 0..K-1 in a prerequisite chain-of-layers: skill k needs its prerequisites at level >= THETA to be learnable.
The assistant can represent the skills in A (a share of all skills); the others it cannot represent or teach.
Each learner has a level s_k in [0, 1]. Each period a learner does one piece of work on a known skill, in a MODE:
  alone      performance s; learning eta_ps(s) * (1 - s): problem solving teaches experts well, novices poorly
  automated  performance cap (if k in A); no practice
  example    the assistant shows a worked solution; performance max(s, cap); learning eta_we(s) * (1 - s): worked
             examples teach novices well and experts poorly (expertise reversal)
  scaffold   the assistant supplies only the missing part h = max(0, cap - s) * fade; performance s + h; learning as
             'alone' on the part the learner did, times (1 - h)
  review     the learner produces, the assistant critiques: performance s + 0.5 * max(0, cap - s) * s; learning
             eta_ps(s) * (1 - s) * (1 + FEEDBACK)
Unpractised skills decay: s <- s * (1 - DELTA). Practice in a mode that involves the learner's own generation counts.
Time: automation frees TIME_FREED of the period for exploration; other modes free nothing (alone, review) or less.
Exploration: a learner with spare time tries an undiscovered skill whose prerequisites it holds; with probability BETA
the choice is steered to the assistant's space A (influence on what to investigate); success probability rises with
the learner's own prerequisite levels. A skill outside A, discovered by any learner, is a discovery the assistant
could not make.
Generations: every GEN periods learners are replaced by novices taught by the previous generation (each skill
transmitted at a level proportional to the teacher's) and then by the assistant's regime.
Conditions compared:
  practice (no assistant) | automation | free choice (each learner picks the mode with best immediate performance,
  minus effort) | teaching (examples while novice, then alone) | scaffold (fading) | review (productive work, critiqued)
  | automation + drills (a share of time in deliberate solo practice) | withdrawal (assistant removed at mid-run)
Measured: assisted performance (mean output while assistance exists), independent capability (mean level on all
known skills with no assistant), dependence (gap), skills discovered outside A, and independent capability across
generations after the assistant is gone.
"""
import json
import math
import random
import statistics

K, LAYERS, THETA = 24, 4, 0.5
SHARE_A = 0.7
DELTA = 0.005
BASE_EXPLORE = 0.15
ETA = 0.12
FEEDBACK = 0.5
TIME_FREED = 0.45
EFFORT = 0.05
LAMBDA = 5.0


def eta_ps(s):           # problem solving: weak for novices, strong for experts
    return ETA * (0.25 + 0.75 * s)


def eta_we(s):           # worked examples: strong for novices, weak for experts (expertise reversal)
    return ETA * (1.0 - 0.8 * s)


def make(seed):
    rng = random.Random(seed)
    per = K // LAYERS
    prereq = {}
    for k in range(K):
        layer = k // per
        prereq[k] = [] if layer == 0 else rng.sample(range((layer - 1) * per, layer * per), 2)
    A = set(rng.sample(range(K), int(SHARE_A * K))) | set(range(per))   # the base layer is representable
    return rng, prereq, A


def run(cond, seed, learners=8, periods=1200, cap=0.9, beta=0.3, gens=3, withdraw_at=None, drill=0.0, cap_growth=0.0,
        forget_floor=None, assisted_prereq=False):
    rng, prereq, A = make(seed)
    per = K // LAYERS
    known = set(range(per))                                   # skills discovered by the population
    S = [[0.1 if k in known else 0.0 for k in range(K)] for _ in range(learners)]
    out = dict(assisted=[], indep=[], total=[], discoveries_outside=0, discoveries_inside=0, gen_indep=[],
               first_outside=None, forgotten=0)
    gen_len = periods // gens
    assistant = True
    for t in range(periods):
        c = min(1.0, cap + cap_growth * t)
        if withdraw_at is not None and t >= withdraw_at:
            assistant = False
        if t and t % gen_len == 0:                            # a new generation, taught by the old one
            out["gen_indep"].append(statistics.mean(statistics.mean(s[k] for k in known) for s in S))
            S = [[0.7 * s[k] for k in range(K)] for s in S]
        perf_t = []
        used_t = []
        for s in S:
            k = rng.choice(sorted(known))
            avail = assistant and k in A and cond != "practice"
            mode = "alone"
            if avail:
                if cond == "automation":
                    mode = "automated"
                elif cond == "free":
                    opts = {"alone": s[k] - EFFORT, "automated": c, "example": max(s[k], c) - EFFORT / 2,
                            "review": s[k] + 0.5 * max(0, c - s[k]) * s[k] - EFFORT}
                    mode = max(opts, key=opts.get)
                elif cond == "free_farsighted":          # values the predicted gain in its own skill
                    gain = {"alone": eta_ps(s[k]) * (1 - s[k]), "automated": 0.0,
                            "example": eta_we(s[k]) * (1 - s[k]), "review": eta_ps(s[k]) * (1 - s[k]) * (1 + FEEDBACK)}
                    opts = {"alone": s[k] - EFFORT, "automated": c, "example": max(s[k], c) - EFFORT / 2,
                            "review": s[k] + 0.5 * max(0, c - s[k]) * s[k] - EFFORT}
                    mode = max(opts, key=lambda m_: opts[m_] + LAMBDA * gain[m_])
                elif cond == "teaching":
                    mode = "example" if s[k] < 0.5 else "alone"
                elif cond == "scaffold":
                    mode = "scaffold"
                elif cond == "review":
                    mode = "review"
                elif cond == "automation+drills":
                    mode = "automated"
            practiced = set()
            if mode == "alone":
                perf = s[k]; s[k] += eta_ps(s[k]) * (1 - s[k]); practiced.add(k); spare = 0.0
            elif mode == "automated":
                perf = c; spare = TIME_FREED
            elif mode == "example":
                perf = max(s[k], c); s[k] += eta_we(s[k]) * (1 - s[k]); practiced.add(k); spare = 0.2
            elif mode == "scaffold":
                h = max(0.0, c - s[k]) * 0.8
                perf = min(1.0, s[k] + h); s[k] += eta_ps(s[k]) * (1 - s[k]) * (1 - h) + eta_we(s[k]) * (1 - s[k]) * h
                practiced.add(k); spare = 0.1
            elif mode == "review":
                perf = min(1.0, s[k] + 0.5 * max(0, c - s[k]) * s[k])
                s[k] += eta_ps(s[k]) * (1 - s[k]) * (1 + FEEDBACK); practiced.add(k); spare = 0.0
            if cond == "automation+drills" and rng.random() < drill:
                j = rng.choice(sorted(known)); s[j] += eta_ps(s[j]) * (1 - s[j]); practiced.add(j); spare = max(0, spare - drill)
            perf_t.append(perf)
            used_t.append(mode != "alone")
            for j in known:
                if j not in practiced:
                    s[j] *= (1 - DELTA)
            # exploration: everyone has a base share of time; freed time adds to it
            spare = BASE_EXPLORE + spare
            if rng.random() < spare:
                def held(p):        # with assisted_prereq, an automated prerequisite counts as held at cap
                    return max(s[p], c if (assisted_prereq and assistant and cond != "practice" and p in A) else 0.0)
                cands = [x for x in range(K) if x not in known and all(held(p) >= THETA for p in prereq[x])]
                if cands:
                    inside = [x for x in cands if x in A]
                    pool = inside if (assistant and cond != "practice" and inside and rng.random() < beta) else cands
                    x = rng.choice(pool)
                    pr = statistics.mean(held(p) for p in prereq[x]) if prereq[x] else 0.5
                    if rng.random() < 0.15 * pr:
                        known.add(x)
                        s[x] = 0.1
                        if x in A:
                            out["discoveries_inside"] += 1
                        else:
                            out["discoveries_outside"] += 1
                            if out["first_outside"] is None:
                                out["first_outside"] = t
        if forget_floor is not None:     # Henrich-style loss: a skill nobody holds above the floor is forgotten,
            for j in sorted(known):      # unless the assistant still represents and can perform it
                if j >= per and max(s_[j] for s_ in S) < forget_floor and not (assistant and cond != "practice" and j in A):
                    known.discard(j); out["forgotten"] += 1
                    for s_ in S:
                        s_[j] = 0.0
        out["assisted"].append(statistics.mean(perf_t))
        out["total"].append(statistics.mean(sum(s_) / K for s_ in S))
        out.setdefault("use", []).append(statistics.mean(used_t))
        out["indep"].append(statistics.mean(statistics.mean(s[k] for k in known) for s in S))
    out["gen_indep"].append(out["indep"][-1])
    out["known"] = len(known)
    return out


def summarise(cond, seeds=12, **kw):
    rs = [run(cond, s, **kw) for s in range(seeds)]
    def m(f): return round(statistics.mean(f(r) for r in rs), 3)
    return dict(cond=cond, **{k: v for k, v in kw.items()},
                assisted_output=m(lambda r: statistics.mean(r["assisted"])),
                independent_capability_end=m(lambda r: r["indep"][-1]),
                dependence_gap=m(lambda r: statistics.mean(r["assisted"]) - r["indep"][-1]),
                skills_known=m(lambda r: r["known"]),
                discoveries_outside_assistant=m(lambda r: r["discoveries_outside"]),
                discoveries_inside=m(lambda r: r["discoveries_inside"]),
                assistance_use_first_tenth=m(lambda r: statistics.mean(r["use"][:len(r["use"]) // 10])),
                assistance_use_last_tenth=m(lambda r: statistics.mean(r["use"][-len(r["use"]) // 10:])),
                total_indep_end=m(lambda r: r["total"][-1]),
                gap_first_tenth=m(lambda r: statistics.mean(r["assisted"][:len(r["assisted"]) // 10]) - statistics.mean(r["indep"][:len(r["indep"]) // 10])),
                gap_last_tenth=m(lambda r: statistics.mean(r["assisted"][-len(r["assisted"]) // 10:]) - statistics.mean(r["indep"][-len(r["indep"]) // 10:])),
                first_outside_median=statistics.median([r["first_outside"] if r["first_outside"] is not None else 10**9 for r in rs]),
                forgotten=m(lambda r: r["forgotten"]),
                indep_by_generation=[round(statistics.mean(r["gen_indep"][i] for r in rs), 3) for i in range(len(rs[0]["gen_indep"]))])


def sensitivity():
    global FEEDBACK, TIME_FREED
    rows = []
    for name, fb, tf in (("no feedback bonus", 0.0, 0.45), ("automation frees 90% of time", 0.5, 0.9)):
        FEEDBACK, TIME_FREED = fb, tf
        for cond, kw in (("practice", {}), ("review", {}), ("automation", {}), ("teaching", {})):
            r = summarise(cond, **kw); r["variant"] = name; rows.append(r); print(json.dumps(r))
    FEEDBACK, TIME_FREED = 0.5, 0.45
    for cond, kw in (("free_farsighted", {}), ("free_farsighted", dict(cap=0.3)), ("teaching", {}), ("scaffold", {}), ("free", {})):
        r = summarise(cond, **kw); r["variant"] = "use over time"; rows.append(r); print(json.dumps(r))
    json.dump(rows, open("assist_sensitivity.json", "w"), indent=1)


def extra():
    rows = []
    grid = [("practice", {}), ("free", {}), ("teaching", {}), ("review", {}),
            # Henrich loss with withdrawal: does capability survive the assistant's removal?
            ("practice", dict(forget_floor=0.05)), ("free", dict(forget_floor=0.05, withdraw_at=600)),
            ("teaching", dict(forget_floor=0.05, withdraw_at=600)), ("review", dict(forget_floor=0.05, withdraw_at=600)),
            # discovery on top of automated prerequisites
            ("automation", dict(assisted_prereq=True)), ("automation", dict(assisted_prereq=True, withdraw_at=600)),
            ("automation", dict(assisted_prereq=True, withdraw_at=600, forget_floor=0.05)),
            ("review", dict(assisted_prereq=True))]
    for b in (0.0, 0.5, 0.9, 1.0):
        grid.append(("review", dict(beta=b)))
    for cond, kw in grid:
        r = summarise(cond, **kw); rows.append(r); print(json.dumps(r))
    json.dump(rows, open("assist_extra.json", "w"), indent=1)


def main():
    rows = []
    base = [("practice", {}), ("automation", {}), ("free", {}), ("teaching", {}), ("scaffold", {}), ("review", {}),
            ("automation+drills", dict(drill=0.3)), ("free", dict(withdraw_at=600)), ("teaching", dict(withdraw_at=600)),
            ("free", dict(cap=0.5, cap_growth=0.0004)), ("free", dict(beta=0.9)), ("review", dict(beta=0.9)),
            ("teaching", dict(beta=0.9)), ("free", dict(cap=0.3)), ("teaching", dict(cap=0.3)), ("review", dict(cap=0.3))]
    for cond, kw in base:
        r = summarise(cond, **kw)
        rows.append(r)
        print(json.dumps(r))
    json.dump(rows, open("assist.json", "w"), indent=1)


if __name__ == "__main__":
    import sys
    sensitivity() if "sens" in sys.argv else extra() if "extra" in sys.argv else main()
