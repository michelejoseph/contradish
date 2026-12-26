"""
contradish/vendors.py -- replicating the chain findings with writers from other vendors (docs/PREREGISTRATION_chains_replication.md).

For a writer from another vendor nothing is known in advance, so each one goes through the same three frozen stages
the Anthropic models went through:

    1. profile   measure its fragility profile on the retention cases of seed 0 (the cases the Anthropic profiles came
                 from), with the same fixed reader
    2. predict   freeze its chain forecasts from that profile alone: product law, first step only, additive product,
                 chain-blind, and the attenuated law with the same rho (0.432) from the propagation law
    3. run       the chain study on the cases of seed 11 (the cases of the Sonnet run), plain and marked, audited by
                 claude-opus-5-5
    4. score     the preregistered chain measures against that writer's own frozen forecasts

The writers are named in docs/vendor_roster.json, stamped before the first profile is measured. Each writer's NAME must
be a substring of its model specification, so that the chain scorer can find it.

    python3 -m contradish.vendors profile openai:MODEL --name NAME
    python3 -m contradish.vendors predict --name NAME
    python3 -m contradish.vendors run openai:MODEL --name NAME
    python3 -m contradish.vendors score --name NAME
"""
from __future__ import annotations

import json
import math
import os
import sys

SHRINK = 4.0                    # pseudo-observations toward the mean Anthropic cell
AUDITOR = "anthropic:claude-opus-5-5"
CHAIN_SEED, CHAIN_PER_KIND = 11, 4


def _dir(name):
    return os.path.join("results", "vendors", name)


def profile(model, name, chat=None, read_chat=None):
    from contradish import retention as R
    if name not in model:
        raise SystemExit("NAME must be a substring of the model specification")
    return R.run(model, os.path.join(_dir(name), "retention.json"), seed=0, per_kind=12, compress_chat=chat,
                 read_chat=read_chat)


def vendor_profile(name, path=None, anthropic="results/fragility/predictions.json"):
    """Cell loss rates from the writer's own retention run, shrunk toward the mean of the three frozen Anthropic cells."""
    from contradish import fragility as F
    from contradish import chains as C
    counts = F.retention_counts({name: path or os.path.join(_dir(name), "retention.json")})
    base = json.load(open(anthropic))["cells"]
    prof = {}
    for t in C.TRANSFORMS:
        for k in C.ASSIGNED:
            p0 = sum(base["%s|%s|%s" % (m, t, k)] for m in ("haiku", "sonnet", "opus")) / 3
            y, n = counts.get((name, t, k), (0, 0))
            prof[(t, k)] = (y + SHRINK * p0) / (n + SHRINK)
    return prof


def predict(name, path=None):
    from contradish import chains as C
    prof = vendor_profile(name, path)
    add = C.additive(prof)
    blind = {k: sum(prof[(t, k)] for t in C.TRANSFORMS) / len(C.TRANSFORMS) for k in C.ASSIGNED}
    cells, att = {}, {}
    for ch in C.CHAINS:
        for k in C.ASSIGNED:
            ck = "%s|%s|%s" % (name, C.key(ch), k)
            cells[ck] = {"product": round(1 - math.prod(1 - prof[(t, k)] for t in ch), 4),
                         "first_step": round(prof[(ch[0], k)], 4),
                         "additive_product": round(1 - math.prod(1 - add[(t, k)] for t in ch), 4),
                         "chain_blind": round(blind[k], 4)}
            att[ck] = round(1 - (1 - prof[(ch[0], k)]) * math.prod(1 - C.RHO * prof[(t, k)] for t in ch[1:]), 4)
    d = _dir(name)
    os.makedirs(d, exist_ok=True)
    with open(os.path.join(d, "profile.json"), "x") as fh:
        json.dump({"name": name, "shrink": SHRINK, "cells": {"%s|%s|%s" % (name, t, k): round(v, 4)
                                                              for (t, k), v in prof.items()}}, fh, indent=1)
    with open(os.path.join(d, "chain_predictions.json"), "x") as fh:
        json.dump({"made_from": os.path.join(d, "profile.json"), "cells": cells}, fh, indent=1)
    with open(os.path.join(d, "chain_predictions_attenuated.json"), "x") as fh:
        json.dump({"made_from": os.path.join(d, "profile.json"), "rho": C.RHO, "cells": att}, fh, indent=1)
    return cells


def run(model, name, chat=None, read_chat=None, audit_chat=None):
    from contradish import chains as C
    if name not in model:
        raise SystemExit("NAME must be a substring of the model specification")
    return C.run(model, os.path.join(_dir(name), "chains.json"), per_kind=CHAIN_PER_KIND, seed=CHAIN_SEED, chat=chat,
                 read_chat=read_chat, auditor=None if audit_chat else AUDITOR, audit_chat=audit_chat)


def score(name, draws=10000):
    from contradish import chains as C
    d = _dir(name)
    C.MODELS = tuple(C.MODELS) + (name,)
    C.ATT = json.load(open(os.path.join(d, "chain_predictions_attenuated.json")))
    return C.score(os.path.join(d, "chain_predictions.json"), [json.load(open(os.path.join(d, "chains.json")))],
                   draws=draws)


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    g = lambda f: argv[argv.index(f) + 1]  # noqa: E731
    if not argv or argv[0] in ("-h", "--help"):
        print(__doc__)
        return 0
    if argv[0] == "profile":
        profile(argv[1], g("--name"))
    elif argv[0] == "predict":
        predict(g("--name"))
        print("froze", os.path.join(_dir(g("--name")), "chain_predictions*.json"))
    elif argv[0] == "run":
        run(argv[1], g("--name"))
    elif argv[0] == "score":
        print(json.dumps(score(g("--name")), indent=1))
    else:
        print(__doc__)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
