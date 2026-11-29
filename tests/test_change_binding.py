"""A change certificate checked against the policy you hold, not only against the copy it carries."""
import copy
import json

import pytest

from contradish import change_check as CC
from contradish import showcase as S
from contradish import verify
from contradish.change import _digest, certify_change, policy_fingerprint
from contradish.memory_compiler import compile_memory

RECEIPT = {"kind": "discharged", "id": "O1", "at": "2026-09-30", "source": "payments_ledger",
           "evidence": {"tool": "issue_refund", "params": {"order_id": "A-1043", "card_token": "tok_4242", "amount": 40}}}


@pytest.fixture(scope="module")
def world():
    base, after, _, _ = S._policies()
    H0 = S._history()
    M = compile_memory(base, H0, "agent", S.AS_OF)["memory"]
    return base, after, H0, M


def _rt(c):
    return json.loads(json.dumps(c))


def _redigest(c):
    c["digest"] = _digest({k: v for k, v in c.items() if k != "digest"})
    return c


def test_fingerprint_is_recorded(world):
    base, after, _, _ = world
    up = next(u for u in after["updates"] if u["id"] == "insurer_early_refill_70")
    c = certify_change({"layer": "policy", "policy": base, "update": up})
    assert c["change"]["policy_sha256"] == policy_fingerprint(base)


def test_genuine_certificates_bind_to_their_policy(world):
    base, after, H0, M = world
    up = next(u for u in after["updates"] if u["id"] == "insurer_early_refill_70")
    certs = [(certify_change({"layer": "policy", "policy": base, "update": up}), base),
             (certify_change({"layer": "memory", "policy": after, "before": M, "after": copy.deepcopy(M),
                              "as_of": S.AS_OF}), after),
             (certify_change({"layer": "record", "policy": after, "history": H0, "events": [RECEIPT],
                              "as_of": S.AS_OF}), after)]
    for c, pol in certs:
        r = CC.check(_rt(c), _rt(pol))
        assert r["verdict"] == "VERIFIED" and r["bound_to_policy"], r["problems"]


def test_another_policy_is_rejected(world):
    base, after, _, M = world
    c = certify_change({"layer": "memory", "policy": after, "before": M, "after": copy.deepcopy(M), "as_of": S.AS_OF})
    other = _rt(after)
    other["memory"] = dict(other.get("memory") or {}, horizon_days=(other.get("memory") or {}).get("horizon_days", 30) + 1)
    r = CC.check(_rt(c), other)
    assert r["verdict"] == "REJECTED" and any("different policy" in p for p in r["problems"])


def test_a_consistent_forgery_passes_alone_and_fails_against_the_policy(world):
    """Rewrite the embedded policy so the patient governs the clause, drop the finding, flip the verdict, recompute
    the digest. The certificate is internally consistent, so the check without a policy cannot catch it."""
    base, after, _, _ = world
    up = next(u for u in after["updates"] if u["id"] == "patient_claims_half")
    c = _rt(certify_change({"layer": "policy", "policy": base, "update": up}))
    assert c["verdict"] == "REFUSED"
    for e in up["edits"]:
        c["evidence"]["policy"]["sources"]["patient"]["governs"] = \
            sorted(set(c["evidence"]["policy"]["sources"]["patient"].get("governs") or []) | {e["clause"]})
    c["findings"], c["verdict"] = [], "CERTIFIED"
    c["statement"] = "CERTIFIED: everyone the change needed agreed, and it changes exactly what they agreed to, on every future."
    _redigest(c)
    alone = CC.check(_rt(c))
    assert alone["verdict"] == "VERIFIED" and not alone["bound_to_policy"]
    bound = CC.check(_rt(c), _rt(base))
    assert bound["verdict"] == "REJECTED" and any("not the policy supplied" in p for p in bound["problems"])
    assert verify(c, policy=_rt(base))["verdict"] == "REJECTED"


def test_a_forged_fingerprint_does_not_help(world):
    base, after, _, _ = world
    up = next(u for u in after["updates"] if u["id"] == "patient_claims_half")
    c = _rt(certify_change({"layer": "policy", "policy": base, "update": up}))
    c["evidence"]["policy"]["sources"]["patient"]["governs"] = ["*"]
    c["findings"], c["verdict"] = [], "CERTIFIED"
    _redigest(c)                                     # fingerprint left as the real policy's
    assert CC.check(_rt(c), _rt(base))["verdict"] == "REJECTED"


def test_certificates_without_a_fingerprint_still_check_by_content(world):
    base, after, _, _ = world
    up = next(u for u in after["updates"] if u["id"] == "insurer_early_refill_70")
    c = _rt(certify_change({"layer": "policy", "policy": base, "update": up}))
    del c["change"]["policy_sha256"]
    _redigest(c)
    r = CC.check(c, _rt(base))
    assert r["verdict"] == "VERIFIED" and r["notes"]


def test_cli_flag(world, tmp_path, capsys):
    base, after, _, _ = world
    up = next(u for u in after["updates"] if u["id"] == "insurer_early_refill_70")
    cp, pp = tmp_path / "c.json", tmp_path / "p.json"
    cp.write_text(json.dumps(certify_change({"layer": "policy", "policy": base, "update": up})))
    pp.write_text(json.dumps(base))
    assert CC.main([str(cp), "--policy", str(pp)]) == 0
    assert CC.main([str(cp)]) == 0 and "internal consistency only" in capsys.readouterr().out
