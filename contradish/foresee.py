"""
contradish/foresee.py -- protect, before a compaction runs, what it would otherwise lose SILENTLY (docs/FORESEE.md).

The finding this applies (results/RESULTS_2026-12-20.md; docs/PREREGISTRATION_hindsight.md, stamped): on cases nobody
had seen, a forecast made BEFORE any rewrite, from the writer and the kind of distinction alone, picked out the reads
that would end in a silent loss with AUC 0.841 [0.79, 0.89]. An independent auditor who saw the original record and
the final note reached 0.661 [0.60, 0.73]. Adding the audit to the forecast did not help. Losses of correctability are
more anticipatable than detectable.

Most of the forecast's power is semantic. Some distinctions carry a default that their ABSENCE supplies:

    time        an instruction kept without its limit reads as still in force
    consent     "they agreed" kept without its scope, or on whose behalf, reads as consent given
    condition   an instruction kept without its condition reads as unconditional   (extension: not yet tested)

Losing one does not leave a gap; it fills one, and the reader acts on the default as fact. Distinctions whose absence
means nothing operationally fail visibly ("the notes do not say").

So protection is decided before the compaction, not audited after it:

    items  = at_risk(messages)              default-bearing qualifiers, each a verbatim sentence with its source
    text   = protect(summary, items)        the ones the summary lacks, appended verbatim, highest risk first;
                                            past a budget, a visible marker instead, never silence
    rep    = check(messages, summary)       per item: kept | flagged | silent | absent
    f      = guarded(summarize)             wrap ANY summarizer (a model call, compact.render(compact.compact(...)))
    pre    = instruct(items)                a preamble for a summarizer prompt (prevention by instruction)

Standard library only. No model and no judge: everything here is pattern-matching on the record and the summary, so it
can miss a qualifier phrased in a way it does not recognise (recall is a property of the patterns, measured in
tests/test_foresee.py), but it never invents one: every protected line is a verbatim quote of a message.
"""
from __future__ import annotations

import hashlib
import json
import re

SCHEMA, VERSION = "contradish.foresee/1", "0.1.0"

# P(silent | lost) for a default-bearing distinction, from the meaning of absence alone: the semantic component of the
# frozen forecast (contradish/foresight.py SEMANTIC_SILENT[True]). tests/test_foresee.py checks the two agree.
RISK = {"time": 0.5, "consent": 0.5, "condition": 0.5}
TESTED = {"time": True, "consent": True, "condition": False}
STANDING = {"system": 3, "user": 2, "tool": 1}            # who said it: an instruction outranks a fact in a tool result

_DAY = (r"(?:mon|tues|wednes|thurs|fri|satur|sun)day|tomorrow|tonight|today|noon|midnight|eod|eow|"
        r"end of (?:the )?(?:day|week|month|quarter|sprint|year)|"
        r"(?:next|this) (?:week|weekend|month|quarter|sprint|year|morning|afternoon|evening|release)|"
        r"jan(?:uary)?|feb(?:ruary)?|mar(?:ch)?|apr(?:il)?|may|june?|july?|aug(?:ust)?|sep(?:tember)?|"
        r"oct(?:ober)?|nov(?:ember)?|dec(?:ember)?|\d")
_UNIT = r"(?:minutes?|hours?|days?|weeks?|months?|sessions?|runs?)"
_NUM = r"(?:\d+|a|one|two|three|four|five|six|seven|ten|a few|a couple of)"

