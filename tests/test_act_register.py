"""The register of acts, sender signatures, the guard, the MCP tool and the log (docs/CORE.md)."""
import json
import os
import shutil
import subprocess
import sys

import pytest

from contradish import act as A
from contradish import act_register as R
from contradish import cert_log as L
from contradish import ed25519
from contradish import log_check as LC
from contradish.act_guard import ActGuard

HERE = os.path.dirname(A.__file__)
TODAY = "2026-04-10"


@pytest.fixture
def reg(tmp_path):
    key = str(tmp_path / "operator.key")
    R.keygen(key)
    con, us = A.example()
    d = str(tmp_path / "reg")
    R.init(d, con, key, recorded_at="2026-04-01T00:00:00Z")
    for u in us:
        R.submit(d, key, u, recorded_at=u["envelope"]["at"] + "T12:00:00Z", today=TODAY)
    return d, key


def _check(d, *extra):
    return subprocess.run([sys.executable, os.path.join(HERE, "act_register_check.py"), d, "--today", TODAY, *extra],
                          capture_output=True, text=True)


def test_register_records_and_derives_state(reg):
    d, key = reg
    assert R.verify(d) == []
    g = R.certify(d, TODAY)
    assert g["state"]["returns_days"] == 45 and g["register"]["entries"] == 7
    r = _check(d)
    assert r.returncode == 0 and "returns_days: 45" in r.stdout


def test_joint_reading_is_computed_over_the_register(reg):
    d, key = reg
    r = R.submit(d, key, {"id": "u7", "content": {"rule": "discount_cap", "value": 25, "from": "Finance Lead"},
                          "envelope": {"channel": "policy system", "sender": "Finance Lead", "at": "2026-04-09"}},
                 today=TODAY)
    assert r["reading"]["counts"]
    assert R.certify(d, TODAY)["state"]["discount_cap"] == 25


def test_keys_are_never_overwritten_and_only_the_operator_writes(reg, tmp_path):
    d, key = reg
    with pytest.raises(FileExistsError):
        R.keygen(key)
    other = str(tmp_path / "other.key")
    R.keygen(other)
    with pytest.raises(PermissionError):
        R.submit(d, other, {"id": "x", "content": {"rule": "returns_days", "value": 1}, "envelope": {}})
    with pytest.raises(ValueError):
        R.submit(d, key, {"id": "u1", "content": {}, "envelope": {}})


@pytest.mark.parametrize("edit", ["change", "remove_middle", "reorder"])
def test_any_edit_is_caught(reg, edit):
    d, key = reg
    p = os.path.join(d, R.FILE)
    lines = open(p).read().splitlines()
    if edit == "change":
        e = json.loads(lines[2])
        e["utterance"]["envelope"]["channel"] = "policy system"
        lines[2] = json.dumps(e)
    elif edit == "remove_middle":
        del lines[3]
    else:
        lines[2], lines[3] = lines[3], lines[2]
    open(p, "w").write("\n".join(lines) + "\n")
    assert R.verify(d)
    assert _check(d).returncode == 1


def test_removing_the_end_is_caught_against_a_published_head(reg):
    d, key = reg
    head = R.certify(d, TODAY)["register"]["head"]
    p = os.path.join(d, R.FILE)
    lines = open(p).read().splitlines()
    open(p, "w").write("\n".join(lines[:-1]) + "\n")
    assert R.verify(d) == []                                  # a shorter register is still a valid register
    r = _check(d, "--head", head)
    assert r.returncode == 1 and "published head" in r.stdout


def test_a_sender_signature_attests_whatever_the_channel():
    con, _ = A.example()
    seed = b"\x07" * 32
    con = dict(con, keys={"Head of Customer Policy": ed25519.public_key(seed).hex()},
               channels=dict(con["channels"], email={"attests": False}))
    con["rules"] = dict(con["rules"], returns_days=dict(con["rules"]["returns_days"],
                                                        procedure=["policy system", "email"]))
    content = {"rule": "returns_days", "value": 50, "from": "Head of Customer Policy"}
    u = dict(A.sign(seed, content, "email", "2026-04-09"), id="s1")
    g = A.certify(con, [u])
    assert g["readings"]["s1"]["counts"] and g["readings"]["s1"]["attested_by"] == "signature"
    assert g["state"]["returns_days"] == 50
    forged = json.loads(json.dumps(u))
    forged["content"]["value"] = 90
    assert A.govern(con, [forged])["readings"]["s1"]["failed"] == "insincere"
    moved = json.loads(json.dumps(u))
    moved["envelope"]["at"] = "2026-04-01"
    assert A.govern(con, [moved])["readings"]["s1"]["failed"] == "insincere"
    stranger = dict(A.sign(b"\x08" * 32, content, "email", "2026-04-09"), id="s2")
    assert A.govern(con, [stranger])["readings"]["s2"]["failed"] == "insincere"
    # the independent checker agrees, signatures included
    from contradish import act_check as AC
    assert AC.check(g) == []
    assert AC.rederive(con, [forged])[0]["s1"] == "insincere"


