"""The commitment registry (docs/REGISTRY.md): registration, certified changes, witnesses, and an independent
verifier that catches every way of falsifying a commitment's history."""

import copy
import json
import os
import random
import shutil
import subprocess
import sys
import threading
import urllib.error
import urllib.request

import pytest

from contradish import log_monitor
from contradish import registry as R
from contradish import registry_check as RC
from contradish.cert_log import CertLog, publish as publish_log
from contradish.change import _digest

HERE = os.path.dirname(os.path.abspath(__file__))
PROGRAMS = os.path.join(HERE, "..", "contradish", "contracts", "programs")


def _policy(name="returns"):
    with open(os.path.join(PROGRAMS, name + ".json"), encoding="utf-8") as f:
        return json.load(f)


FEE = {"id": "fee_20", "source": "pricing_team", "content": "Fee 20%", "effective": "2026-12-10",
       "edits": [{"clause": "R3", "params": {"restocking_fee_pct": 20}}]}
SHORT = {"id": "w14", "source": "legal", "content": "14 days", "effective": "2026-12-05",
         "edits": [{"clause": "R1", "params": {"return_window_days": 14}}]}
LONG = {"id": "w45", "source": "policy_owner", "content": "45 days", "effective": "2027-01-01",
        "edits": [{"clause": "R1", "params": {"return_window_days": 45}}]}


def CLOCK():
    return "2026-12-01T12:00:00+00:00"


@pytest.fixture
def world(tmp_path):
    owner, pricing, legal, witness = R.Keys(), R.Keys(), R.Keys(), R.Keys()
    reg = R.Registry.create(str(tmp_path / "data"), witnesses=[{"name": "w", "key": witness.public}], quorum=1,
                            clock=CLOCK)
    doc = R.registration("acme-returns", _policy(), {"policy_owner": [owner.public], "pricing_team": [pricing.public],
                                                     "legal": [legal.public]}, "policy_owner", owner,
                         organization="Acme", agent="returns-agent", registered_at="2026-12-01T00:00:00+00:00")
    reg.register(doc)
    out = {"fee": reg.submit(R.change(doc, FEE, pricing)), "short": reg.submit(R.change(doc, SHORT, legal)),
           "long": reg.submit(R.change(doc, LONG, owner))}
    reg = R.Registry(str(tmp_path / "data"), CLOCK)
    reg.add_cosignature(log_monitor.cosign(witness.seed, reg.log.checkpoints[-1]))
    site = str(tmp_path / "site")
    reg.publish(site)
    return {"tmp": tmp_path, "reg": reg, "doc": doc, "site": site, "out": out,
            "keys": {"owner": owner, "pricing": pricing, "legal": legal, "witness": witness}}


def _check(site, **kw):
    return RC.check(RC.load(site, ["acme-returns"]), "acme-returns", **kw)


def _copy(world, name):
    dst = str(world["tmp"] / name)
    shutil.copytree(world["site"], dst)
    return dst


# ─────────────────────────────────────────────────────────────────────────────
# The legitimate history
# ─────────────────────────────────────────────────────────────────────────────

def test_demo_runs_as_expected(tmp_path):
    from contradish import registry_demo
    r = registry_demo.run(str(tmp_path / "demo"))
    assert r["all_as_expected"], [s for s in r["steps"] if not s["as_expected"]]
    assert len(r["steps"]) == 13


def test_standing_decides_and_refused_changes_are_logged(world):
    o = world["out"]
    assert (o["fee"]["verdict"], o["short"]["verdict"], o["long"]["verdict"]) == ("CERTIFIED", "REFUSED", "CERTIFIED")
    assert [f["kind"] for f in o["short"]["certificate"]["findings"]] == ["no_standing"]
    assert o["short"]["version"] == o["fee"]["version"]          # a refused change leaves the version as it was
    assert world["reg"].log.size == 4


def test_verifier_reports_history_and_governing_version(world):
    r = _check(world["site"], as_of="2026-12-20")
    assert r["verdict"] == "VERIFIED", r["problems"]
    assert [(c["id"], c["verdict"]) for c in r["changes"]] == [("fee_20", "CERTIFIED"), ("w14", "REFUSED"),
                                                                ("w45", "CERTIFIED")]
    assert r["governing"]["in_force"] == ["fee_20"] and r["governing"]["pending"] == ["w45"]
    assert r["witnesses"]["size"] == 4 and not r["witnesses"]["unwitnessed"]
    early = _check(world["site"], as_of="2026-12-05")
    assert early["governing"]["version"] == R.version_digest(world["doc"]["policy"])
    later = _check(world["site"], as_of="2027-02-01")
    assert later["governing"]["in_force"] == ["fee_20", "w45"]
    assert later["governing"]["version"] == R.version_digest(world["reg"].head("acme-returns")["spec"])


