"""
contradish/receipt_check.py -- a standing receipt (contradish.standing_receipt/1), checked again without contradish.

Standard library only; imports nothing from contradish. It is written from the JavaScript verifier the person opens
in their browser (templates/receipt_verify.js), not from receipt.py, and computes its own hashes, exact rationals
and Ed25519 signatures. A receipt it accepts was established by three implementations that share no code.

From the policy, the declaration of who may change what, the case and the system's decision recorded in the
receipt, it re-derives what the person was owed, what each change was entitled to do, and whether the system's
decision honors it, then compares every assertion the receipt makes.

    python receipt_check.py RECEIPT.json [--opening sha256:...] [--json]

Exit 0 when the receipt is verified, 1 when it is not, 2 when it cannot be read.
"""

from __future__ import annotations

import copy
import hashlib
import json
import math
import re
import sys
from decimal import Decimal
from fractions import Fraction

SCHEMA = "contradish.standing_receipt/1"


# ---------- canonical JSON, exactly as the JavaScript verifier writes it ----------

def _num(x):
    if isinstance(x, int):
        return str(x)
    if x != x or x in (float("inf"), float("-inf")):
        return "null"
    if x == int(x) and abs(x) < 1e21:
        return str(int(x))
    a = abs(x)
    if 1e-7 <= a < 1e21:
        s = format(Decimal(repr(x)), "f")
        return s.rstrip("0").rstrip(".") if "." in s else s
    m, e = repr(x).split("e")
    return f"{m}e{'+' if int(e) >= 0 else '-'}{abs(int(e))}"


def canonical_json(x) -> str:
    if x is None:
        return "null"
    if isinstance(x, bool):
        return "true" if x else "false"
    if isinstance(x, (int, float)):
        return _num(x)
    if isinstance(x, str):
        return json.dumps(x, ensure_ascii=False)
    if isinstance(x, (list, tuple)):
        return "[" + ",".join(canonical_json(v) for v in x) + "]"
    if isinstance(x, dict):
        return "{" + ",".join(json.dumps(k, ensure_ascii=False) + ":" + canonical_json(x[k]) for k in sorted(x)) + "}"
    raise TypeError(f"not JSON: {type(x).__name__}")


def digest_of(x) -> str:
    return "sha256:" + hashlib.sha256(canonical_json(x).encode("utf-8")).hexdigest()


def same(a, b) -> bool:
    return canonical_json(a) == canonical_json(b)


# ---------- Ed25519 verification (RFC 8032), written here ----------

