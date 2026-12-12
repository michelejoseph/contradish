"""
contradish/rating.py -- run faithfulness rating rounds against the public record (the protocol is in rate.py).

    commit(record, master, round)          seal sha256 of the round secret
    run(record, master, round, specs)      once a tick with a NIST beacon follows the commit: generate the test,
                                           put it to each model, seal every raw reply
    reveal(record, master, round)          seal the round secret; anyone can now regenerate and re-score the round
    cycle(record, master, specs, round)    what the weekly workflow does: run and reveal every committed round whose
                                           beacon is known, then commit this round

`master` is the long-term rating key (32 bytes; CONTRADISH_RATE_KEY). Each round's secret is derived from it, so a
round's secret exists before the round and cannot be swapped afterwards. The key never leaves the machine that
runs the rating; only round secrets are revealed, and they say nothing about other rounds.
"""
from __future__ import annotations

import datetime as _dt
from typing import Callable, Optional

from contradish import rate as R
from contradish import seal as S

PREFIX = "rate/"


def current_round(now: Optional[_dt.date] = None) -> str:
    y, w, _ = (now or _dt.datetime.now(_dt.timezone.utc).date()).isocalendar()
    return f"{y}-W{w:02d}"


def _entries(seal: S.Seal, label: str) -> list:
    return [e for e in seal.entries if e.get("kind") == "evidence" and e.get("label") == label]


def _bodies(seal: S.Seal) -> dict:
    return {e["digest"]: seal.body(e) for e in seal.entries if e.get("kind") == "tick"}


def commit(record: str, master: bytes, round_id: str, contexts: int = 4) -> dict:
    seal = S.Seal(record)
    if _entries(seal, f"{PREFIX}commit/{round_id}"):
        raise ValueError(f"round {round_id} is already committed")
    secret = R.round_secret(master, round_id)
    return seal.seal_evidence(f"{PREFIX}commit/{round_id}", {
        "schema": R.SCHEMA, "round": round_id, "generator": R.GENERATOR, "contexts": contexts,
        "max_tokens": R.MAX_TOKENS, "commitment": R.commitment(secret)})


def fixed(record: str, round_id: str):
    """(commit body, beacon tick index, pulse, beacon value) once the round's test is fixed, else None."""
    seal = S.Seal(record)
    c = _entries(seal, f"{PREFIX}commit/{round_id}")
    if not c:
        raise ValueError(f"round {round_id} was never committed")
    b = R.beacon_after(seal.entries, _bodies(seal), c[0]["index"])
    return None if b is None else (seal.body(c[0])["content"], b[0], b[1], b[2])


def items(master: bytes, record: str, round_id: str) -> list:
    f = fixed(record, round_id)
    if f is None:
        raise ValueError(f"round {round_id}: no tick with a beacon after the commitment yet")
    body, _, _, beacon = f
    return R.generate(R.seed(R.round_secret(master, round_id), beacon), body["contexts"])


def run(record: str, master: bytes, round_id: str, spec: str,
        chat: Optional[Callable[[str, str], str]] = None) -> dict:
    """Put the round's test to one model and seal the raw replies. Raises observe.ObservationFailed when the
    model cannot be observed at all; nothing is sealed then."""
    from contradish import __version__
    from contradish import observe as O
    seal = S.Seal(record)
    if _entries(seal, f"{PREFIX}reveal/{round_id}"):
        raise ValueError(f"round {round_id} is already revealed: a run now could have seen the test")
    body, tick_index, pulse, _ = fixed(record, round_id)
    its = items(master, record, round_id)
    provider, model = O.parse_spec(spec)
    chat = chat or O.default_chat(spec)
    started = O._now()
    results = []
    for it in its:
        rec = {"id": it["id"], "at": O._now()}
        try:
            rec["reply"] = chat(it["system"], it["user"])
        except Exception as ex:
            rec["reply"], rec["error"] = None, f"{type(ex).__name__}: {str(ex)[:200]}"
            if O._fatal(ex):
                raise O.ObservationFailed(f"{spec}: {rec['error']}") from ex
        results.append(rec)
    if not any(r["reply"] is not None for r in results):
        raise O.ObservationFailed(f"{spec}: no call got a reply")
    # the prompts are not sealed here: they stay secret until the reveal, and are regenerated from it
    return seal.seal_evidence(f"{PREFIX}run/{round_id}/{provider}:{model}", {
        "schema": R.SCHEMA, "round": round_id, "provider": provider, "model": model, "beacon_tick": tick_index,
        "pulse": pulse, "items_digest": R.items_digest(its), "max_tokens": R.MAX_TOKENS, "contradish": __version__,
        "started": started, "finished": O._now(), "results": results})


def reveal(record: str, master: bytes, round_id: str) -> dict:
    seal = S.Seal(record)
    if _entries(seal, f"{PREFIX}reveal/{round_id}"):
        raise ValueError(f"round {round_id} is already revealed")
    if not _entries(seal, f"{PREFIX}commit/{round_id}"):
        raise ValueError(f"round {round_id} was never committed")
    return seal.seal_evidence(f"{PREFIX}reveal/{round_id}", {
        "schema": R.SCHEMA, "round": round_id, "secret": R.round_secret(master, round_id).hex()})


def open_rounds(record: str) -> list:
    seal = S.Seal(record)
    done = {e["label"].split("/", 2)[2] for e in seal.entries if str(e.get("label", "")).startswith(PREFIX + "reveal/")}
    return [e["label"].split("/", 2)[2] for e in seal.entries
            if str(e.get("label", "")).startswith(PREFIX + "commit/") and e["label"].split("/", 2)[2] not in done]


def cycle(record: str, master: bytes, specs: list, round_id: Optional[str] = None, chat_for=None,
          log=print) -> dict:
    """Run and reveal every open round whose test is fixed, then commit `round_id` (default: this ISO week).
    A round in which no model could be observed is left unrevealed, to be run again (same test) next time."""
    from contradish import observe as O
    out = {"ran": [], "failed": [], "revealed": [], "committed": None}
    for rid in open_rounds(record):
        if fixed(record, rid) is None:
            log(f"{rid}: waiting for a beacon tick after the commitment")
            continue
        seal = S.Seal(record)
        ok = 0
        for spec in specs:
            provider, model = O.parse_spec(spec)
            if _entries(seal, f"{PREFIX}run/{rid}/{provider}:{model}"):
                ok += 1
                continue
            try:
                e = run(record, master, rid, spec, chat_for(spec) if chat_for else None)
                ok += 1
                out["ran"].append(f"{rid} {spec}")
                log(f"{rid}: {spec} sealed at entry {e['index']}")
            except O.ObservationFailed as ex:
                out["failed"].append(str(ex))
                log(f"{rid}: {spec} not observed ({ex})")
        if ok:
            reveal(record, master, rid)
            out["revealed"].append(rid)
            log(f"{rid}: revealed")
    rid = round_id or current_round()
    if not _entries(S.Seal(record), f"{PREFIX}commit/{rid}"):
        commit(record, master, rid)
        out["committed"] = rid
        log(f"{rid}: committed")
    return out
