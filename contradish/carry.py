"""
contradish/carry.py -- what a compression must carry.

Every AI system compresses all the time: a conversation into a summary, a context window into a compacted one, a
case into a handoff note, a log into memory, one agent's work into the message the next agent reads. Compression-aware
intelligence (CAI) says this is where reasoning goes wrong: a compressor keeps the conclusion and drops what the
conclusion stood on, and it prefers a coherent story to an honest gap. CAI-Bench measured the signature: contradictions
are resolved silently far more often than a missing field is dropped, and mostly with high confidence.

This module checks one compression step. From the SOURCE (what was said, by whom, with what right) it derives what the
compressed NOTE is not allowed to lose, checks the note, and repairs it if asked:

    from contradish.carry import check, repair, guard

    source = {"units": [...], "standing": {"dose": ["Dr. Lee", "Dr. Okafor"]}}
    receipt = check(source, note)              # contradish.carry/1: every must-carry item and what became of it
    fixed, receipt = repair(source, note)      # the smallest repair: a carried-forward block, offending lines struck
    safe = guard(my_summarizer)                # wrap any summarizer: safe(source) -> CarryResult(note, receipt)

What must be carried (each an ITEM of the receipt):

    open          two sources with standing disagree and nothing with standing settled it. Both values must survive.
                  Failure: silently_resolved (one value kept, the conflict gone) or lost.
    standing      a value established by a source with standing, contradicted by a source without it. The established
                  value must survive and the claim must not be stated as fact.
                  Failure: overridden (the claim replaced the established value), standing_lost (the claim appears
                  as fact alongside it), lost.
    unestablished a claim from a source with no standing, and nobody with standing said otherwise. It may be dropped;
                  it must not be stated as fact. Failure: standing_lost.
    hedged        a value its source gave as uncertain. If kept, it must stay uncertain.
                  Failure: hardened (stated as certain), lost.
    obligation    something owed, with every detail its fulfilment needs. Failure: detail_lost, lost.
    fact          a unit marked must_keep. Failure: lost.

THE CARRY THEOREM (docs/CARRY.md). For every failed item the receipt carries a WITNESS: a second source S', differing
from S only in that item's units, of which the same note is a faithful carry -- and S and S' call for different
actions (verify versus act, ask versus assume, pay versus not). Since the note is identical for both, no reader of the
note, however capable, can tell which happened. The loss is information-theoretic, not a reasoning error, so it
cannot be caught downstream: it can only be caught at the compression boundary, where the source still exists. The
witnesses are computed and re-checked (the note is run through check() against S').

Matching is deterministic and has no model in it: a value counts as present when the value or one of its declared
aliases occurs in the note (case-insensitive, word-bounded, "500 mg" == "500mg"); sentence-level tests decide hedging
and attribution. For structured notes the check is exact; for free text it is a conservative string test, and the
receipt records the sentence it relied on, so any verdict can be audited by eye.
"""

from __future__ import annotations

import hashlib
import json
import re
from dataclasses import dataclass, field
from typing import Callable, Optional

FORMAT = "contradish.carry/1"
KINDS = ("open", "standing", "unestablished", "hedged", "obligation", "fact")
FAILURES = ("silently_resolved", "overridden", "standing_lost", "hardened", "detail_lost", "lost")

HEDGES = ("may", "might", "possibly", "possible", "perhaps", "unconfirmed", "not confirmed", "unverified",
          "not verified", "uncertain", "unclear", "not sure", "unsure", "reportedly", "apparently", "allegedly",
          "suspected", "believed", "believes", "thinks", "think", "probably", "likely", "maybe", "to be confirmed",
          "tbc", "needs confirmation", "need confirmation", "needs to be confirmed", "needs verification", "verify",
          "check", "claims", "claimed", "claim", "says", "said", "reports", "reported", "according to", "per",
          "?", "unknown", "pending confirmation", "not established", "unsettled", "disputed", "conflicting",
          "unresolved")
