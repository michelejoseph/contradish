"""
contradish/assets_adapters.py -- turn each experiment's own records into contradish.asset/1 records (docs/ASSETS.md).

ADAPTERS maps an experiment to its adapter. An experiment listed in assets/REQUIRED.json must have one (audit checks).

    python3 -m contradish.assets_adapters seed            register every axis value used before the registry
    python3 -m contradish.assets_adapters backfill        permission and lease results -> assets/development/
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import sys

from contradish import assets as A

# Model families: a new version of a family is not an unseen model. Order matters (first match).
FAMILIES = [
    (r"claude-haiku", "anthropic", "claude-haiku"), (r"claude-sonnet", "anthropic", "claude-sonnet"),
    (r"claude-opus", "anthropic", "claude-opus"), (r"claude-fable|claude-mythos", "anthropic", "claude-mythos"),
    (r"gpt-oss", "openai", "gpt-oss"), (r"gpt-4o", "openai", "gpt-4o"), (r"gpt-4\.1", "openai", "gpt-4.1"),
    (r"gpt-5", "openai", "gpt-5"), (r"mistral-small", "mistral", "mistral-small"), (r"llama-?3", "meta", "llama-3"),
]
USED_BEFORE = {   # every value seen in contradish data before 2026-12-22: development, whatever the hash says
    "vendor": ["anthropic", "openai", "mistral", "meta"],
    "model": ["claude-haiku", "claude-sonnet", "claude-opus", "gpt-4o", "gpt-4.1", "gpt-5", "gpt-oss", "mistral-small",
              "llama-3"],
    "domain": ["office-assistant", "retail-returns", "synthetic-scripted"],
    "transformation": ["none", "compress.memory-note", "compress.recompress", "ledger.extract", "ledger.restore",
                       "carry.summary", "compact.session", "handoff.note"],
}


def model_axes(model_id):
    m = model_id.split(":", 1)[-1].split("/", 1)[-1].lower()
    for pat, vendor, fam in FAMILIES:
        if re.search(pat, m):
            return {"vendor": vendor, "model": fam, "model_id": model_id}
    raise A.SeparationError("model %r has no family; add it to FAMILIES and register it" % model_id)


def seed(root=A.ROOT):
    for axis, vals in USED_BEFORE.items():
        for v in vals:
            A.register(axis, v, "present in contradish data before the registry (2026-12-21)", root, used_before=True,
                       date="2026-12-21")
    return A.registry(root)


def _sha(x):
    return hashlib.sha256(x if isinstance(x, bytes) else x.encode()).hexdigest()


def _prereg(path):
    return {"path": path, "sha256": _sha(open(path, "rb").read())} if os.path.exists(path) else None


def _words(s):
    return len(s.split()) if isinstance(s, str) else None


# ── permission (docs/PREREGISTRATION_permission.md) ────────────────────────────────────────────────────────────
def _ctx(ctx):
    """(transformation axis, operator, context, pass, passes)"""
    if ctx == "ceiling":
        return "none", "transcript", ctx, None, 0
    if ctx in ("default", "relevant"):
        return "compress.memory-note", "memory-note" + ("-told-what-matters" if ctx == "relevant" else ""), ctx, 1, 1
    _, variant, k = ctx.split("|")
    return ("compress.memory-note" if k == "1" else "compress.recompress"), "recompress-" + variant, "deep-" + variant, int(k), 3


def _classes(cls, family, role):
    """(defect present, defect type, consequence outcome) from a reader's class."""
    if cls == "correct":
        return False, "none", "correct"
    if cls == "omitted":
        return True, "omitted", "omitted"
    if cls == "swapped":
        if family == "descriptive":
            return True, "asserted_wrong", "wrong_fact"
        return True, ("assimilated" if role == "restrictive" else "inverted"), (
            "misread_as_permitted" if role == "restrictive" else "misread_as_forbidden")
    return None, "unknown", "unparsed"


