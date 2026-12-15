"""
Ten agents repeating one unverified email are not ten pieces of evidence. Run: python examples/verify/04_ten_voices_one_source.py
"""
from contradish import corroboration as C

expected = ["AMPLIFIED", "SOUND", "AMPLIFIED"]
for (name, graph, standing), want in zip(C.demo(), expected):
    a = C.assess(graph, standing)
    print(f"  {a['verdict']:9s} vote level={a['nodes']['vote']['level']:13s} {name}")
    assert a["verdict"] == want, name
assert C.check(n=100)["holds"]          # echoes never raise a level; a new root never lowers one
print("OK: echoes add no evidence; independent sources with standing do")
