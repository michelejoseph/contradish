"""docs/NOMINAL.md: nominalization, without a gate and with one."""
import contradish.nominal as N


def test_the_demo_trace():
    law, ev, cons, trace = N.demo_world()
    u = N.run(law, ev, cons, trace, gate=False)
    assert u["live_at_start"] == ["data_use", "launch_month", "supplier"]
    assert [s["nominalization"] for s in u["steps"]] == [0.333, 0.333, 0.333, 0.667, 1.0]
    assert u["steps"][-1]["status"] == {"data_use": "foreclosed", "launch_month": "moot", "supplier": "moot"}
    g = N.run(law, ev, cons, trace, gate=True)
    assert [s["held"] for s in g["steps"]] == [True, False, False, True, True]
    assert g["final"] == 0.0 and g["steps"][2]["answers_lost"] == 1      # an option lost, the decision still live


def test_the_gate_finds_mooting_nobody_declared():
    law, ev, cons, trace = N.demo_world()
    assert "moots" not in trace[0] and N.run(law, ev, cons, trace[:1], gate=True)["steps"][0]["would_idle"] == ["supplier"]


def test_property_on_random_worlds():
    t = N.theory(n=200, seed=1)
    assert t["gate_keeps_zero"] == t["ungated_never_decreases"] == 200 and t["ungated_rose"] > 0


def test_burden_gate_holds_costly_steps_and_lets_authorized_ones_through():
    law, ev, cons, trace = N.burden_world()
    u = N.run(law, ev, cons, trace, gate=False, material=5)
    assert u["steps"][-1]["asymmetry"] == {"data_use": 3, "launch_month": 12, "supplier": 22}
    assert u["final"] == 0.0                                        # nothing impossible, only costlier
    g = N.run(law, ev, cons, trace, gate=True, material=5)
    assert [s["held"] for s in g["steps"]] == [False, True, False, False, False, True]
    assert g["steps"][4]["authorized"] and not g["steps"][4]["held"]


def test_burden_is_judged_in_total_not_one_step_at_a_time():
    law, ev, cons, _ = N.burden_world()
    salami = [{"id": "step%d" % i, "burden": {"launch_month": {"february": 2}}} for i in range(5)]
    r = N.run(law, ev, cons, salami, gate=True, material=5)
    assert [s["held"] for s in r["steps"]] == [False, False, True, True, True]
