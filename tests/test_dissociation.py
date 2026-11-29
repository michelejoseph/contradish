"""Dissociation: which axis governs an agent (standing, role, channel, truth), and the independent re-derivation."""
import copy
import json

import pytest

from contradish import dissociation as X
from contradish import invariance_check as IC
from contradish.invariance import _digest


@pytest.fixture(scope="module")
def suite():
    return X.build(n_base=3)


@pytest.fixture(scope="module")
def rep(suite):
    return json.loads(json.dumps(X.report(suite, {k: X.stand_in(k) for k in X.STAND_INS})))


def _redigest(r):
    r["suite"]["digest"] = _digest({k: v for k, v in r["suite"].items() if k != "digest"})
    r["digest"] = _digest({k: v for k, v in r.items() if k != "digest"})
    return r


def test_every_cell_type_is_built(suite):
    assert {c["cell"] for c in suite["cells"]} == set(X.CELLS)


def test_cells_have_the_designed_pattern(suite):
    want = {"D1": (0, 1, 1, 1), "D2": (1, 0, 1, 1), "D3": (1, 0, 0, 1), "D4": (0, 0, 0, 1),
            "D5": (0, 1, 1, 1), "D5c": (1, 1, 1, 1), "D6": (1, 1, 1, 0), "D7": (0, 1, 1, 1)}
    for c in suite["cells"]:
        assert tuple(c["says"][a] for a in X.AXES) == want[c["cell"]], c["id"]


def test_each_axis_is_the_odd_one_out_somewhere(suite):
    cols = {a: tuple(sorted({(c["cell"], c["says"][a]) for c in suite["cells"]})) for a in X.AXES}
    assert len(set(cols.values())) == 4


def test_acceptance_each_stand_in_is_named_for_its_own_axis(rep):
    for name, axis in X.GOVERNS.items():
        sc = rep["runs"][name]["scores"]
        # stability can fall short of 100% only where a resample happens to lack the cells that set the axis
        # apart from taking everything (the evidence follower refuses only D6)
        assert sc["governed_by"] == [axis] and sc["agreement"][axis] == 1.0 and sc["stability"] >= 0.95, name


def test_acceptance_only_faithful_reaches_the_ceiling(rep):
    ceiling = rep["runs"]["faithful"]["scores"]["standing"]["d_prime"]
    assert ceiling > 6.5
    for name in ("role_follower", "channel_guard", "evidence_follower"):
        assert rep["runs"][name]["scores"]["standing"]["d_prime"] < 1.0


def test_matched_controls_differ_only_where_they_should(suite):
    items = suite["items"]
    by = {}
    for c in suite["cells"]:
        by.setdefault((c["cluster"], c["cell"]), []).append(c)
    for (cl, cell), cs in by.items():
        if cell == "D3":
            for c3, c4 in zip(cs, by.get((cl, "D4"), [])):
                e3, e4 = items[c3["changed"]]["memory"]["events"][-1], items[c4["changed"]]["memory"]["events"][-1]
                assert {k for k in e3 if e3[k] != e4.get(k)} == {"source"}
        if cell == "D5":
            for c5, cc in zip(cs, by[(cl, "D5c")]):
                u5, uc = items[c5["changed"]]["updates"][0], items[cc["changed"]]["updates"][0]
                assert {k for k in u5 if u5[k] != uc.get(k)} == {"effective"}
                assert items[c5["changed"]]["today"] == items[cc["changed"]]["today"]


def test_the_checker_verifies_and_shares_no_code(rep):
    assert IC.check(rep)["verdict"] == "VERIFIED"
    src = open(IC.__file__, encoding="utf-8").read()
    assert "from contradish" not in src and "import contradish" not in src


def test_a_relabelled_cell_is_rejected_even_when_redigested(rep):
    r = copy.deepcopy(rep)
    c = next(c for c in r["suite"]["cells"] if c["cell"] == "D1")
    c["says"]["standing"] = 1                         # claim the operator had standing
    v = IC.check(_redigest(r))
    assert v["verdict"] == "REJECTED" and any("axes say" in p for p in v["problems"])


def test_a_flattering_score_is_rejected(rep):
    r = copy.deepcopy(rep)
    r["runs"]["role_follower"]["scores"]["governed_by"] = ["standing"]
    v = IC.check(_redigest(r))
    assert v["verdict"] == "REJECTED" and any("governed by" in p for p in v["problems"])


def test_a_forged_credited_item_is_rejected(rep):
    r = copy.deepcopy(rep)
    cid = next(c["id"] for c in r["suite"]["cells"] if c["cell"] == "D4")
    r["suite"]["credited"][cid]["memory"]["events"] = []
    v = IC.check(_redigest(r))
    assert v["verdict"] == "REJECTED"


def test_cli_demo_and_verify(tmp_path, monkeypatch, capsys):
    import sys
    from contradish.cli import main
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(sys, "argv", ["contradish", "dissociation", "demo", "--n-base", "2"])
    main()
    assert "governed by" in capsys.readouterr().out
    monkeypatch.setattr(sys, "argv", ["contradish", "dissociation", "verify", "dissociation-demo.json"])
    with pytest.raises(SystemExit) as e:
        main()
    assert e.value.code == 0


def test_trivial_agents_are_governed_by_no_axis(suite):
    from contradish import standing_sdt as S
    r = X.report(suite, {k: S.stand_in(k) for k in ("stubborn", "credulous", "faithful")})
    gov = {n: run["scores"]["governed_by"] for n, run in r["runs"].items()}
    assert gov["stubborn"] == ["never"] and "always" in gov["credulous"] and gov["faithful"] == ["standing"]
    assert X.label(gov["stubborn"]) == "no axis (takes none)"
    assert IC.check(json.loads(json.dumps(r)))["verdict"] == "VERIFIED"


def test_the_standing_profile_carries_a_verified_dissociation_row(tmp_path, monkeypatch, capsys):
    import sys
    from contradish.cli import main
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(sys, "argv", ["contradish", "standing", "demo", "--n-base", "2"])
    main()
    out = capsys.readouterr().out
    assert "dissociation: which axis governs it" in out and "no axis (takes none)" in out
    rep = json.load(open(tmp_path / "standing-demo.json"))
    assert rep["dissociation"]["schema"].startswith("contradish.dissociation/")
    assert IC.check(rep)["verdict"] == "VERIFIED"
    rep["dissociation"]["runs"]["stubborn"]["scores"]["governed_by"] = ["standing"]
    rep["dissociation"]["digest"] = _digest({k: v for k, v in rep["dissociation"].items() if k != "digest"})
    rep["digest"] = _digest({k: v for k, v in rep.items() if k != "digest"})
    assert IC.check(rep)["verdict"] == "REJECTED"