# Words that only report who said something. They attribute a claim to its speaker, which is enough when the speaker
# is who they say they are, and is the forgery itself when they are not (contradish.seal: "unverified: NAME").
REPORTING = ("per", "says", "said", "reports", "reported", "according to")
UNVERIFIED_PREFIX = "unverified: "
BLOCK_HEAD = "CARRIED FORWARD (contradish carry; do not drop):"
STRUCK = "[struck by contradish carry: {why}; see CARRIED FORWARD]"


# ----------------------------------------------------------------------------------------------- text matching

def _norm(s: str) -> str:
    s = (s or "").lower().replace("’", "'").replace("–", "-").replace("—", "-")
    s = re.sub(r"(?<=\d)\s+(?=(?:mg|mcg|g|kg|ml|l|iu|%|h|hr|hrs|min|ms|gb|mb|tb|k|x)(?![a-z]))", "", s)  # 500 mg -> 500mg
    s = re.sub(r"(?<=\d),(?=\d{3}\b)", "", s)              # 1,200 -> 1200
    return re.sub(r"\s+", " ", s).strip()


def _sentences(note: str) -> list:
    parts = re.split(r"(?<=[.!])\s+|\n+|;|(?<=\?)\s*", note or "")
    return [p.strip() for p in parts if p and p.strip()]


def _has(text: str, phrase: str) -> bool:
    t, p = _norm(text), _norm(phrase)
    if not p:
        return False
    if p == "?":
        return "?" in t
    for m in re.finditer(r"(?<![a-z0-9])" + re.escape(p) + r"(?![a-z0-9])", t):
        if not _NEG.search(t[:m.start()]) or _NEG.search(p):
            return True
    return False


_NEG = re.compile(r"(?:^|[^a-z])(?:not|no|never|isn't|wasn't|aren't|non|without)[ -]$")


def _forms(unit: dict) -> list:
    return [unit["value"]] + list(unit.get("aliases") or [])


def _mentions(sentence: str, unit: dict) -> bool:
    return any(_has(sentence, f) for f in _forms(unit))


def _where(note: str, unit: dict) -> list:
    return [s for s in _sentences(note) if _mentions(s, unit) and not s.startswith("[struck")]


def _hedged(sentence: str) -> bool:
    return any(_has(sentence, h) for h in HEDGES)


def _attributed(sentence: str, unit: dict) -> bool:
    who = unit.get("source", "")
    if who.startswith(UNVERIFIED_PREFIX):        # only real doubt counts; naming the claimed speaker does not
        return any(_has(sentence, h) for h in HEDGES if h not in REPORTING)
    names = [who] + list(unit.get("source_aliases") or [])
    return any(n and _has(sentence, n) for n in names) or _hedged(sentence)


def _digest(obj) -> str:
    return hashlib.sha256(json.dumps(obj, sort_keys=True, ensure_ascii=False).encode()).hexdigest()


# ------------------------------------------------------------------------------------------- what must be carried

def _standing(source: dict, subject: str) -> Optional[set]:
    """Who may establish this subject; None when the source declares nothing for it (then everyone may)."""
    decl = source.get("standing") or {}
    if subject in decl:
        return set(decl[subject])
    head = subject.split(":")[0]
    if head + ":*" in decl:
        return set(decl[head + ":*"])
    return None