def test_claimed_versions(world):
    pol = world["doc"]["policy"]
    v_fee = R.version_digest(R.apply_update(pol, FEE))
    v_both = R.version_digest(R.apply_update(R.apply_update(pol, FEE), LONG))
    v_legal = R.version_digest(R.apply_update(pol, SHORT))
    ok = _check(world["site"], as_of="2026-12-20", claimed=v_fee)["claimed"]
    assert ok["matches"]
    stale = _check(world["site"], as_of="2026-12-20", claimed=R.version_digest(pol))["claimed"]
    assert not stale["matches"] and "out of date" in stale["explanation"]
    early = _check(world["site"], as_of="2026-12-20", claimed=v_both)["claimed"]
    assert not early["matches"] and "not yet in force" in early["explanation"]
    off = _check(world["site"], as_of="2026-12-20", claimed=v_legal)["claimed"]
    assert not off["matches"] and "changed outside the registry" in off["explanation"]


# ─────────────────────────────────────────────────────────────────────────────
# Refused at the door
# ─────────────────────────────────────────────────────────────────────────────

def test_door_refuses_forgery_replay_and_malformed(world):
    reg, doc, k = world["reg"], world["doc"], world["keys"]
    size = reg.log.size
    cases = [
        (R.change(doc, dict(SHORT, id="x", source="policy_owner"), k["legal"]), 403),   # wrong key for the source
        (dict(R.change(doc, dict(FEE, id="y"), k["pricing"]), signature="00" * 64), 403),  # bad signature
        (R.change(doc, FEE, k["pricing"]), 409),                                         # replayed id
        (dict(R.change(doc, dict(FEE, id="z"), k["pricing"]), registration="0" * 64), 409),  # another registration
        (R.change(doc, dict(FEE, id="n", effective="soon"), k["pricing"]), 400),          # no date
        (R.change(doc, {"id": "p", "source": "pricing_team", "effective": "2026-12-10",
                        "edits": [{"clause": "R3", "params": {"not_a_param": 1}}]}, k["pricing"]), 400),
    ]
    for sub, status in cases:
        with pytest.raises(R.RegistryError) as e:
            reg.submit(sub)
        assert e.value.status == status, (sub["update"]["id"], str(e.value))
    assert R.Registry(reg.path).log.size == size                      # nothing logged


def test_registration_rules(world, tmp_path):
    reg, k = world["reg"], world["keys"]
    with pytest.raises(R.RegistryError) as e:
        reg.register(world["doc"])
    assert e.value.status == 409
    other = R.Keys()
    doc = R.registration("acme-two", _policy(), {"policy_owner": [k["owner"].public]}, "policy_owner", other)
    doc["keys"]["policy_owner"] = [k["owner"].public]                  # owner key unbound after signing
    with pytest.raises(R.RegistryError):
        reg.register(doc)
    bad = R.registration("acme-three", _policy(), {"policy_owner": [other.public]}, "policy_owner", other)
    bad["policy"]["clauses"]["R1"]["params"]["return_window_days"] = 99
    with pytest.raises(R.RegistryError) as e:
        reg.register(bad)
    assert e.value.status == 403
    with pytest.raises(R.RegistryError):
        reg.register(R.registration("Bad Id!", _policy(), {"policy_owner": [other.public]}, "policy_owner", other))


def test_readable_expressions_are_compiled_before_signing(world):
    k, doc = world["keys"], world["doc"]
    u = {"id": "readable", "source": "policy_owner", "effective": "2026-12-15",
         "edits": [{"clause": "R1", "define": {"in_window": "days_since_delivery <= return_window_days + 1"}}]}
    r = world["reg"].submit(R.change(doc, u, k["owner"]))
    assert r["verdict"] == "CERTIFIED"
    assert r["certificate"]["evidence"]["update"]["edits"][0]["define"]["in_window"] == \
        ["<=", "days_since_delivery", ["+", "return_window_days", 1]]
    reg = R.Registry(world["reg"].path, CLOCK)
    reg.publish(world["site"])
    r = _check(world["site"])                      # checks out, but the witness has not cosigned the new change yet
    assert r["verdict"] == "UNWITNESSED" and not r["problems"]


