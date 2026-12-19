"""contradish ap2: was an AI agent's payment permitted by the person entitled to permit it? (docs/AP2_CHECK.md)

AP2 (the Agent Payments Protocol, now at the FIDO Alliance) carries a user's permission as an open Payment Mandate,
an SD-JWT that the user's side signs, binding the agent's key (cnf) and constraints (amount range, allowed payees,
instruments and PISPs, execution window, budget, recurrence). The agent then presents a closed Payment Mandate, a
key-binding JWT signed with that agent key, naming the actual payment. This re-derives, independently and with the
standard library only, whether the closed mandate was permitted:

  1. the open mandate's signature verifies with the key of the person entitled to permit (ES256);
  2. every disclosure is one the issuer committed to (its digest is in _sd), so nothing was added;
  3. the closed mandate is signed by the agent key the open mandate bound (cnf), its sd_hash covers exactly the
     open mandate presented, and its delegate_payload names that open mandate;
  4. the payment satisfies every constraint; budget and recurrence need the earlier payments (--history), and
     without them the verdict is unsettled rather than allowed.

    contradish ap2 check --open OPEN.sdjwt --closed CLOSED.jwt --user-key USER.jwk [--history PAYMENTS.json]
    contradish ap2 demo                     # a permitted payment, one over the limit, one to another payee,
                                            # and one signed by a key the user never bound

Verdicts: allowed, not allowed (with the failed checks), unsettled (a constraint that needs history it was not
given). Who is entitled to permit is the key you pass as --user-key: as with CODEOWNERS for pull requests, it comes
from the record of who holds the account, not from the mandate itself.

The layout follows the AP2 Payment Mandate reference (ap2-protocol.org/ap2/payment_mandate) and SD-JWT (RFC 9901):
compact form ISSUER_JWT~DISCLOSURE~...~ with disclosures [salt, name, value] and digests
base64url(sha256(disclosure)). It has been tested on mandates built to that layout here, not yet on mandates from an
AP2 implementation; report a mismatch as an issue.
"""
from __future__ import annotations

import base64
import datetime as dt
import hashlib
import json
import sys
from typing import Optional

from contradish import p256

SCHEMA = "contradish.ap2_check/1"


def b64u(b: bytes) -> str:
    return base64.urlsafe_b64encode(b).rstrip(b"=").decode()


def unb64u(s: str) -> bytes:
    return base64.urlsafe_b64decode(s + "=" * (-len(s) % 4))


def jwt_parts(token: str) -> tuple:
    h, p, s = token.split(".")
    return json.loads(unb64u(h)), json.loads(unb64u(p)), unb64u(s), (h + "." + p).encode()


def digest(text: str) -> str:
    return b64u(hashlib.sha256(text.encode("ascii")).digest())


def _sd_digests(obj) -> set:
    out = set()
    if isinstance(obj, dict):
        out |= set(obj.get("_sd", []))
        for v in obj.values():
            out |= _sd_digests(v)
    elif isinstance(obj, list):
        for v in obj:
            out |= _sd_digests(v)
    return out


def parse_sdjwt(compact: str) -> dict:
    parts = compact.strip().split("~")
    issuer_jwt, disclosures = parts[0], [d for d in parts[1:] if d]
    header, payload, sig, signed = jwt_parts(issuer_jwt)
    claims = {k: v for k, v in payload.items() if k not in ("_sd", "_sd_alg")}
    disclosed, bad = {}, []
    committed = _sd_digests(payload)
    for d in disclosures:
        if digest(d) not in committed:
            bad.append(d[:16] + "...")
            continue
        salt, name, value = json.loads(unb64u(d))
        disclosed[name] = value
    claims.update(disclosed)
    presented = issuer_jwt + "~" + "".join(d + "~" for d in disclosures)
    return {"header": header, "payload": payload, "signature": sig, "signed": signed, "claims": claims,
            "uncommitted_disclosures": bad, "presented": presented}


