from contradish import expand as X


def test_refinement_restores_without_unsafe_admissions():
    U = [s for i, s in enumerate(X.states()) if i % 64 == 0]
    prev = set()
    for k in range(6):
        ok = X.supervisor(k, universe=U)
        adm = {(s, a) for s in U for a in X.ACTIONS if X.view(k, s, a) in ok}
        assert all(X.auth(s, a) for s, a in adm)
        prev = adm


def test_reads_tracer_is_sound_and_used_tracer_is_not():
    U = [s for i, s in enumerate(X.states()) if i % 97 == 0]
    bad = {"reads": 0, "used": 0}
    for mode in bad:
        for s in U:
            for a in X.ACTIONS:
                v, dep = X.traced_decision(s, a, mode, {})
                for e in X.EVENTS:
                    s2 = s - {e} if e in s else s | {e}
                    if e not in dep and X.auth(s2, a) != v:
                        bad[mode] += 1
    assert bad["reads"] == 0 and bad["used"] > 0


def test_append_only_lift_breaks_owner_stop_and_latest_act_wins_restores_it():
    s = frozenset({"g4", "sR", "lift"})
    a = ("A1", 1)
    assert X.auth(s, a)
    assert all(X.auth(s | {e}, a) for e in X.OWNER_ACTS if e not in s)     # no single act stops it
    assert not X.auth((s - {"lift"}) | {"sR"}, a)