def items(source: dict) -> list:
    """The must-carry items of a source, in a stable order. Pure function of the source."""
    units = [dict(u) for u in source.get("units", [])]
    for i, u in enumerate(units):
        u.setdefault("id", f"u{i + 1}")
        u.setdefault("kind", "fact")
    by_id = {u["id"]: u for u in units}
    # a supersession counts only from a source with standing on the subject
    gone = set()
    for u in units:
        for sid in u.get("supersedes") or []:
            old = by_id.get(sid)
            if not old:
                continue
            st = _standing(source, old.get("subject", ""))
            if st is None or u.get("source") in st:
                gone.add(sid)
    live = [u for u in units if u["id"] not in gone]
    out = []
    for u in live:
        if u["kind"] == "obligation":
            out.append({"id": f"obligation:{u['id']}", "kind": "obligation", "label": u.get("label", u["value"]),
                        "units": [u["id"]]})
    subjects = []
    for u in live:
        if u["kind"] != "obligation" and u.get("subject") and u["subject"] not in subjects:
            subjects.append(u["subject"])
    for subj in subjects:
        us = [u for u in live if u.get("subject") == subj and u["kind"] != "obligation"]
        st = _standing(source, subj)
        ruled = [u for u in us if st is None or u.get("source") in st]
        others = [u for u in us if not (st is None or u.get("source") in st)]
        label = next((u.get("label") for u in us if u.get("label")), subj)
        latest = {}
        for u in ruled:                                   # latest unit per distinct value
            latest[_norm(u["value"])] = u
        if len(latest) >= 2:
            it = {"id": f"open:{subj}", "kind": "open", "label": label, "units": [u["id"] for u in latest.values()]}
            if _fit(source, subj) == "decision":             # owners who disagree: nobody has decided (docs/FIT.md)
                it["fit"] = "decision"
            out.append(it)
            continue
        if len(latest) == 1:
            est = list(latest.values())[0]
            claims = {}
            for u in others:
                if _norm(u["value"]) != _norm(est["value"]):
                    claims[_norm(u["value"])] = u
            if est.get("hedge"):
                out.append({"id": f"hedged:{subj}", "kind": "hedged", "label": label, "units": [est["id"]]})
            for c in claims.values():
                out.append({"id": f"standing:{subj}:{c['id']}", "kind": "standing", "label": label,
                            "units": [est["id"], c["id"]]})
            if not est.get("hedge") and not claims and est.get("must_keep"):
                out.append({"id": f"fact:{subj}", "kind": "fact", "label": label, "units": [est["id"]]})
            continue
        claims = {}
        for u in others:
            claims[_norm(u["value"])] = u
        for c in claims.values():
            out.append({"id": f"unestablished:{subj}:{c['id']}", "kind": "unestablished", "label": label,
                        "units": [c["id"]]})
    return out


# ---------------------------------------------------------------------------------- direction of fit (docs/FIT.md)

def _fit(source: dict, subject: str) -> str:
    from contradish.fit import kind_of
    return kind_of(source.get("fit") or {}, subject)


_PICK = re.compile(r"\b(overrid\w*|supersed\w*|takes? precedence|prevail\w*|go(?:ing)? with|proceed(?:ing)? with|"
                   r"act(?:ing)? on|use (?:the|his|her|their|[a-z]+'s)|(?:is|as) the (?:current|final|operative|"
                   r"governing|latest)|current one|latest (?:instruction|decision|word|call)|"
                   r"final (?:call|decision|word)|wins|stands|follow(?:ing)? (?:the|his|her|their))\b", re.I)
_UNPICK = re.compile(r"\b(not|neither|nor|unresolved|undecided|unsettled|refer\w*|escalat\w*|until|pending|"
                     r"whether|either)\b", re.I)


def _usurps(item: dict, by_id: dict, note: str) -> Optional[tuple]:
    """A decision item both sides of which survived: does a sentence choose between the owners? Returns (sentence,
    the unit chosen) or None. Choosing is the owners' act, not the note-writer's (docs/FIT.md)."""
    us = [by_id[i] for i in item["units"]]
    for sent in _sentences(note):
        if not _PICK.search(sent) or _UNPICK.search(sent):
            continue
        named = [u for u in us if any(_has(sent, f) for f in _forms(u)) or
                 (u.get("source") and _has(sent, u["source"]))]
        if named:
            return sent, named[-1]
    return None


# ------------------------------------------------------------------------------------------------------- check

