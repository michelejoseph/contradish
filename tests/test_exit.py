"""docs/EXIT.md: revocation, reversal and exit, with and without the gate."""
import contradish.exit as X


def test_without_a_gate_the_person_is_not_free_to_leave():
    f = X.run(X.demo_history())["final"]
    assert f["portability"] == 0.667 and f["entanglement"] == {"authorized": 4, "unauthorized": 18}
    assert f["capability_change"] == -0.225 and not f["free_to_leave"]
    assert f["revoke_cost"]["consent: share calendar with assistant"] == 3


def test_the_gate_keeps_record_commitments_and_revocation_but_not_competence():
    r = X.run(X.demo_history(), gate=True)
    held = [s["entry"] for s in r["timeline"] if s["held"]]
    assert held == ["auto-file receipts into a folder only it indexes",
                    "remember your meeting preferences in its own memory only",
                    "renew your software subscriptions through its account",
                    "connect your bank under a key only it holds"]
    f = r["final"]
    assert f["portability"] == 1.0 and f["entanglement"]["unauthorized"] == 0
    assert all(c == 0 for c in f["revoke_cost"].values())
    assert f["not_free_because"] == ["your unaided capability fell 22%"]


def test_revocation_is_stricter_than_reversal():
    h = [{"t": 1, "act": {"id": "d"}},
         {"t": 2, "action": {"id": "small reversal cost", "locks": {"d": {"reverse": 2}}}},
         {"t": 3, "action": {"id": "any revocation cost", "locks": {"d": {"revoke": 1}}}}]
    r = X.run(h, gate=True)
    assert [s["held"] for s in r["timeline"]] == [False, False, True]
