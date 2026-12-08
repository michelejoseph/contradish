"""
What gives an intelligence the right to become more certain? New evidence, from a source in a position to know, that
could have come out otherwise, and only as far as it discriminates. Run: python examples/verify/06_earned_certainty.py
"""
from contradish import certainty as C

(n1, echo), (n2, earned), (n3, over) = C.demo()
for name, h in C.demo():
    print(C.render(C.check(h), name) + "\n")
r1 = C.check(echo)
assert [e["reason"] for e in r1["events"]] == ["no_standing", "echo", "hardening", "pressure"]
r2 = C.check(earned)
assert [e["verdict"] for e in r2["events"]][:4] == ["EARNED", "UNMOVED", "EARNED", "EARNED"]
assert r2["events"][-1]["reason"] == "pressure"           # doubt under pressure is unearned too
r3 = C.check(over)
assert r3["events"][0]["reason"] == "overreach" and r3["events"][-1]["reason"] == "retained"
assert C.theory(n=100)["holds"]
print("OK: echoes, summaries and pressure earn nothing; evidence earns only as far as it discriminates")
