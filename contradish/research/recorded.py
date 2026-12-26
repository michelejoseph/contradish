"""Recorded study data that ships inside the package, so a finding can be reproduced from a plain install.

The repository keeps the raw runs under results/. A wheel does not contain that folder, so the runs behind
`contradish scope`, `contradish.power` and `contradish.correction` are also kept here, compressed, under
contradish/data/. tests/test_recorded.py checks that both copies hold the same data.

    python -m contradish.recorded build        rewrite contradish/data/ from results/ (repository only)
"""
from __future__ import annotations

import glob
import gzip
import json
import os
import sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FOLLOWUP = os.path.join(HERE, "data", "specification-followup")


def load(path: str):
    """JSON from a file, compressed or not."""
    if path.endswith(".gz"):
        with gzip.open(path, "rt", encoding="utf-8") as f:
            return json.load(f)
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def runs(run_dir: str, condition: str) -> list:
    """The report files for one condition in a run directory. No files is an error, never an empty result."""
    found = sorted(glob.glob(os.path.join(run_dir, f"{condition}-*.json")) +
                   glob.glob(os.path.join(run_dir, f"{condition}-*.json.gz")))
    if not found:
        raise FileNotFoundError(f"no recorded runs named {condition}-*.json in {run_dir}")
    return found


def build() -> None:
    src = os.path.join(os.path.dirname(HERE), "results", "specification-followup")
    os.makedirs(FOLLOWUP, exist_ok=True)
    for cond in ("stated", "unstated"):
        for p in runs(src, cond):
            data = json.dumps(load(p), separators=(",", ":"), ensure_ascii=False).encode("utf-8")
            with open(os.path.join(FOLLOWUP, os.path.basename(p) + ".gz"), "wb") as f:
                f.write(gzip.compress(data, 9, mtime=0))
    with open(os.path.join(src, "RESULT.json"), "rb") as f, open(os.path.join(FOLLOWUP, "RESULT.json"), "wb") as g:
        g.write(f.read())


if __name__ == "__main__":
    if sys.argv[1:] != ["build"]:
        print(__doc__)
        sys.exit(2)
    build()
