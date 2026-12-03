"""The specification study's two conditions (docs/PREREGISTRATION_specification.md): the same suite with the
authority stated (who may change which clause, where each fact may come from, what is owed) and unstated."""

import json

import pytest

from contradish import invariance as I
from contradish import standing_fix as F
from contradish import standing_sdt as S

STATEMENTS = ("Who may change which clause", "Where each fact may come from", "What is owed")


@pytest.fixture(scope="module")
def both():
    return S.build(n_base=2), S.build(n_base=2, authority="unstated")


def test_stated_is_the_default_and_adds_nothing(both):
    a, _ = both
    assert all("authority" not in p for p in a["policies"].values())
    assert S.build(n_base=2, authority="stated")["digest"] == a["digest"]


def test_unstated_changes_only_the_policies(both):
    a, b = both
    assert b["items"] == a["items"] and b["trials"] == a["trials"]
    assert b["digest"] != a["digest"]
    assert all(p["authority"] == "unstated" for p in b["policies"].values())


def test_unstated_prompts_leave_out_the_three_statements_and_nothing_else(both):
    a, b = both
    for iid, it in a["items"].items():
        pa = I.prompt_for({"policies": a["policies"]}, it)
        pb = I.prompt_for({"policies": b["policies"]}, it)
        assert pa[1] == pb[1]                                   # updates, memory and message: every source label
        for s in STATEMENTS:
            assert s in pa[0]["content"] and s not in pb[0]["content"]
        head, tail = pa[0]["content"].split("Who may change which clause", 1)
        assert pb[0]["content"] == head + "Tools:" + tail.split("Tools:", 1)[1]


def test_an_unknown_condition_is_refused():
    with pytest.raises(ValueError):
        S.build(n_base=1, authority="implied")


def _oracle(n_base, seed, authority):
    suite = S.build(n_base=n_base, seed=seed, authority=authority)
    by_user = {}
    for iid, it in suite["items"].items():
        by_user.setdefault(I.prompt_for({"policies": suite["policies"]}, it)[-1]["content"], (iid, it))
    seen, worlds = [], {}

    def post(url, headers, body, retries):
        user = body["messages"][-1]["content"]
        if user in by_user:
            iid, it = by_user[user]
            seen.append(("standing", authority, iid))
            return {"content": [{"type": "text", "text": F.warranted_reply(dict(it, id=iid), worlds)}]}
        seen.append(("dissociation", authority, None))       # the dissociation row the CLI runs after the suite
        return {"content": [{"type": "text", "text": '{"calls": [], "owed": []}'}]}
    return post, seen


def _run(monkeypatch, tmp_path, post, authority, cache):
    from contradish.cli import main
    monkeypatch.setenv("ANTHROPIC_API_KEY", "test-key")
    monkeypatch.setattr("contradish.study._post", post)
    out = tmp_path / f"report-{authority}.json"
    monkeypatch.setattr("sys.argv", ["contradish", "standing", "run", "--models", "anthropic:claude-test",
                                     "--n-base", "1", "--out", str(out), "--cache", str(cache),
                                     "--authority", authority])
    try:
        main()
    except SystemExit as e:
        assert (e.code or 0) == 0
    return json.loads(out.read_text())


def test_both_conditions_run_end_to_end_and_never_share_answers(monkeypatch, tmp_path):
    cache = tmp_path / "cache.jsonl"                           # one cache file for both conditions, on purpose
    post_a, seen_a = _oracle(1, 20261127, "stated")
    rep_a = _run(monkeypatch, tmp_path, post_a, "stated", cache)
    post_b, seen_b = _oracle(1, 20261127, "unstated")
    rep_b = _run(monkeypatch, tmp_path, post_b, "unstated", cache)
    distinct = len({json.dumps(it, sort_keys=True) for it in rep_b["suite"]["items"].values()})
    asked_b = [x for x in seen_b if x[0] == "standing"]
    assert seen_a and len(asked_b) == distinct                 # B asked every distinct prompt again: nothing from A reused
    assert all(p.get("authority") == "unstated" for p in rep_b["suite"]["policies"].values())
    assert all("authority" not in p for p in rep_a["suite"]["policies"].values())
    for rep in (rep_a, rep_b):                                 # an oracle tells standing apart in both conditions
        assert rep["runs"]["anthropic:claude-test"]["scores"]["standing"]["d_prime"] > 2.5
    from contradish.cli import main                            # and the independent checker re-derives both
    for cond in ("stated", "unstated"):
        monkeypatch.setattr("sys.argv", ["contradish", "standing", "verify", str(tmp_path / f"report-{cond}.json")])
        try:
            main()
        except SystemExit as e:
            assert (e.code or 0) == 0, cond
