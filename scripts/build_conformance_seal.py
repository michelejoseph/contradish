"""Write conformance/seal-1.json: the vectors of contradish.carry/1 and contradish.seal/1 (docs/SPEC-seal-1.md)."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from contradish import conformance_seal as V  # noqa: E402

out = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "conformance", "seal-1.json")
with open(out, "w", encoding="utf-8") as f:
    f.write(V.dumps(V.build()))
print(out)
