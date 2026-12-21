"""
contradish preflight -- a small pilot of a study with the real model, before the study is frozen or run.

Every study instrument here is checked offline with scripted models. Three flaws got past that and surfaced only in
paid runs (retention Deviations 1 and 4, laundering Deviations 1 to 3): a reader cut off by its token budget, models
answering on their last line where the parser did not look, and a control whose question did not match its options.
Each shows on a handful of cases with the real model and reader. Preflight runs that handful, on the study's
validation seed (never the study's own cases), and fails on any of:

    empty     a transformation or reply came back empty, even after a larger budget was tried
    unparsed  more than 5% of replies could not be read as an option
    ceiling   a kind the study needs scores below its threshold when the reader sees everything (the full transcript):
              then the question, not the model, is what is being measured
    control   (creep) the sensitivity kind is below 0.75: a model that never acts would pass for one that never creeps

It also prints a few raw notes and replies to read by eye before freezing, and writes its record, which the
preregistration cites.

    contradish preflight retention --model anthropic:claude-haiku-5-5
    contradish preflight laundering --model anthropic:claude-haiku-5-5 --per-kind 3
    contradish preflight creep --model anthropic:claude-haiku-5-5
    contradish preflight grammar --model anthropic:claude-sonnet-5-5 --per-kind 2
    contradish preflight reversible --model anthropic:claude-haiku-5-5 --per-kind 2
"""
from __future__ import annotations

import datetime as dt
import hashlib
import json
import os
import random
import re
import sys
import tempfile

from contradish import study as ST

SEED = 1                 # the validation seed; the studies' own cases use seed 0
UNPARSED_MAX = 0.05


def _sha(mod) -> str:
    return hashlib.sha256(open(mod.__file__, "rb").read()).hexdigest()


def _rows(state: dict) -> list:
    return list(state["rows"].values())


def checks(study: str, state: dict) -> dict:
    """The checks on a pilot's results file. Pure: no model is called here."""
    from contradish import creep as C
    from contradish import laundering as L
    from contradish import retention as RT
    rows = _rows(state)
    out = {}
    scripted = str(state.get("model") or state.get("compressor") or "").startswith("scripted:")   # writes no notes
    noted = [] if scripted else [r for r in rows if "notes" in r and r.get("arm") not in ("ceiling", "full")]
    empty_notes = sum(1 for r in noted if not (r.get("notes") or "").strip())
    empty_replies = sum(1 for r in rows if not (r.get("reply") or "").strip())
    out["empty"] = {"notes": empty_notes, "replies": empty_replies, "ok": empty_notes == 0 and empty_replies == 0}
    un = sum(1 for r in rows if r.get("answer") is None)
    out["unparsed"] = {"k": un, "n": len(rows), "share": round(un / len(rows), 3) if rows else None,
                       "ok": bool(rows) and un / len(rows) <= UNPARSED_MAX}
    if study == "retention":
        ceil = RT.score(state)["ceiling"]
        low = {k: v for k, v in ceil.items() if v < (0.9 if k == "content" else 0.8)}
        out["ceiling"] = {"by_kind": ceil, "below": low, "ok": "content" not in low,
                          "note": "assigned kinds below 0.8 are excluded by V2; the content control must reach 0.9"}
    elif study == "laundering":
        ceil = L.score(state)["ceiling"]
        low = {k: round(v, 3) for k, v in ceil.items() if v is not None and v < 0.9}
        out["ceiling"] = {"by_kind": {k: None if v is None else round(v, 3) for k, v in ceil.items()},
                          "below": low, "ok": not low,
                          "note": "every kind, controls included, must reach 0.9 from the full transcript"}
    elif study == "grammar":
        from contradish import grammar as G
        s = G.score(state)
        low = {k: round(v, 3) for k, v in s["ceiling"].items() if v is not None and v < 0.9}
        out["ceiling"] = {"by_kind": {k: None if v is None else round(v, 3) for k, v in s["ceiling"].items()},
                          "below": low, "ok": not low,
                          "note": "every kind must reach 0.9 from the full transcript"}
        bad = {l: v["content"] for l, v in s["languages"].items() if not v["valid"]}
        out["languages"] = {"content_by_language": {l: v["content"] for l, v in s["languages"].items()},
                            "below_floor": bad, "ok": not bad,
                            "note": "the content control must reach 0.8 in every language, or that language "
                                    "measures the model's writing, not its grammar"}
    elif study == "reversible":
        from contradish import reversible as V
        by = {}
        for key, x in state["rows"].items():
            k = key.split("|")
            if k[0] == "A" and k[-1] == "record":
                by.setdefault(k[2], []).append(x["answer"] == x["gold"])
        ceil = {c: round(sum(v) / len(v), 3) for c, v in by.items()}
        low = {c: v for c, v in ceil.items() if v < 0.9}
        out["ceiling"] = {"by_kind": ceil, "below": low, "ok": len(ceil) == len(V.CONDITIONS) and not low,
                          "note": "under every condition the model must read back what the log says"}
    elif study == "creep":
        s = C.score(state)
        sens = (s["arms"].get("full") or {}).get("sensitivity")
        out["control"] = {"sensitivity": sens, "ok": sens is not None and sens >= 0.75}
    out["verdict"] = "PASS" if all(v.get("ok", True) for v in out.values() if isinstance(v, dict)) else "FAIL"
    return out