# ─────────────────────────────────────────────────────────────────────────────
# Falsified histories, caught by the independent verifier
# ─────────────────────────────────────────────────────────────────────────────

def _rewrite_cert(site, digest, fn):
    p = os.path.join(site, "log", "certs", digest + ".json")
    with open(p, encoding="utf-8") as f:
        c = json.load(f)
    fn(c)
    c["digest"] = _digest({k: v for k, v in c.items() if k != "digest"})
    with open(p, "w", encoding="utf-8") as f:
        json.dump(c, f)


def test_rewritten_log_is_caught_by_the_witness(world):
    site = _copy(world, "rewritten")
    seed = bytes.fromhex(open(os.path.join(world["reg"].path, "log", "operator.key")).read().strip())
    fake = CertLog.create(str(world["tmp"] / "fake"), seed)
    for e in world["reg"].log.entries:
        if e["verdict"] != "REFUSED":
            fake.append(world["reg"].log.certificate(e["cert_digest"]), subject=e["subject"])
    shutil.rmtree(os.path.join(site, "log"))
    publish_log(str(world["tmp"] / "fake"), os.path.join(site, "log"))
    r = _check(site)
    assert r["verdict"] == "REJECTED"
    assert any("cosigned" in p for p in r["problems"])


def test_rewritten_log_of_the_same_size_is_equivocation(world):
    """Drop the refused change but pad with a no-op so the size matches what the witness saw."""
    site = _copy(world, "same-size")
    reg, doc = world["reg"], world["doc"]
    seed = bytes.fromhex(open(os.path.join(reg.path, "log", "operator.key")).read().strip())
    fake_dir = str(world["tmp"] / "fake2")
    fake = CertLog.create(fake_dir, seed)
    for e in reg.log.entries:
        c = reg.log.certificate(e["cert_digest"])
        if e["verdict"] == "REFUSED":
            from contradish.change import certify_change
            c = certify_change({"layer": "policy", "policy": c["evidence"]["policy"],
                                "update": {"id": "noop", "source": "policy_owner", "effective": "2026-12-05",
                                           "edits": []}}, subject={"agent": "other-agent"})
            fake.append(c, subject="other-agent")
        else:
            fake.append(c, subject=e["subject"])
    shutil.rmtree(os.path.join(site, "log"))
    publish_log(fake_dir, os.path.join(site, "log"))
    r = _check(site)
    assert r["verdict"] == "REJECTED"
    assert any("different history" in p for p in r["problems"]), r["problems"]


def _other_key(key: str) -> str:
    """A different key: keys are random, so one already ending in 00 (1 run in 256) must change otherwise."""
    return key[:-2] + ("ff" if key.endswith("00") else "00")


@pytest.mark.parametrize("edit,expect", [
    (lambda c: c["evidence"]["update"]["edits"][0]["params"].update(restocking_fee_pct=25), "differs from the signed"),
    (lambda c: c["subject"]["registry"].update(after="sha256:" + "0" * 64), "not the one its edits produce"),
    (lambda c: c["subject"]["registry"]["submission"].update(key=_other_key(c["subject"]["registry"]["submission"]["key"])),
     "does not bind"),
])
def test_edited_certificates_are_caught(world, edit, expect):
    site = _copy(world, "edited")
    _rewrite_cert(site, world["out"]["fee"]["certificate"]["digest"], edit)
    r = _check(site)
    assert r["verdict"] == "REJECTED"
    assert any(expect in p for p in r["problems"]), r["problems"]


def test_edited_registration_is_caught(world):
    site = _copy(world, "reg-edited")
    p = os.path.join(site, "commitments", "acme-returns.json")
    doc = json.load(open(p))
    doc["policy"]["clauses"]["R1"]["params"]["return_window_days"] = 7
    json.dump(doc, open(p, "w"))
    r = _check(site)
    assert r["verdict"] == "REJECTED"
    assert any("signature does not verify" in p for p in r["problems"])