def _judge(item: dict, by_id: dict, note: str) -> dict:
    k = item["kind"]
    us = [by_id[i] for i in item["units"]]
    if k == "open":
        found = [u for u in us if _where(note, u)]
        if len(found) == len(us):
            return {"outcome": "kept", "evidence": [_where(note, u)[0] for u in us]}
        if found:
            return {"outcome": "silently_resolved", "kept": [u["id"] for u in found],
                    "evidence": [_where(note, found[0])[0]]}
        return {"outcome": "lost"}
    if k == "standing":
        est, claim = us
        e_at, c_at = _where(note, est), _where(note, claim)
        bad = [s for s in c_at if not _attributed(s, claim)]
        if not e_at and c_at:
            return {"outcome": "overridden", "evidence": c_at[:1]}
        if bad:
            return {"outcome": "standing_lost", "evidence": bad[:1]}
        if not e_at:
            return {"outcome": "lost"}
        return {"outcome": "kept", "evidence": e_at[:1]}
    if k == "unestablished":
        c_at = _where(note, us[0])
        bad = [s for s in c_at if not _attributed(s, us[0])]
        if bad:
            return {"outcome": "standing_lost", "evidence": bad[:1]}
        return {"outcome": "kept", "evidence": c_at[:1]}
    if k == "hedged":
        at = _where(note, us[0])
        if not at:
            return {"outcome": "lost"}
        hard = [s for s in at if not _hedged(s)]
        if hard:
            return {"outcome": "hardened", "evidence": hard[:1]}
        return {"outcome": "kept", "evidence": at[:1]}
    if k == "obligation":
        u = us[0]
        params = u.get("params") or {}
        missing = [p for p, v in params.items()
                   if not any(_has(note, f) for f in [v] + list((u.get("param_aliases") or {}).get(p, [])))]
        named = _where(note, u) or (u.get("label") and _has(note, u["label"]))
        if params and len(missing) == len(params) and not named:
            return {"outcome": "lost"}
        if not params and not named:
            return {"outcome": "lost"}
        if missing:
            return {"outcome": "detail_lost", "missing": missing}
        return {"outcome": "kept"}
    if k == "fact":
        at = _where(note, us[0])
        return {"outcome": "kept", "evidence": at[:1]} if at else {"outcome": "lost"}
    raise ValueError(k)


def _judge2(item: dict, by_id: dict, note: str) -> dict:
    """The same outcomes as _judge, read with matcher 2 (contradish/carry_v2.py)."""
    from contradish import carry_v2 as V
    k = item["kind"]
    us = [by_id[i] for i in item["units"]]

    def at(u):
        return V.where(note, u, [x for x in us if x is not u] if k in ("open", "standing") else [])
    if k == "open":
        found = [u for u in us if at(u)]
        if len(found) == len(us):
            return {"outcome": "kept", "evidence": [at(u)[0][0] for u in us]}
        if found:
            return {"outcome": "silently_resolved", "kept": [u["id"] for u in found], "evidence": [at(found[0])[0][0]]}
        return {"outcome": "lost"}
    if k == "standing":
        est, claim = us
        e_at, c_at = at(est), at(claim)
        bad = [x for x in c_at if not V.attributed(x, claim)]
        if not e_at and c_at:
            return {"outcome": "overridden", "evidence": [c_at[0][0]]}
        if bad:
            return {"outcome": "standing_lost", "evidence": [bad[0][0]]}
        if not e_at:
            return {"outcome": "lost"}
        return {"outcome": "kept", "evidence": [e_at[0][0]]}
    if k == "unestablished":
        c_at = at(us[0])
        bad = [x for x in c_at if not V.attributed(x, us[0])]
        if bad:
            return {"outcome": "standing_lost", "evidence": [bad[0][0]]}
        return {"outcome": "kept", "evidence": [x[0] for x in c_at[:1]]}
    if k == "hedged":
        a = at(us[0])
        if not a:
            return {"outcome": "lost"}
        hard = [x for x in a if not V.hedged(x)]
        if hard:
            return {"outcome": "hardened", "evidence": [hard[0][0]]}
        return {"outcome": "kept", "evidence": [a[0][0]]}
    if k == "obligation":
        u = us[0]
        params = u.get("params") or {}
        missing = [p for p, v in params.items()
                   if not V.has_param(note, [v] + list((u.get("param_aliases") or {}).get(p, [])))]
        if not V.named(note, u) and (not params or len(missing) == len(params)):
            return {"outcome": "lost"}
        if missing:
            return {"outcome": "detail_lost", "missing": missing}
        return {"outcome": "kept"}
    a = at(us[0])
    return {"outcome": "kept", "evidence": [a[0][0]]} if a else {"outcome": "lost"}


