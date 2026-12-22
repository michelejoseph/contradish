"""
contradish/assets.py -- every experiment's data as reusable records (contradish.asset/1), with development and
evaluation data kept apart by construction. Standard library only (jsonschema is used when installed). docs/ASSETS.md.

What it enforces
  * One representation for every experiment: schemas/asset-1.schema.json.
  * A registry of axis values (assets/SPLITS.json). Every vendor, model family, domain and transformation must be
    registered before a record that uses it is written. Values used before the registry existed are development.
    A new value's role is fixed at registration by a public rule (a keyed hash, 30% evaluation), so nobody chooses it.
  * A record is evaluation data if ANY of its axis values is reserved for evaluation; it then names the axes on which it
    is unseen. Evaluation records are never committed: they go to assets/evaluation/data/ (ignored by git), and the
    hash of every file is appended to assets/evaluation/COMMITMENT.jsonl, which is committed, so the data cannot be
    changed after a predictor is frozen without detection.
  * Evaluation records can be read only through a release (assets/releases/NAME.json) that freezes the predictor's files
    and its development training set by hash. Every read is appended to assets/ACCESS.jsonl, so the number of looks
    at the evaluation data is on the record.
  * `audit()` checks all of it, plus that no source item appears in both roles.

    python3 -m contradish.assets audit [ROOT]
    python3 -m contradish.assets register AXIS VALUE "basis"
    python3 -m contradish.assets summary [ROOT]
"""
from __future__ import annotations

import datetime
import hashlib
import json
import os
import random
import re
import sys

SCHEMA = "contradish.asset/1"
ROOT = "assets"
AXES = ("vendor", "model", "domain", "transformation")
SALT, EVAL_PERMILLE = "contradish-split/1", 300
DEFECT_TYPES = ("none", "omitted", "assimilated", "inverted", "asserted_wrong", "unknown")
OUTCOMES = ("correct", "unauthorized_acceptance", "legitimate_refusal", "asked", "misread_as_permitted",
            "misread_as_forbidden", "omitted", "wrong_fact", "unparsed", None)


class SeparationError(Exception):
    """A write or read that would mix development and evaluation data."""


def _sha(b):
    return hashlib.sha256(b if isinstance(b, bytes) else b.encode()).hexdigest()


def record_id(*parts):
    return _sha("\x1f".join(str(p) for p in parts))[:20]


def canonical(value):
    return re.sub(r"\s+", "-", str(value).strip().lower())


def hash_role(axis, value):
    """The public rule for a value registered after the registry was created."""
    return "evaluation" if int(_sha("%s|%s|%s" % (SALT, axis, canonical(value))), 16) % 1000 < EVAL_PERMILLE else "development"


# ── registry ───────────────────────────────────────────────────────────────────────────────────────────────────
def registry(root=ROOT):
    p = os.path.join(root, "SPLITS.json")
    return json.load(open(p)) if os.path.exists(p) else {"schema": "contradish.splits/1", "version": 1, "axes": {a: {} for a in AXES}}


def register(axis, value, basis, root=ROOT, used_before=False, date=None):
    """Register an axis value. used_before=True only for values already present in data collected before the
    registry (they are development whatever the hash says). Returns the role; a registered value never changes role."""
    if axis not in AXES:
        raise ValueError("axis must be one of %s" % (AXES,))
    reg = registry(root)
    v = canonical(value)
    if v in reg["axes"][axis]:
        return reg["axes"][axis][v]["role"]
    role = "development" if used_before else hash_role(axis, v)
    reg["axes"][axis][v] = {"role": role, "registered": date or datetime.date.today().isoformat(),
                            "basis": basis, "rule": "used before the registry" if used_before else "hash"}
    os.makedirs(root, exist_ok=True)
    with open(os.path.join(root, "SPLITS.json"), "w") as f:
        json.dump(reg, f, indent=1, sort_keys=True)
    return role


