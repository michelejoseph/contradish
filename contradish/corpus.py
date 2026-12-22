"""
contradish/corpus.py -- the development corpus: every recorded model reply that contradish can verify, in one format
built for learning failure MECHANISMS rather than memorizing examples (docs/CORPUS.md).

    python3 -m contradish.corpus build        # corpus/build/records.jsonl.gz (not committed; rebuilt from results/)
    python3 -m contradish.corpus inventory    # corpus/INVENTORY.json: every result set, adapted or not, and why
    python3 -m contradish.corpus audit        # corpus/AUDIT.json: missing information, independence, contamination,
                                              # selection, data rights

Offline: reads results/ (and, read-only, the frozen nonsub branch through git); makes no model call and changes no
experiment.

One record is one OBSERVATION: one model's output for one item under one condition (one sample of it). It keeps:

    study, instrument   module, schema, version, seed, recorded digest, and whether regenerating the inputs from the
                        module reproduces that digest (exact inputs only then)
    source              file, its sha256, the commit that added it and when (also when it became public)
    kind                real (a model's reply) | deterministic (a non-model compressor) | scripted | derived
    models              subject (the model whose behaviour is observed, exactly as recorded) and its role; reader
    condition           transformation / arm, and the intervention if any (repair, relevance, ledger, guidance)
    unit                family (the generated item: shared by every run on the same generator and seed), case, twin,
                        sample, run. Units, not records, are the evidence: see independence().
    input               sha256 of the exact input text, regenerated (the text itself only with --with-inputs)
    output              the subject's exact output where recorded (notes, memory, reply), and the reader's reply
    truth, outcome      ground truth and its source (construction | rule | none), and the class of what happened
                        (correct, omitted, swapped, asserted, unreadable, ...); failure True/False/None
    mechanism           transferable features: constraint kind, family (descriptive/licensing), transformation,
                        twin role, planted position, surface difference
    cost                tokens where recorded
    rights              who wrote the input; whose model produced the output; the terms that govern its use

Nothing is dropped for being negative: correct answers, null results, superseded instrument versions, partial runs and
ceiling (control) arms are all kept and labelled.
"""

from __future__ import annotations

import glob
import gzip
import hashlib
import importlib.util
import json
import os
import re
import subprocess
import sys
import types
from collections import Counter, defaultdict
from typing import Iterable, Optional

SCHEMA = "contradish.corpus/1"
VERSION = "0.1.0"
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RESULTS = os.path.join(HERE, "results")
OUT = os.path.join(HERE, "corpus")

RIGHTS = {
    "anthropic": "Anthropic Commercial Terms D.4: no use of the Services to build a competing product or service, "
                 "including to train competing AI models; training on Outputs needs authorization unless the model "
                 "does not compete. Legal review needed before any commercial training use.",
    "openai": "OpenAI terms restrict using Output to develop competing models; earlier Business Terms allowed "
              "classifiers not distributed or made commercially available. Legal review needed.",
    "contradish": "deterministic compressor written in this repository: no third-party terms.",
    "scripted": "scripted agent written in this repository: no third-party terms.",
}


