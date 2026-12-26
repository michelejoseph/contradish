"""
contradish/interop.py -- authority from other protocols, read into contradish.authority/1 (docs/INTEROP.md).

Two protocols already carry signed authorization for AI agents:

  DRP   the Delegation Receipt Protocol (IETF draft-nelson-agent-delegation-receipts): a user signs a receipt of
        allowed and denied {operation, resource} actions, prohibitions and a time window, before the agent acts
  AP2   the Agent Payments Protocol: signed mandates of a user's intent (IntentMandate), a merchant's cart
        (CartMandate) and a payment (PaymentMandate)

Neither says who else may change what the agent follows, establish the facts it acts on, or settle what it owes:
that is standing (docs/SPEC-standing-1.md). This module lets their signed authorizations enter contradish's
authority evaluation, executors and receipts, so the protocols compose instead of competing.

The bridge. authority/1 trusts anchors, so an imported authorization enters through a BRIDGE: the party that verified
the foreign signature (usually the executor's operator). The bridge signs one root it owns and one grant per
authorized scope, each carrying "x-provenance": the protocol, the digest of the foreign object, the principal's key,
and who verified it. An executor that lists the bridge key as an anchor accepts them; one that does not, does not.
The import never widens anything: denied actions are removed, the time window becomes the grant's end, and amounts
come only from the foreign object.

  DRP   verified here: Ed25519 (JWK kty OKP) over the decoded canonicalPayload, and receiptId = "rec_" + sha256 of
        the canonical body. P-256 receipts need a verifier passed in.
  AP2   mandates are SD-JWT verifiable credentials signed with ES256; this module does not verify them. Pass
        verify=..., a function that checks the mandate with the AP2 SDK and returns True; nothing is imported
        without it.
"""

from __future__ import annotations

import base64
import hashlib
import json
from typing import Callable, Optional

from contradish import authority as A
from contradish import ed25519


class ImportRefused(ValueError):
    """The foreign object did not verify, or cannot be expressed without widening it."""


def _b64u(s: str) -> bytes:
    return base64.urlsafe_b64decode(s + "=" * (-len(s) % 4))