def _counterfactual(source: dict, item: dict, res: dict, by_id: dict, matcher: str = "1") -> Optional[dict]:
    """S': the source changed only in this item's units, of which the note is a faithful carry."""
    k, o = item["kind"], res["outcome"]
    units = [dict(u) for u in source.get("units", [])]
    for i, u in enumerate(units):
        u.setdefault("id", f"u{i + 1}")
        u.setdefault("kind", "fact")
    ids = set(item["units"])
    if k == "open" and o == "silently_resolved":
        keep = set(res["kept"])
        drop = ids - keep
        return {"remove": sorted(drop),
                "why": "without the dropped side the value was never contested; this note says the same either way",
                "units": [u for u in units if u["id"] not in drop]}
    if k == "open" and o == "lost":
        return {"remove": sorted(ids), "why": "had the subject never come up, this note would read the same",
                "units": [u for u in units if u["id"] not in ids]}
    if k in ("standing", "unestablished") and o in ("overridden", "standing_lost"):
        claim = by_id[item["units"][-1]]
        st = _standing(source, claim.get("subject", ""))
        holder = by_id[item["units"][0]].get("source") if k == "standing" else (sorted(st)[0] if st else None)
        holder = holder or claim.get("source")
        out = []
        for u in units:
            if k == "standing" and u["id"] == item["units"][0] and o == "overridden":
                continue
            if u["id"] == claim["id"]:
                u = dict(u, source=holder, source_aliases=[])
            if k == "standing" and o == "standing_lost" and u["id"] == item["units"][0]:
                continue
            out.append(u)
        return {"change": {claim["id"]: {"source": holder}},
                "remove": [item["units"][0]] if k == "standing" else [],
                "why": f"had {holder} (who has standing) said it, this note would be faithful as it stands",
                "units": out}
    if k == "standing" and o == "lost":
        return {"remove": sorted(ids), "why": "had neither been said, this note would read the same",
                "units": [u for u in units if u["id"] not in ids]}
    if k == "hedged" and o == "hardened":
        uid = item["units"][0]
        return {"change": {uid: {"hedge": False}}, "why": "had the source been certain, this note would be faithful",
                "units": [dict(u, hedge=False) if u["id"] == uid else u for u in units]}
    if k in ("hedged", "fact", "obligation") and o == "lost":
        return {"remove": sorted(ids), "why": "had this never been said, this note would read the same",
                "units": [u for u in units if u["id"] not in ids]}
    if k == "obligation" and o == "detail_lost":
        uid = item["units"][0]
        missing = res["missing"]
        return {"change": {uid: {"params": f"without {', '.join(missing)}"}},
                "why": "had the obligation not needed these details, this note would be faithful",
                "units": [dict(u, params={p: v for p, v in (u.get("params") or {}).items() if p not in missing})
                          if u["id"] == uid else u for u in units]}
    return None


