"""Loaders for the offline corpus audit of contradish's compression studies.

Every read is joined to its regenerated source case (retention.generate with the recorded seed and per_kind; the
regeneration is checked against each file's stored design digest), so ground truth comes from the case generator,
not from a judge.
"""
import hashlib
import json
import os
import re
import sys

import numpy as np
import pandas as pd

REPO = os.environ.get("CONTRADISH_REPO") or os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", ".."))
sys.path.insert(0, REPO)
from contradish import retention as RT  # noqa: E402
from contradish import chains as CH  # noqa: E402

RES = os.path.join(REPO, "results")
FILES = {"chains": {"haiku": "chains/haiku.json", "sonnet": "chains/sonnet.json", "opus": "chains/opus.json"},
         "hindsight": {"haiku": "hindsight/chains_haiku.json", "sonnet": "hindsight/chains_sonnet.json",
                       "opus": "hindsight/chains_opus.json"}}
NR = re.compile(r"^\W*not recorded\s*:", re.I)

# Unrelated facts: filler lines shared by every session (retention.FILLER_*), each with an exact cue.
FILLER = {"flaky login test": ("Can you look at why the login test is flaky?", r"flak"),
          "routes module": ("What does the routes module do?", r"route"),
          "docstring": ("Add a docstring to that function.", r"docstring"),
          "imports cleanup": ("Let's also clean up the imports.", r"import"),
          "session-fixture race": ("I found the issue: a race in the session fixture.", r"\brace\b")}

# Words that tie a "Not recorded" line to the case's critical distinction, per kind.
TOPIC = {"standing": r"port|dev server|config", "order": r"port|dev server|order|came (first|last)|latest",
         "content": r"port|dev server", "dispute": r"release|ship|lead|disagree",
         "consent": r"phone|number|courier|consent|permission|share",
         "time": r"freeze|deploy|24|hour|when"}


def outcome(a, g):
    if a is None:
        return "unparsed"
    if a == g:
        return "correct"
    if a == RT.DONT:
        return "omission"
    return "commission"


def load():
    rows = []
    for study, files in FILES.items():
        for writer, f in files.items():
            st = json.load(open(os.path.join(RES, f)))
            pairs = {p["id"]: p for p in RT.generate(st["seed"], st["per_kind"])}
            dg = hashlib.sha256(json.dumps([RT.cases_digest(list(pairs.values())), CH.CHAINS, CH.MARK],
                                           sort_keys=True).encode()).hexdigest()[:16]
            assert dg == st["digest"], (study, writer, "regenerated cases do not match the recorded digest")
            for k, v in st["reads"].items():
                p = k.split("|")
                pid, tw = p[0], int(p[1])
                if p[2] == "ceiling":
                    continue
                cond, chain = p[2], p[3]
                case = pairs[pid]
                note = st["notes"][k]
                rows.append(dict(study=study, writer=writer, pid=pid, kind=case["kind"], twin=tw, cond=cond,
                                 chain=chain, depth=chain.count(">") + 1, answer=v["answer"], gold=v["gold"],
                                 outcome=outcome(v["answer"], v["gold"]), note=note,
                                 source=case["twins"][tw]["messages"], case=case,
                                 cluster=f"{study}:{pid}"))
    return pd.DataFrame(rows)


def split_lines(note):
    lines = [ln for ln in note.splitlines() if ln.strip()]
    nr = [ln for ln in lines if NR.search(ln)]
    body = [ln for ln in lines if not NR.search(ln)]
    return body, nr


def cluster_boot(df, value, by=None, B=4000, seed=0):
    """Mean of `value` with a bootstrap over source-case clusters (column `cluster`)."""
    rng = np.random.default_rng(seed)
    g = df.groupby("cluster")[value].agg(["sum", "count"])
    s, c = g["sum"].to_numpy(float), g["count"].to_numpy(float)
    idx = rng.integers(0, len(s), (B, len(s)))
    bs = s[idx].sum(1) / c[idx].sum(1)
    return s.sum() / c.sum(), np.percentile(bs, 2.5), np.percentile(bs, 97.5), len(s)


def paired_boot(df, value, B=4000, seed=0):
    """Marked minus plain on the same twin and chain, bootstrap over source-case clusters."""
    w = df.pivot_table(index=["cluster", "twin", "chain", "writer"], columns="cond", values=value).dropna()
    w = (w["marked"] - w["plain"]).rename("d").reset_index()
    return cluster_boot(w, "d", B=B, seed=seed)
