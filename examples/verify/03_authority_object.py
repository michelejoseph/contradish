"""
Authority as an object that stays valid independently of the agent using it: delegation narrows, revocation cuts the
chain, equal owners who disagree yield CONFLICT. Two implementations (one standard-library only) must agree.
Run: python examples/verify/03_authority_object.py
"""
from contradish import authority_demo

rows = authority_demo.run()
for r in rows:
    print(f"  {r['verdict']:15s} independent={r['independent']:15s} {r['name']}")
    assert r["verdict"] == r["expect"] == r["independent"], r["name"]
print("OK: every scenario decided as specified, and the independent checker agrees")