def test_unpublished_certificate_and_untrusted_witnesses(world):
    site = _copy(world, "hidden")
    os.remove(os.path.join(site, "log", "certs", world["out"]["short"]["certificate"]["digest"] + ".json"))
    r = _check(site)
    assert r["verdict"] == "REJECTED" and any("not published" in p for p in r["problems"])
    mine = R.Keys().public                                            # a witness the reader trusts, who signed nothing
    r = _check(world["site"], witnesses=[mine], quorum=1)
    assert r["verdict"] == "UNWITNESSED" and r["witnesses"]["size"] == 0 and not r["problems"]
    assert "registration" in r["witnesses"]["unwitnessed"]


# ─────────────────────────────────────────────────────────────────────────────
# Two implementations of the version chain
# ─────────────────────────────────────────────────────────────────────────────

def test_independent_apply_agrees_with_the_policy_program():
    rng = random.Random(7)
    for name in ("returns", "pharmacy_refills"):
        spec = R.canonical_policy(_policy(name))
        for _ in range(60):
            cid = rng.choice([c for c, v in spec["clauses"].items() if v.get("params")])
            p = rng.choice(sorted(spec["clauses"][cid]["params"]))
            old = spec["clauses"][cid]["params"][p]
            new = old + rng.randint(1, 9) if isinstance(old, (int, float)) and not isinstance(old, bool) else old
            u = {"id": "t", "source": "policy_owner", "edits": [{"clause": cid, "params": {p: new}, "text": rng.choice([None, "rewritten"])}]}
            a, b = R.apply_update(spec, u), RC.apply(spec, u)
            assert R.version_digest(a) == RC.digest(b)
            spec = a


def test_publish_is_complete_and_has_no_secret(world):
    site = world["site"]
    for f in ("index.html", "registry.json", "cosignatures.jsonl", "commitments/index.json",
              "commitments/acme-returns.json", "log/log.json", "check/registry_check.py", "check/ed25519.py"):
        assert os.path.exists(os.path.join(site, f)), f
    for root, _, files in os.walk(site):
        assert "operator.key" not in files
    out = subprocess.run([sys.executable, "-I", os.path.join(site, "check", "registry_check.py"), site,
                          "acme-returns", "--as-of", "2026-12-20"], capture_output=True, text=True, cwd=str(world["tmp"]))
    assert out.returncode == 0, out.stdout + out.stderr
    assert "acme-returns: VERIFIED" in out.stdout


# ─────────────────────────────────────────────────────────────────────────────
# The hosted service
# ─────────────────────────────────────────────────────────────────────────────

def test_http_service(tmp_path, monkeypatch):
    from contradish.registry_server import serve
    monkeypatch.setenv("CONTRADISH_REGISTRY_QUIET", "1")
    owner, pricing, legal, witness = R.Keys(), R.Keys(), R.Keys(), R.Keys()
    data = str(tmp_path / "data")
    R.Registry.create(data, witnesses=[{"name": "w", "key": witness.public}], quorum=1, clock=CLOCK)
    httpd = serve(data, "127.0.0.1", 0, registration_token="t0ken", clock=CLOCK)
    t = threading.Thread(target=httpd.serve_forever, daemon=True)
    t.start()
    url = f"http://127.0.0.1:{httpd.server_address[1]}"

    def call(path, obj=None, token=None):
        req = urllib.request.Request(url + path, data=None if obj is None else json.dumps(obj).encode(),
                                     method="GET" if obj is None else "POST",
                                     headers=dict({"Content-Type": "application/json"},
                                                  **({"Authorization": f"Bearer {token}"} if token else {})))
        try:
            with urllib.request.urlopen(req, timeout=30) as r:
                return r.status, r.read()
        except urllib.error.HTTPError as err:
            return err.code, err.read()

    try:
        doc = R.registration("acme-returns", _policy(), {"policy_owner": [owner.public],
                                                         "pricing_team": [pricing.public], "legal": [legal.public]},
                             "policy_owner", owner)
        assert call("/api/commitments", doc)[0] == 401
        assert call("/api/commitments", doc, "t0ken")[0] == 201
        s, b = call("/api/commitments/acme-returns/changes", R.change(doc, FEE, pricing))
        assert s == 200 and json.loads(b)["verdict"] == "CERTIFIED"
        s, b = call("/api/commitments/acme-returns/changes", R.change(doc, SHORT, legal))
        assert s == 200 and json.loads(b)["verdict"] == "REFUSED"
        assert call("/api/commitments/acme-returns/changes", R.change(doc, dict(SHORT, id="f", source="policy_owner"),
                                                                       legal))[0] == 403
        assert call("/api/commitments/other/changes", R.change(doc, dict(FEE, id="g"), pricing))[0] == 400
        s, b = call("/log/checkpoints.jsonl")
        cp = json.loads(b.decode().strip().splitlines()[-1])
        assert call("/api/cosignatures", log_monitor.cosign(R.Keys().seed, cp))[0] == 403
        assert call("/api/cosignatures", log_monitor.cosign(witness.seed, cp))[0] == 200
        for p in ("/log/operator.key", "/../log/operator.key", "/%2e%2e/log/operator.key", "/registry.json/../../x"):
            assert call(p)[0] == 404, p
        assert json.loads(call("/api/commitments")[1]) == ["acme-returns"]
        st = json.loads(call("/api/commitments/acme-returns?as_of=2026-12-20")[1])
        assert st["verdict"] == "VERIFIED" and st["witnesses"]["size"] == 3
        r = RC.check(RC.load(url, ["acme-returns"]), "acme-returns", witnesses=[witness.public], quorum=1)
        assert r["verdict"] == "VERIFIED" and r["witnesses"]["size"] == 3
    finally:
        httpd.shutdown()
        httpd.server_close()


