import json
import os
import subprocess
import sys

from contradish import org_check as K
from contradish import org_demo as D
from contradish import orgid as O

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def test_demo_accepts_the_real_commitment_and_refuses_every_fake():
    res = D.run()
    got = {c["name"]: (c["result"]["verdict"], c["expect"]) for c in res["cases"]}
    assert all(v == e for v, e in got.values()), got
    assert got["a real commitment"][0] == "ACCEPTED"
    spoof = [c for c in res["cases"] if c["name"] == "a spoofed Director"][0]["result"]
    assert any("a title in a message is not authority" in t for _, t in spoof["problems"])


def _acme(tmp):
    acme = O.Org.create("acme.example", "Acme", log_dir=str(tmp / "log"))
    acme.add_person("abebe", "Director")
    acme.give_authority("purchase", ["abebe"], max=100_000)
    acme.add_agent("bot")
    web = str(tmp / "web")
    acme.publish(web)
    g = acme.grant("abebe", "bot", "purchase", max=50_000)
    return acme, web, acme.commit("bot", g, to="globex.example", amount=1_000)


def test_a_tampered_document_or_wrong_domain_is_refused(tmp_path):
    acme, web, receipt = _acme(tmp_path)
    assert K.verify(receipt, resolve={"acme.example": web}, to="globex.example")["verdict"] == "ACCEPTED"
    assert K.verify(receipt, resolve={"acme.example": web}, to="initech.example")["verdict"] == "REFUSED"
    p = os.path.join(web, ".well-known", "contradish.json")
    doc = json.load(open(p))
    doc["authority"]["purchase"]["max"] = 10_000_000           # someone edits the published limit
    r = K.verify(receipt, document=doc)
    assert r["verdict"] == "REFUSED" and any(c == "document" for c, _ in r["problems"])
    other = O.Org.create("evil.example", "Evil")
    other.add_agent("bot")
    r = K.verify(receipt, document=other.document())
    assert any(c == "document" for c, _ in r["problems"])


def test_org_check_runs_standalone_with_two_files(tmp_path):
    acme, web, receipt = _acme(tmp_path)
    rp = tmp_path / "receipt.json"
    rp.write_text(json.dumps(receipt))
    for f in ("org_check.py", "ed25519.py"):
        (tmp_path / f).write_bytes(open(os.path.join(HERE, "contradish", f), "rb").read())
    p = subprocess.run([sys.executable, "-I", str(tmp_path / "org_check.py"), str(rp), "--resolve",
                        f"acme.example={web}", "--require-log", "--json"], capture_output=True, text=True,
                       cwd=str(tmp_path), timeout=120)
    assert p.returncode == 0, p.stdout + p.stderr
    assert json.loads(p.stdout)["verdict"] == "ACCEPTED"
    code = open(os.path.join(HERE, "contradish", "org_check.py")).read()
    assert "import contradish" not in code and "from contradish" not in code


def test_mcp_verify_commitment(tmp_path):
    from contradish import mcp_server as M
    acme, web, receipt = _acme(tmp_path)
    r = M.handle({"jsonrpc": "2.0", "id": 1, "method": "tools/call",
                  "params": {"name": "verify_commitment",
                             "arguments": {"receipt": receipt, "resolve": {"acme.example": web}}}})["result"]
    assert r["structuredContent"]["verdict"] == "ACCEPTED"


def test_pinning_refuses_a_replaced_document(tmp_path):
    acme, web, receipt = _acme(tmp_path)
    key = json.load(open(os.path.join(web, ".well-known", "contradish.json")))["root_key"]
    ok = K.verify(receipt, resolve={"acme.example": web}, pin=key)
    assert ok["verdict"] == "ACCEPTED" and ok["summary"]["trust"] == "pinned root key"
    unpinned = K.verify(receipt, resolve={"acme.example": web})
    assert unpinned["verdict"] == "ACCEPTED" and unpinned["summary"]["trust"].startswith("the domain alone")
    thief = O.Org.create("acme.example", "Acme")
    thief.add_person("abebe", "Director")
    thief.give_authority("purchase", ["abebe"], max=10**9)
    thief.add_agent("bot")
    fake = thief.commit("bot", thief.grant("abebe", "bot", "purchase", max=10**8), to="globex.example", amount=10**7)
    assert K.verify(fake, document=thief.document())["verdict"] == "ACCEPTED"   # self-consistent, domain-only
    r = K.verify(fake, document=thief.document(), pin=key)
    assert r["verdict"] == "REFUSED" and any("pinned" in t for _, t in r["problems"])


def test_a_revoked_grant_is_refused(tmp_path):
    acme, web, receipt = _acme(tmp_path)
    acme.revoke_grant(receipt["commitment"]["grant"])
    acme.publish(web)
    r = K.verify(receipt, resolve={"acme.example": web})
    assert r["verdict"] == "REFUSED" and any("revoked" in t for _, t in r["problems"])


def test_scopes_nest_and_times_are_instants(tmp_path):
    acme = O.Org.create("acme.example", "Acme")
    acme.add_person("abebe", "Director")
    acme.give_authority("purchase", ["abebe"], max=100_000)
    acme.add_agent("bot")
    doc = acme.document()
    g = acme.grant("abebe", "bot", "purchase/sensors", max=50_000, expires="2026-12-08T10:00:00Z")
    c = acme.commit("bot", g, to="globex.example", amount=1_000)
    assert K.verify(c, document=doc, at="2026-12-08T02:00:00-07:00")["verdict"] == "ACCEPTED"   # 09:00 UTC
    late = K.verify(c, document=doc, at="2026-12-08T09:00:00-07:00")                            # 16:00 UTC
    assert late["verdict"] == "REFUSED" and any("expired" in t for _, t in late["problems"])
    assert K.verify(c, document=doc, at="2026-12-08T09:00:00")["verdict"] == "REFUSED"         # no offset
    wide = acme.grant("abebe", "bot", "purchase/sensors", max=50_000)
    c2 = acme.commit("bot", wide, to="globex.example", amount=1_000)
    c2["commitment"]["scope"] = "purchase"                                                      # wider than the grant
    c2["commitment"] = O._sign(acme._seeds["bot"], O.P_COMMIT, c2["commitment"])
    r = K.verify(c2, document=doc, at="2026-12-08")
    assert r["verdict"] == "REFUSED" and any("outside the grant" in t for _, t in r["problems"])
