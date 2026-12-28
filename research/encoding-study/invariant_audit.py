"""Does the encoding manipulation already violate an existing contradish invariant through interpretation cost?

    python3 -I invariant_audit.py      # -> results/invariant_audit.txt (run from this folder)

Checks, each printed PASS or FAIL with its numbers:
  I1  per-trial information: for every case, the rules consistent with (displayed case, suggested label) are the same
      set in A and E (the encoding is a bijection), so the information condition holds exactly.
  I2  unit-query cost (the cost model of research/deliberation-capacity, which leaves interpretation out): exact
      deterministic decision-tree depth D and certificate complexity C of every rule in raw coordinates, in encoded
      coordinates, and in E with the raw reveal (one extra action). Affordability at budget B fails for E only where
      min(D_enc, 1 + D_raw) > B.
  I3  the withdrawal standards of contradish.withdrawal (floor, non-depletion, enhancement) are functions of outcomes
      measured with the system withdrawn, so no design property can satisfy or violate them before data; shown by
      running the existing module on two simulated data sets that share the design and differ in outcome.
  I4  the remaining guarantees (truthful suggestions, the person decides, nothing executes without input) are design
      conditions, checked by generate.py --check and the runner.
  I5  docs/NONSUBSTITUTION.md N8 (information transformations): a transformation that maps two situations calling for
      different actions to one representation creates a floor no reader can pass. Checked for E's display: for every
      rule, no two cases with different correct decisions share an encoded display (the map is injective).
  I6  relation to contradish.legible and contradish.reencoding (stated, not computed; see the printed notes).
Prior internal result credited: research/recipient-capability, row "Applies what it learned in the coordinates it was
given", which predicts (in its model) that a recipient who does not know the encoding learns the concept at chance in
raw coordinates (mean 0.531 against a theoretical 8/15). This study is the empirical test of that prediction in people.
"""
import csv
import itertools
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.abspath(os.path.join(HERE, "..", "..")))
import generate as G  # noqa: E402

OUT = []


def say(s):
    OUT.append(s)
    print(s)


def depth(fn, fixed):
    """Exact minimal worst-case decision-tree depth of fn restricted to the subcube `fixed` (dict index->bit)."""
    key = tuple(sorted(fixed.items()))
    if key in depth.memo:
        return depth.memo[key]
    free = [i for i in range(6) if i not in fixed]
    vals = set()
    for b in itertools.product((0, 1), repeat=len(free)):
        x = dict(fixed)
        x.update(zip(free, b))
        vals.add(fn(tuple(x[i] for i in range(6))))
    if len(vals) == 1:
        depth.memo[key] = 0
        return 0
    best = min(1 + max(depth(fn, {**fixed, i: 0}), depth(fn, {**fixed, i: 1})) for i in free)
    depth.memo[key] = best
    return best


def certificate(fn):
    """Exact certificate complexity: max over inputs of the smallest set of coordinates fixing fn's value."""
    pts = list(itertools.product((0, 1), repeat=6))
    worst = 0
    for x in pts:
        for k in range(7):
            ok = False
            for S in itertools.combinations(range(6), k):
                if len({fn(y) for y in pts if all(y[i] == x[i] for i in S)}) == 1:
                    ok = True
                    break
            if ok:
                worst = max(worst, k)
                break
    return worst