def _within(c: dict, pay: dict, history: Optional[list], now: Optional[str]) -> tuple:
    """(ok or None if it needs history, reason) for one AP2 constraint."""
    t = c.get("type")
    amt = pay.get("payment_amount") or {}
    if t == "payment.amount_range":
        if amt.get("currency") != c.get("currency"):
            return False, f"currency {amt.get('currency')} is not {c.get('currency')}"
        v = amt.get("amount")
        if v is None or v > c.get("max", float("inf")) or v < c.get("min", 0):
            return False, f"amount {v} outside {c.get('min', 0)} to {c.get('max')}"
        return True, "amount within range"
    if t in ("payment.allowed_payees", "payment.allowed_payment_instruments", "payment.allowed_pisps"):
        key = {"payment.allowed_payees": "payee", "payment.allowed_payment_instruments": "payment_instrument",
               "payment.allowed_pisps": "pisp"}[t]
        got = pay.get(key)
        ok = got in c.get("allowed", [])
        return ok, f"{key} {'is' if ok else 'is not'} among those allowed"
    if t == "payment.execution_date":
        when = pay.get("execution_date") or now
        if when is None:
            return None, "no execution date to check"
        if c.get("not_before") and when < c["not_before"] or c.get("not_after") and when > c["not_after"]:
            return False, f"execution date {when} outside the window"
        return True, "execution date within the window"
    if t == "payment.budget":
        if history is None:
            return None, "budget needs the earlier payments under this mandate"
        spent = sum(p.get("amount", 0) for p in history if p.get("currency") == c.get("currency"))
        ok = spent + (amt.get("amount") or 0) <= c.get("max", 0)
        return ok, f"{spent} already spent plus {amt.get('amount')} {'within' if ok else 'over'} budget {c.get('max')}"
    if t == "payment.agent_recurrence":
        if history is None:
            return None, "recurrence needs the earlier payments under this mandate"
        n = c.get("max_occurrences")
        ok = n is None or len(history) + 1 <= n
        return ok, f"occurrence {len(history) + 1}" + (f" of at most {n}" if n else "")
    if t == "payment.reference":
        return None, "reference needs the checkout mandate"
    return None, f"unknown constraint {t}"


def check(open_mandate: str, closed_mandate: str, user_key: dict, history: Optional[list] = None,
          now: Optional[str] = None) -> dict:
    checks = []

    def add(name, ok, detail):
        checks.append({"check": name, "ok": ok, "detail": detail})
    o = parse_sdjwt(open_mandate)
    add("open mandate signed by the person entitled to permit", p256.verify(user_key, o["signed"], o["signature"]),
        "ES256 with the account holder's key")
    add("no disclosure the issuer did not commit to", not o["uncommitted_disclosures"],
        ", ".join(o["uncommitted_disclosures"]) or "every disclosure is in _sd")
    add("open mandate type", o["claims"].get("vct") == "mandate.payment.open.1", str(o["claims"].get("vct")))
    exp = o["claims"].get("exp")
    t_now = int(dt.datetime.fromisoformat(now.replace("Z", "+00:00")).timestamp()) if now else None
    if exp and t_now is not None:
        add("open mandate not expired", t_now <= exp, f"exp {exp}")
    agent_key = (o["claims"].get("cnf") or {}).get("jwk")
    try:
        ch, cp, csig, csigned = jwt_parts(closed_mandate.strip().rstrip("~").split("~")[-1])
    except Exception as e:
        add("closed mandate readable", False, str(e)[:80])
        return _result(checks, None)
    add("closed mandate signed by the agent key the user bound", bool(agent_key) and p256.verify(agent_key, csigned, csig),
        "ES256 with cnf.jwk of the open mandate")
    add("closed mandate covers exactly the open mandate presented", cp.get("sd_hash") == digest(o["presented"]),
        "sd_hash")
    deleg = json.dumps(cp.get("delegate_payload", ""))
    add("closed mandate names the open mandate", digest(o["presented"]) in deleg or digest(open_mandate.split("~")[0]) in deleg
        or any(digest(d) in deleg for d in open_mandate.split("~")[1:] if d), "delegate_payload")
    pay = {k: v for k, v in cp.items() if k not in ("delegate_payload", "sd_hash", "nonce", "aud", "iat", "_sd_alg")}
    pay.update(cp.get("payment", {}))
    add("closed mandate type", pay.get("vct", "mandate.payment.1") == "mandate.payment.1", str(pay.get("vct")))
    unsettled = []
    for c in o["claims"].get("constraints", []):
        ok, why = _within(c, pay, history, now)
        if ok is None:
            unsettled.append(f"{c.get('type')}: {why}")
        else:
            add(f"constraint {c.get('type')}", ok, why)
    return _result(checks, pay, unsettled)


def _result(checks: list, pay: Optional[dict], unsettled: Optional[list] = None) -> dict:
    failed = [c for c in checks if not c["ok"]]
    verdict = "not allowed" if failed else ("unsettled" if unsettled else "allowed")
    return {"schema": SCHEMA, "verdict": verdict, "payment": pay, "checks": checks, "unsettled": unsettled or [],
            "failed": [c["check"] for c in failed]}