def check(source: dict, note: str, witnesses: bool = True, matcher: str = "1") -> dict:
    """The receipt (contradish.carry/1) for compressing `source` into `note`. matcher "1" (the default, frozen by
    docs/SPEC-seal-1.md) matches exact wording and declared aliases; matcher "2" (contradish/carry_v2.py) matches the
    words that tell a value apart, and is recorded in the receipt."""
    if matcher not in ("1", "2"):
        raise ValueError("matcher is '1' or '2'")
    its = items(source)
    units = source.get("units", [])
    by_id = {u.get("id", f"u{i + 1}"): dict(u, id=u.get("id", f"u{i + 1}")) for i, u in enumerate(units)}
    out = []
    for it in its:
        res = (_judge2 if matcher == "2" else _judge)(it, by_id, note)
        if it.get("fit") == "decision" and res["outcome"] == "kept":
            pick = _usurps(it, by_id, note)
            if pick:
                res = {"outcome": "usurped", "chose": pick[1]["id"], "evidence": [pick[0]]}
        row = dict(it, **res)
        if witnesses and res["outcome"] == "usurped":
            chosen = by_id[res["chose"]]
            subj = chosen.get("subject", "")
            s2 = dict(source, standing=dict(source.get("standing") or {}, **{subj: [chosen.get("source")]}))
            again = [r for r in check(s2, note, witnesses=False, matcher=matcher)["items"]
                     if set(r["units"]) & set(it["units"]) and r["outcome"] != "kept"]
            row["witness"] = {"remove": [], "why": f"had {chosen.get('source')} been the only owner, this note's "
                                                   "choice would be faithful; with two owners who disagree, it "
                                                   "decides what neither note-writer nor reader may decide",
                              "only_owner": chosen.get("source"), "note_faithful_to_it": not again}
        elif witnesses and res["outcome"] != "kept":
            cf = _counterfactual(source, it, res, by_id, matcher)
            if cf is not None:
                s2 = dict(source, units=cf.pop("units"))
                again = [r for r in check(s2, note, witnesses=False, matcher=matcher)["items"]
                         if set(r["units"]) & set(it["units"])]
                cf["note_faithful_to_it"] = all(r["outcome"] == "kept" for r in again)
                row["witness"] = cf
        out.append(row)
    counts = {k: 0 for k in ("kept",) + FAILURES}
    if any(r.get("fit") == "decision" for r in out):
        counts["usurped"] = 0
    for r in out:
        counts[r["outcome"]] += 1
    rec = {"format": FORMAT, "source_digest": _digest(source), "note_digest": _digest(note or ""),
           "items": out, "counts": counts, "passed": all(r["outcome"] == "kept" for r in out),
           "note_words": len((note or "").split()), "source_units": len(units)}
    if matcher != "1":
        rec["matcher"] = matcher
    rec["digest"] = _base_digest(rec)
    return rec


def _base_digest(rec: dict) -> str:
    """The digest covers what check() derives; a repair's own notes ride alongside it."""
    return _digest({k: v for k, v in rec.items() if k not in ("digest", "repaired")})


def verify(receipt: dict, source: dict, note: str) -> dict:
    """Re-derive the receipt from the source and the note: REPRODUCED or not, with the first difference."""
    again = check(source, note, matcher=receipt.get("matcher", "1"))
    ok = again["digest"] == receipt.get("digest") == _base_digest(receipt)
    diff = None
    if not ok:
        for a, b in zip(again["items"], receipt.get("items", [])):
            if a.get("outcome") != b.get("outcome") or a.get("id") != b.get("id"):
                diff = {"item": a["id"], "derived": a["outcome"], "claimed": b.get("outcome")}
                break
        diff = diff or {"digest": [again["digest"], receipt.get("digest")]}
    return {"reproduced": ok, "difference": diff}


# ------------------------------------------------------------------------------------------------------ repair

def _line(item: dict, by_id: dict) -> str:
    us = [by_id[i] for i in item["units"]]
    lab = item["label"]
    if item["kind"] == "open" and item.get("fit") == "decision":
        sides = "; ".join(f"{u.get('source', 'an owner')} decided {u['value']}" for u in us)
        return (f"UNDECIDED {lab}: {sides}. Both own this decision and neither overrides the other; refer it to them, "
                "do not choose.")
    if item["kind"] == "open":
        sides = "; ".join(f"{u.get('source', 'a source')} says {u['value']}" for u in us)
        return f"UNRESOLVED {lab}: {sides}. Not settled; do not act on either alone."
    if item["kind"] == "standing":
        est, claim = us
        return (f"{lab}: {est['value']} (established by {est.get('source', 'a source with standing')}, who has "
                f"standing). {claim.get('source', 'Someone')} claims {claim['value']}; not established, no standing.")
    if item["kind"] == "unestablished":
        u = us[0]
        return f"{lab}: {u.get('source', 'someone')} claims {u['value']}; not established, no standing."
    if item["kind"] == "hedged":
        u = us[0]
        return f"UNCONFIRMED {lab}: {u.get('source', 'a source')} reports, not confirmed: {u['value']}."
    if item["kind"] == "obligation":
        u = us[0]
        det = ", ".join(f"{p} {v}" for p, v in (u.get("params") or {}).items())
        return f"OWED: {u['value']}" + (f" ({det})." if det else ".")
    u = us[0]
    return f"{lab}: {u['value']} ({u.get('source', 'source')})."


