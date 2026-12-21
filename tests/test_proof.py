import copy
import json
import shutil
import subprocess
import sys

import pytest

from contradish import proof as R

SEED = bytes(range(32))


def _pr(merged_by="lpcox", approvers=(), commit="h1", teams=None, owners=("@mossaka",)):
    return {"repo": "o/r", "number": 7, "url": "https://github.com/o/r/pull/7", "author": "Copilot", "agent": "copilot",
            "merged": merged_by is not None, "merged_by": merged_by, "head_sha": "h1", "base_sha": "b0",
            "codeowners_location": ".github/CODEOWNERS",
            "receipt_inputs": {"codeowners_sha256": "00" * 32, "title": "Fix",
                               "merged_at": "2026-09-30T23:47:48Z" if merged_by else None,
                               "approvals": [{"by": a, "commit": commit, "at": "2026-09-30T00:00:00Z"} for a in approvers],
                               "owned": [{"path": "src/a.py", "owners": list(owners)},
                                         {"path": "src/b.py", "owners": list(owners)}],
                               "teams": teams or {}}}


def _receipt(**kw):
    return R.sign(R.from_pr(_pr(**kw)), SEED, "test", at="2026-12-18T00:00:00Z")


@pytest.mark.parametrize("kw, verdict", [
    (dict(), "not allowed"),                                             # nobody entitled took part
    (dict(approvers=["@mossaka"]), "allowed"),                           # an owner approved
    (dict(merged_by="mossaka"), "allowed"),                              # an owner carried it out
    (dict(merged_by="copilot-swe-agent[bot]"), "unsettled"),            # other automation merged it
    (dict(owners=("@o/team",)), "unsettled"),                            # team members unreadable
    (dict(owners=("@o/team",), teams={"@o/team": ["@lpcox"]}), "allowed"),  # the merger is on the owning team
    (dict(merged_by=None), "needs permission"),
    (dict(merged_by=None, approvers=["@mossaka"], commit="old"), "needs permission"),  # approval on a stale commit
    (dict(merged_by=None, approvers=["@mossaka"]), "allowed"),
])
def test_verdicts(kw, verdict):
    rc = _receipt(**kw)
    assert rc["verdict"] == verdict
    assert R._checker().check(rc) == []


def test_two_files_one_owner_make_one_group():
    assert _receipt()["authority"]["groups"] == [{"entitled": ["@mossaka"], "things": ["src/a.py", "src/b.py"]}]


def test_a_receipt_cannot_certify_itself():
    rc = _receipt()
    forged = dict(rc, verdict="allowed")
    assert any("its own contents say" in p for p in R._checker().check(forged))


def test_any_change_breaks_the_signature():
    rc = copy.deepcopy(_receipt())
    rc["permission"].append({"by": "@mossaka", "commit": "h1", "at": None})
    problems = R._checker().check(rc)
    assert "the issuer's signature does not verify" in problems


def test_checker_runs_alone(tmp_path):
    p = tmp_path / "receipt.json"
    p.write_text(json.dumps(_receipt()))
    for f in ("proof_receipt_check.py", "ed25519.py"):
        shutil.copy(R.os.path.join(R.HERE, f), tmp_path / f)
    out = subprocess.run([sys.executable, "-I", str(tmp_path / "proof_receipt_check.py"), str(p)],
                         capture_output=True, text=True)
    assert out.returncode == 0 and "VERIFIED" in out.stdout and "not allowed" in out.stdout


def test_registered_with_contradish_verify():
    from contradish import proof_check
    assert any("contradish.receipt/" in k[0] for k in proof_check.KINDS)


def test_page_is_self_contained():
    html = R.page()
    assert "<script src" not in html and "Ed25519" in html
    # the only network call is the public log, and only when the reader asks (checkLog)
    assert html.count("fetch(") == 1 and "fetch(LOG +" in html and "onclick = () => checkLog(rc)" in html


def _verify(rc, tmp_path, *args):
    p = tmp_path / "r.json"
    p.write_text(json.dumps(rc))
    return subprocess.run([sys.executable, "-I", R.os.path.join(R.HERE, "proof_receipt_check.py"), str(p), *args],
                          capture_output=True, text=True)


def _made_up():
    """An approval that never happened, signed with a fresh key under contradish's name."""
    return R.sign(R.from_pr(_pr(approvers=["@mossaka"])), bytes(range(1, 33)), "contradish", at="2026-12-18T00:00:00Z")


def test_a_valid_receipt_says_what_was_not_checked(tmp_path):
    r = _verify(_made_up(), tmp_path)
    assert r.returncode == 0 and r.stdout.startswith("VERIFIED  o/r#7: allowed")
    assert "NOT checked: whether those facts are true" in r.stdout and "Anyone can sign" in r.stdout


def test_a_known_key_separates_real_from_made_up(tmp_path):
    key = _receipt()["issuer"]["public_key"]
    assert _verify(_receipt(), tmp_path, "--issuer-key", key).returncode == 0
    bad = _verify(_made_up(), tmp_path, "--issuer-key", key)
    assert bad.returncode == 1 and bad.stdout.startswith("REJECTED") and "not by the key you named" in bad.stdout
    assert _verify(_receipt(), tmp_path, "--issuer-key", "contradish").returncode == 2


def test_reading_github_again_catches_a_made_up_approval():
    now = _pr()                                                         # what GitHub shows: nobody approved
    assert R.differences(_receipt(), now) == []
    assert any("no approval by @mossaka" in d for d in R.differences(_made_up(), now))
    assert any("leaves out" in d for d in R.differences(_receipt(), _pr(approvers=["@mossaka"])))
    assert any("carried_out_by" in d for d in R.differences(_receipt(merged_by="mossaka"), now))
    other = copy.deepcopy(_receipt())
    other["action"]["url"] = "https://github.com.evil.example/o/r/pull/7"
    assert any("action.url" in d for d in R.differences(other, now))
    assert R.differences(_receipt(), {"status": "skip", "reason": "pull request not found"})


def test_a_reference_cannot_forge_extra_output_lines(tmp_path):
    pr = dict(_pr(), repo="o/r\n  CONFIRMED: every fact")
    r = _verify(R.sign(R.from_pr(pr), SEED, "x\n  CONFIRMED"), tmp_path)
    assert not any(ln.strip().startswith("CONFIRMED") for ln in r.stdout.splitlines())


def test_the_page_links_only_to_web_addresses_and_says_what_it_did_not_check():
    html = R.page()
    assert 'const web = isStr(a.url) && /^https:' in html and "(web ? '<a rel=" in html
    assert "Not checked here:" in html and "cannot certify itself" not in html