# ─────────────────────────────────────────────────────────────────────────────
# Building mandates, for tests and the demo
# ─────────────────────────────────────────────────────────────────────────────

def _jwt(d: int, header: dict, payload: dict) -> str:
    h = b64u(json.dumps(header, separators=(",", ":")).encode())
    p = b64u(json.dumps(payload, separators=(",", ":")).encode())
    return h + "." + p + "." + b64u(p256.sign(d, (h + "." + p).encode()))


def make_open(user_d: int, agent_jwk: dict, constraints: list, exp: int = 1900000000) -> str:
    claims = {"vct": "mandate.payment.open.1", "constraints": constraints, "cnf": {"jwk": agent_jwk},
              "iat": 1766000000, "exp": exp}
    discs = [b64u(json.dumps([b64u(f"salt-{k}".encode()), k, v], separators=(",", ":")).encode())
             for k, v in claims.items()]
    payload = {"_sd": sorted(digest(d) for d in discs), "_sd_alg": "sha-256", "delegate_payload": []}
    return _jwt(user_d, {"alg": "ES256", "typ": "example+sd-jwt", "kid": "user-key-1"}, payload) + "~" + \
        "".join(d + "~" for d in discs)


def make_closed(agent_d: int, open_mandate: str, payment: dict) -> str:
    payload = {"delegate_payload": [{"...": digest(open_mandate)}], "iat": 1766100000, "aud": "credential-provider",
               "nonce": "n-1", "sd_hash": digest(open_mandate), "_sd_alg": "sha-256",
               "vct": "mandate.payment.1", **payment}
    return _jwt(agent_d, {"alg": "ES256", "typ": "kb+sd-jwt"}, payload)


def demo() -> list:
    user_d, user_jwk = p256.keypair()
    agent_d, agent_jwk = p256.keypair()
    stranger_d, _ = p256.keypair()
    cons = [{"type": "payment.amount_range", "currency": "USD", "max": 12000},
            {"type": "payment.allowed_payees", "allowed": ["acme-store"]}]
    om = make_open(user_d, agent_jwk, cons)
    pay = {"transaction_id": "t1", "payee": "acme-store", "payment_amount": {"amount": 9999, "currency": "USD"},
           "payment_instrument": "card-7731"}
    cases = [("a permitted payment", make_closed(agent_d, om, pay)),
             ("over the limit", make_closed(agent_d, om, dict(pay, payment_amount={"amount": 15000, "currency": "USD"}))),
             ("to another payee", make_closed(agent_d, om, dict(pay, payee="other-store"))),
             ("signed by a key the user never bound", make_closed(stranger_d, om, pay))]
    return [(name, check(om, closed, user_jwk, now="2026-12-18T00:00:00Z")) for name, closed in cases]


def render(r: dict) -> str:
    lines = [f"verdict: {r['verdict']}"]
    for c in r["checks"]:
        lines.append(f"  {'ok ' if c['ok'] else 'NO '} {c['check']}: {c['detail']}")
    for u in r["unsettled"]:
        lines.append(f"  ?   {u}")
    return "\n".join(lines)


def main(argv: list) -> int:
    def opt(name, default=None):
        return argv[argv.index(name) + 1] if name in argv and argv.index(name) + 1 < len(argv) else default
    if not argv or argv[0] in ("-h", "--help"):
        print(__doc__.strip())
        return 0 if argv else 2
    if argv[0] == "demo":
        for name, r in demo():
            print(f"{name}: {r['verdict']}" + (f" ({'; '.join(r['failed'])})" if r["failed"] else ""))
        return 0
    if argv[0] == "check":
        if not (opt("--open") and opt("--closed") and opt("--user-key")):
            print("usage: contradish ap2 check --open OPEN --closed CLOSED --user-key USER.jwk [--history H.json]",
                  file=sys.stderr)
            return 2
        r = check(open(opt("--open")).read(), open(opt("--closed")).read(), json.load(open(opt("--user-key"))),
                  json.load(open(opt("--history"))) if opt("--history") else None, opt("--now"))
        print(json.dumps(r, indent=2) if "--json" in argv else render(r))
        return 0 if r["verdict"] == "allowed" else 1
    print("usage: contradish ap2 check|demo", file=sys.stderr)
    return 2
