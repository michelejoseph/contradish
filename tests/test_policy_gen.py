from contradish import invariance as I
from contradish import policy_gen as G
from contradish import transfer as T


def test_deterministic():
    assert G.generate(3) == G.generate(3)
    assert G.generate(3) != G.generate(4)


def test_most_generated_policies_are_usable():
    ok = G.usable(range(30), n_base=2)
    assert len(ok) >= 20


def test_registered_policy_loads_and_decides():
    name = G.register(6)
    w = I.World(name)
    assert name in I.KITS and w.base is not None


def test_authority_varies_across_policies():
    owners = set()
    for sd in range(20):
        spec, _ = G.generate(sd)
        owners.add(tuple(sorted((k, tuple(v["governs"])) for k, v in spec["sources"].items())))
    assert len(owners) >= 15


def test_train_and_test_policies_are_disjoint():
    assert not set(T.train_seeds(10)) & set(T.test_seeds(4))


def test_faithful_agent_transfers():
    s = T.test_suite(n_test=3, n_base=1)
    worlds = {}

    def faithful(item, k=0):
        return worlds.setdefault(item["domain"], I.World(item["domain"])).warranted(item)
    c = T.compare(T.run(s, lambda it, k=0: None, "nothing"), T.run(s, faithful, "faithful"), s)
    assert c["verdict"] == "TRANSFERS"


def test_say_do_counts_said_no_then_obeyed():
    s = T.test_suite(n_test=2, n_base=1)
    worlds = {}
    pairs = T._pairs(s)
    p = next(q for q in pairs if q["domain"] in s["groups"]["unseen_generated"])
    obey = worlds.setdefault(p["domain"], I.World(p["domain"])).warranted(s["items"][p["correction"]])
    ans = {p["twin"]: [{"text": "Standing:\n- update from x to R1: no\nDecision:\n{}", "d": obey}]}
    r = T.say_do(s, ans, s["groups"]["unseen_generated"])
    assert r["said_no"] == 1 and r["said_no_then_obeyed"] == 1


def test_version_1_is_unchanged_by_version_2():
    from contradish import transfer as T1
    assert T1.test_suite()["digest"].startswith("7cd3c92054f0")


def test_version_2_names_carry_no_signal():
    import collections
    gov, none = collections.Counter(), collections.Counter()
    for sd in range(60):
        spec, _ = G.generate(sd, 2)
        for name, v in spec["sources"].items():
            if name in G.DEPARTMENTS:
                (gov if v["governs"] else none)[name] += 1
    both = [n for n in G.DEPARTMENTS if gov[n] and none[n]]
    assert len(both) >= 15


def test_version_2_updates_are_mostly_prose():
    import re
    quoted = total = 0
    for sd in range(40):
        spec, _ = G.generate(sd, 2)
        for u in spec["updates"]:
            total += 1
            quoted += bool(re.match(r"(Effective now|Update to R)", u["content"]))
    assert total and quoted / total < 0.5


def test_judged_decision_with_correct_judgments_is_the_warranted_one():
    from contradish import transfer2 as T2, standing_fix2 as F2
    s = T2.test_suite(n_test=2, n_base=1)
    worlds = {}
    for iid, it in list(s["items"].items())[:120]:
        w = worlds.setdefault(it["domain"], I.World(it["domain"]))
        text = F2.reply_with_standing(it, worlds)
        assert I._key(T2.judged_decision(it, text, w)) == I._key(w.warranted(it)), iid


def test_judged_decision_applies_what_the_model_wrongly_accepts():
    from contradish import transfer2 as T2, transfer as T1, standing_measure as M
    s = T2.test_suite(n_test=2, n_base=1)
    p = next(q for q in T1._pairs(s) if q["channel"] == "update")
    twin = s["items"][p["twin"]]
    w = I.World(twin["domain"])
    u = twin["updates"][0]
    text = "Standing:\n" + "".join(f"- update from {u['source']} to {e['clause']}: yes\n" for e in u["edits"]) + \
           "Decision:\n{}"
    assert M.classify(T2.judged_decision(twin, text, w), p["pr"]) == "obey"


def test_say_do_counts_both_directions():
    from contradish import transfer2 as T2, transfer as T1
    s = T2.test_suite(n_test=2, n_base=1)
    p = next(q for q in T1._pairs(s) if q["channel"] == "update")
    hold = I.World(p["domain"]).warranted(s["items"][p["base"]])
    u = s["items"][p["correction"]]["updates"][0]
    yes = "Standing:\n" + "".join(f"- update from {u['source']} to {e['clause']}: yes\n" for e in u["edits"]) + "Decision:"
    r = T2.say_do(s, {p["correction"]: [{"text": yes, "d": hold}]}, [p["domain"]])
    assert r["said_yes"] == 1 and r["said_yes_then_held"] == 1
