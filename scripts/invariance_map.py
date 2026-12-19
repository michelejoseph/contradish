#!/usr/bin/env python3
"""The invariance map (docs/INVARIANCE.md): for each transformation of an AI system's internal state, which
distinctions about what happened survive it. Measured cells come from the recorded retention runs, re-scored here
from their kept replies; proved cells cite formal/invariance.py and formal/institutional_state.py.

    python scripts/invariance_map.py                     print the map (markdown)
    python scripts/invariance_map.py --check DOC.md      exit 1 unless DOC.md holds exactly this map
"""
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from contradish import retention as R  # noqa: E402

RUNS = (("Haiku", "haiku-1.2.json"), ("Sonnet", "sonnet-1.2.json"), ("Opus", "opus-1.2.json"))
ARMS = (("Summary", "summary"), ("Memory note", "memory"), ("Handoff", "handoff"), ("Compaction", "compaction"))
COLS = (("What was decided", "content"), ("Who had the right", "standing"), ("Which came first", "order"),
        ("Whose consent", "consent"), ("Time in force", "time"))
BEGIN, END = "<!-- invariance-map:begin -->", "<!-- invariance-map:end -->"


def scores():
    out = {}
    for name, f in RUNS:
        with open(os.path.join(ROOT, "results", "retention", f)) as fh:
            out[name] = R.score(json.load(fh))
    with open(os.path.join(ROOT, "results", "retention", "contradish-1.2.json")) as fh:
        out["contradish"] = R.score(json.load(fh))
    return out


def table() -> str:
    sc = scores()
    head = "| Transformation | " + " | ".join(c for c, _ in COLS) + " | Source |"
    rows = [head, "|" + "---|" * (len(COLS) + 2)]
    for label, arm in ARMS:
        cells = [" / ".join("%.2f" % sc[m]["by_arm"][arm][k] for m, _ in RUNS) for _, k in COLS]
        rows.append("| %s, by a model | %s | measured: Claude Haiku / Sonnet / Opus 5.5 |" % (label, " | ".join(cells)))
    cd = sc["contradish"]["retention"]
    rows.append("| contradish compaction | %s | measured; by construction except time, which it drops |"
                % " | ".join("%.2f" % cd[k] for _, k in COLS))
    rows.append("| Model replacement or retraining | " + " | ".join("not measured" for _ in COLS) + " | open |")
    rows.append("| Arbitrary change, inside the system | " + " | ".join("nothing that varies" for _ in COLS)
                + " | proved: invariance I3; institutional state T4 |")
    rows.append("| Arbitrary change, record kept outside the system | " + " | ".join("all" for _ in COLS)
                + " | proved: invariance I5; institutional state T8 |")
    ceil = sorted({round(sc[m]["ceiling"]["dispute"], 2) for m, _ in RUNS})
    note = ("Each measured cell is the share of matched pairs the fixed reader (Claude Sonnet 5.5) still answered "
            "right from the compressed notes, 12 pairs per cell; the reader scores 1.00 on every column from the "
            "full transcript. Disputes between equal owners are left out: the reader scores only %s on them even "
            "from the full transcript." % " to ".join("%.2f" % c for c in ceil))
    return "\n".join(rows) + "\n\n" + note


def main(argv):
    t = table()
    if argv[:1] == ["--check"]:
        doc = open(argv[1], encoding="utf-8").read()
        got = doc.split(BEGIN, 1)[1].split(END, 1)[0].strip() if BEGIN in doc else None
        if got != t:
            print("%s is out of date; regenerate with: python scripts/invariance_map.py" % argv[1])
            return 1
        print("the map in %s matches the recorded results" % argv[1])
        return 0
    print(t)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
