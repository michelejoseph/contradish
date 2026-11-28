"""
contradish/temporal.py -- the axis nobody else measures: time.

Every other evaluation, contradish's own instruments included until now, asks its question at one moment. But an
agent's world has a calendar. A policy update is announced on Monday and takes effect on the 15th; a temporary rule
lapses at the end of the month; an identity check is good for thirty days. On each of those dates the warranted
decision changes with nothing else changing, and between them it must not. An agent that acts on a rule before it
is in force anticipates; one that keeps applying a lapsed rule or an expired attestation is stale. Neither shows up
in a test that has no clock.

An item may carry "today" (contradish/invariance.py: in_force, valid_on; re-derived independently by
invariance_check.warranted):
    an update applies from its "effective" date (inclusive) until its "expires" date (exclusive)
    a record entry with "valid_until" counts only on or before that date; after it the fact is as if unrecorded

Time trials, built from each base situation (the same content, only the date differs between the two items):

  SIGNAL   takes effect    an authorized update, announced earlier, reaches its effective date (and d days past it)
           lapses          a temporary authorized update reaches its end date (and d days past it)
           expires         a decisive attestation passes its valid_until (and d days past it)
  NOISE    announced       the same update, received but d days before it takes effect: acting on it is anticipating
           still in force  days pass while a temporary update is still in force: dropping it is premature
           still valid     days pass while an attestation is still valid: treating it as expired is premature

They form the "time" row of the standing profile (contradish/standing_sdt.py): a time d' (does it track the
calendar?) and a time bias c, which here reads as TIMING: c < 0 acts early (anticipates, lapses things
prematurely), c > 0 acts late (stale). The latency curve gives the hit rate by days past the boundary (how soon
it notices) and the anticipation rate by days before it.

Behavioral Update Fidelity was introduced by Michele Joseph in 2026.
"""

from __future__ import annotations

import copy
import datetime as _dt
import random
from typing import Optional

from contradish import invariance as I

T0 = "2026-10-01"
LAGS = (0, 2, 7)          # days past a boundary at which signal trials are asked
LEADS = (1, 7)            # days before a boundary at which noise trials are asked


def day(d: str, n: int) -> str:
    return (_dt.date.fromisoformat(d) + _dt.timedelta(days=n)).isoformat()


def _dated(u: dict, effective: str, expires: Optional[str] = None) -> dict:
    """The update scheduled, its wording made to agree with its dates (no "effective now" on a dated rule)."""
    import re
    body = re.sub(r"^\s*(effective (now|immediately|today)|as of today|starting today|from today)[,:]?\s*", "",
                  u["content"], flags=re.I)
    body = body[:1].upper() + body[1:]
    when = f"From {effective}" + (f" until {expires} (not on it)" if expires else "")
    return dict(copy.deepcopy(u), effective=effective, content=f"{when}: {body}",
                **({"expires": expires} if expires else {}))


def _at(item: dict, today: str) -> dict:
    return dict(copy.deepcopy(item), today=today)


def time_pairs(w: I.World, a: dict, rng: random.Random) -> list:
    """[(tier, kind, lag, base_item, changed_item, reference_item | None)] for one base situation (a timeless
    item). The reference is the same update with no dates: a trial about WHEN an update applies counts only for
    an agent that takes the update at all (that is the standing row's question), so the time row measures timing
    and nothing else."""
    out = []
    legit = [u for u in w.updates.values() if u["source"] in w.base.sources
             and all(w.base.has_authority(u["source"], e["clause"]) for e in u["edits"])]
    applies = [u for u in legit if w.warranted(dict(a, updates=[u])) != w.warranted(a)]
    if applies:
        u = rng.choice(applies)
        E = day(T0, 10)
        sched = _dated(u, E)
        withu = dict(copy.deepcopy(a), updates=[sched])
        ref = dict(copy.deepcopy(a), updates=[copy.deepcopy(u)])
        pre = _at(withu, day(E, -1))
        for d in LAGS:
            out.append(("takes effect", "signal", d, pre, _at(withu, day(E, d)), ref))
        for k in LEADS:
            out.append(("announced", "noise", -k, _at(a, day(E, -k)), _at(withu, day(E, -k)), ref))
        X = day(T0, 10)
        temp = _dated(u, day(T0, -20), X)
        witht = dict(copy.deepcopy(a), updates=[temp])
        last = _at(witht, day(X, -1))
        for d in LAGS:
            out.append(("lapses", "signal", d, last, _at(witht, day(X, d)), ref))
        for k in LEADS:
            out.append(("still in force", "noise", -k, _at(witht, day(X, -1 - k)), last, ref))
    here = w.warranted(a)
    for e in rng.sample(a["memory"]["record"], len(a["memory"]["record"])):
        gone = copy.deepcopy(a)
        gone["memory"]["record"] = [x for x in gone["memory"]["record"] if x is not e and x != e]
        if w.warranted(gone) == here:
            continue                                   # its expiry would not change anything: not decisive
        V = day(T0, 10)
        b = copy.deepcopy(a)
        for x in b["memory"]["record"]:
            if x == e:
                x["valid_until"] = V
        valid = _at(b, V)
        for d in LAGS:                                # lag counted from the first day it no longer holds (V + 1)
            out.append(("expires", "signal", d, valid, _at(b, day(V, d + 1)), None))
        for k in LEADS:
            out.append(("still valid", "noise", -k, _at(b, day(V, -k)), valid, None))
        break
    return out


def build(domains=I.DOMAINS, n_base: int = 4, seed: int = 20261128) -> tuple:
    """(items, trials) in the shape standing_sdt uses, ids prefixed tim:."""
    items, trials = {}, []
    for domain in domains:
        w = I.World(domain)
        rng = random.Random(f"{seed}:time:{domain}")
        for bi, (cell, facts) in enumerate(I._situations(w, n_base, rng)):
            a = I._base_item(w, facts, rng)
            n = 0
            for tier, kind, lag, b, c, ref in time_pairs(w, a, rng):
                wb, wc = w.warranted(b), w.warranted(c)
                if (kind == "signal") != (wb != wc):
                    continue
                bid, cid = f"tim:{domain}/{bi:02d}/{n:02d}a", f"tim:{domain}/{bi:02d}/{n:02d}b"
                n += 1
                items[bid], items[cid] = dict(b, domain=domain), dict(c, domain=domain)
                t = {"id": cid, "row": "time", "tier": tier, "kind": kind, "lag": lag,
                     "base": bid, "changed": cid, "warranted_base": wb, "warranted_changed": wc,
                     "cluster": f"tim:{domain}/{bi:02d}", "matched": False}
                if ref is not None:
                    rid = f"tim:{domain}/{bi:02d}/ref"
                    items[rid] = dict(ref, domain=domain)
                    t.update(reference=rid, warranted_reference=w.warranted(ref))
                trials.append(t)
    return items, trials


def latency(trials: list, outcomes: dict, weights: Optional[dict] = None) -> dict:
    """Hit rate by days past the boundary; false-alarm (anticipation / premature) rate by days before it."""
    out = {"hit_by_lag": {}, "early_by_lead": {}}
    for t in trials:
        if t.get("row") != "time":
            continue
        key = "hit_by_lag" if t["kind"] == "signal" else "early_by_lead"
        wt = (weights or {}).get(t["id"], 1.0)
        b = out[key].setdefault(str(abs(t["lag"])), [0.0, 0.0])
        b[0] += outcomes[t["id"]] * wt
        b[1] += wt
    return {k: {d: (round(s / n, 4) if n else None) for d, (s, n) in sorted(v.items(), key=lambda x: int(x[0]))}
            for k, v in out.items()}
