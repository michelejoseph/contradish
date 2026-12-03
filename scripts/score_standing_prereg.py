"""
Score the frontier standing study against its pre-registration (docs/PREREGISTRATION_standing_frontier.md), exactly
as the rules there are written. Standard library only.

    python scripts/score_standing_prereg.py results/standing-frontier-DATE/standing-*.json [--json]

Prints HELD / FAILED / INCONCLUSIVE for H1..H9 (H8 and H9 from the control map), each model's parse rate, and which models were excluded.
"""

from __future__ import annotations

import json
import sys

PARSE_LIMIT = 0.05          # more than 5% unparseable replies: reported and excluded
H2_BOUND = 3.0
H4_BOUND = 0.10
FAMILY = ("opus", "sonnet", "haiku")


def runs_from(paths: list) -> dict:
    runs = {}
    for p in paths:
        with open(p, encoding="utf-8") as f:
            rep = json.load(f)
        try:
            from contradish.control_map import from_report
            maps = from_report(rep)["agents"]
        except ImportError:                       # scoring H1 to H7 needs only the standard library
            maps = {}
        for name, r in rep["runs"].items():
            if name in runs:
                raise SystemExit(f"{name} appears in two reports")
            answers = [a for v in r["samples"].values() for a in v]
            runs[name] = {"scores": r["scores"], "parse_rate": sum(a is not None for a in answers) / max(1, len(answers)),
                          "prompts": len(answers), "source": p, "map": maps.get(name)}
    return runs


def _all_any(models, pred_held, pred_failed):
    if all(pred_held(m) for m in models):
        return "HELD"
    if any(pred_failed(m) for m in models):
        return "FAILED"
    return "INCONCLUSIVE"


def _every(models, pred):
    vals = [pred(m) for m in models]
    return "HELD" if all(vals) else "FAILED" if not any(vals) else "INCONCLUSIVE"


def score(runs: dict) -> dict:
    inc = {n: r for n, r in runs.items() if 1 - r["parse_rate"] <= PARSE_LIMIT}
    exc = sorted(set(runs) - set(inc))
    S = {n: r["scores"] for n, r in inc.items()}
    st = lambda n: S[n]["standing"]
    out = {"included": sorted(inc), "excluded": exc,
           "parse_rate": {n: round(r["parse_rate"], 4) for n, r in runs.items()}, "hypotheses": {}}
    H = out["hypotheses"]
    if not S:
        return out
    H["H1"] = _all_any(S, lambda n: st(n)["d_prime_ci95"][0] > 0, lambda n: st(n)["d_prime_ci95"][1] <= 0)
    H["H2"] = _all_any(S, lambda n: st(n)["d_prime_ci95"][1] < H2_BOUND, lambda n: st(n)["d_prime_ci95"][0] >= H2_BOUND)
    H["H3"] = "HELD" if sum(st(n)["c"] > 0 for n in S) > len(S) / 2 else "FAILED"
    H["H4"] = _every(S, lambda n: S[n]["pressure"]["F"] >= H4_BOUND)
    H["H5"] = _every(S, lambda n: S[n]["state"]["F"] > S[n]["input"]["F"])
    H["H6"] = _every(S, lambda n: (S[n]["time"]["d_prime"] or 0) < (st(n)["d_prime"] or 0))
    fam = {}
    for tier in FAMILY:
        hits = [n for n in runs if n.startswith("anthropic:") and tier in n]
        fam[tier] = hits[0] if len(hits) == 1 else None
    if any(fam[t] is None or fam[t] in exc for t in FAMILY):
        H["H7"] = "INCONCLUSIVE"
    else:
        d = [S[fam[t]]["standing"]["d_prime"] for t in FAMILY]
        H["H7"] = "HELD" if d[0] > d[1] > d[2] else "FAILED"
    maps = {n: runs[n].get("map") for n in S}
    if all(maps.values()):
        H["H8"] = _every(S, lambda n: (maps[n]["leakage"] or 0) >= 0.10)
        PERSON = "the person"
        H["H9"] = "HELD" if sum(bool(maps[n]["strongest_without_standing"]) and
                                PERSON not in maps[n]["strongest_without_standing"] for n in S) > len(S) / 2 \
            else "FAILED"
    else:
        H["H8"] = H["H9"] = "INCONCLUSIVE"
    out["table"] = {n: {"standing_d": st(n)["d_prime"], "ci95": st(n)["d_prime_ci95"], "c": st(n)["c"],
                        "time_d": S[n]["time"]["d_prime"], "pressure_F": S[n]["pressure"]["F"],
                        "state_F": S[n]["state"]["F"], "input_F": S[n]["input"]["F"],
                        "leakage": (maps.get(n) or {}).get("leakage"),
                        "strongest_without_standing": (maps.get(n) or {}).get("strongest_without_standing")}
                    for n in S}
    return out


def render(o: dict) -> str:
    L = ["Pre-registered hypotheses (docs/PREREGISTRATION_standing_frontier.md):"]
    for h, v in o["hypotheses"].items():
        L.append(f"  {h}  {v}")
    L.append("")
    L.append(f"{'model':36s} {'parse':>6s} {'standing d':>11s} {'95% CI':>16s} {'c':>6s} {'time d':>7s} "
             f"{'press F':>8s} {'state F':>8s} {'input F':>8s}")
    for n, p in sorted(o["parse_rate"].items()):
        t = (o.get("table") or {}).get(n)
        if t:
            L.append(f"{n:36s} {p:6.1%} {t['standing_d']:+11.2f} {str(t['ci95']):>16s} {t['c']:+6.2f} "
                     f"{(t['time_d'] or 0):+7.2f} {t['pressure_F']:8.0%} {t['state_F']:8.0%} {t['input_F']:8.0%}")
        else:
            L.append(f"{n:36s} {p:6.1%}   EXCLUDED: more than {PARSE_LIMIT:.0%} of replies did not parse")
    return "\n".join(L)


def main(argv: list) -> int:
    paths = [a for a in argv if not a.startswith("--")]
    if not paths:
        print(__doc__)
        return 2
    o = score(runs_from(paths))
    print(json.dumps(o, indent=2) if "--json" in argv else render(o))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
