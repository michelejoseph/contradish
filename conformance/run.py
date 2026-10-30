#!/usr/bin/env python3
"""Run the memory-transformation conformance vectors against an implementation.

    python conformance/run.py                       contradish's own check_transform, then the standalone checker
    python conformance/run.py --impl MODULE:FUNC    your implementation: FUNC(vector) -> {"verdict", "violations_by_kind"}

Normative: the verdict and the SET of violation kinds. Counts are informative (they depend on how an implementation
enumerates critical days, which the spec leaves open as long as the verdict and kinds agree). Exit 0 iff all pass.
"""
import glob
import importlib
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))


def vectors():
    for p in sorted(glob.glob(os.path.join(HERE, "transform", "*.json"))):
        with open(p) as f:
            yield p, json.load(f)


def contradish_impl(vec):
    sys.path.insert(0, os.path.dirname(HERE))
    from contradish.transform import check_transform
    return check_transform(vec["policy"], vec["before"], vec["after"], vec["as_of"])


def main(argv):
    impl = contradish_impl
    if "--impl" in argv:
        mod, fn = argv[argv.index("--impl") + 1].split(":")
        impl = getattr(importlib.import_module(mod), fn)
    sys.path.insert(0, os.path.dirname(HERE))
    import importlib.util
    spec = importlib.util.spec_from_file_location("mc", os.path.join(os.path.dirname(HERE), "contradish", "memory_check.py"))
    mc = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mc)
    ok = True
    for p, vec in vectors():
        got = impl(vec)
        exp = vec["expected"]
        same = got["verdict"] == exp["verdict"] and set(got["violations_by_kind"]) == set(exp["violations_by_kind"])
        extra = ""
        if impl is contradish_impl:
            r = mc.check_verdict(got)
            extra = f"  independent re-derivation: {r['verdict']}"
            same = same and r["verdict"] == "VERIFIED"
        ok &= same
        print(f"{'PASS' if same else 'FAIL'}  {os.path.basename(p)}  {vec['name']}: {got['verdict']} "
              f"{sorted(got['violations_by_kind'])}{extra}")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