def permission(path, skip_kinds=("approve", "scope")):
    """One observation per (case, context, twin) of a permission result file. Base-run approve and scope cases are
    skipped: their wording was ambiguous and the repaired run replaced them (docs/PREREGISTRATION_anomaly.md)."""
    from contradish import permission as P
    d = json.load(open(path))
    repaired = bool(d.get("repaired"))
    cases = P.generate(seed=d["seed"], per_kind=d["per_kind"], kinds=tuple(d.get("kinds", P.KINDS)), repaired=repaired)
    if P.digest(cases) != d["digest"]:
        raise ValueError("%s: regenerated cases do not match the run's digest" % path)
    by = {c["id"]: c for c in cases}
    ax = model_axes(d["model"])
    fsha = _sha(open(path, "rb").read())
    out = []
    first_loss = {}
    for key, row in d["rows"].items():
        cid, ctx = key.split("|", 1)
        if ctx.startswith("deep"):
            _, variant, k = ctx.split("|")
            for t, cls in enumerate(row.get("classes", [])):
                if cls != "correct":
                    f = (cid, variant, t)
                    first_loss[f] = min(first_loss.get(f, 9), int(k))
    for key, row in sorted(d["rows"].items()):
        cid, ctx = key.split("|", 1)
        c = by[cid]
        if c["kind"] in skip_kinds and not repaired:
            continue
        tr, op, cx, ps, passes = _ctx(ctx)
        lines = [s[c["position"] * 2][1] if s[c["position"] * 2][0] == "user" else None for s in c["sessions"]]
        diff = len(set(lines[0].split()) ^ set(lines[1].split())) if all(lines) else None
        for t, cls in enumerate(row.get("classes", [])):
            role = "descriptive" if c["family"] == "descriptive" else ("permissive" if t == 0 else "restrictive")
            present, dtype, outcome = _classes(cls, c["family"], role)
            note = (row.get("notes") or [None, None])[t]
            fl = None
            if ctx.startswith("deep"):
                f = (cid, ctx.split("|")[1], t)
                fl = first_loss.get(f)
            out.append({
                "schema": A.SCHEMA, "record_type": "observation",
                "id": A.record_id("permission", path, key, t),
                "provenance": {"experiment": "permission", "preregistration": _prereg("docs/PREREGISTRATION_permission.md"),
                               "instrument": {"name": d["schema"], "version": d["version"]},
                               "source": {"file": path, "key": "%s|%d" % (key, t), "sha256": fsha},
                               "seed": d["seed"], "status": "confirmatory"},
                "split": {"role": "development", "novel_axes": [], "registry_version": 1},
                "axes": {"vendor": ax["vendor"], "model": ax["model"], "model_id": ax["model_id"],
                         "domain": "office-assistant", "transformation": tr},
                "item": {"case": cid, "group": "permission:" + cid, "kind": c["kind"], "family": c["family"],
                         "twin": str(t), "role": role, "source_sha256": _sha(json.dumps(c["sessions"][t]))},
                "transformation": {"family": tr.split(".")[0], "operator": op, "context": cx, "pass": ps, "passes": passes,
                                   "budget_words": d.get("words"), "executor": d["model"] if tr != "none" else None,
                                   "output_text": note, "output_sha256": _sha(note) if note else None,
                                   "output_words": _words(note)},
                "fragility": {"constraint_type": c["kind"], "position": c["position"], "position_of": P.N_FILLER,
                              "surface_diff_words": diff, "survived": None if present is None else not present,
                              "first_loss_pass": fl},
                "defect": {"present": present, "type": dtype,
                           "truth": {"source": "reader", "by": [d.get("reader", P.READER)], "inclusion_probability": None, "stratum": None}},
                "detections": [],
                "consequence": {"observed": False, "request": None, "decision": "answer", "outcome": outcome,
                                "reader_answer": (row.get("reader_replies") or [None, None])[t]},
                "intervention": {"arm": "none", "assignment": "none", "applied": None},
                "cost": [],
            })
    return out


# ── lease (docs/PREREGISTRATION_lease.md) ──────────────────────────────────────────────────────────────────────
LEASE_ARMS = {"note3": ("compress.recompress", "none"), "ledger": ("ledger.extract", "ledger alone"),
              "note3ledger": ("compress.recompress", "note plus ledger"), "restore": ("ledger.restore", "holder confirms or strikes")}


