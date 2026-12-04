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