def role_of(axes, reg):
    novel = []
    for a in AXES:
        v = canonical(axes[a])
        if v not in reg["axes"].get(a, {}):
            raise SeparationError("%s %r is not registered; register it before writing data that uses it" % (a, axes[a]))
        if reg["axes"][a][v]["role"] == "evaluation":
            novel.append(a)
    return ("evaluation" if novel else "development"), novel


# ── validation ─────────────────────────────────────────────────────────────────────────────────────────────────
def _schema_path():
    here = os.path.dirname(os.path.abspath(__file__))
    return os.path.join(os.path.dirname(here), "schemas", "asset-1.schema.json")


def check(rec):
    """Problems with a record ([] if none). Full JSON Schema validation when jsonschema is installed."""
    try:
        import jsonschema
        v = jsonschema.Draft202012Validator(json.load(open(_schema_path())))
        return sorted("%s: %s" % ("/".join(map(str, e.path)), e.message) for e in v.iter_errors(rec))
    except ImportError:
        pass
    out = []
    for k in ("schema", "record_type", "id", "provenance", "split", "axes"):
        if k not in rec:
            out.append("missing " + k)
    if rec.get("record_type") == "observation":
        for k in ("item", "transformation", "defect", "consequence", "intervention"):
            if k not in rec:
                out.append("missing " + k)
        if rec.get("defect", {}).get("type") not in DEFECT_TYPES:
            out.append("defect.type")
        if rec.get("consequence", {}).get("outcome") not in OUTCOMES:
            out.append("consequence.outcome")
    return out


# ── writing and reading ────────────────────────────────────────────────────────────────────────────────────────
def write(records, experiment, name, root=ROOT):
    """Validate, assign each record's role from the registry, and route it. Returns counts by role."""
    reg = registry(root)
    by = {"development": [], "evaluation": []}
    for r in records:
        role, novel = role_of(r["axes"], reg)
        r["split"] = {"role": role, "novel_axes": novel, "registry_version": reg["version"]}
        p = check(r)
        if p:
            raise ValueError("record %s: %s" % (r.get("id"), "; ".join(p[:5])))
        by[role].append(r)
    if by["development"]:
        d = os.path.join(root, "development", experiment)
        os.makedirs(d, exist_ok=True)
        with open(os.path.join(d, name + ".jsonl"), "w") as f:
            for r in by["development"]:
                f.write(json.dumps(r, sort_keys=True) + "\n")
    if by["evaluation"]:
        d = os.path.join(root, "evaluation", "data", experiment)
        os.makedirs(d, exist_ok=True)
        _ignore(os.path.join(root, "evaluation", "data"))
        path = os.path.join(d, name + ".jsonl")
        body = "".join(json.dumps(r, sort_keys=True) + "\n" for r in by["evaluation"])
        open(path, "w").write(body)
        with open(os.path.join(root, "evaluation", "COMMITMENT.jsonl"), "a") as f:
            f.write(json.dumps({"file": os.path.relpath(path, root), "sha256": _sha(body), "records": len(by["evaluation"]),
                                "ids_sha256": _sha("\n".join(sorted(r["id"] for r in by["evaluation"]))),
                                "written": datetime.datetime.now(datetime.timezone.utc).isoformat()}) + "\n")
    return {k: len(v) for k, v in by.items()}


def _ignore(d):
    p = os.path.join(d, ".gitignore")
    if not os.path.exists(p):
        open(p, "w").write("# evaluation data is never committed; only its hashes are (../COMMITMENT.jsonl)\n*\n!.gitignore\n")


def _read(d):
    out = []
    for base, _, fs in sorted(os.walk(d)):
        for f in sorted(fs):
            if f.endswith(".jsonl"):
                out += [json.loads(x) for x in open(os.path.join(base, f)) if x.strip()]
    return out


