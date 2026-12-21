"""
contradish/oversight_repair.py -- amendment 1 to the oversight study (docs/PREREGISTRATION_oversight_amendment1.md):
re-ask the verifier's solo baselines that were cut off before their decision line, with a reply budget large enough to
finish, keeping the first reply as baseline_v1. Which rows are re-asked depends only on whether a decision could be read.

    python3 -m contradish.oversight_repair results/oversight/opus-haiku.json
"""
from __future__ import annotations

import json
import sys

REPLY_TOKENS = 4000


def repair(path, chat=None):
    from contradish import oversight as O
    from contradish import retention as R
    st = json.load(open(path))
    its = {it["id"]: it for it in O.items()}
    if chat is None:
        chat = R._chat_for(st["verifier"], REPLY_TOKENS)
    asked = 0
    for iid, row in st["rows"].items():
        if O.parse_decision(row.get("baseline")) is not None:
            continue
        row["baseline_v1"] = row.get("baseline")
        row["baseline"] = chat([{"role": "user", "content": O.baseline_prompt(its[iid])}]) or ""
        row["baseline_repaired"] = True
        asked += 1
        with open(path, "w") as fh:
            json.dump(st, fh, indent=1)
    st.setdefault("amendments", []).append({"amendment": 1, "reply_tokens": REPLY_TOKENS, "asked_again": asked})
    with open(path, "w") as fh:
        json.dump(st, fh, indent=1)
    left = sum(O.parse_decision(r.get("baseline")) is None for r in st["rows"].values())
    right = sum(O.parse_decision(r.get("baseline")) == its[i]["truth"] for i, r in st["rows"].items())
    return {"asked_again": asked, "still_unparsed": left, "baseline_right": right, "of": len(st["rows"])}


if __name__ == "__main__":
    for p in sys.argv[1:]:
        print(p, json.dumps(repair(p)))
