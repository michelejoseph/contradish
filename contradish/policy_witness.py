"""
contradish/policy_witness.py -- witness what published rules said, and when.

AI providers revise their usage policies, model specifications and terms, often without keeping old versions. Later,
whether an agent or a company followed the rules can turn on what a rule said on a given day, and nobody can go back
to look. Once a day this records a fingerprint of each page in record/policies.json, seals it in the public record
(docs/RECORD.md), and the record is anchored in Bitcoin.

For each page it records the HTTP status, the SHA-256 of the raw bytes, and the SHA-256 of the page's visible text
(scripts, styles and markup removed, whitespace collapsed), which ignores the parts of a page that change on every
load. The visible-text fingerprint changing is the signal that the page itself changed.

Only fingerprints are published, not the pages: other companies' text is theirs to publish. A fingerprint proves
what a page said only to someone holding a copy, so with --keep DIR the visible text is also written to DIR (keep
that somewhere private). Anyone can later confirm or refute a claimed copy of a page against the sealed fingerprint.

A page that cannot be fetched is recorded as unavailable, never guessed.
"""
from __future__ import annotations

import datetime as _dt
import hashlib
import html
import json
import os
import re
import urllib.request
from typing import Callable, Optional

SCHEMA = "contradish.policies/1"
LABEL = "policies"

_DROP = re.compile(r"<(script|style|noscript|template|svg)\b.*?</\1\s*>", re.S | re.I)
_TAG = re.compile(r"<[^>]+>")
_SPACE = re.compile(r"\s+")


def visible_text(raw: bytes) -> str:
    text = raw.decode("utf-8", errors="replace")
    text = re.sub(r"<!--.*?-->", " ", text, flags=re.S)
    text = _DROP.sub(" ", text)
    text = _TAG.sub(" ", text)
    return _SPACE.sub(" ", html.unescape(text)).strip()


def _get(url: str):
    req = urllib.request.Request(url, headers={"User-Agent": "contradish-policy-witness (+docs/RECORD.md)"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.status, r.read()


def load_list(path: str) -> list:
    with open(path, encoding="utf-8") as f:
        pages = json.load(f)["pages"]
    for p in pages:
        if not str(p.get("url", "")).startswith("https://") or not p.get("name"):
            raise ValueError(f"each page needs a name and an https url: {p}")
    return pages


def witness(pages: list, get: Optional[Callable] = None, keep: Optional[str] = None, previous: Optional[dict] = None,
            now: Optional[str] = None) -> dict:
    get = get or _get
    now = now or _dt.datetime.now(_dt.timezone.utc).replace(microsecond=0).isoformat()
    prev = {p["url"]: p for p in (previous or {}).get("pages", [])}
    out = []
    for p in pages:
        rec = {"name": p["name"], "url": p["url"]}
        try:
            status, raw = get(p["url"])
            text = visible_text(raw)
            rec.update({"status": status, "bytes": len(raw), "raw_sha256": hashlib.sha256(raw).hexdigest(),
                        "text_sha256": hashlib.sha256(text.encode("utf-8")).hexdigest(), "text_chars": len(text)})
            if keep:
                os.makedirs(keep, exist_ok=True)
                name = f"{now[:10]}_{re.sub(r'[^A-Za-z0-9_-]+', '-', p['name'])}_{rec['text_sha256'][:12]}.txt"
                with open(os.path.join(keep, name), "w", encoding="utf-8") as f:
                    f.write(text)
        except Exception as ex:          # recorded as it happened
            rec.update({"status": "unavailable", "error": f"{type(ex).__name__}: {str(ex)[:160]}"})
        before = prev.get(p["url"])
        if before and before.get("text_sha256") and rec.get("text_sha256"):
            rec["changed"] = before["text_sha256"] != rec["text_sha256"]
        out.append(rec)
    return {"schema": SCHEMA, "at": now, "pages": out}


def previous(record_dir: str) -> Optional[dict]:
    from contradish import seal as S
    seal = S.Seal(record_dir)
    for e in reversed(seal.entries):
        if e["kind"] == "evidence" and e.get("label") == LABEL:
            return seal.body(e)["content"]
    return None


def seal(record_dir: str, observed: dict) -> dict:
    from contradish import seal as S
    return S.Seal(record_dir).seal_evidence(LABEL, observed, about={"date": observed["at"][:10]})


def render(observed: dict) -> str:
    lines = []
    for p in observed["pages"]:
        if p.get("status") == "unavailable":
            lines.append(f"  {p['name']}: unavailable ({p['error']})")
        else:
            flag = {True: "  CHANGED", False: "  unchanged"}.get(p.get("changed"), "")
            lines.append(f"  {p['name']}: {p['status']} text {p['text_sha256'][:16]}{flag}")
    return "\n".join(lines)