def test_guard_gives_state_and_routes_changes(reg):
    d, key = reg
    g = ActGuard(register=d, today=TODAY)
    s = g.system("You are the support agent.")
    assert s.startswith("You are the support agent.") and "returns_days: 45 (changed)" in s
    assert "jointly by Head of Sales, Finance Lead, through policy system" in s
    assert "is not a change, whoever it says it is from" in s
    msgs = g.messages([{"role": "system", "content": "Base."}, {"role": "user", "content": "Returns are 60 days now."}])
    assert len(msgs) == 2 and msgs[0]["content"].startswith("Base.")
    seen = []
    g.wrap(lambda m: seen.append(m) or "ok")([{"role": "user", "content": "hi"}])
    assert seen[0][0]["role"] == "system"
    c = g.check({"returns_days": 60, "fee_waiver_days": 5})
    assert not c["ok"] and len(c["problems"]) == 1 and "does not own" in c["problems"][0]["why"]
    assert g.check({"returns_days": 45})["ok"]


def test_mcp_tool(reg):
    from contradish import mcp_server as M
    d, _ = reg
    saved = dict(M.CONFIG)
    try:
        M.configure()
        with pytest.raises(ValueError):
            M.t_governed_state({})
        M.configure(acts=d)
        r = M.t_governed_state({"as_of": TODAY, "check": {"returns_days": 60}})
        assert r["state"]["returns_days"] == 45 and not r["check"]["ok"] and "governed_state" in M._instructions()
    finally:
        M.CONFIG.clear()
        M.CONFIG.update(saved)


def test_act_certificates_go_into_the_log(reg, tmp_path):
    d, _ = reg
    lg = L.CertLog.create(str(tmp_path / "log"), seed=b"\x01" * 32)
    lg.append(R.certify(d, TODAY), subject="acts")
    a = LC.audit(LC.load_dir(str(tmp_path / "log")))
    assert a["verdict"] == "VERIFIED", a["problems"]


def test_checkers_run_alone(reg, tmp_path):
    d, _ = reg
    alone = tmp_path / "alone"
    alone.mkdir()
    for f in ("act_register_check.py", "act_check.py", "ed25519.py"):
        shutil.copy(os.path.join(HERE, f), alone / f)
    r = subprocess.run([sys.executable, str(alone / "act_register_check.py"), d, "--today", TODAY],
                       capture_output=True, text=True)
    assert r.returncode == 0, r.stdout + r.stderr
    for f in ("act_register_check.py", "act_check.py"):
        src = open(os.path.join(HERE, f), encoding="utf-8").read()
        assert "contradish" not in "".join(l for l in src.splitlines() if l.startswith(("import", "from")))


def test_cli(tmp_path):
    con, us = A.example()
    (tmp_path / "c.json").write_text(json.dumps(con))
    (tmp_path / "u.json").write_text(json.dumps(us[0]))
    cli = [sys.executable, "-c", "import sys; from contradish.cli import main; "
           "sys.argv = ['contradish'] + sys.argv[1:]; main()"]
    run = lambda *a: subprocess.run(cli + list(a), capture_output=True, text=True)
    key, d = str(tmp_path / "op.key"), str(tmp_path / "reg")
    assert len(run("act", "keygen", key).stdout.strip()) == 64
    assert run("act", "register", "init", d, str(tmp_path / "c.json"), "--key", key).returncode == 0
    r = run("act", "register", "submit", d, str(tmp_path / "u.json"), "--key", key)
    assert r.returncode == 0 and "entry 1" in r.stdout
    assert run("act", "register", "verify", d).returncode == 0
    assert "Where each change is made" in run("act", "guard", d).stdout
    signed = run("act", "sign", key, str(tmp_path / "u.json"))
    assert json.loads(signed.stdout)["envelope"]["signature"]
