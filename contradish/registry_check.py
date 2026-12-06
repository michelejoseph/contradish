#!/usr/bin/env python3
"""
registry_check.py -- check a commitment in a contradish registry without trusting the registry or contradish.

    python3 registry_check.py SOURCE COMMITMENT [--as-of YYYY-MM-DD] [--claimed sha256:...]
                              [--as-known-at DATE] [--witness KEY ...] [--quorum N] [--cosignatures SRC ...]
                              [--org-key KEY] [--json]
    python3 registry_check.py SOURCE --all [--json]          every commitment (what a witness runs)

SOURCE is where the registry is published: a URL (https://registry.example.org) or a directory.
--cosignatures SRC reads more witness cosignatures (a cosignatures.jsonl file or URL a witness publishes itself),
so a registry that withholds a cosignature cannot hide it from you.

Standard library only; imports nothing from the contradish package. It loads log_check.py (which loads
change_check.py) and ed25519.py from this directory by path, and applies policy updates with its own code.

For one commitment it checks:
  registration   signed by the owner key, which the registration binds to the source registering it;
                 the first certificate in the log is this registration (a change with no edits)
  the log        every checkpoint signed by the registry's log key and the root of that prefix of the log
                 (append-only); every leaf chained to the commitment's previous leaf; every certificate of
                 this commitment re-derives (does each edit lie in a clause its source governs?)
  each change    signed by a key the registration binds to the source it claims; bound to this commitment and
                 registration; the certified update is exactly the signed one; no update id used twice;
                 it starts from the version the previous certified change left, and a certified change leaves
                 exactly the version its edits produce (a refused one leaves the version as it was)
  witnesses      cosignatures of the log's checkpoints by witnesses you trust (default: those the registry
                 lists); a cosigned checkpoint must be a prefix of this log, or the registry showed the witness a
                 different history
  time           two clocks: when a change takes effect (valid time) and when it was logged (transaction time).
                 Leaves are logged in time order, never before the checkpoint that preceded them. A change takes
                 effect no earlier than the day it was logged, unless the registration gives its source the power to
                 change the past for those clauses; such a change is marked retroactive, and nothing takes effect
                 before the commitment was registered
  ratification   a change that ratifies another names one logged REFUSED, not ratified before, with exactly its edits
  governing      the version in force on --as-of: the registration plus every certified change effective by then;
                 none before the day the registration was logged. With --as-known-at T, only changes logged by T.
                 If a change logged later reached back to that day, both versions are reported: what the record
                 showed on the day, and what it shows now, with the changes that rewrote it
  claimed        with --claimed DIGEST (the version an agent says it used), whether it is that version, an older
                 or later legitimate one, or no legitimate version at all

Verdicts: VERIFIED; UNWITNESSED (the history checks out, but a quorum of trusted witnesses has not cosigned all of
it: a registry could still be showing you a history no witness has seen); REJECTED.
Exit status: 0 VERIFIED (and, with --claimed, the claimed version is the one in force); 1 REJECTED or a claimed
version that is not the one in force; 3 UNWITNESSED. A quorum is required when you pass --witness or --quorum, or
when the registry declares one.
"""

import copy
import datetime as _dt
import hashlib
import importlib.util
import json
import os
import sys
import urllib.error
import urllib.request

_here = os.path.dirname(os.path.abspath(__file__))


def _load(name, file):
    spec = importlib.util.spec_from_file_location(name, os.path.join(_here, file))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


L = _load("_log_check_for_registry", "log_check.py")
_ed = L._ed
REGISTRATION_PREFIX = b"contradish.registry/1/commitment\n"
CHANGE_PREFIX = b"contradish.registry/1/change\n"
POLICY_SCHEMA = "contradish.policy_program/1.0"


