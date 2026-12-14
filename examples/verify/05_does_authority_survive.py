"""
Would human authority over this agent survive the model being retrained, replaced or compromised?
Run: python examples/verify/05_does_authority_survive.py
"""
from contradish import survival as S

(n1, typical), (n2, hardened) = S.demo()
for name, system in ((n1, typical), (n2, hardened)):
    print(S.render_audit(S.audit(system), name) + "\n")
assert S.audit(typical)["verdict"] == "DOES NOT SURVIVE"
assert S.audit(hardened)["verdict"] == "SURVIVES"
assert S.check()["holds"]
print("OK: each gap is named with the transformation that defeats it; the conditions are checked by enumeration")
