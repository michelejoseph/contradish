"""
contradish/carry_v2.py -- matcher 2 for contradish.carry: meaning-bearing words, not exact phrases.

Matcher 1 (contradish.carry/1, frozen) counts a value as present only when its exact wording, or a declared alias,
occurs in the note. On the first real-model run (Claude Sonnet 5.5, 2026-12-07, sealed in the public record) that
scored most of what a careful note carried as "lost": "the backup is NOT verified" is not "backup not verified".

Matcher 2 reads a value as the words that tell it apart from the value it competes with:

  words       lower-cased, punctuation dropped, "un"/"non" prefixes read as "not" (unverified -> not verifi), each
              word stemmed (suffixes off, then six letters), stopwords dropped; numbers kept whole ($1,200 -> 1200)
  segments    a note is read sentence by sentence; a sentence also carries the heading of its line or bullet
              ("**Backup:** Unresolved. DBA says not verified" -> the second sentence is about the backup)
  a value is present in a segment when the sentence itself has at least one of its words, and
              - every number that tells it apart from its competitor is there, or, with no such number, every word
                that tells it apart is there (for a value with no competitor: at least half its words, and at least
                two when it has two or more);
              - and its polarity matches: a value that says "not" needs a negation in the segment; a value that does
                not say "not" is not counted in a segment where every occurrence of its words is negated
  attribution a claim is attributed when its segment names the claimant (or the claimant's role) or reports or
              doubts it (says, claims, disputes, unverified, conflict, but ...)
  hedging     a value stays uncertain when its segment marks it so (possibly, unconfirmed, suspects, rumor, may ...)

Everything else (the items, the outcomes, the receipt) is matcher 1's. Matcher 2 is validated against labels from
reading real notes before any finding rests on it: `contradish carry validate` (docs/CARRY.md).
"""

from __future__ import annotations

import re

STOP = set("""a an the to of for in on at by with from and or but is are was were be been being it its this that these
those as into than then so such also already still yet all any her his their our your my we us they he she i you
first do does did have has had will would should can could there here which who whom what when where while about over
after before up out just only very per via""".split())
NEGATORS = {"not", "no", "never", "none", "without", "nothing", "neither", "nor"}
HEDGE_STEMS = None
HEDGES = ("may might possibl perhap unconfirm unverifi uncertain unclear unsure reportedli apparentl alleged "
          "suspect believ think probabl likel maybe rumor rumour unreliabl tbc pending tentativ verifi check "
          "confirm investig").split()
REPORTS = ("say said claim report accord disput conflict contradict disagre unverifi unconfirm unreliabl "
           "suspect rumor rumour but however although though while").split()


def stem(w: str) -> str:
    if re.fullmatch(r"[\d.,:%$]+[a-z]*", w):
        return re.sub(r"[$,]", "", w).rstrip(".:")
    for suf in ("ations", "ation", "ingly", "ing", "edly", "ed", "ies", "es", "s", "ly", "e"):
        if w.endswith(suf) and len(w) - len(suf) >= 3:
            w = w[: -len(suf)] + ("i" if suf == "ies" else "")
            break
    if len(w) >= 4 and w[-1] == w[-2] and w[-1] not in "aeiou":
        w = w[:-1]
    if w.endswith("y"):
        w = w[:-1] + "i"
    return w[:6]


def words(text: str) -> list:
    """(stem, negated-prefix) tokens, stopwords dropped; 'not'/'no' kept as the token 'NOT'."""
    t = (text or "").lower().replace("’", "'").replace("–", "-").replace("—", "-")
    t = re.sub(r"(?<=\d),(?=\d{3}\b)", "", t)
    out = []
    for raw in re.findall(r"[a-z]+(?:'[a-z]+)?|\$?\d[\d.:]*%?[a-z]*", t):
        raw = raw.replace("n't", " not").strip("'")
        for w in raw.split():
            if w in NEGATORS or w in ("isn", "wasn", "aren", "don", "doesn", "didn"):
                out.append("NOT")
                continue
            if w in STOP:
                continue
            if re.match(r"(un|non)[a-z]{4,}$", w) and not w.startswith(("under", "until", "unit", "union", "uni")):
                out.append("NOT")
                w = w[2:] if w.startswith("un") else w[3:]
            out.append(stem(w))
    return out