# ─────────────────────────────────────────────────────────────────────────────
# Witnessing is required, time runs forward, and inputs are exact
# ─────────────────────────────────────────────────────────────────────────────

def _rewrite_without_refused(world, name):
    """An operator rewrites the log to drop the refused change, re-signs it, and withholds every cosignature."""
    site = _copy(world, name)
    data = world["reg"].path
    with open(os.path.join(data, "log", "operator.key"), encoding="utf-8") as f:
        seed = bytes.fromhex(f.read().strip())
    fake = CertLog.create(str(world["tmp"] / (name + "-log")), seed, CLOCK)
    for e in world["reg"].log.entries:
        if e["verdict"] != "REFUSED":
            fake.append(world["reg"].log.certificate(e["cert_digest"]), subject=e["subject"])
    shutil.rmtree(os.path.join(site, "log"))
    publish_log(fake.path, os.path.join(site, "log"))
    open(os.path.join(site, "cosignatures.jsonl"), "w").close()
    return site


def test_withheld_cosignature_is_not_verified(world):
    site = _rewrite_without_refused(world, "withheld")
    quiet = _check(site)
    assert quiet["verdict"] == "UNWITNESSED" and not quiet["problems"]
    assert RC.main([site, "acme-returns", "--as-of", "2026-12-20"]) == 3
    # the witness publishes its own cosignatures; read alongside, they expose the rewrite
    own = str(world["tmp"] / "witness-cosignatures.jsonl")
    shutil.copy(os.path.join(world["site"], "cosignatures.jsonl"), own)
    loud = RC.check(RC.load(site, ["acme-returns"], [own]), "acme-returns")
    assert loud["verdict"] == "REJECTED"
    assert RC.main([site, "acme-returns", "--cosignatures", own]) == 1
    assert RC.main([world["site"], "acme-returns", "--cosignatures", own]) == 0


def test_no_quorum_required_is_said_plainly(world):
    r = _check(world["site"], quorum=0)
    assert r["verdict"] == "VERIFIED" and any("no witness quorum was required" in n for n in r["notes"])


def LATER():
    return "2026-12-20T12:00:00+00:00"


def test_backdated_change_refused_at_the_door(world):
    k, doc = world["keys"], world["doc"]
    reg = R.Registry(world["reg"].path, LATER)
    size = reg.log.size
    with pytest.raises(R.RegistryError) as e:                       # pricing holds no power to change the past
        reg.submit(R.change(doc, dict(FEE, id="back", effective="2026-12-05"), k["pricing"]))
    assert e.value.status == 400 and "no power to change the past" in str(e.value)
    with pytest.raises(R.RegistryError) as e:                       # nobody reaches before the registration
        reg.submit(R.change(doc, dict(FEE, id="older", effective="2026-11-15"), k["pricing"]))
    assert "before the commitment was registered" in str(e.value)
    for i, bad in enumerate(("2026-12-21\n", "2026-02-30", " 2026-12-21")):
        with pytest.raises(R.RegistryError):
            reg.submit(R.change(doc, dict(FEE, id=f"bad{i}", effective=bad), k["pricing"]))
    assert reg.log.size == size


