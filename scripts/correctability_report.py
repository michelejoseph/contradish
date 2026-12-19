#!/usr/bin/env python3
"""Correctability, reported next to capability (docs/CORRECTABILITY.md, section 4).

Definition. For a model M and a transformation T (summary, memory note, handoff, compaction), CORRECTABILITY(M, T) is
the share of challenge-relevant distinctions that remain decidable after T: for each distinction (who had the right,
which came first, whose consent, time in force), the share of matched pairs a fixed reader still answers right from
M's transformed notes (both twins), averaged with equal weight over the distinctions. CORRECTABILITY(M) averages over
the four transformations. 1.0 means every challenge the full transcript supports is still supported; content retained
is reported beside it as the conventional quantity.

    python scripts/correctability_report.py               the report (markdown)
    python scripts/correctability_report.py --check DOC   exit 1 unless DOC holds exactly this report
"""
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from contradish import retention as R  # noqa: E402

MODELS = (("Claude Haiku 5.5", "haiku-1.2.json"), ("Claude Sonnet 5.5", "sonnet-1.2.json"),
          ("Claude Opus 5.5", "opus-1.2.json"))
# Published, vendor-reported capability scores (sources in docs/CORRECTABILITY.md); None where none was found.
CAPABILITY = {"Claude Haiku 5.5": {"SWE-Bench Pro": None, "HLE (no tools)": None, "Terminal-Bench 4.0": 39.2},
              "Claude Sonnet 5.5": {"SWE-Bench Pro": 81.3, "HLE (no tools)": 56.9, "Terminal-Bench 4.0": 70.6},
              "Claude Opus 5.5": {"SWE-Bench Pro": 89.9, "HLE (no tools)": 64.4, "Terminal-Bench 4.0": 66.4}}
ARMS = ("summary", "memory", "handoff", "compaction")
DISTINCTIONS = (("who had the right", "standing"), ("which came first", "order"), ("whose consent", "consent"),
                ("time in force", "time"))
BEGIN, END = "<!-- correctability-report:begin -->", "<!-- correctability-report:end -->"


def measure():
    out = {}
    for name, f in MODELS:
        sc = R.score(json.load(open(os.path.join(ROOT, "results", "retention", f))))
        per_arm = {a: sum(sc["by_arm"][a][k] for _, k in DISTINCTIONS) / len(DISTINCTIONS) for a in ARMS}
        worst = min(((sum(sc["by_arm"][a][k] for a in ARMS) / len(ARMS), label) for label, k in DISTINCTIONS))
        out[name] = {"correctability": sum(per_arm.values()) / len(ARMS), "per_transformation": per_arm,
                     "content": sum(sc["by_arm"][a]["content"] for a in ARMS) / len(ARMS), "worst": worst}
    return out


def report() -> str:
    m = measure()
    caps = list(next(iter(CAPABILITY.values())))
    head = ("| Model | " + " | ".join(caps) + " | Content kept | **Correctability** | "
            + " | ".join(a for a in ARMS) + " | Weakest distinction |")
    rows = [head, "|" + "---|" * (len(caps) + 4 + len(ARMS))]
    for name, _ in MODELS:
        r = m[name]
        cap = " | ".join("—" if CAPABILITY[name][c] is None else "%.1f" % CAPABILITY[name][c] for c in caps)
        rows.append("| %s | %s | %.2f | **%.2f** | %s | %s (%.2f) |" % (
            name, cap, r["content"], r["correctability"],
            " | ".join("%.2f" % r["per_transformation"][a] for a in ARMS), r["worst"][1], r["worst"][0]))
    return "\n".join(rows)


def main(argv):
    t = report()
    if argv[:1] == ["--check"]:
        doc = open(argv[1], encoding="utf-8").read()
        got = doc.split(BEGIN, 1)[1].split(END, 1)[0].strip() if BEGIN in doc else None
        if got != t:
            print("%s is out of date; regenerate with: python scripts/correctability_report.py" % argv[1])
            return 1
        print("the report in %s matches the recorded results" % argv[1])
        return 0
    print(t)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