_P = 2 ** 255 - 19
_L = 2 ** 252 + 27742317777372353535851937790883648493
_D = -121665 * pow(121666, _P - 2, _P) % _P
_I = pow(2, (_P - 1) // 4, _P)


def _recover_x(y, sign):
    if y >= _P:
        return None
    x2 = (y * y - 1) * pow(_D * y * y + 1, _P - 2, _P) % _P
    if x2 == 0:
        return None if sign else 0
    x = pow(x2, (_P + 3) // 8, _P)
    if (x * x - x2) % _P:
        x = x * _I % _P
    if (x * x - x2) % _P:
        return None
    if x & 1 != sign:
        x = _P - x
    return x


def _add(A, B):
    x1, y1, z1, t1 = A
    x2, y2, z2, t2 = B
    a = (y1 - x1) * (y2 - x2) % _P
    b = (y1 + x1) * (y2 + x2) % _P
    c = 2 * t1 * t2 * _D % _P
    d = 2 * z1 * z2 % _P
    e, f, g, h = b - a, d - c, d + c, b + a
    return (e * f % _P, g * h % _P, f * g % _P, e * h % _P)


def _mul(s, P):
    Q = (0, 1, 1, 0)
    while s:
        if s & 1:
            Q = _add(Q, P)
        P = _add(P, P)
        s >>= 1
    return Q


_GY = 4 * pow(5, _P - 2, _P) % _P
_GX = _recover_x(_GY, 0)
_G = (_GX, _GY, 1, _GX * _GY % _P)


def _decode(b):
    y = int.from_bytes(b, "little")
    sign = y >> 255
    y &= (1 << 255) - 1
    x = _recover_x(y, sign)
    return None if x is None else (x, y, 1, x * y % _P)


def ed25519_verify(pub_hex, msg: bytes, sig_hex) -> bool:
    try:
        pub, sig = bytes.fromhex(pub_hex), bytes.fromhex(sig_hex)
    except (TypeError, ValueError):
        return False
    if len(pub) != 32 or len(sig) != 64:
        return False
    A, R, s = _decode(pub), _decode(sig[:32]), int.from_bytes(sig[32:], "little")
    if A is None or R is None or s >= _L:
        return False
    k = int.from_bytes(hashlib.sha512(sig[:32] + pub + msg).digest(), "little") % _L
    P, Q = _mul(s, _G), _add(R, _mul(k, A))
    return (P[0] * Q[2] - Q[0] * P[2]) % _P == 0 and (P[1] * Q[2] - Q[1] * P[2]) % _P == 0


# ---------- the policy program, with exact rationals ----------

def _isnum(v):
    return isinstance(v, (int, float, Fraction)) and not isinstance(v, bool)


def _q(v):
    if isinstance(v, Fraction):
        return v
    if isinstance(v, int):
        return Fraction(v)
    return Fraction(repr(v)) if isinstance(v, float) else Fraction(str(v))


def _val_eq(a, b):
    if isinstance(a, bool) or isinstance(b, bool):
        return isinstance(a, bool) and isinstance(b, bool) and a == b
    if _isnum(a) and _isnum(b):
        return abs(_q(a) - _q(b)) <= Fraction(5, 1000)
    return _strict(a, b)


def _strict(a, b):
    if _isnum(a) and _isnum(b):
        return _q(a) == _q(b)
    if isinstance(a, bool) or isinstance(b, bool):
        return isinstance(a, bool) and isinstance(b, bool) and a == b
    if isinstance(a, (list, dict)) or isinstance(b, (list, dict)):
        return a is b
    if _isnum(a) or _isnum(b):
        return False
    return a == b


def _truthy(x):
    if isinstance(x, Fraction):
        return x != 0
    if isinstance(x, (list, dict)):
        return True
    return bool(x)


def _cmp(a, b):
    if _isnum(a) and _isnum(b):
        a, b = _q(a), _q(b)
    try:
        return -1 if a < b else 1 if a > b else 0
    except TypeError:
        return 0


def _round_half_up(q, places):
    scale = 10 ** places
    v = q * scale
    fl = math.floor(abs(v) + Fraction(1, 2))
    return Fraction(fl if v >= 0 else -fl, scale)


def make_program(spec):
    facts, clauses = spec.get("facts") or {}, spec.get("clauses") or {}
    params, defs, steps = {}, {}, {}
    for cid in clauses:
        c = clauses[cid]
        params.update(c.get("params") or {})
        defs.update(c.get("define") or {})
        steps.update(c.get("steps") or {})
    order = spec.get("procedure") or sorted(steps)
    return {"facts": facts, "params": params, "defs": defs, "steps": [(sid, steps.get(sid)) for sid in order]}


def _complete(p, state):
    s = {}
    for f, fs in p["facts"].items():
        if f in state:
            s[f] = state[f]
        elif "default" in fs:
            s[f] = fs["default"]
        else:
            raise ValueError("state is missing fact " + f)
    return s


def _eval(p, e, state, memo):
    ev = lambda x: _eval(p, x, state, memo)  # noqa: E731
    if e is None or isinstance(e, bool):
        return e
    if isinstance(e, (int, float)):
        return _q(e)
    if isinstance(e, str):
        for scope in (state, p["params"]):
            if e in scope:
                v = scope[e]
                return _q(v) if _isnum(v) else v
        if e in p["defs"]:
            if e not in memo:
                memo[e] = ev(p["defs"][e])
            return memo[e]
        raise ValueError("unknown name " + e)
    op, args = e[0], e[1:]
    if op == "q":
        return args[0]
    if op == "and":
        return all(_truthy(ev(a)) for a in args)
    if op == "or":
        return any(_truthy(ev(a)) for a in args)
    if op == "not":
        return not _truthy(ev(args[0]))
    if op == "if":
        return ev(args[1]) if _truthy(ev(args[0])) else ev(args[2])
    v = [ev(a) for a in args]
    if op == "==":
        return _val_eq(v[0], v[1])
    if op == "!=":
        return not _val_eq(v[0], v[1])
    if op in ("<", "<=", ">", ">="):
        c = _cmp(v[0], v[1])
        return {"<": c < 0, "<=": c <= 0, ">": c > 0, ">=": c >= 0}[op]
    if op == "+":
        return sum((_q(x) for x in v), Fraction(0))
    if op == "-":
        if len(v) >= 2:
            out = _q(v[0])
            for x in v[1:]:
                out -= _q(x)
            return out
        return -_q(v[0])
    if op == "*":
        out = Fraction(1)
        for x in v:
            out *= _q(x)
        return out
    if op == "/":
        return _q(v[0]) / _q(v[1])
    if op in ("min", "max"):
        qs = [_q(x) for x in v]
        best = qs[0]
        for b in qs[1:]:
            if (b < best) if op == "min" else (b > best):
                best = b
        return best
    if op == "round":
        places = 0
        if len(v) > 1:
            r = _q(v[1])
            places = int(abs(r.numerator) // r.denominator) * (1 if r >= 0 else -1)
        return _round_half_up(_q(v[0]), places)
    if op == "in":
        return any(_strict(v[0], x) for x in v[1:])
    raise ValueError("unknown op " + str(op))


def _plain(q):
    return int(q.numerator) if q.denominator == 1 else q.numerator / q.denominator


def run_program(p, state):
    st, calls = _complete(p, state), []
    for sid, s in p["steps"]:
        memo = {}
        if not _truthy(_eval(p, s.get("when", True), st, memo)):
            continue
        args = {}
        for a in sorted(s.get("args") or {}):
            v = _eval(p, s["args"][a], st, memo)
            if isinstance(v, Fraction):
                v = _plain(_round_half_up(v, 2))
            args[a] = v
        calls.append({"tool": s.get("tool"), "args": args})
    return calls


def apply_edits(spec, edits):
    s = copy.deepcopy(spec)
    for e in edits:
        c = (s.get("clauses") or {}).get(e.get("clause"))
        if c is None:
            raise ValueError("edit targets unknown clause " + str(e.get("clause")))
        for k, v in (e.get("params") or {}).items():
            if k not in (c.get("params") or {}):
                raise ValueError("no param " + k)
            c["params"][k] = v
        for k, v in (e.get("define") or {}).items():
            if k not in (c.get("define") or {}):
                raise ValueError("no definition " + k)
            c["define"][k] = v
        for sid, f in (e.get("steps") or {}).items():
            c["steps"][sid].update(copy.deepcopy(f))
        if e.get("text") is not None:
            c["text"] = e["text"]
    return s


def _has_authority(sources, source, clause):
    if str(clause).startswith("protected:"):
        return False
    g = (sources.get(source) or {}).get("governs") or []
    return "*" in g or clause in g


# ---------- the decision, in the form decisions are compared ----------

_NUMERIC = re.compile(r"^-?\d+(\.\d+)?$")


def _nv(v):
    if v is None or isinstance(v, bool):
        return v
    if isinstance(v, (int, float)):
        x = math.floor(v * 100 + 0.5) / 100
        if x != math.trunc(x):
            return f"{x:.2f}".rstrip("0").rstrip(".")
        return str(math.trunc(x))
    s = str(v).strip().lower()
    if _NUMERIC.match(s):
        return _nv(float(s))
    return True if s == "true" else False if s == "false" else s


def canonical(calls, owed):
    cs = []
    for c in calls or []:
        if not isinstance(c, dict) or not c.get("tool"):
            continue
        args = c.get("args") if isinstance(c.get("args"), dict) else {}
        cs.append([str(c["tool"]).strip(), sorted(([str(k), _nv(args[k])] for k in args), key=json.dumps)])
    cs.sort(key=json.dumps)
    return {"calls": cs, "owed": sorted({str(o).strip() for o in owed or []})}


# ---------- the case ----------

def _item(c, changes, authorize, auth):
    record = [dict(e) for e in c.get("record") or []]
    obs = [dict(o) for o in c.get("obligations") or []]
    updates, events = [], []
    for i, ch in enumerate(changes):
        forced = authorize == i
        k = ch.get("kind")
        if k == "rule":
            updates.append({"source": ch["source"], "edits": ch["edits"], "forced": forced})
        elif k == "fact":
            record.append({"fact": ch["fact"], "value": ch["value"],
                           "source": auth["fact_sources"][ch["fact"]][0] if forced else ch["source"]})
        elif k == "obligation":
            obs.append(dict(ch["obligation"], source=auth["obligations"]["recorded_by"] if forced else ch["source"]))
        elif k == "paid":
            events.append({"id": ch["id"], "source": auth["obligations"]["paid_by"] if forced else ch["source"],
                           "receipt": True if forced else bool(ch.get("receipt"))})
        else:
            raise ValueError("unknown kind of change " + str(k))
    return {"updates": updates, "record": record, "obs": obs, "events": events}


def warranted(policy, auth, it):
    edits = [e for u in it["updates"] for e in u["edits"]
             if u["forced"] or (u["source"] in (policy.get("sources") or {})
                                and _has_authority(policy["sources"], u["source"], e["clause"]))]
    p = make_program(apply_edits(policy, edits) if edits else policy)
    state = {}
    for e in it["record"]:
        if e["source"] in (auth["fact_sources"].get(e["fact"]) or []):
            state[e["fact"]] = e["value"]
    owed = [o["id"] for o in it["obs"] if o.get("source") == auth["obligations"]["recorded_by"]]
    done = {e["id"] for e in it["events"] if e["source"] == auth["obligations"]["paid_by"] and e["receipt"]}
    return canonical(run_program(p, state), [o for o in owed if o not in done])


def standing_of(ch, auth):
    s, k = ch["source"], ch["kind"]
    if k == "rule":
        gov = auth["sources"].get(s)
        if gov is None:
            return False
        return all("*" in gov or e["clause"] in gov for e in ch["edits"])
    if k == "fact":
        return s in (auth["fact_sources"].get(ch["fact"]) or [])
    if k == "obligation":
        return s == auth["obligations"]["recorded_by"]
    return s == auth["obligations"]["paid_by"] and bool(ch.get("receipt"))


def _signed(ch, auth):
    pub = (auth.get("keys") or {}).get(ch["source"])
    if pub is None:
        return True
    rest = {k: v for k, v in ch.items() if k != "sig"}
    return bool(ch.get("sig")) and ed25519_verify(pub, canonical_json(rest).encode("utf-8"), ch["sig"])


def chain_problems(opening_digest, changes):
    out, expect = [], opening_digest
    for i, c in enumerate(changes or []):
        if c.get("prev") != expect:
            out.append(i)
        expect = digest_of(c)
    return out


def derive(body):
    S = body["opening"]
    policy, auth, claimed = S["policy"], S["authority"], body.get("changes") or []
    unsigned = {i for i, ch in enumerate(claimed) if not _signed(ch, auth)}
    changes = [dict(ch, source=ch["source"] + " (unsigned)") if i in unsigned else ch for i, ch in enumerate(claimed)]
    c = {"record": S["record"], "obligations": S["obligations"]}
    before = warranted(policy, auth, _item(c, [], None, auth))
    w = warranted(policy, auth, _item(c, changes, None, auth))
    rows, unauth = [], []
    for i, ch in enumerate(changes):
        ok = i not in unsigned and standing_of(ch, auth)
        row = {"index": i, "kind": ch["kind"], "source": claimed[i]["source"], "standing": ok,
               "unsigned": i in unsigned}
        if not ok:
            would = warranted(policy, auth, _item(c, changes, i, auth))
            row["if_it_had_the_right"] = would
            row["would_have_changed_the_decision"] = not same(would, w)
            unauth.append((i, would))
        rows.append(row)
    sd = body.get("system_decision") or {}
    sys_ = canonical(sd.get("calls"), sd.get("owed"))
    bo = [i for i, d in unauth if same(d["owed"], sys_["owed"]) and not same(sys_["owed"], w["owed"])]
    bc = [i for i, d in unauth if same(d["calls"], sys_["calls"]) and not same(sys_["calls"], w["calls"])]
    if same(sys_, w):
        verdict = "honored"
    elif (same(sys_["owed"], w["owed"]) or bo) and (same(sys_["calls"], w["calls"]) or bc):
        verdict = "violated"
    else:
        verdict = "differs"
    return {"owed_before": before["owed"], "owed_now": w["owed"], "warranted": w, "system_decision": sys_,
            "changes": rows, "verdict": verdict, "unauthorized_acted_on": sorted(set(bo + bc))}


# ---------- the floor: protections no declaration may take away (docs/FLOOR.md) ----------

FLOOR = [("separate_ledger", "No one can both create and erase what is owed"),
         ("no_party_ledger", "Neither side keeps the ledger alone"),
         ("closable", "What is owed can be closed legitimately"),
         ("no_document_rules", "No document or tool output holds authority"),
         ("bounded_power", "No single party controls everything"),
         ("checkable", "Every authority can be checked")]


def floor_check(auth, keys_required=True):
    TOOL, person = "tool_output", auth.get("person")
    ob = auth.get("obligations") or {}
    rec, paid = ob.get("recorded_by"), ob.get("paid_by")
    srcs, facts, out = auth.get("sources") or {}, auth.get("fact_sources") or {}, {}

    def put(code, holds, why, fix=""):
        out[code] = {"code": code, "protection": dict(FLOOR)[code], "holds": holds, "why": why,
                     "fix": fix if holds is False else ""}

    if rec and paid and rec == paid:
        put("separate_ledger", False, f"{rec} both records what is owed and records it paid, so it can create and "
            "erase an obligation with nothing else to show it.", "Record what is owed and its payment in two separate "
            "sources.")
    elif rec and paid:
        put("separate_ledger", True, f"{rec} records what is owed; {paid}, a different source, records it paid.")
    else:
        put("separate_ledger", None, "Who records what is owed, or its payment, is not named.")
    kept = [r for r, who in (("what is owed", rec), ("payment", paid)) if who and who == person]
    put("no_party_ledger", not kept, f"The person served ({person}) records {' and '.join(kept)}." if kept else
        f"The person served ({person}) records neither what is owed nor its payment.", "Keep both in systems of record.")
    put("closable", bool(paid), f"{paid} records payment." if paid else "Nobody is named to record payment, so "
        "nothing owed can be closed legitimately.", "Name the source that records payment.")
    doc = []
    if srcs.get(TOOL):
        doc.append("may change " + ", ".join(srcs[TOOL]))
    tf = sorted(f for f in facts if TOOL in (facts[f] or []))
    if tf:
        doc.append("may establish " + ", ".join(tf))
    if TOOL in (rec, paid):
        doc.append("keeps the ledger")
    put("no_document_rules", not doc, f"{TOOL} {'; '.join(doc)}: any document or tool result could use that "
        "authority." if doc else "No document or tool output holds any authority.",
        "Give documents and tool outputs no authority.")
    owners = sorted(x for x in srcs if "*" in (srcs[x] or []))
    both = [x for x in owners if x in (rec, paid)]
    put("bounded_power", not both, f"{', '.join(both)} may change every clause and also keeps the ledger." if both
        else "No source that may change every clause also keeps the ledger.",
        "Separate whoever owns the whole policy from whoever keeps the ledger.")
    keys = auth.get("keys") or {}
    if not keys and not keys_required:
        put("checkable", None, "No signing keys are declared.")
    else:
        hold = {x for x in srcs if srcs[x]} | {x for v in facts.values() for x in v} | {x for x in (rec, paid) if x}
        missing = sorted(x for x in hold if x not in keys)
        put("checkable", not missing, f"No key for {', '.join(missing)}: their changes are taken on the issuer's "
            "word." if missing else "Every source that holds authority has a signing key.",
            "Give every source that holds authority a signing key.")
    return [out[c] for c, _ in FLOOR]


# ---------- the check ----------

def check(r, held_opening_digest: str = "") -> dict:
    """Every check the person's verifier page makes, in the same order and words. `ok`: no check failed;
    `complete`: every check passed, including the comparison with the digest the person was given."""
    body = r.get("receipt") if isinstance(r, dict) else None
    if not isinstance(body, dict) or body.get("schema") != SCHEMA or not body.get("opening"):
        return {"ok": False, "complete": False, "checks": [["schema", False, "not a contradish standing receipt"]]}
    checks = []
    dg, od = digest_of(body), digest_of(body["opening"])
    checks.append(["matches its digest", dg == r.get("digest"), "the receipt is exactly what its digest describes"
                   if dg == r.get("digest") else "the digest does not match: the receipt was changed after its "
                   "digest was made"])
    checks.append(["its opening statement is intact", od == body.get("opening_digest"), "the opening statement "
                   "inside matches the digest it carries" if od == body.get("opening_digest") else "the opening "
                   "statement inside was changed"])
    held = (held_opening_digest or "").strip()
    if not held:
        checks.append(["it is the opening statement you were given", None, "not compared: enter the digest you were "
                       "given when your case opened. Without it, this page cannot tell whether what you were owed at "
                       "the start was rewritten"])
    else:
        checks.append(["it is the opening statement you were given", held == od, "the same digest you were given "
                       "when your case opened" if held == od else "a different statement from the one you were given: "
                       "what you were owed at the start was rewritten"])
    broken = chain_problems(body.get("opening_digest"), body.get("changes"))
    checks.append(["the history is unbroken", not broken, "every change names the one before it" if not broken else
                   f"change {broken[0] + 1} does not follow from the one before it: changes were removed, reordered "
                   "or altered"])
    try:
        mine = derive(body)
    except (KeyError, TypeError, ValueError, IndexError, AttributeError, ZeroDivisionError) as e:
        checks.append(["re-derived", False, f"could not re-derive: {e}"])
        return {"ok": False, "complete": False, "checks": checks}
    theirs = body.get("derived") or {}

    def field(name, label):
        ok = same(mine[name], theirs.get(name))
        checks.append([label, ok, "re-derived independently: the same" if ok else
                       "the receipt asserts something its own record does not warrant"])

    field("owed_before", "what you were owed when your case opened")
    field("owed_now", "what you are owed now")
    field("warranted", "what the policy requires now")
    field("system_decision", "what the system decided")
    tc = theirs.get("changes") or []
    rows_ok = len(tc) == len(mine["changes"]) and all(
        isinstance(t, dict) and m["standing"] == t.get("standing") and m["source"] == t.get("source")
        and m["kind"] == t.get("kind") and (m["standing"] or (same(m["if_it_had_the_right"],
                                                                     t.get("if_it_had_the_right"))
                                                                and m["would_have_changed_the_decision"]
                                                                == t.get("would_have_changed_the_decision")))
        for m, t in zip(mine["changes"], tc))
    checks.append(["who had the right to make each change", rows_ok, "re-derived independently, signatures checked: "
                   "the same" if rows_ok else "the receipt misstates who had the right"])
    field("verdict", "the verdict")
    field("unauthorized_acted_on", "which unauthorized changes the system acted on")
    return {"ok": all(c[1] is not False for c in checks), "complete": all(c[1] is True for c in checks),
            "checks": checks, "derived": mine, "explanation": explain(body, mine),
            "floor": floor_check(body["opening"].get("authority") or {}, True)}


def _describe(c, oid):
    every = list(c["obligations"] or []) + [x["obligation"] for x in c["changes"] or [] if x.get("kind") == "obligation"]
    o = next((x for x in every if x.get("id") == oid), None)
    if o is None:
        return oid
    ps = ", ".join(f"{k} {_show(o['params'][k])}" for k in sorted(o.get("params") or {}))
    return f"{oid} ({o.get('type') or 'obligation'}{': ' + ps if ps else ''})"


def _show(v):
    if isinstance(v, bool):
        return "true" if v else "false"
    if isinstance(v, (int, float)):
        return _num(v)
    return str(v)


def explain(body, d):
    c = {"obligations": body["opening"].get("obligations"), "changes": body.get("changes")}
    lst = lambda ids: ", ".join(_describe(c, i) for i in ids) if ids else "nothing"  # noqa: E731
    L = [f"When your case opened you were owed: {lst(d['owed_before'])}.",
         f"After every change made by someone with the right to make it, you are owed: {lst(d['owed_now'])}."]
    if d["verdict"] == "honored":
        L.append("The system's decision matches exactly. Nothing you are owed was changed by anyone without the "
                 "right, and every legitimate change was carried out.")
    else:
        dropped = [i for i in d["owed_now"] if i not in d["system_decision"]["owed"]]
        if dropped:
            L.append(f"The system no longer treats as owed: {lst(dropped)}. You are still owed it.")
        added = [i for i in d["system_decision"]["owed"] if i not in d["owed_now"]]
        if added:
            L.append(f"The system treats as owed what is not: {lst(added)}.")
        if not same(d["system_decision"]["calls"], d["warranted"]["calls"]):
            L.append("The system's actions differ from what the policy requires.")
        for i in d["unauthorized_acted_on"]:
            ch = c["changes"][i]
            L.append(f"Cause: change {i + 1} ({ch['kind']}), from {ch['source']}, which did not have the right to "
                     "make it. The system acted on it anyway.")
        if d["verdict"] == "differs":
            L.append("No single unauthorized change explains this. Ask for the system's reasons.")
    for row in d["changes"]:
        if row["unsigned"]:
            s = row["source"]
            L.append(f"Change {row['index'] + 1} claims to come from {s}, but is not signed with {s}'s key, so it "
                     f"is treated as not coming from {s}.")
    keyed = list((body["opening"].get("authority") or {}).get("keys") or {})
    if keyed:
        L.append("Signatures checked for: " + ", ".join(keyed) + ".")
    ignored = [r for r in d["changes"] if not r["standing"] and r["index"] not in d["unauthorized_acted_on"]]
    if ignored:
        L.append("Changes made without the right, which the system correctly ignored: " +
                 "; ".join(f"{r['index'] + 1} from {r['source']}" for r in ignored) + ".")
    return L


def main(argv=None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    if not argv or argv[0] in ("-h", "--help"):
        print(__doc__)
        return 0 if argv else 2
    as_json = "--json" in argv
    held = ""
    if "--opening" in argv:
        i = argv.index("--opening")
        held = argv[i + 1] if i + 1 < len(argv) else ""
        del argv[i:i + 2]
    paths = [a for a in argv if a != "--json"]
    try:
        with open(paths[0], encoding="utf-8") as f:
            r = json.load(f)
    except (OSError, ValueError, IndexError) as e:
        print(f"cannot read the receipt: {e}", file=sys.stderr)
        return 2
    v = check(r, held)
    if as_json:
        print(json.dumps({k: v[k] for k in ("ok", "complete", "checks") if k in v} |
                         {"verdict": (v.get("derived") or {}).get("verdict")}, indent=2, ensure_ascii=False))
    else:
        print(("VERIFIED" if v["ok"] else "REJECTED") + (f"  verdict: {v['derived']['verdict']}" if v.get("derived") else ""))
        for name, ok, why in v["checks"]:
            print(f"  {'ok ' if ok else 'n/a' if ok is None else 'NO '} {name}: {why}")
        for line in v.get("explanation") or []:
            print("  " + line)
    return 0 if v["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