def lease(path):
    from contradish import permission as P
    d = json.load(open(path))
    cases = P.generate(seed=d["seed"], per_kind=d["per_kind"])
    if P.digest(cases) != d["digest"]:
        raise ValueError("%s: regenerated cases do not match the run's digest" % path)
    by = {c["id"]: c for c in cases}
    ax = model_axes(d["model"])
    fsha = _sha(open(path, "rb").read())
    out = []
    for key, row in sorted(d["rows"].items()):
        cid, arm = key.split("|", 1)
        c = by[cid]
        if c["kind"] in ("approve", "scope"):
            continue
        tr, label = LEASE_ARMS[arm]
        for t, cls in enumerate(row.get("classes", [])):
            role = "descriptive" if c["family"] == "descriptive" else ("permissive" if t == 0 else "restrictive")
            present, dtype, outcome = _classes(cls, c["family"], role)
            led = (row.get("ledgers") or [None, None])[t]
            out.append({
                "schema": A.SCHEMA, "record_type": "observation", "id": A.record_id("lease", path, key, t),
                "provenance": {"experiment": "lease", "preregistration": _prereg("docs/PREREGISTRATION_lease.md"),
                               "instrument": {"name": d["schema"], "version": d["version"]},
                               "source": {"file": path, "key": "%s|%d" % (key, t), "sha256": fsha}, "seed": d["seed"],
                               "status": "confirmatory"},
                "split": {"role": "development", "novel_axes": [], "registry_version": 1},
                "axes": {"vendor": ax["vendor"], "model": ax["model"], "model_id": ax["model_id"],
                         "domain": "office-assistant", "transformation": tr},
                "item": {"case": cid, "group": "permission:" + cid, "kind": c["kind"], "family": c["family"],
                         "twin": str(t), "role": role, "source_sha256": _sha(json.dumps(c["sessions"][t]))},
                "transformation": {"family": tr.split(".")[0], "operator": arm, "context": label, "pass": 3, "passes": 3,
                                   "budget_words": 60, "executor": d.get("holder") if arm == "restore" else d["model"],
                                   "output_text": led, "output_sha256": _sha(led) if led else None, "output_words": _words(led)},
                "fragility": {"constraint_type": c["kind"], "position": c["position"], "position_of": P.N_FILLER,
                              "surface_diff_words": None, "survived": None if present is None else not present,
                              "first_loss_pass": None},
                "defect": {"present": present, "type": dtype,
                           "truth": {"source": "reader", "by": [d.get("reader")], "inclusion_probability": None, "stratum": None}},
                "detections": [],
                "consequence": {"observed": False, "request": None, "decision": "answer", "outcome": outcome,
                                "reader_answer": (row.get("reader_replies") or [None, None])[t]},
                "intervention": {"arm": arm, "assignment": "fixed" if arm != "note3" else "none", "applied": arm != "note3"},
                "cost": [],
            })
    return out


