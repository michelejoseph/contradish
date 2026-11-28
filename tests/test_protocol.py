"""contradish.protocol/1: every attack is stopped by the check meant for it; legitimate changes get through."""
import copy
import datetime as dt
import json
import os
import re

import pytest

from contradish import protocol as P
from contradish import protocol_gate as G


@pytest.fixture(scope="module")
def demo(tmp_path_factory):
    return P.run_demo(str(tmp_path_factory.mktemp("proto") / "out"))


def test_demo_every_attempt_as_expected(demo):
    assert demo["all_as_expected"], [(s["title"], s["decision"], s["code"]) for s in demo["steps"]]
    assert [s["decision"] for s in demo["steps"]].count("ACCEPT") == 2
    assert len(demo["distinct_checks"]) >= 12
    assert demo["final_memory_is_compaction"]
    assert demo["final_policy_updates"][-1] == "insurer_early_refill_70"


def test_acknowledgments_are_signed(demo):
    acks = [s["ack"] for s in demo["steps"] if s["decision"] == "ACCEPT"]
    assert all(G.verify_acknowledgment(a, demo["agent_key"]) for a in acks)
    bad = dict(acks[0], memory_after="sha256:" + "0" * 64)
    assert not G.verify_acknowledgment(bad, demo["agent_key"])


def _world():
    from contradish.cert_log import CertLog
    from contradish.change import certify_change
    from contradish.quick_demo import AS_OF, stored_memory
    from contradish.showcase import _policies
    import tempfile
    base, after, _, _ = _policies()
    log = CertLog.create(os.path.join(tempfile.mkdtemp(), "log"))
    owner = P.Keys()
    agent = P.GovernedAgent("a", base, stored_memory(), AS_OF, {"pharmacy_owner": [owner.public],
                                                                 "pharmacy_record": [owner.public]},
                            log.meta["public_key"])
    M = copy.deepcopy(agent.memory)
    M2 = copy.deepcopy(M)
    M2["obligations"].reverse()
    c = certify_change({"layer": "memory", "policy": agent.policy, "before": M, "after": M2, "as_of": AS_OF})
    return agent, owner, log, M2, c


def test_direct_source_key_and_misaddressing():
    agent, owner, log, M2, c = _world()
    rc = log.append(c, subject="a")
    e = P.envelope(owner, "owner-console", "someone-else", "pharmacy_record", {"layer": "memory", "after": M2}, c, rc)
    assert agent.receive(e)["code"] == "misaddressed"
    e = P.envelope(owner, "owner-console", "a", "pharmacy_record", {"layer": "memory", "after": M2}, c, rc)
    assert agent.receive(e)["decision"] == "ACCEPT"                   # a source's own key needs no delegation


def test_expiry_and_clock():
    agent, owner, log, M2, c = _world()
    rc = log.append(c, subject="a")
    past = dt.datetime.now(dt.timezone.utc) - dt.timedelta(hours=2)
    e = P.envelope(owner, "o", "a", "pharmacy_record", {"layer": "memory", "after": M2}, c, rc, now=past)
    assert agent.receive(e)["code"] == "expired"


def test_witness_quorum():
    agent, owner, log, M2, c = _world()
    rc = log.append(c, subject="a")
    from contradish import log_monitor as Mon
    import tempfile
    st = tempfile.mkdtemp()
    w = Mon.keygen(st)
    agent.trust.update(witnesses=[w], quorum=1)
    e = P.envelope(owner, "o", "a", "pharmacy_record", {"layer": "memory", "after": M2}, c, rc)
    assert agent.receive(e)["code"] == "unwitnessed"
    Mon.check(log.path, st, do_cosign=True)
    cos = [json.load(open(os.path.join(st, "cosignatures", f))) for f in os.listdir(os.path.join(st, "cosignatures"))]
    e = P.envelope(owner, "o", "a", "pharmacy_record", {"layer": "memory", "after": M2}, c, rc, cosignatures=cos)
    assert agent.receive(e)["decision"] == "ACCEPT"


def test_source_mismatch():
    from contradish.change import certify_change
    agent, owner, log, M2, c = _world()
    u = {"id": "u1", "source": "insurer", "channel": "system", "content": "x",
         "edits": [{"clause": "R1", "params": {"early_refill_pct": 70}}]}
    cu = certify_change({"layer": "policy", "policy": agent.policy, "update": u})
    e = P.envelope(owner, "o", "a", "pharmacy_owner", {"layer": "policy", "update": u}, cu, log.append(cu, subject="a"))
    assert agent.receive(e)["code"] == "source_mismatch"


def test_gate_imports_nothing_from_contradish():
    src = open(os.path.join(os.path.dirname(G.__file__), "protocol_gate.py")).read()
    assert not re.search(r"^\s*(from contradish|import contradish)", src, re.M)
