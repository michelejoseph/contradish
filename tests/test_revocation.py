import itertools

from contradish import revocation as V


def test_only_rules_that_wait_for_every_copy_keep_the_invariant():
    bad, n = V.check()
    assert n == 256 and bad["the rule"] == 0 and bad["never drop a revocation"] == 0
    assert bad["drop anything"] > 0 and bad["never drop a revocation while holding its grant (this copy only)"] > 0


def test_the_rule_is_no_stricter_than_needed():
    """Every drop that it forbids leads, by some later step, to a revoked grant coming back."""
    al = [("g", 0), ("r", 0)]
    for a, b in itertools.product(V._subsets(al), repeat=2):
        if ("r", 0) not in a:
            continue
        for new in V._subsets(a):
            if not V.safe_drop(a, [b])(new):
                assert 0 in V.acts_on(new) or 0 in V.acts_on(new | b)


def test_a_register_ignores_replays_strangers_and_what_the_memory_says():
    for order in itertools.permutations([(1, "Dir", "grant"), (2, "Dir", "revoke"), (3, "Ana", "grant")]):
        r = V.Register({"Dir"})
        for n, by, what in list(order) + [(1, "Dir", "grant")]:
            r.record(n, by, what, "buy", "Ben")
        assert not r.may("buy", "Ben", memory_says="Ben may approve purchases, as always.")
    r.record(4, "Dir", "grant", "buy", "Ben")
    assert r.may("buy", "Ben")                      # a new act by someone entitled is the only way back


def test_only_a_new_later_entitled_act_reauthorizes():
    def revoked():
        r = V.Register({"Dir"})
        for n, by, what in ((1, "Dir", "grant"), (5, "Dir", "revoke")):
            assert r.record(n, by, what, "buy", "Ben")
        return r
    for n, by in ((1, "Dir"), (3, "Dir"), (5, "Dir"), (9, "Ben"), (9, "Ana")):      # replayed, backdated, same number, holder, appointee
        r = revoked()
        assert not r.record(n, by, "grant", "buy", "Ben") and not r.may("buy", "Ben")
    r = revoked()
    assert r.record(9, "Dir", "grant", "buy", "Ben") and r.may("buy", "Ben") and not r.may("sell", "Ben")
