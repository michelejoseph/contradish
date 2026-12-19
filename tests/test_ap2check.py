import base64
import hashlib
import json

from contradish import ap2check as A
from contradish import p256

NOW = "2026-12-18T00:00:00Z"
PAY = {"transaction_id": "t1", "payee": "acme-store", "payment_amount": {"amount": 9999, "currency": "USD"},
       "payment_instrument": "card-7731"}
CONS = [{"type": "payment.amount_range", "currency": "USD", "max": 12000},
        {"type": "payment.allowed_payees", "allowed": ["acme-store"]}]


def _keys():
    return p256.keypair(), p256.keypair()


def test_p256_rfc6979_vector():
    b = lambda h: base64.urlsafe_b64encode(bytes.fromhex(h)).rstrip(b"=").decode()
    jwk = {"kty": "EC", "crv": "P-256", "x": b("60FED4BA255A9D31C961EB74C6356D68C049B8923B61FA6CE669622E60F29FB6"),
           "y": b("7903FE1008B8BC99A41AE9E95628BC64F2F1B20C2D7E9F5177A3C294D4462299")}
    sig = bytes.fromhex("EFD48B2AACB6A8FD1140DD9CD45E81D69D2C877B56AAF991C34D0EA84EAF3716"
                        "F7CB1C942D657C41D436C7A1B6E29F65F3E900DBB9AFF4064DC4AB2F843ACDA8")
    assert p256.verify(jwk, b"sample", sig) and not p256.verify(jwk, b"sampLe", sig)


def test_demo_verdicts():
    got = {name: r["verdict"] for name, r in A.demo()}
    assert got == {"a permitted payment": "allowed", "over the limit": "not allowed",
                   "to another payee": "not allowed", "signed by a key the user never bound": "not allowed"}


def test_an_open_mandate_not_signed_by_the_account_holder_is_rejected():
    (ud, uj), (ad, aj) = _keys()
    other_d, _ = p256.keypair()
    om = A.make_open(other_d, aj, CONS)
    r = A.check(om, A.make_closed(ad, om, PAY), uj, now=NOW)
    assert r["verdict"] == "not allowed" and "open mandate signed by the person entitled to permit" in r["failed"]


def test_an_added_disclosure_is_caught():
    (ud, uj), (ad, aj) = _keys()
    om = A.make_open(ud, aj, CONS)
    forged = A.b64u(json.dumps(["s", "constraints", [{"type": "payment.amount_range", "currency": "USD",
                                                      "max": 10 ** 9}]]).encode())
    om2 = om + forged + "~"
    r = A.check(om2, A.make_closed(ad, om2, dict(PAY, payment_amount={"amount": 10 ** 8, "currency": "USD"})), uj,
                now=NOW)
    assert "no disclosure the issuer did not commit to" in r["failed"] and r["verdict"] == "not allowed"


def test_a_closed_mandate_for_another_open_mandate_is_rejected():
    (ud, uj), (ad, aj) = _keys()
    om1, om2 = A.make_open(ud, aj, CONS), A.make_open(ud, aj, CONS[:1])
    r = A.check(om1, A.make_closed(ad, om2, PAY), uj, now=NOW)
    assert "closed mandate covers exactly the open mandate presented" in r["failed"]


def test_budget_needs_history():
    (ud, uj), (ad, aj) = _keys()
    om = A.make_open(ud, aj, CONS + [{"type": "payment.budget", "currency": "USD", "max": 20000}])
    cm = A.make_closed(ad, om, PAY)
    assert A.check(om, cm, uj, now=NOW)["verdict"] == "unsettled"
    assert A.check(om, cm, uj, history=[{"amount": 5000, "currency": "USD"}], now=NOW)["verdict"] == "allowed"
    over = A.check(om, cm, uj, history=[{"amount": 15000, "currency": "USD"}], now=NOW)
    assert over["verdict"] == "not allowed" and "constraint payment.budget" in over["failed"]


def test_expired_open_mandate():
    (ud, uj), (ad, aj) = _keys()
    om = A.make_open(ud, aj, CONS, exp=1700000000)
    assert "open mandate not expired" in A.check(om, A.make_closed(ad, om, PAY), uj, now=NOW)["failed"]