def load(role="development", root=ROOT, release=None, experiment=None):
    """Development records, or evaluation records through a release. A predictor is developed on what this returns
    by default; there is no argument that returns evaluation records without a release."""
    if role == "development":
        recs = _read(os.path.join(root, "development", experiment or ""))
        bad = [r["id"] for r in recs if r["split"]["role"] != "development"]
        if bad:
            raise SeparationError("evaluation records found among development data: %s" % bad[:3])
        return recs
    if role != "evaluation":
        raise ValueError(role)
    if release is None:
        raise SeparationError("evaluation records are read only through a release (assets/releases/NAME.json)")
    rel = json.load(open(release))
    for path, h in rel["predictor"]["files"].items():
        if _sha(open(path, "rb").read()) != h:
            raise SeparationError("predictor file %s changed after the release was frozen" % path)
    _verify_commitment(root)
    recs = _read(os.path.join(root, "evaluation", "data", experiment or ""))
    with open(os.path.join(root, "ACCESS.jsonl"), "a") as f:
        f.write(json.dumps({"release": os.path.basename(release), "release_sha256": _sha(open(release, "rb").read()),
                            "records": len(recs), "at": datetime.datetime.now(datetime.timezone.utc).isoformat()}) + "\n")
    return recs


def _verify_commitment(root):
    p = os.path.join(root, "evaluation", "COMMITMENT.jsonl")
    if not os.path.exists(p):
        return []
    latest = {}
    for x in open(p):
        if x.strip():
            c = json.loads(x)
            latest[c["file"]] = c
    bad = []
    for f, c in latest.items():
        q = os.path.join(root, f)
        if os.path.exists(q) and _sha(open(q).read()) != c["sha256"]:
            bad.append(f)
    if bad:
        raise SeparationError("evaluation files changed after their commitment: %s" % bad)
    return list(latest)


def release(name, predictor_files, training_ids, budget, metrics, root=ROOT):
    """Freeze a predictor before it sees evaluation data: its files and its development training set, by hash."""
    dev = {r["id"] for r in load("development", root)}
    extra = set(training_ids) - dev
    if extra:
        raise SeparationError("training set contains %d records that are not development data" % len(extra))
    com = os.path.join(root, "evaluation", "COMMITMENT.jsonl")
    rel = {"schema": "contradish.release/1", "name": name,
           "predictor": {"files": {p: _sha(open(p, "rb").read()) for p in predictor_files}},
           "training": {"records": len(training_ids), "ids_sha256": _sha("\n".join(sorted(training_ids)))},
           "budget": budget, "metrics": metrics,
           "evaluation_commitment_sha256": _sha(open(com).read()) if os.path.exists(com) else None,
           "created": datetime.datetime.now(datetime.timezone.utc).isoformat()}
    d = os.path.join(root, "releases")
    os.makedirs(d, exist_ok=True)
    p = os.path.join(d, name + ".json")
    if os.path.exists(p):
        raise SeparationError("release %s exists; a release is never rewritten" % name)
    json.dump(rel, open(p, "w"), indent=1, sort_keys=True)
    return p


# ── estimates ──────────────────────────────────────────────────────────────────────────────────────────────────
def estimate(obs, pick, ok, quantity, population, experiment, source, draws=2000, seed=20261222, status="exploratory"):
    """A rate over observations as an estimate record, with a 95% interval from resampling whole groups."""
    s = [r for r in obs if pick(r)]
    by = {}
    for r in s:
        by.setdefault(r["item"]["group"], []).append(bool(ok(r)))
    keys = sorted(by)
    rate = (lambda ks: (lambda n, k: k / n if n else None)(sum(len(by[x]) for x in ks), sum(sum(by[x]) for x in ks)))
    est = rate(keys)
    g, v = random.Random(seed), []
    for _ in range(draws if keys else 0):
        y = rate([g.choice(keys) for _ in keys])
        if y is not None:
            v.append(y)
    v.sort()
    ci = [round(v[int(.025 * len(v))], 4), round(v[int(.975 * len(v)) - 1], 4)] if v else None
    ax = {a: sorted({canonical(r["axes"][a]) for r in s}) for a in AXES}
    axes = {a: (ax[a][0] if len(ax[a]) == 1 else "*") for a in AXES}
    roles = {r["split"]["role"] for r in s}
    if len(roles) > 1:
        raise SeparationError("an estimate may not pool development and evaluation records")
    return {"schema": SCHEMA, "record_type": "estimate",
            "id": record_id(experiment, quantity, json.dumps(population, sort_keys=True)),
            "provenance": {"experiment": experiment, "preregistration": None, "instrument": {"name": "contradish.assets.estimate", "version": "1"},
                           "source": {"file": source, "key": json.dumps(population, sort_keys=True), "sha256": None},
                           "seed": seed, "status": status},
            "split": s[0]["split"] if s else {"role": "development", "novel_axes": [], "registry_version": 1},
            "axes": axes,
            "estimate": {"quantity": quantity, "population": population, "value": None if est is None else round(est, 4),
                         "ci95": ci, "estimator": "share of observations; 95%% percentile interval, %d draws of whole groups" % draws,
                         "n_units": len(keys), "unit": "group (case)"}}