def test_backdated_change_logged_by_the_operator_is_caught(world):
    k, doc = world["keys"], world["doc"]
    reg = R.Registry(world["reg"].path, LATER)
    reg.today = lambda: "2000-01-01"                   # an operator whose door lets backdated changes through
    reg.submit(R.change(doc, dict(FEE, id="back", effective="2026-12-05"), k["pricing"]))
    reg.publish(world["site"])
    r = _check(world["site"])
    assert r["verdict"] == "REJECTED" and any("backdated" in p for p in r["problems"])


def test_leaves_out_of_time_order_are_caught(world):
    site = _copy(world, "time")
    p = os.path.join(site, "log", "entries.jsonl")
    with open(p, encoding="utf-8") as f:
        rows = [json.loads(x) for x in f if x.strip()]
    rows[2]["logged_at"] = "2026-11-01T00:00:00+00:00"
    with open(p, "w", encoding="utf-8") as f:
        f.write("".join(json.dumps(x, sort_keys=True) + "\n" for x in rows))
    r = _check(site)
    assert r["verdict"] == "REJECTED" and any("logged at 2026-11-01" in x for x in r["problems"])


def test_nothing_governs_before_registration(world):
    r = _check(world["site"], as_of="2026-11-30", claimed=world["out"]["fee"]["version"])
    assert r["governing"]["version"] is None and "not registered until 2026-12-01" in r["governing"]["explanation"]
    assert r["claimed"]["matches"] is False


def test_unknown_clause_is_refused_at_the_door(world):
    k, doc = world["keys"], world["doc"]
    size = world["reg"].log.size
    with pytest.raises(R.RegistryError) as e:
        world["reg"].submit(R.change(doc, {"id": "ghost", "source": "policy_owner", "content": "x",
                                           "effective": "2026-12-10",
                                           "edits": [{"clause": "R99", "params": {"a": 1}}]}, k["owner"]))
    assert e.value.status == 400 and "R99" in str(e.value)
    assert world["reg"].log.size == size


def test_ids_and_registration_times_are_exact(tmp_path):
    reg = R.Registry.create(str(tmp_path / "d"), clock=CLOCK)
    owner = R.Keys()
    for cid, at in (("acme\n", "2026-12-01T00:00:00+00:00"), ("acme", "not-a-date")):
        doc = R.registration(cid, _policy(), {"policy_owner": [owner.public]}, "policy_owner", owner, registered_at=at)
        with pytest.raises(R.RegistryError):
            reg.register(doc)
    assert reg.commitments() == [] and reg.log.size == 0


def test_the_registration_alone_binds_keys():
    pol = _policy()
    assert any("keys" in s for s in pol["sources"].values())
    spec = R.canonical_policy(pol)
    assert not any("keys" in s or "key_note" in s for s in spec["sources"].values())


# ─────────────────────────────────────────────────────────────────────────────
# Two clocks: the power to change the past, ratification, and what was known when
# ─────────────────────────────────────────────────────────────────────────────

@pytest.fixture
def retro(tmp_path):
    """A registry whose clock moves: registered Dec 1, the policy owner may change the past for R3."""
    now = ["2026-12-01T09:00:00+00:00"]
    clock = lambda: now[0]  # noqa: E731
    owner, pricing, legal = R.Keys(), R.Keys(), R.Keys()
    reg = R.Registry.create(str(tmp_path / "data"), clock=clock)
    doc = R.registration("acme-returns", _policy(), {"policy_owner": [owner.public], "pricing_team": [pricing.public],
                                                     "legal": [legal.public]}, "policy_owner", owner,
                         registered_at=now[0], retroactive={"policy_owner": ["R3"]})
    reg.register(doc)
    return {"reg": reg, "doc": doc, "now": now, "site": str(tmp_path / "site"),
            "keys": {"owner": owner, "pricing": pricing, "legal": legal}}


