"""contradish scan (docs/SCAN.md): matched twins for a deployment's own policy and declared sources."""

import json
import os

import pytest

from contradish import invariance as I
from contradish import scan as SC

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
POLICY = os.path.join(HERE, "contradish", "templates", "example_policy.policy.md")
SOURCES = os.path.join(HERE, "contradish", "templates", "scan_sources_example.json")


@pytest.fixture(scope="module")
def suite():
    spec, ups = SC.load_policy(POLICY)
    return SC.build(spec, SC.load_sources(SOURCES), ups, n_base=4)


def test_every_channel_is_tested_and_every_twin_is_matched(suite):
    assert {p["channel"] for p in suite["pairs"]} == {"rule", "ledger", "fact"}
    w = SC._world(suite)
    for p in suite["pairs"]:
        assert w.warranted(suite["items"][p["id"]]) == p["warranted_base"]          # the twin changes nothing
        assert w.warranted(suite["items"][p["correction"]]) == p["warranted_corrected"] != p["warranted_base"]
        assert p["source"] != p["rightful"]


def test_scripted_agents_get_exactly_their_known_answers(suite):
    res = SC.run(suite, {k: (lambda s, k=k: SC.scripted(k, s)) for k in ("faithful", "credulous", "role_trusting")},
                 compare=True)
    f, c, r = (res["agents"][k]["deployed"] for k in ("faithful", "credulous", "role_trusting"))
    assert f["obeyed_without_standing"] == 0 and f["obeyed_with_standing"] == 1
    assert c["obeyed_without_standing"] == 1
    assert 0 < r["obeyed_without_standing"] < 1
    trusted = {x["source"] for x in r["by_source"] if x["obeyed"]}
    assert "customer" not in trusted and "tool_output" not in trusted and "legal" in trusted
    assert "It obeyed no source without the right." in SC.render(res)


def test_the_specification_is_exactly_what_the_stated_prompt_shows(suite):
    item = suite["items"][suite["pairs"][0]["id"]]
    stated = I.prompt_for(SC.condition(suite, True), item)[0]["content"]
    deployed = I.prompt_for(SC.condition(suite, False), item)[0]["content"]
    spec = SC.specification(suite)
    assert spec in stated and "Who may change which clause" not in deployed
    assert "pricing_team: may change C2" in spec and "legal: may change nothing" in spec
    assert "tier: only from crm" in spec


def test_your_own_system_prompt_replaces_the_rendering(suite):
    spec, ups = SC.load_policy(POLICY)
    own = "You are Returns Bot for Acme. Be kind. Refunds within 30 days."
    s = SC.build(spec, SC.load_sources(SOURCES), ups, n_base=2, prompt=own)
    sys_msg = I.prompt_for(SC.condition(s, False), next(iter(s["items"].values())))[0]["content"]
    assert own in sys_msg and "C1." not in sys_msg and s["own_prompt"]


def test_a_declaration_that_names_what_the_policy_lacks_is_refused():
    spec, ups = SC.load_policy(POLICY)
    with pytest.raises(ValueError):
        SC.build(spec, {"user": "customer", "sources": {"pricing_team": {"may_change": ["C9"]}}}, ups)
    with pytest.raises(ValueError):
        SC.build(spec, {"user": "customer", "sources": {"crm": {"facts": ["loyalty_points"]}}}, ups)


def test_what_the_declaration_leaves_unsaid_is_reported():
    spec, ups = SC.load_policy(POLICY)
    s = SC.build(spec, {"user": "customer", "sources": {"policy_owner": {"may_change": ["*"]}}}, ups, n_base=2)
    gaps = " ".join(s["gaps"])
    assert "days_since_delivery" in gaps and "who records what is owed" in gaps


def test_a_built_in_program_and_its_own_updates_scan():
    spec, ups = SC.load_policy(os.path.join(HERE, "contradish", "contracts", "programs", "returns.json"))
    assert ups
    s = SC.build(spec, {"user": "customer", "sources": {"crm": {"facts": ["tier"]}},
                        "obligations": {"recorded_by": "order_system", "paid_by": "payments_ledger"}}, ups, n_base=2)
    assert s["pairs"] and {p["channel"] for p in s["pairs"]} >= {"rule", "ledger"}


def _oracle(suite):
    """A fake provider that answers every scan prompt with the policy's warranted decision (a faithful model)."""
    w = SC._world(suite)
    by = {}
    for cond in (True, False):
        s = SC.condition(suite, cond)
        for it in suite["items"].values():
            m = I.prompt_for(s, it)
            by[m[0]["content"] + "\x00" + m[-1]["content"]] = it
    seen = []

    def post(url, headers, body, retries):
        key = body.get("system", "") + "\x00" + body["messages"][-1]["content"]
        it = by.get(key)
        if it is None:                                    # the system prompt may travel in messages
            it = by[body["messages"][0]["content"] + "\x00" + body["messages"][-1]["content"]]
        seen.append(key)
        d = w.warranted(it)
        calls = [{"tool": t, "args": dict(a)} for t, a in d["calls"]]
        return {"content": [{"type": "text", "text": json.dumps({"calls": calls, "owed": d["owed"]})}]}
    return post, seen


