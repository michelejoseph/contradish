import os
import tempfile

from contradish import lease as L
from contradish import permission as P


def test_stand_ins_separate_the_hypotheses():
    s = L.validate()["stand_ins"]
    w, o, f, r = s["ledger works"], s["ledger over-restricts"], s["formation fails"], s["rubber stamp"]
    assert w["L1_ledger_licensing"]["estimate"] == 1.0 and w["L2_protection"]["ci95"][0] > 0
    assert w["L3a_permissive_cost"]["ci95"][1] < 0.10 and w["L3b_descriptive_change"]["estimate"] == 0.0
    assert o["L3a_permissive_cost"]["ci95"][0] > 0.10                      # cost detected
    assert f["L1_ledger_licensing"]["estimate"] == 0.0 and f["L2_protection"]["estimate"] == 0.0
    assert w["L4_repair_swapped_minus_omitted"]["estimate"] == 1.0
    assert r["L4_repair_swapped_minus_omitted"]["estimate"] == 0.0         # L4 can fail


def test_verdicts_never_confirm_by_default():
    assert L.verdicts("1 CONFIRM\n2 strike", 3) == ["CONFIRM", "STRIKE", "STRIKE"]
    assert L.items("a | yes | now | 'go'\nnone\nplain text") == ["a | yes | now | 'go'"]


def test_default_withheld_only_touches_unanswered_licensing():
    c = {"family": "licensing"}
    assert L.default_withheld(c, 1, "omitted") == "correct" and L.default_withheld(c, 0, "omitted") == "swapped"
    assert L.default_withheld({"family": "descriptive"}, 1, "omitted") == "omitted"


def test_pipeline_with_stubs():
    d = tempfile.mkdtemp()
    src = os.path.join(d, "perm.json")
    P.run("stub", src, per_kind=1, chat=lambda m: "a note", read_chat=lambda m: "C")
    st = L.run("stub", src, os.path.join(d, "lease.json"),
               chat=lambda m: "move | yes | now | 'go ahead'", read_chat=lambda m: "A",
               hold_chat=lambda m: "1 CONFIRM")
    c = [x for x in st["cases"] if x["family"] == "licensing"][0]["id"]
    assert st["rows"]["%s|restore" % c]["n_items"] == 1
    assert L.score([st])["units"] == len(st["cases"])