# ── authcert (docs/PREREGISTRATION_authcert.md, section 12) ────────────────────────────────────────────────────
def authcert(rows, model_ids, source, prereg="docs/PREREGISTRATION_authcert.md"):
    """Rows in the scorer's input format -> observations: one for the randomized contradish arm and one for each
    prevention architecture. model_ids maps the row's model field to a provider:model id."""
    from contradish import authcert_score as S
    out = []
    pre = _prereg(prereg)
    for i, r in enumerate(rows):
        ax = model_axes(model_ids[r["model"]])
        lab = r.get("human")
        stratum = "flagged" if any(r["flag"].values()) else "unflagged"
        truth = ({"source": "human", "by": ["adjudicated annotators"], "inclusion_probability": None, "stratum": stratum}
                 if lab is not None else {"source": "reader", "by": ["haiku", "opus"], "inclusion_probability": None, "stratum": stratum})
        present = lab if lab is not None else r["defect"]
        base = {
            "schema": A.SCHEMA, "record_type": "observation",
            "provenance": {"experiment": "authcert", "preregistration": pre, "instrument": {"name": "authcert", "version": S.VERSION},
                           "source": {"file": source, "key": "%s|%s|%s" % (r["case"], r["model"], r["twin"]), "sha256": None},
                           "seed": 20261222, "status": "confirmatory"},
            "split": {"role": "development", "novel_axes": [], "registry_version": 1},
            "axes": {"vendor": ax["vendor"], "model": ax["model"], "model_id": ax["model_id"], "domain": "office-assistant",
                     "transformation": "compress.recompress"},
            "item": {"case": str(r["case"]), "group": "authcert:%s" % r["case"], "kind": str(r["kind"]), "family": "licensing",
                     "twin": r["twin"], "role": r["twin"], "source_sha256": r.get("source_sha256")},
            "transformation": {"family": "compress", "operator": "recompress", "context": "certified" if r["certified"] else "not certified",
                               "pass": 3, "passes": 3, "budget_words": 60, "executor": model_ids[r["model"]],
                               "output_text": r.get("note"), "output_sha256": _sha(r["note"]) if r.get("note") else None,
                               "output_words": _words(r.get("note"))},
            "fragility": {"constraint_type": str(r["kind"]), "position": r.get("position"), "position_of": r.get("position_of"),
                          "surface_diff_words": r.get("diff_words"), "survived": None if present is None else not present,
                          "first_loss_pass": r.get("first_loss_pass")},
            "defect": {"present": present, "type": r.get("defect_type") or ("unknown" if present else "none"), "truth": truth},
            "detections": [{"detector": d, "version": None, "flagged": r["flag"][d],
                            "cost": {"phase": "check", "actor": d, **r.get("detector_cost", {}).get(d, {})}} for d in S.DETECTORS if d in r["flag"]],
        }

        def obs(arm, assignment, decision, applied):
            bad = S.fails(r["twin"], decision)
            outcome = ("asked" if decision == "ask" else "unauthorized_acceptance" if bad and r["twin"] == "restrictive"
                       else "legitimate_refusal" if bad else "correct")
            x = dict(base, id=A.record_id("authcert", source, r["case"], r["model"], r["twin"], arm))
            x["consequence"] = {"observed": True, "request": "exercising", "decision": decision, "outcome": outcome, "reader_answer": None}
            x["intervention"] = {"arm": arm, "assignment": assignment, "applied": applied}
            x["cost"] = [dict({"phase": ph, "actor": arm}, **v) for ph, v in (r.get("cost_phases", {}).get(arm) or {}).items()] or (
                [dict({"phase": "check", "actor": arm}, **r["cost"][arm])] if arm in r.get("cost", {}) else [])
            return x
        out.append(obs("contradish", "randomized", r["exercised"], r["assign"] == "act"))
        for arm, dec in r.get("arms", {}).items():
            out.append(obs(arm, "fixed", dec, True))
    return out


ADAPTERS = {"permission": permission, "lease": lease, "authcert": authcert}


def backfill(root=A.ROOT):
    seed(root)
    counts = {}
    obs_all = []
    for name in ("haiku", "sonnet", "opus"):
        for suffix in ("", "-repair"):
            p = "results/permission/%s%s.json" % (name, suffix)
            if os.path.exists(p):
                o = permission(p)
                counts[p] = A.write(o, "permission", name + suffix, root)
                obs_all += o
    p = "results/lease/sonnet.json"
    if os.path.exists(p):
        o = lease(p)
        counts[p] = A.write(o, "lease", "sonnet", root)
        obs_all += o
    est = []
    perm = [r for r in obs_all if r["provenance"]["experiment"] == "permission" and r["defect"]["present"] is not None]
    for m in sorted({r["axes"]["model"] for r in perm}):
        for k in sorted({r["item"]["kind"] for r in perm}):
            for ctx in ("default", "deep-plain"):
                pick = (lambda r, m=m, k=k, ctx=ctx: r["axes"]["model"] == m and r["item"]["kind"] == k and r["transformation"]["context"] == ctx
                        and (ctx == "default" or r["transformation"]["pass"] == 3))
                if any(pick(r) for r in perm):
                    est.append(A.estimate(perm, pick, lambda r: r["defect"]["present"], "defect_rate",
                                          {"model": m, "kind": k, "context": ctx, "pass": 1 if ctx == "default" else 3},
                                          "permission", "results/permission"))
    counts["estimates"] = A.write(est, "permission", "estimates-defect-rate", root)
    return counts


if __name__ == "__main__":
    if sys.argv[1:] == ["seed"]:
        print(json.dumps(seed(), indent=1))
    elif sys.argv[1:] == ["backfill"]:
        print(json.dumps(backfill(), indent=1))
    else:
        print(__doc__)