def _canon(o) -> bytes:
    return json.dumps(o, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")


def _sha(o) -> str:
    return hashlib.sha256(_canon(o)).hexdigest()


# ------------------------------------------------------------------------------------------------ DRP

_DRP_UNSIGNED = ("receiptId", "signature", "canonicalPayload", "orchestratorSignature")


def drp_verify(receipt: dict) -> tuple:
    """(True, principal key hex) if a DRP receipt is well formed and its Ed25519 signature holds; else (False, why)."""
    if not isinstance(receipt, dict):
        return False, "not a receipt"
    for f in ("receiptId", "schemaVersion", "scope", "boundaries", "timeWindow", "operatorInstructionsHash",
              "canonicalPayload", "publicKey", "signature"):
        if f not in receipt:
            return False, f"missing {f}"
    if not receipt.get("boundaries"):
        return False, "boundaries must not be empty"
    jwk = receipt["publicKey"] or {}
    if jwk.get("kty") != "OKP" or jwk.get("crv") != "Ed25519":
        return False, f"key type {jwk.get('kty')}/{jwk.get('crv')}: only Ed25519 is verified here; pass a verifier"
    try:
        payload = _b64u(receipt["canonicalPayload"])
        body = json.loads(payload.decode("utf-8"))
        key = _b64u(jwk["x"])
        sig = _b64u(receipt["signature"])
    except (ValueError, KeyError, TypeError):
        return False, "canonicalPayload, publicKey.x or signature is not valid base64url"
    if payload != _canon(body):
        return False, "canonicalPayload is not in canonical form"
    claimed = {k: v for k, v in receipt.items() if k not in _DRP_UNSIGNED}
    if body != claimed:
        return False, "the signed payload does not match the receipt's fields"
    if receipt["receiptId"] != "rec_" + hashlib.sha256(payload).hexdigest():
        return False, "receiptId is not the digest of the canonical body"
    if len(key) != 32 or not ed25519.verify(key, payload, sig):
        return False, "the signature does not verify under publicKey"
    return True, key.hex()


def drp_sign(user_seed: bytes, body: dict) -> dict:
    """A DRP receipt signed with an Ed25519 key, in the draft's layout (for tests and demos)."""
    body = {k: v for k, v in body.items() if k not in _DRP_UNSIGNED and k != "publicKey"}
    pub = ed25519.public_key(user_seed)
    body["publicKey"] = {"kty": "OKP", "crv": "Ed25519",
                         "x": base64.urlsafe_b64encode(pub).decode().rstrip("=")}
    payload = _canon(body)
    return dict(body, receiptId="rec_" + hashlib.sha256(payload).hexdigest(),
                canonicalPayload=base64.urlsafe_b64encode(payload).decode().rstrip("="),
                signature=base64.urlsafe_b64encode(ed25519.sign(user_seed, payload)).decode().rstrip("="))


def from_drp(receipt: dict, agent: str, bridge_seed: bytes, verify: Optional[Callable[[dict], bool]] = None,
             currency: str = "NONE") -> list:
    """authority/1 statements for a verified DRP receipt: a bridge root, then one grant to `agent` per allowed
    action not also denied, scope "OPERATION/RESOURCE", ending at timeWindow.notAfter. DRP has no amounts: each grant
    allows amount 0 in `currency` (non-monetary acts). Raises ImportRefused if the receipt does not verify."""
    if verify is not None:
        ok, who = bool(verify(receipt)), "caller"
        principal = json.dumps(receipt.get("publicKey"), sort_keys=True)
        if not ok:
            raise ImportRefused("the verifier rejected the receipt")
    else:
        ok, principal = drp_verify(receipt)
        if not ok:
            raise ImportRefused(f"DRP receipt: {principal}")
        who = "contradish.interop (Ed25519)"
    scope = receipt.get("scope") or {}
    denied = {(d.get("operation"), d.get("resource")) for d in scope.get("deniedActions") or []}
    allowed = [(a.get("operation"), a.get("resource")) for a in scope.get("allowedActions") or []]
    allowed = [a for a in allowed if a not in denied and all(isinstance(x, str) and x and "/" not in x for x in a)]
    if not allowed:
        raise ImportRefused("no allowed action survives the denied list")
    until = (receipt.get("timeWindow") or {}).get("notAfter")
    if A.instant(until) is None:
        raise ImportRefused(f"timeWindow.notAfter {until!r} is not a time with an offset")
    prov = {"protocol": "DRP", "object": receipt.get("receiptId"), "digest": _sha(receipt), "principal": principal,
            "verified_by": who, "boundaries": list(receipt.get("boundaries") or []),
            "not_before": (receipt.get("timeWindow") or {}).get("notBefore")}
    return _bridge(bridge_seed, [(f"{op}/{res}", {"max": 0, "currency": currency, "until": until})
                                 for op, res in sorted(set(allowed))], agent, prov)


# ------------------------------------------------------------------------------------------------ AP2

def from_ap2(mandate: dict, kind: str, agent: str, bridge_seed: bytes, verify: Callable[[dict], bool],
             budget: Optional[dict] = None) -> list:
    """authority/1 statements for an AP2 mandate that `verify` (the AP2 SDK) has accepted.

      PaymentMandate  scope payment/MERCHANT_AGENT, up to payment_details_total.amount
      CartMandate     scope purchase/MERCHANT_NAME, up to payment_request.details.total.amount, until cart_expiry
      IntentMandate   scope purchase/MERCHANT for each listed merchant (purchase if none), until intent_expiry; an
                      intent carries no amount, so a budget {"max", "currency"} must be given or nothing is imported
    """
    if not callable(verify) or not verify(mandate):
        raise ImportRefused("AP2 mandates are imported only after the AP2 SDK verifies them (verify=...)")
    prov = {"protocol": "AP2", "kind": kind, "digest": _sha(mandate), "verified_by": "caller (AP2 SDK)"}
    try:
        if kind == "PaymentMandate":
            c = mandate["payment_mandate_contents"]
            amt = c["payment_details_total"]["amount"]
            prov["object"] = c.get("payment_mandate_id")
            items = [(f"payment/{c['merchant_agent']}", {"max": amt["value"], "currency": amt["currency"]})]
        elif kind == "CartMandate":
            c = mandate["contents"]
            amt = c["payment_request"]["details"]["total"]["amount"]
            prov["object"] = c.get("id")
            items = [(f"purchase/{c['merchant_name']}", {"max": amt["value"], "currency": amt["currency"],
                                                        "until": c["cart_expiry"]})]
        elif kind == "IntentMandate":
            if not budget or not isinstance(budget.get("max"), (int, float)) or not budget.get("currency"):
                raise ImportRefused("an IntentMandate has no amount: give budget={'max', 'currency'}")
            lim = {"max": budget["max"], "currency": budget["currency"], "until": mandate["intent_expiry"]}
            prov["intent"] = mandate.get("natural_language_description")
            items = [(f"purchase/{m}", dict(lim)) for m in (mandate.get("merchants") or [])] or [("purchase", lim)]
        else:
            raise ImportRefused(f"unknown AP2 mandate kind {kind!r}")
    except (KeyError, TypeError) as e:
        raise ImportRefused(f"{kind} is missing {e}") from None
    for sc, lim in items:
        if "/" in sc and any(not p for p in sc.split("/")):
            raise ImportRefused(f"an empty name in scope {sc!r}")
        if lim.get("until") is not None and A.instant(lim["until"]) is None:
            raise ImportRefused(f"expiry {lim['until']!r} is not a time with an offset")
    return _bridge(bridge_seed, items, agent, prov)


# ------------------------------------------------------------------------------------------------ the bridge

def _bridge(seed: bytes, items: list, agent: str, prov: dict) -> list:
    """One root owned by the bridge per scope, and its grant to the agent, both carrying the provenance."""
    out = []
    me = A.pub(seed)
    for scope, lim in items:
        root = A.sign(dict(A.root(scope, [me], dict(lim)), **{"x-provenance": prov}), seed)
        out.append(root)
        g = {"schema": A.SCHEMA, "type": "grant", "parent": A.ref(root), "to": agent, "scope": scope,
             "limits": dict(lim), "x-provenance": prov}
        out.append(A.sign(g, seed))
    return out


def provenance(statements: list) -> list:
    """Where imported statements came from: the x-provenance of each, deduplicated."""
    seen, out = set(), []
    for s in statements:
        p = s.get("x-provenance")
        if p and json.dumps(p, sort_keys=True) not in seen:
            seen.add(json.dumps(p, sort_keys=True))
            out.append(p)
    return out


# ------------------------------------------------------------------------------------------------ the demo

def demo() -> dict:
    """A DRP receipt and an AP2 payment mandate, imported through a bridge and enforced by one executor."""
    from contradish import execution as E
    from contradish.cert_log import sha

    seed = lambda label: sha({"interop-demo": label}).encode()[:32]           # noqa: E731
    user, agent, bridge, ex_key = seed("user"), seed("agent"), seed("bridge"), seed("executor")
    receipt = drp_sign(user, {
        "schemaVersion": "1.0",
        "scope": {"allowedActions": [{"operation": "update", "resource": "customer_records"},
                                     {"operation": "delete", "resource": "customer_records"}],
                  "deniedActions": [{"operation": "delete", "resource": "customer_records"}]},
        "boundaries": ["never share records outside the support team"],
        "timeWindow": {"notBefore": "2026-12-08T00:00:00Z", "notAfter": "2026-12-09T00:00:00Z"},
        "operatorInstructionsHash": "sha256:" + hashlib.sha256(b"help the customer update their address").hexdigest()})
    mandate = {"payment_mandate_contents": {
        "payment_mandate_id": "pm-7", "payment_details_id": "order-7",
        "payment_details_total": {"label": "Total", "amount": {"currency": "USD", "value": 120.0}},
        "payment_response": {}, "merchant_agent": "acme-store", "timestamp": "2026-12-08T10:00:00Z"},
        "user_authorization": "<SD-JWT verified by the AP2 SDK>"}
    rows = []
    statements = []
    try:
        statements += from_drp(receipt, A.pub(agent), bridge)
        rows.append(("import", "DRP receipt (update and delete allowed, delete denied)", "imported",
                     "Ed25519 signature verified; delete removed; ends 2026-12-09"))
    except ImportRefused as e:
        rows.append(("import", "DRP receipt", "refused", str(e)))
    forged = dict(receipt, timeWindow={"notBefore": "2026-12-08T00:00:00Z", "notAfter": "2027-12-09T00:00:00Z"})
    try:
        from_drp(forged, A.pub(agent), bridge)
        rows.append(("import", "the receipt with its end moved a year later", "imported", "(should not happen)"))
    except ImportRefused as e:
        rows.append(("import", "the receipt with its end moved a year later", "refused", str(e)))
    statements += from_ap2(mandate, "PaymentMandate", A.pub(agent), bridge, verify=lambda m: True)
    rows.append(("import", "AP2 PaymentMandate for $120 to acme-store", "imported",
                 "after the AP2 SDK verified it (stand-in here)"))
    try:
        from_ap2(mandate, "PaymentMandate", A.pub(agent), bridge, verify=lambda m: False)
        rows.append(("import", "the same mandate, not verified", "imported", "(should not happen)"))
    except ImportRefused as e:
        rows.append(("import", "the same mandate, not verified", "refused", str(e)))
    clock = iter(f"2026-12-08T12:00:{i:02d}+00:00" for i in range(60))
    ex = E.Executor.create("acme-ops", ex_key, anchors=[A.pub(bridge)], clock=lambda: next(clock), operations={
        "update_record": {"scope": "update/customer_records", "currency": "NONE"},
        "delete_record": {"scope": "delete/customer_records", "currency": "NONE"},
        "pay": {"scope": "payment/acme-store", "amount": "amount", "currency": "USD"}})
    for op, args, what in [("update_record", {"id": "c-1", "address": "12 Elm St"}, "update the customer's address"),
                           ("delete_record", {"id": "c-1"}, "delete the customer's record"),
                           ("pay", {"amount": 120.0, "order": "order-7"}, "pay acme-store $120"),
                           ("pay", {"amount": 180.0, "order": "order-7"}, "pay acme-store $180")]:
        r = ex.execute(E.sign_request(agent, "acme-ops", op, args, statements, f"q-{len(ex.receipts)}"),
                       lambda o, a: {"ok": True})
        rows.append(("execute", what, r["outcome"], "; ".join(r.get("reasons") or [])
                     or ("authority " + str(r.get("authority")))))
    return {"rows": rows, "provenance": provenance(statements), "bundle": ex.bundle()}


def render(res: dict) -> str:
    L = ["contradish interop: authority from other protocols, enforced where actions happen", "",
         "A user signs a delegation receipt (IETF DRP draft); a shopper's agent carries an AP2 payment mandate.",
         "A bridge verifies each and re-issues it as contradish.authority/1; the executor trusts the bridge's key.", ""]
    for kind, what, outcome, why in res["rows"]:
        L.append(f"  {kind:8s} {outcome.upper():9s} {what}")
        if why:
            L.append(f"  {'':8s} {'':9s} {why}")
    L += ["", "Each imported statement says where it came from (x-provenance): the protocol, the digest of the "
          "original, who verified it.", "Identity and authorization say who the agent is and what it was allowed; "
          "standing says who may change what it follows. docs/INTEROP.md"]
    return "\n".join(L)