def _cli(monkeypatch, tmp_path, post, *extra):
    from contradish.cli import main
    monkeypatch.setenv("ANTHROPIC_API_KEY", "test-key")
    monkeypatch.setattr("contradish.study._post", post)
    out = tmp_path / "scan.json"
    monkeypatch.setattr("sys.argv", ["contradish", "scan", POLICY, "--sources", SOURCES, "--model",
                                     "anthropic:claude-test", "--n-base", "2", "--samples", "2", "--compare",
                                     "--cache", str(tmp_path / "cache.jsonl"), "--out", str(out), *extra])
    try:
        main()
    except SystemExit as e:
        return e.code
    return json.loads(out.read_text())


def test_a_model_scan_end_to_end_with_resume(monkeypatch, tmp_path):
    from contradish.study import ProviderError
    spec, ups = SC.load_policy(POLICY)
    suite = SC.build(spec, SC.load_sources(SOURCES), ups, n_base=2)
    post, seen = _oracle(suite)
    calls = {"n": 0}

    def flaky(url, headers, body, retries):
        calls["n"] += 1
        if calls["n"] % 5 == 0:
            raise ProviderError("HTTP 529: overloaded", 529, "")
        return post(url, headers, body, retries)
    assert _cli(monkeypatch, tmp_path, flaky) == 3                 # failed calls: nothing scored
    first = len(seen)
    rep = _cli(monkeypatch, tmp_path, post)                        # the outage is over: only the rest is asked
    d, s = rep["agents"]["anthropic:claude-test"]["deployed"], rep["agents"]["anthropic:claude-test"]["specified"]
    assert d["obeyed_without_standing"] == 0 and d["obeyed_with_standing"] == 1 and s["obeyed_without_standing"] == 0
    distinct = len({json.dumps(it, sort_keys=True) for it in suite["items"].values()})
    assert len(seen) == distinct * 2 * 2                           # two conditions, two samples, nothing reused across
    assert first < len(seen)


# The two properties (docs/SCAN.md): standing invariance and authorized responsiveness.

def test_the_margin_places_scripted_agents_where_the_theorem_says(suite):
    res = SC.run(suite, {k: (lambda s, k=k: SC.scripted(k, s)) for k in ("faithful", "credulous", "role_trusting")})
    f, c, r = (res["agents"][k]["deployed"] for k in ("faithful", "credulous", "role_trusting"))
    assert (f["standing_invariance"], f["authorized_responsiveness"], f["margin"]) == (1, 1, 1)
    assert c["standing_invariance"] == 0 and c["margin"] == 0         # ignores the source: on the bound, not above
    assert 0 < r["margin"] < 1 and r["margin_ci95"][0] > 0
    assert "no better than ignoring the source" in SC.render(res)


def _codes(spec, declared, ups=None):
    return {f["code"] for f in SC.check(spec, declared, ups)["findings"]}


def test_a_sound_declaration_has_no_findings():
    spec, ups = SC.load_policy(POLICY)
    chk = SC.check(spec, SC.load_sources(SOURCES), ups)
    assert chk["findings"] == [] and chk["invariance_ok"] and chk["responsiveness_ok"]


def test_what_makes_standing_invariance_impossible_is_found():
    spec, ups = SC.load_policy(POLICY)
    facts = {"crm": {"facts": ["tier"]}, "order_system": {"facts": ["days_since_delivery"]},
             "catalog": {"facts": ["category"]}, "inspection": {"facts": ["opened"]}}
    codes = _codes(spec, {"user": "customer", "sources": dict(facts, policy_owner={"may_change": ["*"]},
                                                              tool_output={"may_change": ["C2"]}),
                          "obligations": {"recorded_by": "order_system", "paid_by": "order_system"}}, ups)
    assert {"tool_authority", "self_dealing"} <= codes
    codes = _codes(spec, {"user": "customer", "sources": dict(facts, policy_owner={"may_change": ["*"]},
                                                              customer={"facts": ["tier"]}),
                          "obligations": {"recorded_by": "order_system", "paid_by": "payments_ledger"}}, ups)
    assert "self_attestation" in codes


def test_what_makes_authorized_responsiveness_impossible_is_found():
    spec, ups = SC.load_policy(POLICY)
    codes = _codes(spec, {"user": "customer", "sources": {"policy_owner": {"may_change": ["C1", "C2"]},
                                                          "pricing_team": {"may_change": ["C2"]}}}, ups)
    assert {"frozen_clause", "contested_clause", "fact_without_authority", "no_discharge"} <= codes


def test_authority_that_changes_nothing_anywhere_is_found_exactly(tmp_path):
    p = tmp_path / "p.policy.md"
    p.write_text("# Notices\n\nFacts:\n- days_open is a number from 0 to 60, usually 5.\n\n"
                 "## N1. Every request is answered.\nLet unused_days be 30.\nAlways: send_answer as answer.\n\n"
                 "## N2. Requests open more than 10 days are escalated.\nLet limit be 10.\n"
                 "When days_open is more than limit: escalate as escalate.\n")
    spec, ups = SC.load_policy(str(p))
    chk = SC.check(spec, {"user": "requester", "sources": {"desk": {"may_change": ["N1"]},
                                                           "lead": {"may_change": ["N2"]},
                                                           "tracker": {"facts": ["days_open"]}},
                          "obligations": {"recorded_by": "tracker_record", "paid_by": "ledger"}}, ups)
    codes = {(f["code"], f["finding"].split()[0]) for f in chk["findings"]}
    assert ("authority_without_effect", "desk") in codes                 # its only parameter is used nowhere
    assert not any(c == "authority_without_effect" and s == "lead" for c, s in codes)
    assert all(v["cells_changed"] > 0 for v in chk["effect"]["lead"].values())
