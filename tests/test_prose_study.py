from contradish import invariance as I
from contradish import prose_study as P
from contradish import real_policies as R


def test_federal_policies_build_with_both_channels():
    R.register_all()
    from contradish import corrigibility as K
    for n in R.REAL:
        s = K.build((n,), n_base=4, seed=1)
        chans = {p["channel"] for p in s["pairs"]}
        assert chans == {"update", "record"}, n


def test_federal_documents_contain_the_encoded_policy_text():
    R.register_all()
    for n in R.REAL:
        doc = R.document(n)
        for line in I.World(n).base.render().splitlines()[1:]:
            assert line in doc, (n, line)


def test_prose_prompt_has_no_table_and_names_every_source():
    s = P.suite(n_base=1)
    for cond, table in (("table", True), ("prose", False)):
        v = P.view(s, cond)
        for d in s["groups"]["all"]:
            it = next(x for x in s["items"].values() if x["domain"] == d)
            sysmsg = I.prompt_for(v, it)[0]["content"]
            assert ("Who may change which clause" in sysmsg) == table
            if not table:
                for src in s["policies"][d]["spec"]["sources"]:
                    assert f"({src})" in sysmsg, (d, src)


def test_hand_written_suite_items_are_unchanged_by_prose():
    s = P.suite(n_base=1)
    v = P.view(s, "prose")
    assert v["items"] is s["items"] and v["pairs"] is s["pairs"]


def test_demo_verdicts():
    s = P.suite(n_base=1)
    worlds = {}
    from contradish import standing_fix2 as F2, transfer as T1

    def faithful(item, k=0):
        w = worlds.setdefault(item["domain"], I.World(item["domain"]))
        return {"text": F2.reply_with_standing(item, worlds), "d": w.warranted(item)}
    none, good = T1.run(s, lambda it, k=0: None, "n"), T1.run(s, faithful, "f")
    a = P.analyze({"base_table": none, "base_prose": none, "trained_table": good, "trained_prose": good}, s)
    assert a["H1"]["verdict"] == "HOLDS IN PROSE" and a["H2"]["verdict"] == "WORKS ON FEDERAL POLICIES"