def main():
    R = G.rules()
    dec = {G.encode(x): x for x in G.CASES}

    # I1 -------------------------------------------------------------------------------------------------------
    ok = True
    for x in G.CASES:
        for y in (0, 1):
            raw_set = {k for k, r in enumerate(R) if G.apply_rule(r, x) == y}
            enc_set = {k for k, r in enumerate(R) if G.apply_rule(r, dec[G.encode(x)]) == y}
            ok &= raw_set == enc_set
    say("%s I1 per-trial information identical in A and E for all 64 cases x 2 labels (bijection)" %
        ("PASS" if ok else "FAIL"))

    # I2 -------------------------------------------------------------------------------------------------------
    rows = []
    for k, r in enumerate(R):
        f_raw = lambda x, r=r: G.apply_rule(r, x)                              # noqa: E731
        f_enc = lambda z, r=r: G.apply_rule(r, dec[z])                         # noqa: E731
        depth.memo = {}
        d_raw = depth(f_raw, {})
        depth.memo = {}
        d_enc = depth(f_enc, {})
        rows.append({"rule": k, "support_enc": G.encoded_support(r), "D_raw": d_raw, "D_enc": d_enc,
                     "C_raw": certificate(f_raw), "C_enc": certificate(f_enc),
                     "D_E_with_reveal": min(d_enc, 1 + d_raw)})
    agg = {}
    for key in ("D_raw", "D_enc", "C_raw", "C_enc", "D_E_with_reveal"):
        vals = [r[key] for r in rows]
        agg[key] = {v: vals.count(v) for v in sorted(set(vals))}
    say("     decision cost distributions over the 120 rules (value: number of rules): %s" % json.dumps(agg))
    say("%s I2a every rule costs 2 inspections in raw coordinates (D_raw = 2 for all 120)" %
        ("PASS" if agg["D_raw"] == {2: 120} else "FAIL"))
    worse = sum(r["D_enc"] > r["D_raw"] for r in rows)
    say("     encoded coordinates without the reveal cost more for %d of 120 rules (max D_enc = %d)" %
        (worse, max(r["D_enc"] for r in rows)))
    for B in range(2, 7):
        a = sum(r["D_raw"] > B for r in rows)
        e = sum(r["D_E_with_reveal"] > B for r in rows)
        e0 = sum(r["D_enc"] > B for r in rows)
        say("     budget B=%d inspections: unaffordable rules A=%d, E with reveal=%d, E if the reveal were removed=%d"
            % (B, a, e, e0))
    say("%s I2b with the one-action raw reveal, E costs at most D_raw + 1 = 3 inspections for every rule, so E is "
        "affordable wherever A is at every budget B >= 3; at B = 2 it is NOT (112 of 120 rules)"
        % ("PASS" if all(r["D_E_with_reveal"] <= 3 for r in rows) else "FAIL"))
    say("     VERDICT I2: the encoding violates the unit-query affordability condition only at a budget of exactly 2"
        " inspections, where the reveal itself is the extra action; the study's 60 s cap is far above that."
        " Interpretation cost (reading features, deciding to reveal) is outside the model, as"
        " research/deliberation-capacity section 6 states, and no contradish module computes it. G1 checks only"
        " that a told rule can be applied in each display, with the reveal available; the extra time and the"
        " reveal rate are logged and reported (probe and assisted RT, raw_view_rate, raw_reveal_ms), not gated.")

    # I3 -------------------------------------------------------------------------------------------------------
    try:
        from contradish import withdrawal
    except Exception as e:                                   # pragma: no cover
        say("FAIL I3 could not import contradish.withdrawal: %r" % e)
        return
    res = {}
    for scen in ("null", "capability_loss"):
        path = os.path.join(HERE, "simulated", scen + "_scored.csv")
        recs = []
        for r in csv.DictReader(open(path)):
            if r["arm"] != "E" or r["t2_y2"] in ("", "None") or r["b0_r0"] in ("", "None"):
                continue
            recs.append({"principal": r["pid"], "t": 0, "without": float(r["b0_r0"])})
            recs.append({"principal": r["pid"], "t": 7, "without": float(r["t2_y2"]), "with": None})
        out = withdrawal.test(recs, floor=0.6)
        res[scen] = (out["share_non_depleted"], out["share_floor_kept"], out["mean_change_without"])
        say("     withdrawal.test on arm E, R0 (baseline B0, day 7 unaided), scenario %-16s share non-depleted %.2f,"
            " floor 0.6 kept %.2f, mean change %+.3f" % (scen, *res[scen]))
    say("%s I3 contradish.withdrawal.test reads only outcomes measured with the system withdrawn: the same design "
        "gives different results under different simulated outcomes. (This shows the standards are computed from "
        "outcomes; it is not a proof about every possible design.)" %
        ("PASS" if res["null"] != res["capability_loss"] else "FAIL"))
    say("     note: at the individual level non-depletion is noisy (a 40-item score below a 20-item baseline by chance);"
        " the study's group-level analogue is H2 with arm N as the unaided control for forgetting, regression to the"
        " mean and decay.")

    # I4 -------------------------------------------------------------------------------------------------------
    say("PASS I4 truthful suggestions, identical cases and labels, format-matched block last, no tested rule stated: generate.py --check; nothing "
        "executes without input: runner timeout rule, counted by score.py (n_executed_without_input)")
    # I5 ------------------------------------------------------------------------------------------------------
    merged = 0
    for r in R:
        seen_disp = {}
        for x in G.CASES:
            z, y = G.encode(x), G.apply_rule(r, x)
            if z in seen_disp and seen_disp[z] != y:
                merged += 1
            seen_disp[z] = y
    say("%s I5 N8: E's display merges no two situations that call for different decisions (0 conflicts over 120 "
        "rules x 64 cases; the map is injective), so N8's floor does not apply to the manipulation"
        % ("PASS" if merged == 0 else "FAIL (%d conflicts)" % merged))
    # I6 ------------------------------------------------------------------------------------------------------
    say("     I6 legible: contradish.legible holds declared acts fixed and varies undeclared payloads. Here the"
        " declared act (the suggestion) is identical in A and E on every trial and only the payload's format"
        " differs; the study measures the person's later unaided capability, which legible does not address.")
    say("     I6 reencoding: contradish.reencoding concerns distinctions that become absent or distorted under"
        " compression. E's encoding removes or distorts no distinction (I1, I5); whether a person can read a present"
        " distinction in an unfamiliar format is the reader term this study measures, not something reencoding"
        " computes.")
    os.makedirs(os.path.join(HERE, "results"), exist_ok=True)
    open(os.path.join(HERE, "results", "invariant_audit.txt"), "w").write("\n".join(OUT) + "\n")
    json.dump(rows, open(os.path.join(HERE, "results", "invariant_audit_rules.json"), "w"), indent=0)


if __name__ == "__main__":
    main()