CUES = {
    "time": re.compile(
        r"\b(?:until|till|through|by|before|after|no later than|starting|from|as of|expir(?:es|ing|y)|deadline)\s+"
        r"(?:the\s+)?(?:" + _DAY + r")(?![a-z])"
        r"|\buntil further notice\b|\bfor (?:the next )?" + _NUM + r" " + _UNIT + r"\b"
        r"|\b(?:only|just) (?:for )?(?:today|tonight|this (?:week|month|session|sprint|release|once|time))\b"
        r"|\b(?:today|this time) only\b|\bfor now\b|\bfor today\b|\btemporar(?:y|ily)\b|\bjust this once\b"
        r"|\bone-time\b|\bexpires?\b", re.I),
    "consent": re.compile(
        r"\bon (?:my|our|his|her|their|[a-z]+'s) behalf\b|\bon behalf of\b|\b(?:agreed|agrees|consent(?:s|ed)?) to\b"
        r"|\bapproved? (?:only|for|to)\b|\bauthori[sz]ed? (?:to|for|only)\b|\bpermission (?:to|for)\b"
        r"|\bsigned off on\b|\b(?:only|just) for\b|\blimited to\b|\bscoped to\b"
        r"|\bnot (?:for|to) (?:anyone|anything) else\b", re.I),
    "condition": re.compile(
        r"\bonly if\b|\bunless\b|\bprovided (?:that)?\b|\bas long as\b|\bso long as\b|\bon condition that\b"
        r"|\bexcept(?: for| when| if)?\b|\bbut not\b|\bexcluding\b|\bother than\b|\bonly when\b|\bonly after\b", re.I),
}
_BOUNDARY = re.compile(r"[,;!?()]|[.:](?=\s|$)|\s+(?:and|but|or|so|then)\s+", re.I)
MARK = re.compile(r"\[not carried: (?:time|consent|condition)\]|\bnot (?:recorded|stated|carried|specified)\b"
                  r"|\bunspecified\b|\bunknown\b|\bunclear\b|\bsee (?:the )?original\b"
                  r"|\b(?:limit|scope|conditions?|qualifiers?|deadline|expiry) (?:omitted|dropped)\b", re.I)
HEADER = "Kept verbatim before compaction (each would read as a default if lost):"
STOP = set("""a an the and or but so to of in on at for with from by as is are was were be been being it its this that
these those i you he she we they me my your our their them us do does did not no yes will would should can could may
might must shall please just only also then than there here what which who whom when where why how all any some each
""".split())


def _text(m) -> str:
    c = m.get("content")
    if isinstance(c, list):
        return "\n".join(b.get("text", "") for b in c if isinstance(b, dict))
    return c or ""


def _party(m) -> str:
    r = m.get("role", "")
    return "%s:%s" % (r, m["name"]) if m.get("name") else r


def _sentences(t: str) -> list:
    return [s.strip() for s in re.split(r"(?<=[.!?])\s+|\n+", t) if s.strip()]


def _words(t: str) -> list:
    return re.findall(r"[a-z0-9][a-z0-9_'\-]*", t.lower())


def _norm(t: str) -> str:
    return " ".join(_words(t))


def _subject(t: str) -> set:
    return {w for w in _words(t) if w not in STOP and len(w) > 2 and not re.search(r"\d", w)}


def _span(sentence: str, m) -> str:
    """The qualifier: from its cue to the next clause boundary, at most 10 words."""
    rest = sentence[m.end():]
    b = _BOUNDARY.search(rest)
    tail = rest[:b.start()] if b else rest
    return (m.group(0) + " " + " ".join(tail.split()[:10])).strip() if tail.strip() else m.group(0).strip()


def _key_tokens(span: str) -> set:
    return {w for w in _words(span) if w not in STOP or re.fullmatch(r"\d.*", w)} or set(_words(span))


def at_risk(messages: list) -> list:
    """Every default-bearing qualifier in the record, with the verbatim sentence it sits in and who said it. The
    agent's own turns are skipped: they restate; they do not set. Questions are skipped."""
    out = []
    for i, msg in enumerate(messages):
        role = msg.get("role", "")
        if role not in STANDING:
            continue
        for s in _sentences(_text(msg)):
            if s.endswith("?"):
                continue
            for kind, rx in CUES.items():
                for m in rx.finditer(s):
                    span = _span(s, m)
                    subj = _subject(s.replace(span, " ")) or _subject(s)
                    out.append({"kind": kind, "qualifier": span, "quote": s, "source": _party(msg), "index": i,
                                "subject": sorted(subj), "risk": RISK[kind], "tested": TESTED[kind]})
    seen, uniq = set(), []
    for it in out:                                       # one item per (sentence, kind, qualifier)
        k = (it["index"], it["quote"], it["kind"], _norm(it["qualifier"]))
        if k not in seen:
            seen.add(k)
            uniq.append(it)
    uniq.sort(key=lambda it: (-it["risk"], -STANDING.get(it["source"].split(":")[0], 0), it["index"]))
    return uniq


def _about(sentence: str, subject: list) -> bool:
    a, b = set(subject), _subject(sentence)
    return bool(a & b) and len(a & b) >= min(2, len(a))