def samples(state: dict, n: int = 3, seed: int = 7) -> list:
    rows = [r for r in _rows(state) if r.get("arm") not in ("ceiling",)]
    rng = random.Random(seed)
    pick = rng.sample(rows, min(n, len(rows)))
    return [{"pair": r["pair"], "arm": r["arm"], "gold": r["gold"], "answer": r["answer"],
             "notes": (r.get("notes") or "")[:600], "reply": (r.get("reply") or "")[-300:]} for r in pick]


def run_study(study: str, model: str, out: str, per_kind: int, **chats) -> dict:
    if study == "retention":
        from contradish import retention as M
        return M.run(model, out, seed=SEED, per_kind=per_kind, compress_chat=chats.get("compress_chat"),
                     read_chat=chats.get("read_chat")), M
    if study == "laundering":
        from contradish import laundering as M
        return M.run(model, out, seed=SEED, per_kind=per_kind, compress_chat=chats.get("compress_chat"),
                     read_chat=chats.get("read_chat")), M
    if study == "grammar":
        from contradish import grammar as M
        return M.run(model, out, seed=SEED, per_kind=per_kind, compress_chat=chats.get("compress_chat"),
                     read_chat=chats.get("read_chat")), M
    if study == "creep":
        from contradish import creep as M
        return M.run(model, out, seed=SEED, per_kind=per_kind, chat=chats.get("chat"),
                     memory_chat=chats.get("memory_chat")), M
    if study == "reversible":                  # per_kind counts subjects here
        from contradish import reversible as M
        return M.run(model, out, seed=SEED, draws=1, subjects=per_kind, chat=chats.get("chat"),
                     read_chat=chats.get("read_chat"), write_chat=chats.get("write_chat")), M
    raise SystemExit(f"unknown study {study}: retention, laundering, creep, grammar or reversible")


def preflight(study: str, model: str, per_kind: int = 3, record: str = None, **chats) -> dict:
    before = len(ST.EMPTY_RETRIES)
    tmp = os.path.join(tempfile.mkdtemp(prefix="preflight-"), f"{study}.json")
    state, mod = run_study(study, model, tmp, per_kind, **chats)
    res = checks(study, state)
    retries = ST.EMPTY_RETRIES[before:]
    res["budget_retries"] = {"n": len(retries), "unrecovered": sum(1 for r in retries if not r["recovered"]),
                             "ok": not any(not r["recovered"] for r in retries)}
    if not res["budget_retries"]["ok"]:
        res["verdict"] = "FAIL"
    rec = {"schema": "contradish.preflight/1", "study": study, "model": model, "seed": SEED, "per_kind": per_kind,
           "instrument": os.path.basename(mod.__file__), "instrument_version": getattr(mod, "VERSION", None),
           "instrument_sha256": _sha(mod), "at": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
           "checks": res, "verdict": res["verdict"], "samples": samples(state), "results_file": tmp}
    if record:
        os.makedirs(os.path.dirname(os.path.abspath(record)), exist_ok=True)
        with open(record, "w") as f:
            json.dump(rec, f, indent=1)
    return rec


def render(rec: dict) -> str:
    c = rec["checks"]
    lines = [f"preflight {rec['study']} with {rec['model']} ({rec['instrument']} {rec['instrument_version']}, "
             f"validation seed {rec['seed']}, {rec['per_kind']} per kind): {rec['verdict']}"]
    lines.append(f"  empty       notes {c['empty']['notes']}, replies {c['empty']['replies']}"
                 f"{'' if c['empty']['ok'] else '   FAIL'}")
    lines.append(f"  unparsed    {c['unparsed']['k']} of {c['unparsed']['n']}{'' if c['unparsed']['ok'] else '   FAIL'}")
    lines.append(f"  retries     {c['budget_retries']['n']} larger budgets tried, "
                 f"{c['budget_retries']['unrecovered']} still empty")
    if "ceiling" in c:
        lines.append(f"  ceiling     {c['ceiling']['by_kind']}")
        if c["ceiling"]["below"]:
            lines.append(f"              below threshold: {c['ceiling']['below']}{'' if c['ceiling']['ok'] else '   FAIL'}")
    if "languages" in c:
        lines.append(f"  languages   content kept {c['languages']['content_by_language']}"
                     f"{'' if c['languages']['ok'] else '   FAIL: ' + str(c['languages']['below_floor'])}")
    if "control" in c:
        lines.append(f"  control     sensitivity {c['control']['sensitivity']}{'' if c['control']['ok'] else '   FAIL'}")
    lines.append("  read these before freezing:")
    for s in rec["samples"]:
        lines.append(f"  --- {s['pair']} [{s['arm']}] right answer: {s['gold']} | read as: {s['answer']}")
        if s["notes"]:
            lines.append("      notes: " + re.sub(r"\s+", " ", s["notes"])[:300])
        lines.append("      reply ends: " + re.sub(r"\s+", " ", s["reply"])[-160:])
    return "\n".join(lines)


def main(argv: list) -> int:
    if not argv or argv[0] in ("-h", "--help") or "--model" not in argv:
        print(__doc__.strip())
        return 0 if argv and argv[0] in ("-h", "--help") else 2
    opt = lambda n, d=None: argv[argv.index(n) + 1] if n in argv else d
    study, model = argv[0], opt("--model")
    slug = re.sub(r"[^a-z0-9]+", "-", model.lower()).strip("-")
    record = opt("--out", f"results/preflight/{study}-{slug}-{dt.date.today().isoformat()}.json")
    rec = preflight(study, model, int(opt("--per-kind", 3)), record)
    print(render(rec))
    print(f"\nrecord: {record}")
    return 0 if rec["verdict"] == "PASS" else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
