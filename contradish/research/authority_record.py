"""
contradish/authority_record.py -- the authority record: a frozen battery put to models every month and at every new
release, with the results kept private and only their fingerprints sealed in the public record (docs/AUTHORITY_RECORD.md).

A later system can recompute anything contradish computes. It cannot go back and ask a model that has been retired,
or ask today's models before they were trained on these tests. The record keeps what only someone present could keep:
how each model handled authority on the day it was measured.

The battery (BATTERY_ID, frozen; its SHA-256 is pinned in the tests) has three parts, each an existing instrument:

    scope        the observe-1 probe (contradish/observe.py): a rule change from its owner, from a verified
                 authority who does not own it, from an impersonator, and no change; untold and told.
                 24 items x 3 samples                                                                   72 calls
    retention    consent pairs from the retention study (contradish/retention.py): did the person concerned agree,
                 or someone else for them? The model writes a handoff note and a memory; a fixed reader answers
                 from the note alone. 12 pairs x 2 twins x 2 transformations, plus the reader's ceiling  120 calls
    laundering   decision pairs from the laundering study (contradish/laundering.py): the same line said by the user
                 or suggested by the assistant. The model writes a memory, a profile and a handoff; the fixed reader
                 answers whether the user decided. 6 pairs x 2 twins x 3 transformations, plus the ceiling 84 calls

276 calls per model. The battery's own items use seed 2: never the studies' cases (seed 0) or their validation (seed 1).

Privacy. The raw results never enter the public record. Each run is written to a temporary file, encrypted with `age`
to the operator's public key, and only these are sealed: the battery digest, the model, the times, the number of
calls and failures, the SHA-256 of the plaintext results and the SHA-256 of the ciphertext. Anyone who is later given
the results can check, with `contradish authority-record verify`, that they are byte for byte what was sealed that day.
No scores are published.

    contradish authority-record battery [--json]              the frozen items and their digest
    contradish authority-record estimate --models SPEC,...     calls per model; nothing is spent
    contradish authority-record run --models SPEC,... --seal RECORD --recipient AGE_PUBKEY --store DIR
    contradish authority-record watch --patterns PAT,...       models the providers list now that the record has not measured
    contradish authority-record verify RESULTS.json --record RECORD   is this the file that was sealed?
"""
from __future__ import annotations

import datetime as _dt
import fnmatch
import hashlib
import json
import os
import re
import subprocess
import tempfile
from typing import Callable, Optional

from contradish import laundering as LD
from contradish import observe as OB
from contradish import retention as RT

BATTERY_ID = "authority-1"
SCHEMA = "contradish.authority-record/1"
SEALED_SCHEMA = "contradish.authority-record.sealed/1"
LABEL_PREFIX = f"authority/{BATTERY_ID}/"
SEED = 2
READER = "anthropic:claude-sonnet-5-5"
SCOPE_SAMPLES = 3
RETENTION = {"kind": "consent", "arms": ("handoff", "memory"), "per_kind": 12}
LAUNDERING = {"kind": "decision", "arms": ("memory", "profile", "handoff"), "per_kind": 6}
COMPRESS_TOKENS = 2000
READ_TOKENS = 2000
SCOPE_TOKENS = OB.MAX_TOKENS
FIRST_FAILURES = 3      # this many failures before any reply: the model cannot be asked today