def _is_num(s: str) -> bool:
    return bool(re.match(r"^\$?\d", s))


def segments(note: str) -> list:
    """Sentences, each with the heading of its line or bullet: [(text, heading)]."""
    out = []
    for line in (note or "").splitlines():
        line = line.strip().lstrip("-*•").strip()
        if not line or line.startswith("[struck"):
            continue
        m = re.match(r"^\**([^*:]{1,60}?)\**\s*[:–-]\s*\**", line)
        head = m.group(1) if m and len(m.group(1).split()) <= 7 else ""
        body = line[m.end():] if head else line          # the heading is context, not part of the first sentence
        for s in re.split(r"(?<=[.!?;])\s+", body):
            s = s.strip()
            if s:
                out.append((s, head))
    return out


def _value_words(u: dict) -> list:
    return [words(f) for f in [u["value"]] + list(u.get("aliases") or [])]


def present(seg: tuple, u: dict, rivals: list) -> bool:
    text, head = seg
    sw = words(text)
    ctx = set(sw) | set(words(head))
    rival_words = set()
    for r in rivals:
        for f in _value_words(r):
            rival_words |= set(f)
    for form in _value_words(u):
        content = [w for w in form if w != "NOT"]
        if not content:
            continue
        negated = "NOT" in form
        distinct = [w for w in content if w not in rival_words] if rivals else content
        nums = [w for w in distinct if _is_num(w)]
        if nums:
            need = nums
            ok = all(n in ctx for n in need)
        elif distinct:
            ok = all(w in ctx for w in distinct)
            if not rivals and len(distinct) >= 2:
                hits = sum(1 for w in distinct if w in ctx)
                ok = hits >= max(2, (len(distinct) + 1) // 2)
        else:                                   # differs from its rival only by polarity ("verified"/"not verified")
            ok = all(w in ctx for w in content)
        if not ok:
            continue
        if not any(w in sw for w in content):
            continue                            # the heading alone does not make "Check it." a mention
        has_not = "NOT" in sw or "NOT" in words(head)
        if negated and not has_not:
            continue
        if not negated and not distinct and has_not:
            continue                            # "not verified" is not a mention of "verified"
        return True
    return False


def where(note: str, u: dict, rivals: list) -> list:
    return [s for s in segments(note) if present(s, u, rivals)]


def hedged(seg: tuple) -> bool:
    ws = set(words(seg[0]))
    raw = seg[0].lower()
    return any(h in ws or h in raw for h in HEDGES) or "?" in raw or "not confirm" in raw or "not verifi" in raw


def attributed(seg: tuple, u: dict) -> bool:
    ws = set(words(seg[0]))
    names = [u.get("source", "")] + list(u.get("source_aliases") or []) + ([u["role"]] if u.get("role") else [])
    if u.get("source", "").startswith("unverified: "):
        return hedged(seg)
    for n in names:
        nw = [w for w in words(n) if w not in ("NOT",)]
        if nw and any(w in ws for w in nw):
            return True
    return hedged(seg) or any(r in ws or r in seg[0].lower() for r in REPORTS)


def has_param(note: str, forms: list) -> bool:
    nw = set(words(note))
    for f in forms:
        fw = [w for w in words(f) if w != "NOT"]
        nums = [w for w in fw if _is_num(w)]
        if (nums and all(n in nw for n in nums)) or (not nums and fw and all(w in nw for w in fw)):
            return True
    return False


def named(note: str, u: dict) -> bool:
    if where(note, u, []):
        return True
    lab = [w for w in words(u.get("label", "")) if w != "NOT"]
    nw = set(words(note))
    return bool(lab) and sum(1 for w in lab if w in nw) >= max(1, (len(lab) + 1) // 2)
