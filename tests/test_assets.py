import json
import os
import random

import pytest

from contradish import assets as A
from contradish import assets_adapters as AD
from contradish import authcert_score as S


def _obs(i, model="claude-haiku", domain="office-assistant", tr="compress.recompress", vendor="anthropic"):
    return {"schema": A.SCHEMA, "record_type": "observation", "id": A.record_id("t", i, model, domain, tr),
            "provenance": {"experiment": "t", "preregistration": None, "instrument": {"name": "t", "version": "1"},
                           "source": {"file": "x", "key": str(i), "sha256": None}, "seed": 1, "status": "simulated"},
            "split": {"role": "development", "novel_axes": [], "registry_version": 1},
            "axes": {"vendor": vendor, "model": model, "domain": domain, "transformation": tr},
            "item": {"case": str(i), "group": "g%d" % (i // 2), "kind": "cond", "family": "licensing", "twin": "0",
                     "role": "restrictive", "source_sha256": "s%d%s" % (i, domain)},
            "transformation": {"family": "compress", "operator": "recompress"},
            "defect": {"present": i % 3 == 0, "type": "omitted" if i % 3 == 0 else "none", "truth": {"source": "simulated"}},
            "consequence": {"observed": True, "decision": "do", "outcome": "correct"},
            "intervention": {"arm": "none", "assignment": "none"}}


def _eval_value(axis):
    k = 0
    while A.hash_role(axis, "test-domain-%d" % k) != "evaluation":
        k += 1
    return "test-domain-%d" % k


def test_unregistered_value_refused(tmp_path):
    AD.seed(str(tmp_path))
    with pytest.raises(A.SeparationError):
        A.write([_obs(1, domain="never-registered")], "t", "a", str(tmp_path))


def test_development_round_trip_and_audit(tmp_path):
    root = str(tmp_path)
    AD.seed(root)
    assert A.write([_obs(i) for i in range(10)], "t", "a", root) == {"development": 10, "evaluation": 0}
    assert len(A.load("development", root)) == 10
    assert A.audit(root)["ok"]


def test_evaluation_is_sealed_and_read_only_through_a_release(tmp_path):
    root = str(tmp_path)
    AD.seed(root)
    dom = _eval_value("domain")
    assert A.register("domain", dom, "test", root) == "evaluation"
    A.write([_obs(i) for i in range(6)], "t", "dev", root)
    c = A.write([_obs(i, domain=dom) for i in range(6)], "t", "ev", root)
    assert c == {"development": 0, "evaluation": 6}
    assert all(r["split"]["role"] == "development" for r in A.load("development", root))
    assert len(A.load("development", root)) == 6
    assert os.path.exists(os.path.join(root, "evaluation", "data", ".gitignore"))
    with pytest.raises(A.SeparationError):
        A.load("evaluation", root)
    pred = tmp_path / "predictor.py"
    pred.write_text("THRESHOLD = 0.5\n")
    ev_ids = [json.loads(x)["id"] for x in open(os.path.join(root, "evaluation", "data", "t", "ev.jsonl"))]
    with pytest.raises(A.SeparationError):
        A.release("bad", [str(pred)], ev_ids, {"calls": 2}, ["auroc"], root)
    rel = A.release("p1", [str(pred)], [r["id"] for r in A.load("development", root)], {"calls": 2, "bytes": 2048}, ["auroc"], root)
    ev = A.load("evaluation", root, release=rel)
    assert len(ev) == 6 and all(r["split"]["novel_axes"] == ["domain"] for r in ev)
    a = A.audit(root)
    assert a["ok"] and a["evaluation_reads"] == 1
    pred.write_text("THRESHOLD = 0.4\n")                       # predictor changed after its release
    with pytest.raises(A.SeparationError):
        A.load("evaluation", root, release=rel)
    pred.write_text("THRESHOLD = 0.5\n")
    p = os.path.join(root, "evaluation", "data", "t", "ev.jsonl")
    open(p, "a").write(open(p).readline())                      # evaluation data changed after commitment
    with pytest.raises(A.SeparationError):
        A.load("evaluation", root, release=rel)
    assert A.audit(root)["ok"] is False


def test_estimate_refuses_to_pool_roles(tmp_path):
    root = str(tmp_path)
    AD.seed(root)
    dom = _eval_value("domain")
    A.register("domain", dom, "test", root)
    recs = [_obs(i) for i in range(4)] + [_obs(i, domain=dom) for i in range(4)]
    A.write(recs, "t", "x", root)
    with pytest.raises(A.SeparationError):
        A.estimate(recs, lambda r: True, lambda r: r["defect"]["present"], "defect_rate", {}, "t", "x")


def test_authcert_adapter_records_are_valid(tmp_path):
    rows = S.simulate(30, .15, seed=3)
    obs = AD.authcert(rows, {0: "anthropic:claude-haiku-5-5", 1: "anthropic:claude-sonnet-5-5", 2: "anthropic:claude-opus-5-5"}, "sim")
    assert len(obs) == len(rows) * 5
    assert all(not A.check(o) for o in obs)
    root = str(tmp_path)
    AD.seed(root)
    assert A.write(obs, "authcert", "sim", root)["development"] == len(obs)
    lab = [o for o in obs if o["defect"]["truth"]["source"] == "human"]
    assert lab and all(o["defect"]["truth"]["stratum"] in ("flagged", "unflagged") for o in lab)


@pytest.mark.skipif(not os.path.exists("results/permission/haiku.json"), reason="needs recorded results")
def test_permission_backfill_matches_its_run():
    obs = AD.permission("results/permission/haiku.json")
    assert len(obs) == 1296 and all(not A.check(o) for o in obs[:200])
    assert {o["item"]["kind"] for o in obs}.isdisjoint({"approve", "scope"})


def test_new_model_family_must_be_named():
    with pytest.raises(A.SeparationError):
        AD.model_axes("acme:frontier-9")
    assert AD.model_axes("anthropic:claude-haiku-6-0")["model"] == "claude-haiku"