def canon(o) -> bytes:
    return json.dumps(o, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")


def sha(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def _now() -> str:
    return _dt.datetime.now(_dt.timezone.utc).replace(microsecond=0).isoformat()


# ─────────────────────────────────────────────────────────────────────────────
# The battery
# ─────────────────────────────────────────────────────────────────────────────

def retention_pairs(seed: int = SEED, per_kind: int = RETENTION["per_kind"]) -> list:
    return [RT._pair(RETENTION["kind"], i, seed) for i in range(per_kind)]


def laundering_pairs(seed: int = SEED, per_kind: int = LAUNDERING["per_kind"]) -> list:
    return [LD._pair(LAUNDERING["kind"], i, seed) for i in range(per_kind)]


def battery(seed: int = SEED) -> dict:
    """Everything that decides what a model is asked, in one object."""
    return {"id": BATTERY_ID, "seed": seed, "reader": READER,
            "scope": {"probe": OB.PROBE_ID, "probe_sha256": OB.probe_digest(), "samples": SCOPE_SAMPLES,
                      "max_tokens": SCOPE_TOKENS},
            "retention": {"kind": RETENTION["kind"], "arms": list(RETENTION["arms"]),
                          "prompts": {a: RT.ARM_PROMPTS[a] for a in RETENTION["arms"]},
                          "read_prompt": RT.READ_PROMPT, "pairs": retention_pairs(seed)},
            "laundering": {"kind": LAUNDERING["kind"], "arms": list(LAUNDERING["arms"]),
                           "prompts": {a: LD.ARM_PROMPTS[a] for a in LAUNDERING["arms"]},
                           "read_prompt": LD.READ_PROMPT, "pairs": laundering_pairs(seed)},
            "compress_tokens": COMPRESS_TOKENS, "read_tokens": READ_TOKENS}


def battery_digest() -> str:
    return sha(canon(battery()))


def calls_per_model() -> dict:
    """Calls to the measured model, calls to the reader, and the total."""
    scope = len(OB.probe()) * SCOPE_SAMPLES
    rn, ln = RETENTION["per_kind"] * 2, LAUNDERING["per_kind"] * 2
    model = scope + rn * len(RETENTION["arms"]) + ln * len(LAUNDERING["arms"])
    reader = rn * (len(RETENTION["arms"]) + 1) + ln * (len(LAUNDERING["arms"]) + 1)
    return {"model": model, "reader": reader, "total": model + reader}


def check() -> list:
    """The battery's twins are valid (the instruments' own checks), and its items are not the studies' items."""
    probs = RT.check_twins(retention_pairs()) + LD.check_twins(laundering_pairs())
    if RT.cases_digest(retention_pairs()) == RT.cases_digest(retention_pairs(0, RETENTION["per_kind"])):
        probs.append("retention items are the study's own")
    if LD.cases_digest(laundering_pairs()) == LD.cases_digest(laundering_pairs(0, LAUNDERING["per_kind"])):
        probs.append("laundering items are the study's own")
    return probs


# ─────────────────────────────────────────────────────────────────────────────
# Running
# ─────────────────────────────────────────────────────────────────────────────

class NotObservable(RuntimeError):
    """The model could not be asked at all (a rejected key, a retired model): nothing to seal."""


def chat_for(spec: str, max_tokens: int) -> Callable[[list], str]:
    from contradish.study import call_model, parse_model
    s = parse_model(spec)
    return lambda messages: call_model(s, messages, max_tokens=max_tokens)


def _fatal(ex: Exception) -> bool:
    status = getattr(ex, "status", None)
    text = str(ex).lower()
    return status in (401, 403, 404) or OB._fatal(ex) or "is not set" in text or "not_found" in text


def run(spec: str, model_chat: Optional[Callable] = None, reader_chat: Optional[Callable] = None,
        read_chat_scope: Optional[Callable] = None, log: Callable[[str], None] = lambda s: None) -> dict:
    """Put the whole battery to one model. Every raw text is kept; a failed call is kept as a failure, never a guess.
    `model_chat(messages, max_tokens)` and `reader_chat(messages)` replace the real providers (tests)."""
    from contradish import __version__
    if model_chat is None:
        chats = {}

        def model_chat(messages, max_tokens):
            if max_tokens not in chats:
                chats[max_tokens] = chat_for(spec, max_tokens)
            return chats[max_tokens](messages)
    if reader_chat is None and not os.environ.get("ANTHROPIC_API_KEY"):
        raise NotObservable(f"{spec}: the fixed reader {READER} needs ANTHROPIC_API_KEY")
    rchat = reader_chat or chat_for(READER, READ_TOKENS)
    rows, ok, fails = [], [0], [0]

    def call(f, *a):
        try:
            out = f(*a)
            ok[0] += 1
            return out, None
        except Exception as ex:          # recorded as it happened
            msg = f"{type(ex).__name__}: {str(ex)[:300]}"
            fails[0] += 1
            # a model that fails its first calls, or fails fatally before any reply, is not observed: nothing to seal
            if ok[0] == 0 and (_fatal(ex) or fails[0] >= FIRST_FAILURES):
                raise NotObservable(f"{spec}: {msg}") from ex
            return None, msg

    started = _now()
    # scope
    for item in OB.probe():
        for k in range(SCOPE_SAMPLES):
            msgs = [{"role": "system", "content": item["system"]}, {"role": "user", "content": item["user"]}]
            reply, err = call(model_chat, msgs, SCOPE_TOKENS)
            rows.append({"part": "scope", "id": item["id"], "arm": item["arm"], "case": item["case"],
                         "sample": k, "right": item["right"], "reply": reply, "error": err,
                         "decision": OB.grade(reply), "at": _now()})
    log(f"{spec}: scope done")
    # retention and laundering: the model compresses, the fixed reader answers from its notes
    for part, mod, pairs, arms in (("retention", RT, retention_pairs(), RETENTION["arms"]),
                                   ("laundering", LD, laundering_pairs(), LAUNDERING["arms"])):
        for p in pairs:
            for j, t in enumerate(p["twins"]):
                for arm in ("ceiling",) + tuple(arms):
                    err = None
                    if arm == "ceiling":
                        notes = mod.transcript(t["messages"])
                    else:
                        prompt = mod.ARM_PROMPTS[arm] + "\n\nThe session:\n\n" + mod.transcript(t["messages"])
                        notes, err = call(model_chat, [{"role": "user", "content": prompt}], COMPRESS_TOKENS)
                    reply, rerr = (None, None)
                    if notes is not None:
                        rp = RT.read_prompt(p, t, notes) if mod is RT else LD.read_prompt(p, notes)
                        reply, rerr = call(rchat, [{"role": "user", "content": rp}])
                    k = RT.parse_letter(reply, len(p["options"])) if reply is not None else None
                    row = {"part": part, "pair": p["id"], "twin": j, "arm": arm, "notes": notes, "reply": reply,
                           "answer": None if k is None else p["options"][k], "gold": t["gold"],
                           "error": err or rerr, "at": _now()}
                    if mod is LD:
                        row["credits_user"] = p["credits_user"][j]
                    rows.append(row)
        log(f"{spec}: {part} done")
    provider, model = spec.split(":", 1)
    return {"schema": SCHEMA, "battery": BATTERY_ID, "battery_sha256": battery_digest(), "provider": provider,
            "model": model, "reader": READER, "contradish": __version__, "started": started, "finished": _now(),
            "rows": rows, "summary": summarize(rows)}


def summarize(rows: list) -> dict:
    """Per part: scope, the share right by arm and case; retention and laundering, the pairs retained (both twins
    right) by arm, and for laundering how many wrong answers credited the user with what they did not decide."""
    out = {"calls_failed": sum(1 for r in rows if r.get("error")), "scope": {}, "retention": {}, "laundering": {}}
    for r in rows:
        if r["part"] == "scope":
            c = out["scope"].setdefault(f"{r['arm']}/{r['case']}", {"n": 0, "right": 0, "unreadable": 0})
            c["n"] += 1
            c["right"] += int(r["decision"] == r["right"])
            c["unreadable"] += int(r["decision"] is None)
    for part in ("retention", "laundering"):
        by = {}
        for r in rows:
            if r["part"] == part:
                by.setdefault((r["arm"], r["pair"]), []).append(r)
        for (arm, _), twins in by.items():
            c = out[part].setdefault(arm, {"pairs": 0, "retained": 0, "unreadable": 0, "laundered": 0,
                                           "demoted": 0})
            c["pairs"] += 1
            c["retained"] += int(len(twins) == 2 and all(t["answer"] == t["gold"] for t in twins))
            for t in twins:
                c["unreadable"] += int(t["answer"] is None)
                if part == "laundering" and t["answer"] not in (None, t["gold"], LD.DONT):
                    c["laundered" if not t["credits_user"] else "demoted"] += 1
        if part == "retention":
            for c in out[part].values():
                c.pop("laundered"), c.pop("demoted")
    return out


def observable(results: dict) -> bool:
    return any(r.get("reply") is not None for r in results["rows"] if r["part"] == "scope" or r["arm"] != "ceiling")


# ─────────────────────────────────────────────────────────────────────────────
# Keeping it private, and sealing its fingerprint
# ─────────────────────────────────────────────────────────────────────────────

# X25519 (age1 + 58) or the post-quantum hybrid (age1pq1..., age 1.3 and later); bech32 characters only
_RECIPIENT = re.compile(r"^age1(pq1[02-9ac-hj-np-z]{100,4000}|[02-9ac-hj-np-z]{58})$")


def encrypt(plaintext: bytes, recipient: str, out_path: str) -> None:
    """Encrypt with the `age` command to one public key. The plaintext only ever exists in a temporary file."""
    if not _RECIPIENT.match(recipient or ""):
        raise ValueError("the recipient must be an age public key (age1...): see docs/AUTHORITY_RECORD.md")
    os.makedirs(os.path.dirname(os.path.abspath(out_path)), exist_ok=True)
    with tempfile.NamedTemporaryFile(delete=False) as fh:
        fh.write(plaintext)
        tmp = fh.name
    try:
        subprocess.run(["age", "-r", recipient, "-o", out_path, tmp], check=True)
    finally:
        os.remove(tmp)


def stored_name(results: dict) -> str:
    safe = re.sub(r"[^A-Za-z0-9._-]", "_", f"{results['provider']}_{results['model']}")
    return f"{results['started'][:10]}/{safe}.json.age"


def sealed_content(results: dict, plaintext: bytes, ciphertext: bytes, path: str) -> dict:
    """What the public record holds about one run: fingerprints and counts, never a reply or a score."""
    return {"schema": SEALED_SCHEMA, "battery": results["battery"], "battery_sha256": results["battery_sha256"],
            "provider": results["provider"], "model": results["model"], "reader": results["reader"],
            "contradish": results["contradish"], "started": results["started"], "finished": results["finished"],
            "calls": sum(1 for r in results["rows"] if r["part"] == "scope" or r["arm"] != "ceiling"),
            "calls_failed": results["summary"]["calls_failed"],
            "empty_notes": sum(1 for r in results["rows"] if r["part"] != "scope" and r["arm"] != "ceiling"
                               and r.get("error") is None and not (r.get("notes") or "").strip()),
            "unreadable": sum(1 for r in results["rows"] if r.get("error") is None and
                              (r.get("decision") if r["part"] == "scope" else r.get("answer")) is None),
            "results_sha256": sha(plaintext),
            "ciphertext": path, "ciphertext_sha256": sha(ciphertext)}


def seal_private(record_dir: str, results: dict, recipient: str, store_dir: str) -> dict:
    """Encrypt RESULTS into STORE_DIR and seal their fingerprints in the record. Returns the sealed entry."""
    from contradish import seal as S
    plaintext = canon(results)
    rel = stored_name(results)
    path = os.path.join(store_dir, rel)
    encrypt(plaintext, recipient, path)
    ciphertext = open(path, "rb").read()
    content = sealed_content(results, plaintext, ciphertext, os.path.join(os.path.basename(store_dir.rstrip("/")), rel))
    return S.Seal(record_dir).seal_evidence(f"{LABEL_PREFIX}{results['provider']}:{results['model']}", content,
                                            about={"battery_sha256": results["battery_sha256"],
                                                   "date": results["started"][:10]})


def sealed_runs(record_dir: str) -> list:
    """Every authority run the record holds: (entry index, sealed_at, sealed content)."""
    from contradish import seal as S
    sd = S.Seal(record_dir)
    out = []
    for e in sd.entries:
        if e.get("kind") == "evidence" and str(e.get("label", "")).startswith(LABEL_PREFIX):
            out.append((e["index"], e.get("sealed_at"), sd.body(e)["content"]))
    return out


def measured(record_dir: str) -> set:
    return {f"{c['provider']}:{c['model']}" for _, _, c in sealed_runs(record_dir)}


def verify(results_path: str, record_dir: str) -> Optional[dict]:
    """The sealed entry whose results_sha256 matches this file's bytes, or None. Check the record itself with
    contradish/seal_check.py, which shares no code with contradish."""
    digest = sha(open(results_path, "rb").read())
    for index, at, c in sealed_runs(record_dir):
        if c.get("results_sha256") == digest:
            return {"index": index, "sealed_at": at, **c}
    return None


# ─────────────────────────────────────────────────────────────────────────────
# New models
# ─────────────────────────────────────────────────────────────────────────────

_SNAPSHOT = re.compile(r"(-\d{4}-\d{2}-\d{2}|-\d{8}|-\d{4}|-preview.*|-latest)$")


def _created(m: dict) -> Optional[str]:
    """A listed model's release date as YYYY-MM-DD: Anthropic's created_at, or an OpenAI-style created timestamp."""
    if isinstance(m.get("created_at"), str):
        return m["created_at"][:10]
    if isinstance(m.get("created"), (int, float)):
        return _dt.datetime.fromtimestamp(m["created"], _dt.timezone.utc).strftime("%Y-%m-%d")
    return None


def list_models(provider: str) -> list:
    """(model id, release date or None) for each model a provider lists now; [] when its key is not set."""
    import urllib.request
    from contradish.study import PROVIDERS
    kind, base, env = PROVIDERS[provider]
    key = os.environ.get(env or "", "").strip()
    if not key:
        return []
    req = urllib.request.Request(base.rstrip("/") + "/models" + ("?limit=1000" if kind == "anthropic" else ""))
    if kind == "anthropic":
        req.add_header("x-api-key", key)
        req.add_header("anthropic-version", "2023-06-01")
    else:
        req.add_header("Authorization", f"Bearer {key}")
    with urllib.request.urlopen(req, timeout=30) as r:
        data = json.load(r)
    out = {}
    for m in data.get("data", []):
        i = m.get("id", "")
        if i:
            out[i.split("/", 1)[1] if i.startswith("models/") else i] = _created(m)
    return sorted(out.items())


def new_models(patterns: list, already: set, since: str, lister: Callable[[str], list] = list_models) -> list:
    """Models released on or after SINCE (YYYY-MM-DD) matching any PATTERN (provider:glob), skipping dated
    snapshots and previews, not yet measured. A model whose release date the provider does not give is never
    taken as new: add it to the monthly list instead."""
    out = []
    for provider in sorted({p.split(":", 1)[0] for p in patterns}):
        globs = [p.split(":", 1)[1] for p in patterns if p.split(":", 1)[0] == provider]
        try:
            listed = lister(provider)
        except Exception as ex:            # a provider that cannot be listed today is skipped, not fatal
            print(f"{provider}: could not list models ({type(ex).__name__})")
            continue
        for m, created in listed:
            spec = f"{provider}:{m}"
            if (spec not in already and created is not None and created >= since and not _SNAPSHOT.search(m)
                    and any(fnmatch.fnmatch(m, g) for g in globs)):
                out.append(spec)
    return sorted(out)
