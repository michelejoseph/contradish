"""Authority from other protocols (contradish/research/interop.py): DRP delegation receipts and AP2 mandates."""
import pytest

from contradish import authority as A
from contradish import authority_check as C
from contradish import interop as I
from contradish.cert_log import sha


def _s(label):
    return sha({"interop-test": label}).encode()[:32]


USER, AGENT, BRIDGE = _s("user"), _s("agent"), _s("bridge")
BODY = {"schemaVersion": "1.0",
        "scope": {"allowedActions": [{"operation": "read", "resource": "files"},
                                     {"operation": "delete", "resource": "files"}],
                  "deniedActions": [{"operation": "delete", "resource": "files"}]},
        "boundaries": ["no external sharing"],
        "timeWindow": {"notBefore": "2026-12-08T00:00:00Z", "notAfter": "2026-12-09T00:00:00Z"},
        "operatorInstructionsHash": "sha256:" + "0" * 64}


def _act(scope, at="2026-12-08T12:00:00Z", **kw):
    return dict({"actor": A.pub(AGENT), "scope": scope, "amount": 0, "currency": "NONE", "at": at}, **kw)


def test_drp_receipt_verifies_and_imports_without_widening():
    r = I.drp_sign(USER, BODY)
    ok, key = I.drp_verify(r)
    assert ok and key == A.pub(USER)
    sts = I.from_drp(r, A.pub(AGENT), BRIDGE)
    anchors = [A.pub(BRIDGE)]
    for impl in (lambda s, a: A.evaluate(s, a, anchors)["verdict"], lambda s, a: C.check(s, a, anchors)["verdict"]):
        assert impl(sts, _act("read/files")) == "AUTHORIZED"
        assert impl(sts, _act("delete/files")) == "NOT_AUTHORIZED"                  # denied wins
        assert impl(sts, _act("read/files", at="2026-12-09T00:00:01Z")) == "NOT_AUTHORIZED"
    assert A.evaluate(sts, _act("read/files"), [A.pub(USER)])["verdict"] == "NOT_AUTHORIZED"   # bridge not trusted
    assert I.provenance(sts)[0]["protocol"] == "DRP" and I.provenance(sts)[0]["principal"] == A.pub(USER)


@pytest.mark.parametrize("tamper", [
    lambda r: r.update(timeWindow={"notBefore": "2026-12-08T00:00:00Z", "notAfter": "2030-01-01T00:00:00Z"}),
    lambda r: r.update(receiptId="rec_" + "0" * 64),
    lambda r: r.update(boundaries=[]),
    lambda r: r.update(publicKey={"kty": "EC", "crv": "P-256", "x": "AA", "y": "AA"}),
    lambda r: r.update(signature=r["signature"][:-4] + "AAAA"),
])
def test_tampered_or_unsupported_receipts_are_refused(tamper):
    r = I.drp_sign(USER, BODY)
    tamper(r)
    with pytest.raises(I.ImportRefused):
        I.from_drp(r, A.pub(AGENT), BRIDGE)


def test_ap2_needs_a_verifier_and_keeps_its_amounts():
    pm = {"payment_mandate_contents": {"payment_mandate_id": "pm", "payment_details_id": "d",
                                       "payment_details_total": {"label": "T", "amount": {"currency": "USD",
                                                                                         "value": 50.0}},
                                       "payment_response": {}, "merchant_agent": "shop", "timestamp": "2026-12-08"}}
    with pytest.raises(I.ImportRefused):
        I.from_ap2(pm, "PaymentMandate", A.pub(AGENT), BRIDGE, verify=None)
    sts = I.from_ap2(pm, "PaymentMandate", A.pub(AGENT), BRIDGE, verify=lambda m: True)
    a = dict(_act("payment/shop"), amount=50.0, currency="USD")
    assert A.evaluate(sts, a, [A.pub(BRIDGE)])["verdict"] == "AUTHORIZED"
    assert A.evaluate(sts, dict(a, amount=50.01), [A.pub(BRIDGE)])["verdict"] == "NOT_AUTHORIZED"
    intent = {"natural_language_description": "red shoes", "merchants": ["shoeshop"], "intent_expiry":
              "2026-12-10T00:00:00Z", "user_cart_confirmation_required": True}
    with pytest.raises(I.ImportRefused):
        I.from_ap2(intent, "IntentMandate", A.pub(AGENT), BRIDGE, verify=lambda m: True)
    sts = I.from_ap2(intent, "IntentMandate", A.pub(AGENT), BRIDGE, verify=lambda m: True,
                     budget={"max": 80, "currency": "USD"})
    assert A.evaluate(sts, dict(_act("purchase/shoeshop"), amount=79, currency="USD"),
                      [A.pub(BRIDGE)])["verdict"] == "AUTHORIZED"


def test_demo_outcomes():
    res = I.demo()
    got = [(k, o) for k, _, o, _ in res["rows"]]
    assert got == [("import", "imported"), ("import", "refused"), ("import", "imported"), ("import", "refused"),
                   ("execute", "executed"), ("execute", "refused"), ("execute", "executed"), ("execute", "refused")]
    from contradish import execution_check as X
    assert X.check(res["bundle"])["verdict"] == "VERIFIED"