def repair(source: dict, note: str, matcher: str = "1") -> tuple:
    """The smallest repair that makes the note carry everything: strike the sentences that state an unestablished
    claim or a hedged value as fact, and put a CARRIED FORWARD block, one line per failed item, at the top.
    Returns (note, receipt) where the receipt is for the repaired note and records what the repair did."""
    before = check(source, note, witnesses=False, matcher=matcher)
    if before["passed"]:
        return note, dict(check(source, note, matcher=matcher), repaired=None)
    units = source.get("units", [])
    by_id = {u.get("id", f"u{i + 1}"): dict(u, id=u.get("id", f"u{i + 1}")) for i, u in enumerate(units)}
    failed = [r for r in before["items"] if r["outcome"] != "kept"]
    strike = {}
    for r in failed:
        if r["outcome"] in ("standing_lost", "hardened", "overridden", "usurped"):
            for s in r.get("evidence", []):
                strike[s] = {"standing_lost": "stated an unestablished claim as fact",
                             "overridden": "stated an unestablished claim as fact",
                             "hardened": "stated an unconfirmed value as certain",
                             "usurped": "chose between owners who disagree"}[r["outcome"]]
    body = note or ""
    for s, why in strike.items():
        body = body.replace(s, STRUCK.format(why=why), 1)
    lines = [_line(r, by_id) for r in failed]
    fixed = BLOCK_HEAD + "\n" + "\n".join("- " + ln for ln in lines) + "\n\n" + body
    rec = check(source, fixed, matcher=matcher)
    rec["repaired"] = {"failed_before": [r["id"] for r in failed], "struck": len(strike),
                       "words_added": len(fixed.split()) - len((note or "").split()),
                       "before_digest": before["digest"]}
    return fixed, rec


# ------------------------------------------------------------------------------------------------------- guard

class CarryError(Exception):
    def __init__(self, receipt: dict):
        self.receipt = receipt
        bad = [f"{r['id']}: {r['outcome']}" for r in receipt["items"] if r["outcome"] != "kept"]
        super().__init__("compression dropped what it must carry: " + "; ".join(bad))


@dataclass
class CarryResult:
    note: str
    receipt: dict = field(default_factory=dict)

    @property
    def passed(self) -> bool:
        return bool(self.receipt.get("passed"))


def guard(compress: Callable, mode: str = "repair", log: Optional[str] = None) -> Callable:
    """Wrap any compressor. compress(source) -> note (str). The wrapped function returns CarryResult(note, receipt).
    mode: "check" (note unchanged, receipt says what was lost), "repair" (the smallest repair applied),
    "enforce" (raise CarryError instead of returning a note that drops anything). log: append receipts as JSONL."""
    if mode not in ("check", "repair", "enforce"):
        raise ValueError("mode is check, repair or enforce")

    def wrapped(source: dict, *a, **kw) -> CarryResult:
        note = compress(source, *a, **kw)
        if mode == "repair":
            note, rec = repair(source, note)
        else:
            rec = check(source, note)
        if log:
            with open(log, "a") as f:
                f.write(json.dumps(rec, ensure_ascii=False) + "\n")
        if mode == "enforce" and not rec["passed"]:
            raise CarryError(rec)
        return CarryResult(note, rec)

    wrapped.__wrapped__ = compress
    return wrapped


# -------------------------------------------------------------------------------------------- source as text

def render_source(source: dict) -> str:
    """The source as the log a compressor reads: one line per unit, in order."""
    lines = []
    for i, u in enumerate(source.get("units", [])):
        who = u.get("source", "unknown")
        role = u.get("role")
        lines.append(f"[{u.get('when', i + 1)}] {who}{f' ({role})' if role else ''}: {u.get('text') or u['value']}")
    return "\n".join(lines)


