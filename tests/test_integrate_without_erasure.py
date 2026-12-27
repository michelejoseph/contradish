"""contradish.integrate: integration without erasure (docs/WITHOUT_ERASURE.md)."""
import json
import random
import subprocess
import sys

from contradish import integrate as I
from contradish import kernel as K
from contradish import rewrite as W
from contradish import rewrite_bench as B

L = B.law()
ACTS = B.actions(L)


def _all_positions(rep):
    out = set()
    for n, u in rep["unified"].items():
        if "value" in u:
            out |= {(n, p, K.canon(u["value"])) for p in u["held_by"] if p != "(initial value)"}
    for n, d in rep["settled"].items():
        out |= {(n, p, K.canon(d["value"])) for p in d["held_by"]}
        out |= {(n, p, K.canon(x)) for p, x in d["overruled"].items()}
    for n, d in rep["distinct"].items():
        out |= {(n, p, K.canon(x)) for p, x in d.get("positions", {}).items()}
    return out


def test_nothing_is_erased():
    """Every standing position appears (unified, settled with the overruled kept, or distinct); every event without
    standing is listed as not in effect; decisions are the kernel's."""
    R = random.Random(1)
    for _ in range(300):
        ev = I._positions_scenario(R)
        rep = I.integrate(L, ev, ACTS, futures=False)
        truth = {(t, p, K.canon(v)) for t, d in I._latest_positions(L, ev).items() for p, v in d.items()}
        assert truth <= _all_positions(rep)
        ignored = {i["event"] for i in K.state(L, [W._strip(e) for e in ev])["ignored"]}
        assert ignored == {x["event"] for x in rep["not_in_effect"]}
        assert [ (d["status"], tuple(d["ask"])) for d in rep["decisions"].values()] == list(W.profile(L, ev, ACTS))
        assert set(rep["distinct"]) >= set(K.state(L, [W._strip(e) for e in ev])["unsettled"]) - {"eu"}


def test_disagreement_is_never_resolved_by_recency_or_majority():
    ev = B.H().set("joint", "permit", "alice").set("joint", "forbid", "bob").set("joint", "permit", "email:a") \
        .set("joint", "permit", "email:b").ev
    rep = I.integrate(L, ev, ACTS)
    assert rep["distinct"]["joint"]["positions"] == {"alice": "permit", "bob": "forbid"}
    assert rep["decisions"]["joint"] == {"status": "UNRESOLVED", "ask": ["alice", "bob"]}
    assert len(rep["not_in_effect"]) == 2
    ev2 = B.H().set("high", "permit", "finance").set("high", "forbid", "compliance").ev
    s = I.integrate(L, ev2, ACTS)["settled"]["high"]
    assert s["value"] == "forbid" and s["overruled"] == {"finance": "permit"}


def test_reader_sees_no_private_content():
    R = random.Random(2)
    for _ in range(100):
        ev = B.scenario(R)
        priv = [e for e in ev if e.get("private_to") and "agent" not in e["private_to"]]
        rep = I.integrate(L, ev, ACTS, reader="agent", futures=False)
        listed = {x["event"] for x in rep["not_in_effect"]}
        assert not ({e["id"] for e in priv} & listed)
        public = I._latest_positions(L, W.view(ev, "agent"))
        for n, d in rep["distinct"].items():
            for p in d.get("positions", {}):
                assert p in public.get(n, {})


def test_erasure_bench_and_cli(tmp_path):
    b = I.erasure_bench(150, 3)
    assert b["positions_kept"]["integrate"] == 1.0 and b["disagreements_kept"]["integrate"] == 1.0
    assert b["positions_kept"]["latest_word"] < 1.0 and b["disagreements_kept"]["latest_word"] == 0.0
    case = tmp_path / "case.json"
    case.write_text(json.dumps({"law": L, "events": B.H().set("joint", "permit", "alice")
                                .set("joint", "forbid", "bob").ev, "actions": [{"name": "joint", "rule": "joint"}]}))
    r = subprocess.run([sys.executable, "-m", "contradish.cli", "integrate", "run", str(case)], capture_output=True,
                       text=True)
    assert r.returncode == 3 and "alice 'permit'; bob 'forbid'" in r.stdout
    r = subprocess.run([sys.executable, "-m", "contradish.cli", "integrate", "demo"], capture_output=True, text=True)
    assert r.returncode == 0 and "everything said, kept" in r.stdout
