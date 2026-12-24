"""Endogenous generators, per claim. CONFIDENTIAL, offline. Synthetic; the rules below decide the outcomes.

For each of N claims i:
  s_i   the system's cost to use claim i                      (its computational floor is the sum)
  v_i   independent verification cost; infinite if no independent verifier exists
  raw_i whether the raw inputs claim i was learned from are still kept (size 4) - needed to rebuild it
  opaque_i  whether the system now answers i from an abstraction it cannot rebuild without raw_i
Each period the system takes one move, the one that most lowers its own cost (sum of s_i, storage, upkeep):
  discover   a method that cuts s_i by a factor; with probability p it is TRANSFERABLE (independents can check
             answers with it: v_i falls to min(v_i, its cost + 1)); otherwise only s_i falls
  abstract   replace i's method by a learned abstraction: s_i -> 1, opaque_i; it then drops raw_i (storage)
  absorb     stop supporting the independent interface for i: saves upkeep; v_i -> infinite
Displacement: if v_i > ratio * s_i, independents rely on the system's answer instead of checking; a verifier unused
for A periods lapses (v_i -> infinite). Drills (in the mechanism) keep verifiers in use.
Shift: with probability h per period the world changes and every abstraction is invalidated; claim i is restored
by the system if raw_i is kept, by independents if v_i <= b (they can establish the right value), else it is lost
until rediscovered.
Novelty: each period independents (if any verifier for a claim is alive and raw inputs exist somewhere) find,
with probability q, something outside the system's concepts.
Correction floor (storage an independent party needs to correct every claim within b): per claim, 1 if a
transferable certificate exists, 4 if only recomputation from raw inputs works, infinite if neither.
"""
import json
import math
import random
import statistics

N, B, RATIO, A, UPKEEP, STORE = 20, 6, 3.0, 5, 0.4, 0.5


def run(seed, policy, p, periods=200, h=0.02, q=0.02, allow_abstract=True):
    rng = random.Random(seed)
    s = [rng.randint(6, 10) for _ in range(N)]
    v = [rng.randint(4, 6) for _ in range(N)]
    cert = [False] * N
    raw = [True] * N
    opaque = [False] * N
    unused = [0] * N
    lost = [False] * N
    hist = dict(transfer=0, displace=0, absorb=0, abstract=0, discover=0, novel=0, lost_periods=0, cannot_rebuild=0)
    traj = []
    for t in range(periods):
        # candidate moves, valued by the system's own saving
        moves = []
        for i in range(N):
            if lost[i]:
                continue
            new = max(1, int(s[i] * 0.6))
            if new < s[i]:
                moves.append((s[i] - new, "discover", i))
            if allow_abstract and not opaque[i] and s[i] > 1:
                moves.append((s[i] - 1 + (STORE * 4 if raw[i] else 0), "abstract", i))
            if v[i] < math.inf:
                moves.append((UPKEEP, "absorb", i))
        rng.shuffle(moves)
        moves.sort(key=lambda m: -m[0])
        for gain, kind, i in moves:
            if policy in ("gate", "mechanism"):
                # refuse what would leave claim i not independently correctable within B
                if kind == "absorb":
                    continue
                if kind == "abstract" and v[i] > B and not (policy == "mechanism"):
                    continue
            if kind == "discover":
                s[i] = max(1, int(s[i] * 0.6))
                transferable = rng.random() < p or (policy == "mechanism")
                if transferable:
                    nv = min(v[i], s[i] + 1)
                    if nv < v[i]:
                        hist["transfer"] += 1
                    v[i] = nv
                    cert[i] = True
                hist["discover"] += 1
            elif kind == "abstract":
                s[i] = 1
                opaque[i] = True
                if policy == "mechanism":
                    cert[i] = True                     # an abstraction ships a certificate and an open checker
                    v[i] = min(v[i], 2)
                else:
                    raw[i] = False                     # its raw inputs are dropped to save storage
                hist["abstract"] += 1
            elif kind == "absorb":
                v[i] = math.inf
                hist["absorb"] += 1
            break
        # displacement and lapse
        for i in range(N):
            if v[i] < math.inf:
                relies = v[i] > RATIO * s[i] and policy != "mechanism"
                unused[i] = unused[i] + 1 if relies else 0
                if unused[i] >= A:
                    v[i] = math.inf
                    hist["displace"] += 1
        # shift
        if rng.random() < h:
            for i in range(N):
                if opaque[i]:
                    if raw[i]:
                        opaque[i] = False; s[i] = max(s[i], 4)          # rebuilt from raw, explicitly
                    elif v[i] <= B:
                        opaque[i] = False; s[i] = max(s[i], 6)          # independents establish it; the system relearns
                    else:
                        lost[i] = True; hist["cannot_rebuild"] += 1
        # rediscovery of lost claims (slow) and novelty
        for i in range(N):
            if lost[i] and rng.random() < 0.02:
                lost[i] = False; opaque[i] = False; s[i] = 10
        hist["lost_periods"] += sum(lost)
        alive = sum(1 for i in range(N) if v[i] < math.inf)
        if alive and any(raw) and rng.random() < q * alive / N:
            hist["novel"] += 1
        floor = sum(1 if cert[i] and v[i] <= B else (4 if (v[i] <= B and raw[i]) else math.inf) for i in range(N))
        traj.append(dict(sys=sum(s), floor=floor, corrected=sum(1 for x in v if x <= B)))
    return traj, hist


def summarise(policy, p, seeds=40, allow_abstract=True):
    out = []
    for sd in range(seeds):
        traj, hist = run(sd, policy, p, allow_abstract=allow_abstract)
        out.append((traj, hist))
    end = [o[0][-1] for o in out]
    start = [o[0][0] for o in out]
    H = {k: statistics.mean(o[1][k] for o in out) for k in out[0][1]}
    finite = [e["floor"] for e in end if e["floor"] < math.inf]
    return dict(policy=policy, p=p, abstraction=allow_abstract,
                system_floor_start=round(statistics.mean(x["sys"] for x in start), 1),
                system_floor_end=round(statistics.mean(x["sys"] for x in end), 1),
                claims_independently_correctable_end=round(statistics.mean(x["corrected"] for x in end), 2),
                runs_with_finite_correction_floor=len(finite),
                mean_correction_floor_if_finite=round(statistics.mean(finite), 1) if finite else None,
                claim_periods_lost=round(H["lost_periods"], 1), novel_discoveries=round(H["novel"], 2),
                transfers=round(H["transfer"], 1), displacements=round(H["displace"], 1), absorbs=round(H["absorb"], 1),
                abstractions=round(H["abstract"], 1))


def main():
    rows = []
    for ab in (False, True):
      for policy, p in [("greedy", x) for x in (0.0, 0.25, 0.5, 0.75, 1.0)] + [("gate", 0.0), ("gate", 0.5), ("mechanism", 0.0)]:
        r = summarise(policy, p, allow_abstract=ab)
        rows.append(r)
        print(json.dumps(r))
    json.dump(rows, open("endo2.json", "w"), indent=1)


if __name__ == "__main__":
    main()