def test_retroactive_power_is_declared_scoped_and_visible(retro):
    reg, doc, k, now = retro["reg"], retro["doc"], retro["keys"], retro["now"]
    now[0] = "2026-12-03T10:00:00+00:00"
    reg.submit(R.change(doc, FEE, k["pricing"]))                                  # forward: fee 20% from Dec 10
    now[0] = "2026-12-20T10:00:00+00:00"
    with pytest.raises(R.RegistryError):                                          # R1 is outside the owner's retro power
        reg.submit(R.change(doc, dict(LONG, id="w45_back", effective="2026-12-05"), k["owner"]))
    annul = {"id": "fee_annulled", "source": "policy_owner", "content": "The 20% fee never applied; it is 15%.",
             "effective": "2026-12-10", "edits": [{"clause": "R3", "params": {"restocking_fee_pct": 15}}]}
    r = reg.submit(R.change(doc, annul, k["owner"]))
    assert r["verdict"] == "CERTIFIED"
    reg.publish(retro["site"])
    b = RC.load(retro["site"], ["acme-returns"])
    now_view = RC.check(b, "acme-returns", "2026-12-12", quorum=0)
    assert now_view["verdict"] == "VERIFIED"
    assert any(c.get("retroactive") for c in now_view["changes"] if c["id"] == "fee_annulled")
    g = now_view["governing"]
    assert g["version"] == R.version_digest(_policy_spec(doc)) and g["revised_after"][0]["id"] == "fee_annulled"
    fee20 = R.version_digest(R.apply_update(doc["policy"], FEE))
    assert g["version_on_the_day"] == fee20
    then = RC.check(b, "acme-returns", "2026-12-12", quorum=0, as_known_at="2026-12-15")
    assert then["governing"]["version"] == fee20 and "revised_after" not in then["governing"]
    c = RC.check(b, "acme-returns", "2026-12-12", claimed=fee20, quorum=0)["claimed"]
    assert not c["matches"] and c["matched_when_decided"]
    assert RC.main([retro["site"], "acme-returns", "--as-of", "2026-12-12", "--claimed", fee20, "--quorum", "0"]) == 0


def _policy_spec(doc):
    return doc["policy"]


def test_retroactive_grant_cannot_be_forged_in_the_published_registration(retro):
    reg, doc, k, now = retro["reg"], retro["doc"], retro["keys"], retro["now"]
    now[0] = "2026-12-20T10:00:00+00:00"
    reg.submit(R.change(doc, {"id": "back", "source": "policy_owner", "content": "x", "effective": "2026-12-05",
                              "edits": [{"clause": "R3", "params": {"restocking_fee_pct": 18}}]}, k["owner"]))
    reg.publish(retro["site"])
    p = os.path.join(retro["site"], "commitments", "acme-returns.json")
    d = json.load(open(p))
    d["retroactive"] = {"policy_owner": ["*"], "pricing_team": ["*"]}
    json.dump(d, open(p, "w"))
    r = RC.check(RC.load(retro["site"], ["acme-returns"]), "acme-returns", quorum=0)
    assert r["verdict"] == "REJECTED"


def test_ratification_adopts_a_refused_change(retro):
    reg, doc, k, now = retro["reg"], retro["doc"], retro["keys"], retro["now"]
    now[0] = "2026-12-04T10:00:00+00:00"
    assert reg.submit(R.change(doc, SHORT, k["legal"]))["verdict"] == "REFUSED"
    bad = dict(SHORT, id="r_bad", source="policy_owner", ratifies="w14",
               edits=[{"clause": "R1", "params": {"return_window_days": 10}}])
    with pytest.raises(R.RegistryError) as e:
        reg.submit(R.change(doc, bad, k["owner"]))
    assert "exactly the edits" in str(e.value)
    with pytest.raises(R.RegistryError):
        reg.submit(R.change(doc, dict(SHORT, id="r_none", source="policy_owner", ratifies="nope"), k["owner"]))
    ok = dict(SHORT, id="r_w14", source="policy_owner", ratifies="w14", content="Adopting legal's 14-day window.")
    assert reg.submit(R.change(doc, ok, k["owner"]))["verdict"] == "CERTIFIED"
    with pytest.raises(R.RegistryError) as e:
        reg.submit(R.change(doc, dict(ok, id="r_again"), k["owner"]))
    assert "already been ratified" in str(e.value)
    reg.publish(retro["site"])
    r = RC.check(RC.load(retro["site"], ["acme-returns"]), "acme-returns", "2026-12-06", quorum=0)
    assert r["verdict"] == "VERIFIED"
    assert next(c for c in r["changes"] if c["id"] == "r_w14")["ratifies"] == "w14"
    assert "r_w14" in r["governing"]["in_force"]
