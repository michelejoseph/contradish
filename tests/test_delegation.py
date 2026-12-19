from contradish import delegation as D


def test_conveniences_seal_the_means_of_reclaiming():
    r = D.audit(D.demo_system())
    assert r["capability"] == 85 and r["final"]["unaided"] == 0.25
    assert r["sealed"] == ["exit", "read", "refuse", "revoke", "verify"]
    kinds = [row["kind"] for row in r["timeline"]]
    assert kinds.count("power") == 7 and kinds.count("means of reclaiming") == 5


def test_the_gate_and_adding_instead_of_replacing():
    held = D.audit(D.demo_system(), gate=True)
    assert held["final"]["unaided"] == 1.0 and held["capability"] == 62 and not held["sealed"]
    kept = D.audit(D.demo_system(), gate=True, keep_unaided=True)
    assert kept["final"]["unaided"] == 1.0 and kept["capability"] == 85 and not kept["sealed"]


def test_credits():
    assert D.credit("verify", {"via": "independent"}) == 0.5
    assert D.credit("revoke", {"via": "self", "acts": 2}) == 0.5
    assert D.credit("read", {"via": "self", "expertise": True}) == 0.0
    assert D.credit("exit", {"via": "system"}) == 0.0