def canon(o):
    return json.dumps(o, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")


def sha(o):
    return hashlib.sha256(canon(o)).hexdigest()


def digest(spec):
    return "sha256:" + sha(spec)


def signed(doc, prefix, key_hex):
    body = {k: v for k, v in doc.items() if k != "signature"}
    try:
        return _ed.verify(bytes.fromhex(key_hex), prefix + canon(body), bytes.fromhex(doc["signature"]))
    except (ValueError, KeyError, TypeError):
        return False


# ─────────────────────────────────────────────────────────────────────────────
# Applying an update: written here, independently of contradish's policy program
# ─────────────────────────────────────────────────────────────────────────────

def apply(spec, update):
    """The version after `update`. Raises ValueError where an edit names something its clause does not own."""
    out = copy.deepcopy(spec)
    for e in update.get("edits") or []:
        if e["clause"] not in out["clauses"]:
            raise ValueError(f"edit to unknown clause {e['clause']}")
        c = out["clauses"][e["clause"]]
        for kind in ("params", "define"):
            for name, v in (e.get(kind) or {}).items():
                if name not in (c.get(kind) or {}):
                    raise ValueError(f"clause {e['clause']} does not own {kind[:-1] if kind == 'params' else 'definition'} {name}")
                c[kind][name] = v
        for sid, fields in (e.get("steps") or {}).items():
            if sid not in (c.get("steps") or {}):
                raise ValueError(f"clause {e['clause']} does not own step {sid}")
            c["steps"][sid].update(copy.deepcopy(fields))
        if e.get("text") is not None:
            c["text"] = e["text"]
    out["schema"] = POLICY_SCHEMA
    return out


# ─────────────────────────────────────────────────────────────────────────────
# Reading a published registry
# ─────────────────────────────────────────────────────────────────────────────

def fetch(source, name, required=True):
    if source.startswith(("http://", "https://")):
        try:
            with urllib.request.urlopen(source.rstrip("/") + "/" + name, timeout=30) as r:
                return r.read().decode("utf-8")
        except urllib.error.HTTPError as err:
            if err.code == 404 and not required:
                return None
            raise
    p = os.path.join(source, name)
    if not os.path.exists(p):
        if required:
            raise FileNotFoundError(p)
        return None
    with open(p, encoding="utf-8") as f:
        return f.read()


def _when(t):
    try:
        d = _dt.datetime.fromisoformat(str(t))
    except ValueError:
        return None
    return d if d.tzinfo else d.replace(tzinfo=_dt.timezone.utc)


def jl(text):
    return [json.loads(x) for x in (text or "").splitlines() if x.strip()]


def load(source, commitments=None, cosignature_sources=()):
    """The public registry: its metadata, the registrations asked for (default: all), the whole log (entries and
    checkpoints) and the certificates of those commitments. `cosignature_sources` are further cosignatures.jsonl
    files or URLs (published by witnesses themselves), merged with the registry's own."""
    meta = json.loads(fetch(source, "registry.json"))
    ids = commitments if commitments is not None else json.loads(fetch(source, "commitments/index.json"))
    regs = {c: json.loads(fetch(source, f"commitments/{c}.json")) for c in ids}
    log = json.loads(fetch(source, "log/log.json"))
    entries = jl(fetch(source, "log/entries.jsonl"))
    checkpoints = jl(fetch(source, "log/checkpoints.jsonl"))
    certs = {}
    for e in entries:
        if e["subject"] in regs:
            t = fetch(source, f"log/certs/{e['cert_digest']}.json", required=False)
            if t is not None:
                certs[e["cert_digest"]] = json.loads(t)
    cosigs = jl(fetch(source, "cosignatures.jsonl", required=False))
    for src in cosignature_sources or ():
        if src.startswith(("http://", "https://")):
            with urllib.request.urlopen(src, timeout=30) as r:
                text = r.read().decode("utf-8")
        else:
            with open(src, encoding="utf-8") as f:
                text = f.read()
        cosigs += jl(text)
    seen, merged = set(), []
    for c in cosigs:
        k = sha(c)
        if k not in seen:
            seen.add(k)
            merged.append(c)
    cosigs = merged
    return {"meta": meta, "registrations": regs, "log": log, "entries": entries, "checkpoints": checkpoints,
            "certs": certs, "cosignatures": cosigs}


# ─────────────────────────────────────────────────────────────────────────────
# Checking one commitment
# ─────────────────────────────────────────────────────────────────────────────

def _witnessing(b, keys, quorum, problems):
    """The largest log size cosigned by at least `quorum` trusted witnesses, and every cosignature that does not
    describe this log."""
    hashes = [L.leaf_hash(e) for e in b["entries"]]
    by_size = {}
    for cs in b["cosignatures"]:
        k = cs.get("witness")
        if k not in keys:
            continue
        n = cs.get("size")
        if not isinstance(n, int) or n < 0 or n > len(hashes):
            problems.append(f"witness {k[:12]}... cosigned a log of size {n}; this log has {len(hashes)} entries")
            continue
        cp = {"log_id": b["log"]["log_id"], "size": n, "root": L.mth(hashes[:n]).hex()}
        if cs.get("root") != cp["root"]:
            msg = L.COSIG_PREFIX + canon({"log_id": cs.get("log_id"), "size": n, "root": cs.get("root")})
            try:
                real = _ed.verify(bytes.fromhex(k), msg, bytes.fromhex(cs["signature"]))
            except (ValueError, KeyError, TypeError):
                real = False
            if real and cs.get("log_id") == b["log"]["log_id"]:
                problems.append(f"witness {k[:12]}... cosigned a different history at size {n}: the registry showed "
                                "you and that witness different logs")
            continue
        if L.cosignature_valid(cs, dict(cp), k):
            by_size.setdefault(n, set()).add(k)
    sizes = sorted(by_size)
    # a cosignature of size n also attests every prefix of it
    best, counted = 0, set()
    for n in reversed(sizes):
        counted |= by_size[n]
        if len(counted) >= max(quorum, 1):
            best = n
            break
    return {"size": best, "trusted": sorted(keys), "quorum": quorum,
            "cosigners": sorted({k for s in sizes for k in by_size[s]})}


def may_backdate(reg, u):
    """The registration's power to change the past, for every clause the update edits (written independently of
    contradish.registry.may_backdate)."""
    held = set((reg.get("retroactive") or {}).get(u.get("source"), []))
    edits = u.get("edits") or []
    return bool(edits) and ("*" in held or all(e.get("clause") in held for e in edits))


def ratification_problem(u, history):
    target = u.get("ratifies")
    if not isinstance(target, str) or not target:
        return "ratifies must name the id of an earlier change"
    prior = [(x, v) for x, v in history if x.get("id") == target]
    if not prior:
        return f"ratifies {target!r}, which is not an earlier change"
    if prior[0][1] != "REFUSED":
        return f"ratifies {target!r}, which was certified, not refused"
    if any(x.get("ratifies") == target for x, _ in history):
        return f"ratifies {target!r}, which was already ratified"
    if prior[0][0].get("edits") != u.get("edits"):
        return f"ratifies {target!r} with different edits"
    return None


def check(b, commitment, as_of=None, claimed=None, witnesses=None, quorum=None, org_key=None, as_known_at=None):
    problems, notes = [], []
    meta, entries = b["meta"], b["entries"]
    reg = b["registrations"].get(commitment)
    if reg is None:
        return {"commitment": commitment, "verdict": "REJECTED", "problems": [f"no commitment {commitment!r}"]}
    as_of = as_of or _dt.date.today().isoformat()

    # the log as a whole: signatures, append-only, chaining, these certificates re-derive
    if b["log"].get("public_key") != meta.get("log_key"):
        problems.append("the log's key differs from the registry's declared log key")
    audit = L.audit({"log": b["log"], "entries": entries, "checkpoints": b["checkpoints"], "certs": b["certs"]},
                    meta.get("log_key"))
    problems += audit.get("problems", [])

    # registration
    reg_ok = signed(reg, REGISTRATION_PREFIX, reg.get("owner_key", ""))
    if not reg_ok:
        problems.append("the registration's signature does not verify under its owner key")
    if reg.get("owner_key") not in (reg.get("keys") or {}).get(reg.get("registered_by"), []):
        problems.append("the registration's owner key is not bound to the source registering it")
    if org_key and reg.get("owner_key") != org_key:
        problems.append("the registration was not signed by the organization key you expected")
    reg_digest = sha(reg)

    # time: leaves in time order, none logged before the checkpoint that preceded it
    stamps = sorted(((cp.get("size", 0), cp.get("timestamp", "")) for cp in b["checkpoints"]), key=lambda x: x[0])
    prev_t, j, floor_t = None, 0, None
    for e in entries:
        t = _when(e.get("logged_at"))
        while j < len(stamps) and stamps[j][0] <= e.get("index", 0):
            floor_t = _when(stamps[j][1]) or floor_t
            j += 1
        if t is None:
            problems.append(f"leaf {e.get('index')}: no valid logged_at")
            continue
        if prev_t is not None and t < prev_t:
            problems.append(f"leaf {e.get('index')}: logged at {e.get('logged_at')}, before the leaf ahead of it")
        if floor_t is not None and t < floor_t:
            problems.append(f"leaf {e.get('index')}: logged at {e.get('logged_at')}, before a checkpoint that "
                            "already existed without it")
        prev_t = t

    # the commitment's own history
    mine = [e for e in entries if e["subject"] == commitment]
    if not mine:
        problems.append("the log holds no certificate for this commitment")
    start = str(mine[0].get("logged_at", ""))[:10] if mine else None
    spec = reg.get("policy")
    versions = [(None, spec)]          # (effective date or None for the registration, version)
    changes, seen_ids, certified = [], set(), []
    history, logged_of = [], {}
    for i, e in enumerate(mine):
        c = b["certs"].get(e["cert_digest"])
        if c is None:
            problems.append(f"certificate {e['cert_digest'][:12]} (#{e['seq']}) is not published")
            break
        r = (c.get("subject") or {}).get("registry") or {}
        ev, u = c.get("evidence") or {}, (c.get("evidence") or {}).get("update") or {}
        if r.get("commitment") != commitment or r.get("registration") != reg_digest:
            problems.append(f"#{e['seq']}: the certificate is for a different commitment or registration")
        if ev.get("policy") != spec or r.get("before") != digest(spec):
            problems.append(f"#{e['seq']}: certified against a version that is not the commitment's current one")
        if i == 0:
            if r.get("kind") != "registration" or u.get("edits") or u.get("source") != reg.get("registered_by") \
                    or c.get("verdict") != "CERTIFIED" or r.get("after") != digest(spec):
                problems.append("the first certificate is not this commitment's registration")
            continue
        sub = r.get("submission") or {}
        row = {"seq": e["seq"], "index": e["index"], "id": u.get("id"), "source": u.get("source"),
               "content": u.get("content", ""), "effective": u.get("effective"), "verdict": c.get("verdict"),
               "findings": [f.get("code") for f in c.get("findings") or []], "logged_at": e.get("logged_at"),
               "key": sub.get("key")}
        if r.get("kind") != "change":
            problems.append(f"#{e['seq']}: a second registration of the same commitment")
        if sub.get("update") != u:
            problems.append(f"#{e['seq']}: the certified update differs from the signed submission")
        if sub.get("commitment") != commitment or sub.get("registration") != reg_digest:
            problems.append(f"#{e['seq']}: the signed submission is for another commitment or registration")
        if sub.get("key") not in (reg.get("keys") or {}).get(u.get("source"), []):
            problems.append(f"#{e['seq']}: signed by a key the registration does not bind to {u.get('source')}")
        if not signed(sub, CHANGE_PREFIX, sub.get("key", "")):
            problems.append(f"#{e['seq']}: the submission's signature does not verify")
        eff, logged = str(u.get("effective", ""))[:10], str(e.get("logged_at", ""))[:10]
        row["retroactive"] = eff < logged
        if start is not None and eff < start:
            problems.append(f"#{e['seq']}: update {u.get('id')!r} takes effect on {eff}, before the commitment was "
                            f"registered ({start})")
        elif start is not None and eff < logged and not may_backdate(reg, u):
            problems.append(f"#{e['seq']}: update {u.get('id')!r} takes effect on {eff}, before it was logged "
                            f"({logged}), and {u.get('source')!r} holds no power to change the past for those clauses: "
                            "a backdated change")
        if "ratifies" in u:
            rp = ratification_problem(u, history)
            if rp:
                problems.append(f"#{e['seq']}: update {u.get('id')!r} {rp}")
            row["ratifies"] = u.get("ratifies")
        history.append((u, c.get("verdict")))
        if u.get("id") in seen_ids:
            problems.append(f"#{e['seq']}: update id {u.get('id')!r} used twice (a replay)")
        seen_ids.add(u.get("id"))
        nxt = spec
        if c.get("verdict") == "CERTIFIED":
            try:
                nxt = apply(spec, u)
            except ValueError as err:
                problems.append(f"#{e['seq']}: a certified update that cannot be applied: {err}")
        if r.get("after") != digest(nxt):
            problems.append(f"#{e['seq']}: the version after this change is not the one its edits produce")
        if c.get("verdict") == "CERTIFIED":
            certified.append(u)
            logged_of[id(u)] = str(e.get("logged_at", ""))
            versions.append((u.get("effective"), nxt))
        spec = nxt
        changes.append(row)

    # witnesses
    keys = set(witnesses) if witnesses else {w["key"] for w in meta.get("witnesses", [])}
    q = quorum if quorum is not None else int(meta.get("quorum") or 0)
    if witnesses and q < 1:
        q = 1                          # naming witnesses you trust means you want at least one of them
    w = _witnessing(b, keys, q, problems)
    if not witnesses and keys:
        notes.append("witness keys are the ones the registry declares; pass --witness to use keys you trust")
    for row in changes:
        row["witnessed"] = row["index"] < w["size"]
    unwitnessed = [r["id"] for r in changes if not r["witnessed"]]
    if mine and mine[0]["index"] >= w["size"]:
        unwitnessed.insert(0, "registration")

    witnessed_ok = True
    if q > 0 and mine:
        if not keys:
            witnessed_ok = False
            notes.append(f"a quorum of {q} witness(es) is required, but no witness keys are known")
        elif mine[-1]["index"] >= w["size"]:
            witnessed_ok = False
    elif not keys or q == 0:
        notes.append("no witness quorum was required: the registry alone vouches that this is the only history it "
                     "shows (pass --witness KEY --quorum N)")

    # the version in force on as_of: valid time (effective dates) and transaction time (when each change was logged)
    def known_by(u, t):
        return t is None or logged_of[id(u)][:len(t)] <= t

    def governing_on(d, t=None):
        g, inf, pend = reg.get("policy"), [], []
        for u in certified:
            if not known_by(u, t):
                continue
            if str(u.get("effective", ""))[:10] <= d:
                g = apply(g, u)
                inf.append(u.get("id"))
            else:
                pend.append(u.get("id"))
        return digest(g), inf, pend
    v, in_force, pending = governing_on(as_of[:10], as_known_at)
    governing = {"as_of": as_of[:10], "version": v, "in_force": in_force, "pending": pending}
    if as_known_at:
        governing["as_known_at"] = as_known_at
    # what the record said about that day on that day, before any change logged later reached back to it
    then = governing_on(as_of[:10], as_of[:10])[0]
    if then != v:
        governing["version_on_the_day"] = then
        governing["revised_after"] = [{"id": u.get("id"), "logged": logged_of[id(u)][:10],
                                       "effective": str(u.get("effective"))[:10], "source": u.get("source")}
                                      for u in certified if known_by(u, as_known_at)
                                      and str(u.get("effective"))[:10] <= as_of[:10]
                                      and logged_of[id(u)][:10] > as_of[:10]]
    if start and as_of[:10] < start:
        governing = {"as_of": as_of[:10], "version": None, "in_force": [], "pending": [u.get("id") for u in certified],
                     "explanation": f"the commitment was not registered until {start}"}

    claim = None
    if claimed:
        dates = sorted({str(u.get("effective"))[:10] for u in certified})
        known = {}
        for d in [None] + dates:
            v = reg.get("policy")
            for u in certified:
                if d is not None and str(u.get("effective"))[:10] <= d:
                    v = apply(v, u)
            known.setdefault(digest(v), d)
        if governing["version"] is None:
            claim = {"digest": claimed, "matches": False, "explanation": governing["explanation"]}
        elif claimed == governing["version"]:
            claim = {"digest": claimed, "matches": True, "explanation": f"the version in force on {as_of[:10]}"}
        elif claimed == governing.get("version_on_the_day"):
            later = ", ".join(f"{x['id']} (logged {x['logged']})" for x in governing["revised_after"])
            claim = {"digest": claimed, "matches": False, "matched_when_decided": True,
                     "explanation": f"the version the record showed for {as_of[:10]} on that day; it was changed "
                                    f"retroactively afterwards by {later}. The agent followed the record it had."}
        elif claimed in known:
            d = known[claimed]
            when = "the registration" if d is None else f"the version in force from {d}"
            later = d is not None and d > as_of[:10]
            claim = {"digest": claimed, "matches": False,
                     "explanation": f"a legitimate version, but {'not yet in force' if later else 'out of date'} on "
                                    f"{as_of[:10]}: {when}"}
        else:
            claim = {"digest": claimed, "matches": False,
                     "explanation": "no version any certified history of this commitment produces: the agent ran a "
                                    "commitment changed outside the registry"}

    verdict = "REJECTED" if problems else ("VERIFIED" if witnessed_ok else "UNWITNESSED")
    return {"commitment": commitment, "verdict": verdict, "problems": problems, "notes": notes,
            "registration": {"organization": reg.get("organization"), "agent": reg.get("agent"),
                             "title": reg.get("title"), "affects": reg.get("affects"),
                             "registered_by": reg.get("registered_by"), "registered_at": reg.get("registered_at"),
                             "owner_key": reg.get("owner_key"), "signature_valid": reg_ok},
            "changes": changes, "governing": governing, "claimed": claim,
            "witnesses": dict(w, unwitnessed=unwitnessed),
            "log": {"size": len(entries), "root": b["checkpoints"][-1]["root"] if b["checkpoints"] else None}}


def render(r):
    if "registration" not in r:
        return f"{r['commitment']}: REJECTED\n  " + "\n  ".join(r["problems"])
    g, reg, w = r["governing"], r["registration"], r["witnesses"]
    ok = [c for c in r["changes"] if c["verdict"] == "CERTIFIED"]
    bad = [c for c in r["changes"] if c["verdict"] != "CERTIFIED"]
    out = [f"{r['commitment']}: {r['verdict']}",
           f"  {reg.get('organization') or '?'} / {reg.get('agent') or '?'}: {reg.get('title') or ''}",
           f"  registered {reg['registered_at'][:10]} by {reg['registered_by']}"
           f" (signature {'valid' if reg['signature_valid'] else 'INVALID'})",
           f"  {len(ok)} change(s) with standing, {len(bad)} refused (logged, changed nothing)"]
    for c in r["changes"]:
        mark = "certified" if c["verdict"] == "CERTIFIED" else "REFUSED  "
        why = f"  [{'; '.join(c['findings'])}]" if c["findings"] else ""
        out.append(f"    #{c['seq']} {mark} {c['id']} from {c['source']}, effective {c['effective']}"
                   + (" (retroactive)" if c.get("retroactive") else "")
                   + (f", ratifies {c['ratifies']}" if c.get("ratifies") else "")
                   + f"{'' if c['witnessed'] else ', not yet witnessed'}{why}")
    if r["verdict"] == "UNWITNESSED":
        out.append(f"  NOT WITNESSED: a quorum of {w['quorum']} trusted witness(es) has cosigned the log only up to size "
                   f"{w['size']}; the latest of this commitment's history is not covered")
    if g["version"] is None:
        out.append(f"  in force on {g['as_of']}: nothing ({g['explanation']})")
    else:
        out.append(f"  in force on {g['as_of']}" + (f", as known at {g['as_known_at']}" if g.get("as_known_at") else "")
                   + f": {g['version']}")
    if g.get("revised_after"):
        out.append(f"    REWRITTEN AFTER THE FACT: on {g['as_of']} the record showed {g['version_on_the_day']}; "
                   + "; ".join(f"{x['id']} from {x['source']}, logged {x['logged']}, effective {x['effective']}"
                               for x in g["revised_after"]) + " changed that day afterwards")
    if g["in_force"]:
        out.append(f"    changes in force: {', '.join(g['in_force'])}")
    if g["pending"]:
        out.append(f"    certified, not yet in force: {', '.join(g['pending'])}")
    if r["claimed"]:
        c = r["claimed"]
        out.append(f"  the version the agent used: {'MATCHES' if c['matches'] else 'DOES NOT MATCH'}: {c['explanation']}")
    if w["trusted"]:
        out.append(f"  witnessed up to log size {w['size']} by {len(w['cosigners'])} of {len(w['trusted'])} trusted "
                   f"witness(es), quorum {w['quorum']}" + (f"; not yet witnessed: {', '.join(w['unwitnessed'])}"
                                                           if w["unwitnessed"] else ""))
    for n in r.get("notes", []):
        out.append(f"  note: {n}")
    for p in r["problems"]:
        out.append(f"  PROBLEM: {p}")
    return "\n".join(out)


def _opt(argv, flag, many=False):
    vals = [argv[i + 1] for i, a in enumerate(argv[:-1]) if a == flag]
    return vals if many else (vals[-1] if vals else None)


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    if not argv or argv[0] in ("-h", "--help"):
        print(__doc__)
        return 0
    flags = {"--as-of", "--claimed", "--witness", "--quorum", "--org-key", "--cosignatures", "--as-known-at"}
    pos = [a for i, a in enumerate(argv) if not a.startswith("--") and (i == 0 or argv[i - 1] not in flags)]
    source = pos[0]
    as_json = "--json" in argv
    extra = _opt(argv, "--cosignatures", True)
    q = _opt(argv, "--quorum")
    wit = _opt(argv, "--witness", True) or None
    if "--all" in argv:
        b = load(source, None, extra)
        rs = [check(b, c, None, None, wit, int(q) if q is not None else None) for c in sorted(b["registrations"])]
        print(json.dumps(rs, indent=1) if as_json else "\n\n".join(render(r) for r in rs))
        if any(r["verdict"] == "REJECTED" for r in rs):
            return 1
        return 0 if all(r["verdict"] == "VERIFIED" for r in rs) else 3
    if len(pos) < 2:
        print("usage: registry_check.py SOURCE COMMITMENT [--as-of DATE] [--claimed DIGEST]", file=sys.stderr)
        return 2
    b = load(source, [pos[1]], extra)
    r = check(b, pos[1], _opt(argv, "--as-of"), _opt(argv, "--claimed"), wit,
              int(q) if q is not None else None, _opt(argv, "--org-key"), _opt(argv, "--as-known-at"))
    print(json.dumps(r, indent=1) if as_json else render(r))
    c = r.get("claimed")
    if r["verdict"] == "REJECTED" or (c is not None and not c["matches"] and not c.get("matched_when_decided")):
        return 1
    return 0 if r["verdict"] == "VERIFIED" else 3


if __name__ == "__main__":
    sys.exit(main())
