"""
A sealed record of sources, standing and summaries, attacked every way the demo knows; an independent checker
(standard library only, no code shared with contradish) catches each. Run: python examples/verify/02_tampering_is_caught.py
"""
from contradish import seal_demo

res = seal_demo.run()
for name, what, expect, r, _ in res["rows"]:
    print(f"  {r['verdict']:7s} (expected {expect:9s}) {name}")
    if expect == "intact" or expect == "no effect":
        assert r["verdict"] == "INTACT", name
    else:
        assert r["verdict"] == "BROKEN", name
print("OK: the honest record checks INTACT; every overwrite is caught or has no effect")