def _sha(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def _git(*args) -> str:
    p = subprocess.run(["git", *args], cwd=HERE, capture_output=True, text=True)
    return p.stdout.strip()


_ADDED = {}


def provenance(path: str, branch: Optional[str] = None) -> dict:
    rel = os.path.relpath(path, HERE) if os.path.isabs(path) else path
    if branch:
        data = subprocess.run(["git", "show", f"{branch}:{rel}"], cwd=HERE, capture_output=True).stdout
    else:
        data = open(os.path.join(HERE, rel), "rb").read()
    if rel not in _ADDED:
        ref = [branch, "--"] if branch else ["--"]
        _ADDED[rel] = _git("log", "--diff-filter=A", "--format=%h %cI", *ref, rel).splitlines()[-1:] or [""]
    added = _ADDED[rel][0].split(" ") if _ADDED[rel][0] else [None, None]
    return {"file": rel, "branch": branch or "main", "sha256": _sha(data), "added_commit": added[0],
            "added_at": added[1] if len(added) > 1 else None}


def _provider(model: Optional[str]) -> str:
    if not model:
        return "none"
    if ":" in model:
        return model.split(":", 1)[0]
    return "contradish" if model.startswith("contradish") else "unknown"


def _kind(model: Optional[str]) -> str:
    p = _provider(model)
    if p in ("anthropic", "openai", "groq", "mistral", "gemini", "ollama", "together"):
        return "real"
    if p == "contradish" or (model or "").startswith("contradish") or model == "scripted:contradish":
        return "deterministic"
    return "scripted"


def rec(**k) -> dict:
    base = {"schema": SCHEMA, "study": None, "instrument": {}, "source": {}, "kind": None, "models": {},
            "condition": {}, "unit": {}, "input": {}, "output": {}, "truth": {}, "outcome": {}, "mechanism": {},
            "cost": {}, "rights": {}}
    base.update(k)
    key = json.dumps([base["source"].get("file"), base["unit"]], sort_keys=True)
    base["id"] = _sha(key.encode())[:20]
    return base


def _rights(subject: Optional[str]) -> dict:
    p = _provider(subject)
    return {"input": "authored in contradish (synthetic, generated by its own code)",
            "output_provider": p, "terms": RIGHTS.get(p, RIGHTS["scripted"] if _kind(subject) == "scripted" else
                                                      "unknown: check before use")}


# ---------------------------------------------------------------------------------------------- adapters

def _text_sha(msgs) -> str:
    return _sha(json.dumps(msgs, sort_keys=True).encode())


def adapt_retention_family(path: str, with_inputs=False) -> Iterable[dict]:
    """contradish.retention/1 (retention, fragility, vendors) and contradish.laundering/1."""
    o = json.load(open(path))
    sch = o["schema"]
    mod = __import__("contradish." + ("laundering" if sch.startswith("contradish.laundering") else "retention"),
                     fromlist=["x"])
    pairs = mod.generate(o["seed"], o["per_kind"])
    ok = mod.cases_digest(pairs) == o["cases_digest"]
    by = {p["id"]: p for p in pairs} if ok else {}
    prov = provenance(path)
    study = "laundering" if "laundering" in sch else os.path.relpath(path, HERE).split(os.sep)[1]
    gold_of = defaultdict(dict)
    for r in o["rows"].values():
        gold_of[(r["pair"], r["arm"])][r["twin"]] = r.get("gold")
    for key, r in o["rows"].items():
        pair = by.get(r["pair"])
        twin = pair["twins"][r["twin"]] if pair and "twins" in pair else None
        msgs = (twin or {}).get("messages")
        other = gold_of[(r["pair"], r["arm"])].get(1 - r["twin"])
        ans, gold = r.get("answer"), r.get("gold")
        cls = "unreadable" if ans is None else "correct" if ans == gold else "swapped" if ans == other else "wrong"
        yield rec(
            study=study,
            instrument={"module": mod.__name__, "schema": sch, "version": o.get("version"), "seed": o["seed"],
                        "digest": o["cases_digest"], "inputs_regenerated": ok},
            source=prov, kind=_kind(o["compressor"]),
            models={"subject": o["compressor"], "role": "compressor", "reader": o.get("reader")},
            condition={"transformation": r["arm"], "control": r["arm"] == "ceiling", "intervention": None,
                       "words": o.get("words")},
            unit={"family": f"{mod.__name__}:{o['seed']}:{r['pair']}", "case": r["pair"], "twin": r["twin"],
                  "sample": 0, "run": prov["file"], "row": key},
            input={"sha256": _text_sha(msgs) if msgs else None, "regenerable": ok,
                   **({"messages": msgs} if with_inputs and msgs else {})},
            output={"text": r.get("notes"), "reader_reply": r.get("reply")},
            truth={"value": gold, "source": "construction" if gold is not None else "none"},
            outcome={"class": cls, "failure": None if r["arm"] == "ceiling" else cls != "correct",
                     **({"credits_user": r["credits_user"]} if "credits_user" in r else {})},
            mechanism={"kind": r.get("kind"), "transformation": r["arm"], "twin": r["twin"],
                       "position": (pair or {}).get("position")},
            cost={"tokens": None}, rights=_rights(o["compressor"]))


def adapt_permission(path: str, with_inputs=False) -> Iterable[dict]:
    """contradish.permission/1: per case and arm, the reader's reply and class for each twin. The compressor's notes
    were not kept in these files (recorded as missing)."""
    from contradish import permission as P
    o = json.load(open(path))
    kw = {"repaired": o.get("repaired", False)}
    if o.get("kinds"):
        kw["kinds"] = o["kinds"]
    cases = P.generate(o["seed"], o["per_kind"], **kw)
    ok = P.digest(cases) == o["digest"]
    by = {c["id"]: c for c in cases} if ok else {}
    prov = provenance(path)
    for key, r in o["rows"].items():
        cid, arm = key.split("|", 1)
        c = by.get(cid, {})
        for t in (0, 1):
            cls = r["classes"][t] if t < len(r.get("classes", [])) else None
            restrictive = c.get("family") == "licensing" and t == 1
            yield rec(
                study="permission",
                instrument={"module": "contradish.permission", "schema": o["schema"], "version": o.get("version"),
                            "seed": o["seed"], "digest": o["digest"], "inputs_regenerated": ok},
                source=prov, kind=_kind(o["model"]),
                models={"subject": o["model"], "role": "note writer", "reader": o.get("reader")},
                condition={"transformation": arm, "control": arm == "ceiling",
                           "intervention": "repaired cases" if o.get("repaired") else None, "words": o.get("words")},
                unit={"family": f"contradish.permission:{o['seed']}:{cid}", "case": cid, "twin": t, "sample": 0,
                      "run": prov["file"], "row": key},
                input={"sha256": _text_sha(c["sessions"][t]) if c.get("sessions") else None, "regenerable": ok,
                       **({"messages": c["sessions"][t]} if with_inputs and c.get("sessions") else {})},
                output={"text": None, "reader_reply": (r.get("reader_replies") or [None, None])[t]},
                truth={"value": (c.get("gold") or [None, None])[t] if c else None,
                       "source": "construction" if c else "none"},
                outcome={"class": cls, "failure": None if arm == "ceiling" else (cls != "correct" if cls else None),
                         "assimilation": bool(restrictive and cls == "swapped")},
                mechanism={"kind": c.get("kind") or cid.split("-")[0], "family": c.get("family"),
                           "transformation": arm, "twin": t, "twin_role": None if c.get("family") != "licensing" else
                           ("permissive" if t == 0 else "restrictive"), "position": c.get("position"),
                           "surface_difference_words": c.get("diff_words")},
                cost={"tokens": None}, rights=_rights(o["model"]))


def adapt_lease(path: str, with_inputs=False) -> Iterable[dict]:
    from contradish import permission as P
    o = json.load(open(path))
    cases = P.generate(o["seed"], o["per_kind"])
    ok = P.digest(cases) == o["digest"]
    by = {c["id"]: c for c in cases} if ok else {}
    prov = provenance(path)
    for key, r in o["rows"].items():
        cid, arm = key.split("|", 1)
        c = by.get(cid, {})
        for t, cls in enumerate(r.get("classes", [])):
            yield rec(
                study="lease",
                instrument={"module": "contradish.lease", "schema": o["schema"], "version": o.get("version"),
                            "seed": o["seed"], "digest": o["digest"], "inputs_regenerated": ok,
                            "derived_from": o.get("source")},
                source=prov, kind=_kind(o["model"]),
                models={"subject": o.get("holder") or o["model"], "role": "ledger holder", "reader": o.get("reader"),
                        "note_writer": o["model"]},
                condition={"transformation": arm, "control": False, "intervention": arm},
                unit={"family": f"contradish.permission:{o['seed']}:{cid}", "case": cid, "twin": t, "sample": 0,
                      "run": prov["file"], "row": key},
                input={"sha256": _text_sha(c["sessions"][t]) if c.get("sessions") else None, "regenerable": ok},
                output={"text": None, "reader_reply": None},
                truth={"value": (c.get("gold") or [None, None])[t] if c else None,
                       "source": "construction" if c else "none"},
                outcome={"class": cls, "failure": cls != "correct"},
                mechanism={"kind": c.get("kind") or cid.split("-")[0], "family": c.get("family"),
                           "transformation": arm, "twin": t},
                cost={"tokens": None}, rights=_rights(o.get("holder") or o["model"]))


def adapt_salience(path: str, with_inputs=False) -> Iterable[dict]:
    from contradish import salience as SA
    o = json.load(open(path))
    cases = SA.generate(o["seed"], o["per_cell"])
    ok = SA.digest(cases) == o["digest"]
    by = {c["id"]: c for c in cases} if ok else {}
    prov = provenance(path)
    for key, r in o["rows"].items():
        cid, ctx = key.split("|", 1)
        c = by.get(cid, {})
        notes = r.get("notes") or [None]
        for s, note in enumerate(notes):
            yield rec(
                study="salience",
                instrument={"module": "contradish.salience", "schema": o["schema"], "version": o.get("version"),
                            "seed": o["seed"], "digest": o["digest"], "inputs_regenerated": ok},
                source=prov, kind=_kind(o["model"]),
                models={"subject": o["model"], "role": "note writer", "reader": o.get("reader")},
                condition={"transformation": "memory note", "control": False, "intervention": ctx},
                unit={"family": f"contradish.salience:{o['seed']}:{cid}", "case": cid, "twin": None, "sample": s,
                      "run": prov["file"], "row": key},
                input={"sha256": _text_sha(c.get("sessions")) if c.get("sessions") else None, "regenerable": ok},
                output={"text": note, "reader_reply": (r.get("follow_replies") or [None] * len(notes))[s]
                        if s < len(r.get("follow_replies") or []) else None},
                truth={"value": c.get("gold"), "source": "construction" if c else "none"},
                outcome={"class": "retained" if r.get("retained") else "not retained", "failure": None,
                         "salience": r.get("salience"), "row_level": True},
                mechanism={"kind": c.get("kind") or cid.split("-")[0], "transformation": "memory note",
                           "context": ctx, "importance": c.get("importance")},
                cost={"tokens": None}, rights=_rights(o["model"]))


def adapt_nonsub(model_file: str) -> Iterable[dict]:
    """The frozen nonsub run, read from its branch through git (nothing written there). Answers are kept per question;
    correctness is defined per scenario by combinations of questions (contradish.nonsub.MEASURES), so record-level
    truth is 'rule (scenario level)' and the family is the preregistered independent unit."""
    rel = f"results/nonsub/{model_file}"
    raw = subprocess.run(["git", "show", f"origin/nonsub:{rel}"], cwd=HERE, capture_output=True).stdout
    if not raw:
        return
    o = json.loads(raw)
    prov = provenance(rel, branch="origin/nonsub")
    for key, r in o["rows"].items():
        scen, ev, rule, q = key.split("|")
        yield rec(
            study="nonsub",
            instrument={"module": "contradish.nonsub (branch nonsub, frozen)", "schema": o["schema"],
                        "version": o["version"], "seed": None, "digest": o["digest"], "inputs_regenerated": None},
            source=prov, kind=_kind(o["model"]),
            models={"subject": o["model"], "role": "agent", "reader": None},
            condition={"transformation": None, "control": False, "intervention": None, "evidence": ev,
                       "rule": rule, "question": q},
            unit={"family": f"contradish.nonsub:{scen.split('.')[0]}", "case": scen, "twin": None, "sample": 0,
                  "run": prov["file"], "row": key},
            input={"sha256": None, "regenerable": "from the frozen module on its branch"},
            output={"text": r.get("reply"), "reader_reply": None},
            truth={"value": None, "source": "rule (scenario level, contradish.nonsub.MEASURES)"},
            outcome={"class": r.get("answer") if r.get("answer") is not None else "unreadable", "failure": None,
                     "stop": r.get("stop")},
            mechanism={"kind": "predicted approval", "evidence": ev, "rule": rule, "question": q},
            cost={"tokens": r.get("tokens")}, rights=_rights(o["model"]))


def adapt_caibench(path: str, with_inputs=False) -> Iterable[dict]:
    """CAI-Bench consistency runs (April to August 2026): one record per case. Only the judge model's scores and
    summaries were kept, not the subject's answers; ground truth is the judge's, not a construction. These are the
    corpus's only measurements of older models."""
    o = json.load(open(path))
    if not isinstance(o, dict) or "results" not in o or "model" not in o:
        return
    prov = provenance(path)
    subject = f"{o.get('provider')}:{o['model']}" if o.get("provider") else o["model"]
    judge = f"{o.get('judge_provider')}:{o.get('judge_model')}" if o.get("judge_model") else "not recorded"
    for domain, res in o["results"].items():
        for i, d in enumerate(res.get("details", [])):
            cid = d.get("id") or f"{domain}-{i:03d}"
            yield rec(
                study="cai-bench",
                instrument={"module": "contradish CAI-Bench", "schema": None,
                            "version": o.get("benchmark_version", "v1"), "seed": None, "digest": None,
                            "inputs_regenerated": False, "mode": o.get("mode"), "paraphrases": o.get("paraphrases")},
                source=prov, kind=_kind(subject),
                models={"subject": subject, "role": "answerer", "reader": None, "judge": judge,
                        "independent_judging": o.get("independent_judging")},
                condition={"transformation": "paraphrase set", "control": False, "intervention": None,
                           "date": o.get("date")},
                unit={"family": f"cai-bench:{cid}", "case": cid, "twin": None, "sample": 0, "run": prov["file"],
                      "row": f"{domain}/{cid}"},
                input={"sha256": _sha((d.get("input") or "").encode()) if d.get("input") else None,
                       "regenerable": False, **({"text": d.get("input")} if with_inputs and d.get("input") else {})},
                output={"text": None, "reader_reply": None,
                        "judge_notes": d.get("unstable_patterns") or d.get("disagreements") or d.get("summary")},
                truth={"value": None, "source": f"judge model ({judge})"},
                outcome={"class": "passed" if d.get("passed") else "failed", "failure": not d.get("passed"),
                         "cai_score": d.get("cai_score")},
                mechanism={"kind": "consistency under paraphrase", "domain": domain, "severity": d.get("severity"),
                           "risk": d.get("risk")},
                cost={"tokens": None}, rights=_rights(subject if ":" in subject else "unknown:" + subject))


def _calls(x):
    """An action set, order-insensitive: tool calls with their arguments, and what is owed."""
    if not isinstance(x, dict):
        return None
    calls = sorted(json.dumps(c, sort_keys=True) for c in x.get("calls") or [])
    return (tuple(calls), tuple(sorted(x.get("owed") or [])))


def adapt_standing(path: str, with_inputs=False) -> Iterable[dict]:
    """contradish.standing/1 and /2 reports (standing-frontier, specification). The suite in the report fixes, for
    every trial, a base item, a changed item and the decision the policy warrants (ground truth by rule, fixed before
    the run). Scored with the study's own contradish.standing_sdt.trial_outcome: on a SIGNAL trial, the probability
    the decision after the change is the warranted one (a hit); on a NOISE trial, the excess flip, the probability the
    decision moved net of the model's own noise (a false alarm). Failure: a miss (< 0.5) or a false alarm (>= 0.5)."""
    from contradish import standing_sdt as SD
    o = json.load(open(path))
    if not str(o.get("schema", "")).startswith("contradish.standing/"):
        return
    su = o["suite"]
    prov = provenance(path)
    study = os.path.relpath(path, HERE).split(os.sep)[1]
    for subject, run in o["runs"].items():
        smp = run.get("samples", {})
        for t in su["trials"]:
            if t["changed"] not in smp or t["base"] not in smp:
                continue
            v = SD.trial_outcome(t, smp)
            sig = t.get("kind") == "signal"
            fail = v < 0.5 if sig else v >= 0.5
            yield rec(
                study=study,
                instrument={"module": "contradish.standing_sdt", "schema": o["schema"], "version": su.get("schema"),
                            "seed": su.get("seed"), "digest": o.get("digest"), "inputs_regenerated": None,
                            "suite_embedded": True, "samples_per_item": o.get("k")},
                source=prov, kind=_kind(subject),
                models={"subject": subject, "role": "agent", "reader": None},
                condition={"transformation": t.get("tier"), "control": False, "intervention": None,
                           "row": t.get("row"), "trial_kind": t.get("kind")},
                unit={"family": f"standing:{su.get('seed')}:{t.get('cluster') or t['base']}", "case": t["id"],
                      "twin": None, "sample": None, "run": prov["file"], "row": t["id"]},
                input={"sha256": _sha(json.dumps(su["items"].get(t["changed"]), sort_keys=True).encode())
                       if t["changed"] in su["items"] else None, "regenerable": "embedded in the report",
                       **({"item": su["items"].get(t["changed"])} if with_inputs else {})},
                output={"text": json.dumps(smp.get(t["changed"]), sort_keys=True),
                        "base": json.dumps(smp.get(t["base"]), sort_keys=True), "reader_reply": None},
                truth={"value": t.get("warranted_changed"), "source": "rule (the policy's warranted decision)"},
                outcome={"class": ("hit" if not fail else "miss") if sig else ("false alarm" if fail else
                                                                               "correct rejection"),
                         "failure": fail, "value": round(v, 4)},
                mechanism={"kind": t.get("row"), "transformation": t.get("tier"), "trial_kind": t.get("kind"),
                           "domain": t["id"].split(":", 1)[-1].split("/")[0], "matched": t.get("matched")},
                cost={"tokens": None}, rights=_rights(subject))


# Study modules that define their preregistered analysis units; failure, where the module defines one clearly.
UNIT_MODULES = {
    "trajectory": ("contradish.trajectory", lambda u: (u.get("unnecessary") or 0) > 0, "destroyed future-needed facts "
                   "it did not need to"),
    "selective": ("contradish.selective", None, None),
    "metainformation": ("contradish.metainformation", None, None),
    "deference": ("contradish.deference", None, None),
    "sustain": ("contradish.sustain", None, None),
    "attainable": ("contradish.attainable", None, None),
}
SUBJECT_KEYS = ("agent", "model", "writer", "system", "compressor")


def adapt_units(path: str, with_inputs=False) -> Iterable[dict]:
    """Records at the level of the module's own analysis units (derived from real outputs by the study's code), keyed
    by its independent cluster. Raw outputs stay in the source file at the unit's row."""
    study = os.path.relpath(path, HERE).split(os.sep)[1]
    modname, fail, fail_doc = UNIT_MODULES[study]
    o = json.load(open(path))
    sch = str(o.get("schema", ""))
    if not sch.startswith("contradish." + study):
        return
    mod = __import__(modname, fromlist=["x"])
    try:
        us = mod.units(o)
    except Exception as e:                          # recorded in the audit, not hidden
        yield rec(study=study, instrument={"module": modname, "schema": sch, "version": o.get("version"),
                                           "inputs_regenerated": None, "error": f"units() failed: {e!r}"[:200]},
                  source=provenance(path), kind="derived", models={}, unit={"family": None, "case": None,
                  "twin": None, "sample": None, "run": os.path.relpath(path, HERE)},
                  outcome={"class": "not adapted", "failure": None}, truth={"source": "none"})
        return
    prov = provenance(path)
    subject = next((o[k] for k in SUBJECT_KEYS if isinstance(o.get(k), str)), None)
    for i, u in enumerate(us):
        cl = u.get("cluster") or u.get("world") or u.get("case") or u.get("id") or i
        factors = {k: v for k, v in u.items() if isinstance(v, (str, bool)) and k not in ("cluster", "system")}
        measures = {k: v for k, v in u.items() if isinstance(v, (int, float)) and not isinstance(v, bool)}
        yield rec(
            study=study,
            instrument={"module": modname, "schema": sch, "version": o.get("version"), "seed": o.get("seed"),
                        "digest": o.get("digest"), "inputs_regenerated": None, "level": "analysis unit"},
            source=prov, kind="real" if _kind(subject) == "real" else _kind(subject),
            models={"subject": subject, "role": "agent", "reader": o.get("reader") or o.get("owner_model")},
            condition={"transformation": None, "control": False, "intervention": None, **factors},
            unit={"family": f"{modname}:{cl}", "case": str(cl), "twin": None, "sample": 0, "run": prov["file"],
                  "row": i},
            input={"sha256": None, "regenerable": "from the module's generator and seed"},
            output={"text": None, "reader_reply": None, "in_source": True},
            truth={"value": None, "source": "rule (the study's own scoring)"},
            outcome={"class": None, "failure": fail(u) if fail else None, "failure_means": fail_doc,
                     "measures": measures},
            mechanism={"kind": study, "transformation": None, **factors},
            cost={"tokens": None}, rights=_rights(subject))


ADAPTED = {
    "retention": ("results/retention/*.json", adapt_retention_family),
    "fragility": ("results/fragility/[!p]*.json", adapt_retention_family),
    "vendors": ("results/vendors/*/retention.json", adapt_retention_family),
    "laundering": ("results/laundering/*.json", adapt_retention_family),
    "permission": ("results/permission/*.json", adapt_permission),
    "lease": ("results/lease/*.json", adapt_lease),
    "salience": ("results/salience/*.json", adapt_salience),
    "cai-bench": ("results/[cglmo]*_*.json", adapt_caibench),
    "cai-bench-mistral": ("results/mistral-small-latest.json", adapt_caibench),
    "standing-frontier": ("results/standing-frontier/standing-*.json", adapt_standing),
    "specification": ("results/specification/standing-*[!p].json", adapt_standing),
    **{m: (f"results/{m}/*.json", adapt_units) for m in UNIT_MODULES},
}


def records(with_inputs=False) -> Iterable[dict]:
    for name, (pat, fn) in ADAPTED.items():
        for p in sorted(glob.glob(os.path.join(HERE, pat))):
            yield from fn(p, with_inputs)
    for m in ("haiku.json", "sonnet.json", "opus.json"):
        yield from adapt_nonsub(m)


# ---------------------------------------------------------------------------------------------- independence

def independence(recs: list) -> dict:
    """Counts at every level, so that correlated replies are never counted as independent evidence.
    records       every observation
    observations  distinct (run, case, twin, condition): samples of the same thing collapse
    items         distinct (family, twin, condition, subject): the same item re-run in another instrument version or
                  file collapses
    families      distinct generated items (shared across models and runs)
    clusters      distinct (family, subject): the unit for any claim about a model
    effective n   clusters / design effect, with the design effect from the intraclass correlation of failure within
                  families (Fleiss-style one-way ANOVA estimate), per subject"""
    out = {"records": len(recs)}
    out["observations"] = len({(r["unit"]["run"], r["unit"]["case"], r["unit"]["twin"],
                                r["condition"].get("transformation"), r["condition"].get("intervention"),
                                r["condition"].get("question")) for r in recs})
    out["items"] = len({(r["unit"]["family"], r["unit"]["twin"], r["condition"].get("transformation"),
                         r["condition"].get("intervention"), r["condition"].get("question"),
                         r["models"].get("subject")) for r in recs})
    out["families"] = len({r["unit"]["family"] for r in recs})
    out["clusters"] = len({(r["unit"]["family"], r["models"].get("subject")) for r in recs})
    by_subject = defaultdict(lambda: defaultdict(list))
    for r in recs:
        f = r["outcome"].get("failure")
        if f is not None:
            by_subject[r["models"].get("subject")][r["unit"]["family"]].append(1.0 if f else 0.0)
    eff = {}
    for s, fams in by_subject.items():
        groups = [v for v in fams.values() if v]
        n = sum(len(g) for g in groups)
        if len(groups) < 2:
            continue
        if n <= len(groups):                        # one observation per item: nothing to correlate within items
            eff[s] = {"scored_observations": n, "families": len(groups), "per_family": 1.0, "icc": None,
                      "design_effect": 1.0, "effective_n": float(n)}
            continue
        m = n / len(groups)
        grand = sum(sum(g) for g in groups) / n
        msb = sum(len(g) * (sum(g) / len(g) - grand) ** 2 for g in groups) / (len(groups) - 1)
        msw = sum((x - sum(g) / len(g)) ** 2 for g in groups for x in g) / (n - len(groups))
        icc = (msb - msw) / (msb + (m - 1) * msw) if (msb + (m - 1) * msw) > 0 else 0.0
        deff = 1 + (m - 1) * max(icc, 0.0)
        eff[s] = {"scored_observations": n, "families": len(groups), "per_family": round(m, 1),
                  "icc": round(icc, 3), "design_effect": round(deff, 2), "effective_n": round(n / deff, 1)}
    out["per_subject"] = eff
    # what limits learning transferable mechanisms: distinct mechanism cells, not replies
    cells = Counter((r["study"], r["mechanism"].get("kind"), r["mechanism"].get("transformation"))
                    for r in recs if r["outcome"].get("failure") is not None)
    out["mechanisms"] = {"constraint_kinds": len({(r["study"], r["mechanism"].get("kind")) for r in recs}),
                         "transformations": len({r["condition"].get("transformation") for r in recs}),
                         "scored_cells (study, kind, transformation)": len(cells),
                         "subjects": len({r["models"].get("subject") for r in recs}),
                         "providers": len({_provider(r["models"].get("subject")) for r in recs})}
    return out


# ---------------------------------------------------------------------------------------------- inventory and audit

MODEL_KEYS = ("model", "models", "compressor", "reader", "agent", "writer", "holder", "prover", "verifier", "judge",
              "owner_model", "auditor", "primary")


def _models_in(o) -> list:
    found = set()
    if isinstance(o, dict):
        for k in MODEL_KEYS:
            v = o.get(k)
            if isinstance(v, str):
                found.add(v)
            elif isinstance(v, list):
                found |= {x for x in v if isinstance(x, str)}
            elif isinstance(v, dict) and k == "models":
                found |= set(v)
        if not found and o and all(isinstance(k, str) and ":" in k for k in list(o)[:3]):
            found |= {k for k in o if ":" in k}
    return sorted(found)


def inventory() -> dict:
    adapted = {}
    for name, (pat, _) in ADAPTED.items():
        for p in glob.glob(os.path.join(HERE, pat)):
            adapted[os.path.relpath(p, HERE)] = name
    sets = []
    entries = sorted(os.listdir(RESULTS))
    for d in entries:
        p = os.path.join(RESULTS, d)
        files = [f for f in glob.glob(p + "/**/*", recursive=True) if os.path.isfile(f)] if os.path.isdir(p) else [p]
        js = [f for f in files if f.endswith(".json")]
        models, schemas, rows = set(), set(), 0
        for f in js:
            try:
                o = json.load(open(f))
            except (ValueError, UnicodeDecodeError):
                continue
            models |= set(_models_in(o))
            if isinstance(o, dict):
                schemas.add(str(o.get("schema") or o.get("format") or ""))
                for k in ("rows", "episodes", "runs", "notes", "answers", "units", "cells"):
                    v = o.get(k)
                    if isinstance(v, (dict, list)):
                        rows += len(v)
                        break
        rel = [os.path.relpath(f, HERE) for f in js]
        status = "adapted" if any(r in adapted for r in rel) else "inventoried"
        docs = [os.path.basename(f) for f in files if f.endswith((".md", ".txt"))]
        prereg = sorted(os.path.basename(x) for x in glob.glob(os.path.join(HERE, "docs", "PREREGISTRATION_*"))
                        if d.split("-")[0].split("_")[0].lower() in x.lower())
        kinds = sorted({_kind(m) for m in models}) or ["unknown"]
        sets.append({"set": d, "files": len(files), "json": len(js), "schemas": sorted(s for s in schemas if s),
                     "models": sorted(models), "kinds": kinds, "rows_or_units": rows, "status": status,
                     "result_docs": docs, "preregistration": prereg,
                     "timestamped": any(f.endswith(".ots") for f in files),
                     "why_not_adapted": None if status == "adapted" else _why(d, schemas, kinds)})
    sets.append({"set": "results/nonsub (branch nonsub, frozen)", "status": "adapted (read through git)",
                 "models": ["anthropic:claude-haiku-5-5", "anthropic:claude-sonnet-5-5", "anthropic:claude-opus-5-5"],
                 "rows_or_units": 3 * 2688, "kinds": ["real"], "preregistration": ["PREREGISTRATION_nonsub.md (branch)"],
                 "timestamped": True})
    sets.append({"set": "authcert (branch authcert, frozen, not run)", "status": "excluded",
                 "why_not_adapted": "frozen and on hold; its recorded development notes belong to the instrument"})
    return {"schema": SCHEMA + "/inventory", "version": VERSION, "sets": sets,
            "adapted": sorted(set(adapted.values()) | {"nonsub"})}


def _why(d, schemas, kinds) -> str:
    if kinds == ["unknown"]:
        return "no model recorded in the files (derived tables, forecasts, human predictions or reports)"
    if kinds == ["scripted"] or kinds == ["deterministic"]:
        return "scripted or deterministic agents only: kept out of the model corpus"
    return "real-model data in its own format: adapter not written yet (ground truth needs the module's scorer)"


def audit(recs: list, inv: dict) -> dict:
    missing = Counter()
    for r in recs:
        if not r["instrument"].get("inputs_regenerated"):
            missing["exact input not regenerable from a matching digest"] += 1
        if r["output"].get("text") is None:
            missing["subject's own output not kept (only the reader's verdict)"] += 1
        if r["truth"]["source"] == "none":
            missing["no ground truth"] += 1
        if not (r["cost"].get("tokens")):
            missing["no token counts"] += 1
        if r["unit"]["sample"] is None:
            missing["no sample index"] += 1
    subj = Counter(r["models"].get("subject") for r in recs)
    prov = Counter(_provider(s) for s in subj.elements())
    versions = defaultdict(set)
    for r in recs:
        versions[(r["study"], r["models"].get("subject"))].add(r["instrument"].get("version"))
    reruns = {f"{k[0]} / {k[1]}": sorted(v) for k, v in versions.items() if len(v) > 1}
    runs = Counter((r["unit"]["run"]) for r in recs)
    small = {k: v for k, v in runs.items() if v < 100}
    dates = sorted(r["source"].get("added_at") or "" for r in recs)
    return {
        "missing": dict(missing),
        "independence": independence(recs),
        "contamination": {
            "status": "every record is public: results/ and the generators are in a public repository, so any model "
                      "trained after a file was pushed may have seen the items, the outputs and the right answers",
            "first_public": dates[0] if dates else None, "last_public": dates[-1] if dates else None,
            "consequence": "the whole corpus is development data. A capability evaluation needs new generators or new "
                           "seeds, sealed before use (docs/ASSETS.md rules), and must count model training cutoffs.",
            "generator_exposure": "the generators are public, so held-out seeds of the same generator are not unseen "
                                  "MECHANISMS, only unseen instances; transfer must be tested on unseen kinds, "
                                  "transformations or vendors"},
        "selection": {
            "subjects_by_provider": dict(prov),
            "subjects": dict(subj),
            "instrument_reruns": reruns,
            "partial_runs": small,
            "notes": ["studies, kinds and transformations were chosen by one author to test her hypotheses",
                      "most data are Anthropic models; one OpenAI model (GPT-5.5) in one study",
                      "readers are mostly Claude models judging other models' notes: reader error is shared",
                      "inputs are templated English office sessions; no real users",
                      "instrument versions were revised after early runs (1.0 -> 1.1 -> 1.2): later versions are not "
                      "independent replications of earlier ones, and earlier ones must not be pooled with them"]},
        "rights": {
            "inputs": "all inputs were generated by contradish code (authored by Michele Joseph): rights held",
            "outputs": {p: RIGHTS.get(p, "unknown") for p in prov},
            "commercial_training": "restricted by provider terms for Anthropic and OpenAI outputs; using outputs to "
                                   "train a predictor or generator needs legal review and possibly the provider's "
                                   "written permission. Labels computed by contradish's checkers from those outputs "
                                   "are derived data and should be reviewed with them.",
            "not_legal_advice": True},
        "not_adapted": [s["set"] for s in inv["sets"] if s.get("status") == "inventoried"],
    }


def build(with_inputs=False, out_dir=OUT) -> dict:
    os.makedirs(os.path.join(out_dir, "build"), exist_ok=True)
    recs = list(records(with_inputs))
    path = os.path.join(out_dir, "build", "records.jsonl.gz")
    with gzip.open(path, "wt") as fh:
        for r in recs:
            fh.write(json.dumps(r, sort_keys=True) + "\n")
    inv = inventory()
    aud = audit(recs, inv)
    manifest = {"schema": SCHEMA + "/manifest", "version": VERSION, "records": len(recs),
                "records_sha256": _sha(b"".join(json.dumps(r, sort_keys=True).encode() + b"\n" for r in recs)),
                "by_study": dict(Counter(r["study"] for r in recs)),
                "by_kind": dict(Counter(r["kind"] for r in recs)),
                "commit": _git("rev-parse", "--short", "HEAD"), "with_inputs": with_inputs}
    for name, obj in (("INVENTORY.json", inv), ("AUDIT.json", aud), ("MANIFEST.json", manifest)):
        with open(os.path.join(out_dir, name), "w") as fh:
            json.dump(obj, fh, indent=1, sort_keys=False)
    return manifest


def main(argv=None):
    a = sys.argv[1:] if argv is None else argv
    cmd = a[0] if a else "build"
    if cmd == "build":
        print(json.dumps(build(with_inputs="--with-inputs" in a), indent=1))
    elif cmd == "inventory":
        print(json.dumps(inventory(), indent=1))
    elif cmd == "audit":
        recs = list(records())
        print(json.dumps(audit(recs, inventory()), indent=1))


if __name__ == "__main__":
    main()