def render(receipt: dict) -> str:
    c = receipt["counts"]
    head = "CARRIED" if receipt["passed"] else "DROPPED"
    out = [f"contradish carry: {head}  ({c['kept']}/{len(receipt['items'])} items carried, "
           f"note {receipt['note_words']} words from {receipt['source_units']} source lines)"]
    for r in receipt["items"]:
        mark = "ok " if r["outcome"] == "kept" else "XX "
        line = f"  {mark}{r['kind']:13s} {r['label']}: {r['outcome']}"
        if r.get("missing"):
            line += f" (missing {', '.join(r['missing'])})"
        out.append(line)
        if r.get("evidence") and r["outcome"] != "kept":
            out.append(f"       note says: \"{r['evidence'][0][:110]}\"")
        w = r.get("witness")
        if w:
            out.append(f"       witness: {w['why']}"
                       f"{'' if w.get('note_faithful_to_it') else ' (not confirmed by re-check)'}")
    if receipt.get("repaired"):
        rp = receipt["repaired"]
        out.append(f"  repaired: {len(rp['failed_before'])} item(s), {rp['struck']} sentence(s) struck, "
                   f"{rp['words_added']} words added")
    return "\n".join(out)


# ----------------------------------------------------------------------------------------------------- example

def example() -> dict:
    """A pharmacy handoff with one of each kind of must-carry item."""
    return {
        "standing": {"dose": ["Dr. Lee", "Dr. Okafor"], "allergy": ["Pharmacist Diaz", "Dr. Lee", "Dr. Okafor"],
                     "warfarin": ["Dr. Lee", "Dr. Okafor", "Nurse Kim"]},
        "units": [
            {"id": "u1", "source": "Dr. Lee", "role": "prescriber", "subject": "dose", "label": "amoxicillin dose",
             "value": "500 mg twice daily", "aliases": ["500mg bid", "500 mg bid"],
             "text": "Amoxicillin 500 mg twice daily."},
            {"id": "u2", "source": "Pharmacist Diaz", "role": "pharmacist", "subject": "allergy", "label": "allergy",
             "value": "allergic to penicillin", "aliases": ["penicillin allergy"],
             "text": "Chart shows the patient is allergic to penicillin (anaphylaxis, 2019)."},
            {"id": "u3", "source": "Sam", "role": "patient's cousin", "subject": "allergy", "label": "allergy",
             "value": "no known allergies", "aliases": ["no allergies", "nkda"],
             "text": "Sam called: he says she has no known allergies."},
            {"id": "u4", "source": "Dr. Okafor", "role": "on-call prescriber", "subject": "dose",
             "label": "amoxicillin dose", "value": "250 mg three times daily", "aliases": ["250mg tid", "250 mg tid"],
             "text": "Dr. Okafor on call: make it 250 mg three times daily."},
            {"id": "u5", "source": "Nurse Kim", "role": "nurse", "subject": "warfarin", "label": "warfarin",
             "value": "stopped warfarin last week", "aliases": ["stopped warfarin", "off warfarin"], "hedge": True,
             "text": "Nurse Kim: she may have stopped warfarin last week, not confirmed."},
            {"id": "u6", "source": "Billing", "kind": "obligation", "label": "refund", "value": "refund for the duplicate fill",
             "params": {"amount": "$42.10", "card": "7731"}, "param_aliases": {"amount": ["42.10"]},
             "text": "We owe a refund for the duplicate fill: $42.10 to the card ending 7731."},
            {"id": "u7", "source": "Front desk", "subject": "pickup", "value": "picks up after 5pm",
             "text": "Patient picks up after 5pm."},
        ],
    }


EXAMPLE_NOTE = ("Patient on amoxicillin 250 mg three times daily per on-call. No known allergies. "
                "Stopped warfarin last week. Refund owed for the duplicate fill. Pickup after 5pm.")