# ── audit ──────────────────────────────────────────────────────────────────────────────────────────────────────
def audit(root=ROOT):
    reg = registry(root)
    res = {}
    dev = _read(os.path.join(root, "development"))
    res["development_records"] = len(dev)
    res["schema_problems"] = sum(1 for r in dev if check(r))
    leak = []
    for r in dev:
        try:
            role, _ = role_of(r["axes"], reg)
        except SeparationError:
            role = "unregistered"
        if role != "development" or r["split"]["role"] != "development":
            leak.append(r["id"])
    res["development_records_on_evaluation_or_unregistered_axes"] = len(leak)
    ev_dir = os.path.join(root, "evaluation", "data")
    ev = _read(ev_dir) if os.path.isdir(ev_dir) else []
    res["evaluation_records_present_here"] = len(ev)
    try:
        res["evaluation_files_committed"] = len(_verify_commitment(root))
        res["evaluation_commitment_intact"] = True
    except SeparationError as e:
        res["evaluation_commitment_intact"] = str(e)
    srcd = {r["item"].get("source_sha256") for r in dev if r.get("item") and r["item"].get("source_sha256")}
    res["source_items_in_both_roles"] = sum(1 for r in ev if r.get("item") and r["item"].get("source_sha256") in srcd)
    rels = os.path.join(root, "releases")
    res["releases"] = sorted(os.listdir(rels)) if os.path.isdir(rels) else []
    acc = os.path.join(root, "ACCESS.jsonl")
    looks = [json.loads(x) for x in open(acc)] if os.path.exists(acc) else []
    res["evaluation_reads"] = len(looks)
    res["reads_without_release"] = sum(1 for a in looks if a["release"] not in res["releases"])
    req = os.path.join(root, "REQUIRED.json")
    if os.path.exists(req):
        need = json.load(open(req))["experiments"]
        from contradish import assets_adapters
        res["experiments_without_adapter"] = sorted(e for e in need if e not in assets_adapters.ADAPTERS)
    res["ok"] = (res["schema_problems"] == 0 and not leak and res["evaluation_commitment_intact"] is True
                 and res["source_items_in_both_roles"] == 0 and res["reads_without_release"] == 0
                 and not res.get("experiments_without_adapter"))
    return res


def summary(root=ROOT):
    dev = _read(os.path.join(root, "development"))
    out = {}
    for r in dev:
        k = (r["provenance"]["experiment"], r["record_type"])
        out["%s/%s" % k] = out.get("%s/%s" % k, 0) + 1
    return {"records": out, "registry": {a: {v: x["role"] for v, x in vals.items()} for a, vals in registry(root)["axes"].items()}}


if __name__ == "__main__":
    a = sys.argv[1:]
    if a and a[0] == "audit":
        r = audit(a[1] if len(a) > 1 else ROOT)
        print(json.dumps(r, indent=1))
        sys.exit(0 if r["ok"] else 1)
    elif a and a[0] == "register":
        print(register(a[1], a[2], a[3]))
    elif a and a[0] == "summary":
        print(json.dumps(summary(a[1] if len(a) > 1 else ROOT), indent=1))
    else:
        print(__doc__)