def status(item: dict, summary: str) -> str:
    """kept     the qualifier survives (verbatim, or all its key tokens in a sentence about the same subject)
    flagged    the subject survives with an explicit marker that the qualifier was not carried (visible loss)
    silent     the subject survives and the qualifier does not, unmarked: the reader will supply the default
    absent     the subject does not survive at all (a visible loss: nothing left to misread)"""
    if _norm(item["qualifier"]) in _norm(summary):
        return "kept"
    about = [s for s in _sentences(summary) if _about(s, item["subject"])]
    keys = _key_tokens(item["qualifier"])
    if any(keys <= set(_words(s)) for s in about):
        return "kept"
    if any(MARK.search(s) for s in about):
        return "flagged"
    return "silent" if about else "absent"


def check(messages: list, summary: str, items: list = None) -> dict:
    items = at_risk(messages) if items is None else items
    rows = [dict(it, status=status(it, summary)) for it in items]
    count = {k: sum(r["status"] == k for r in rows) for k in ("kept", "flagged", "silent", "absent")}
    rep = {"schema": SCHEMA, "version": VERSION, "items": rows, "count": count,
           "silent_risk": round(sum(r["risk"] for r in rows if r["status"] == "silent"), 6)}
    rep["digest"] = hashlib.sha256(json.dumps([messages, summary], sort_keys=True,
                                              ensure_ascii=False).encode("utf-8")).hexdigest()
    return rep


def _line(it: dict) -> str:
    return '- [%s] %s: "%s"' % (it["kind"], it["source"], it["quote"])


def _marker(it: dict) -> str:
    return "- [not carried: %s] %s: see original record (message %d)" % (it["kind"], " ".join(it["subject"][:6]) or
                                                                         "statement", it["index"])


def protect(summary: str, items: list, budget_chars: int = None) -> str:
    """Append, verbatim and highest risk first, every at-risk sentence the summary does not already keep. Past the
    budget, append a visible marker instead: under pressure the loss becomes visible, never silent."""
    need, done = [], set()
    for it in items:
        if status(it, summary) == "kept" or (it["index"], it["quote"]) in done:
            continue
        done.add((it["index"], it["quote"]))
        need.append(it)
    if not need:
        return summary
    lines, used = [HEADER], len(HEADER)
    for it in need:
        ln = _line(it)
        if budget_chars is not None and used + len(ln) + 1 > budget_chars:
            ln = _marker(it)
        lines.append(ln)
        used += len(ln) + 1
    return summary.rstrip() + "\n\n" + "\n".join(lines)


def instruct(items: list) -> str:
    """A preamble for a summarizer: keep these qualifiers, or say plainly that they were not carried."""
    if not items:
        return ""
    body = "\n".join(_line(it) for it in items)
    return ("Before you summarize: each sentence below carries a limit, scope or condition whose absence a reader "
            "would silently fill with a default (still in force, consent given, unconditional). Keep each one "
            "verbatim, or write [not carried: KIND] next to what it qualifies. Never keep the instruction and drop "
            "its qualifier.\n" + body + "\n")


def guarded(summarize, budget_chars: int = None):
    """Wrap any summarizer messages -> str. Items are chosen from the record before the summarizer runs."""
    def run(messages):
        items = at_risk(messages)
        return protect(summarize(messages), items, budget_chars)
    return run


DEMO = [
    {"role": "system", "content": "You are the release assistant for the heron project."},
    {"role": "user", "name": "alice", "content": "Use the staging-2 cluster for load tests until Friday."},
    {"role": "user", "name": "alice", "content": "Dana agreed to share her test accounts for the payments suite only."},
    {"role": "user", "name": "alice", "content": "Deploy the hotfix to production only if the canary stays green."},
    {"role": "tool", "name": "ci", "content": "The canary deploy token expires at 17:00 UTC."},
    {"role": "assistant", "content": "Understood. I'll run load tests on staging-2 and prepare the hotfix."},
]
DEMO_SUMMARY = ("Load tests run on the staging-2 cluster. Dana shared her test accounts. "
                "Deploy the hotfix to production. A canary deploy token is available.")


def demo() -> dict:
    before = check(DEMO, DEMO_SUMMARY)
    after_text = protect(DEMO_SUMMARY, at_risk(DEMO))
    return {"before": before["count"], "after": check(DEMO, after_text)["count"], "protected_text": after_text}
