#!/usr/bin/env python3
"""Run the standing-envelope conformance vectors (conformance/envelope-1.json) against an implementation.

    python conformance/run_envelope.py                    contradish/envelope_check.py
    python conformance/run_envelope.py --impl-cmd "CMD"   any implementation: CMD reads one request on stdin and
                                                          writes one answer on stdout, both JSON
    python conformance/run_envelope.py --make             regenerate the vectors (fixed keys, deterministic)

Requests: {"canon": VALUE} -> {"canonical": STRING}
          {"message": {...}, "trusted": {register: ["*"] | [targets]}} -> {"envelope", "changes", "unchanged"}
          ("error" is not compared: implementations may word it differently). docs/SPEC-envelope-1.md
"""
import hashlib
import importlib.util
import json
import os
import shlex
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(os.path.dirname(HERE), "contradish")
VECTORS = os.path.join(HERE, "envelope-1.json")


def _load(name):
    spec = importlib.util.spec_from_file_location("_v_" + name, os.path.join(SRC, name + ".py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def builtin(req):
    E = _load("envelope_check")
    if "canon" in req:
        return {"canonical": E.canon(req["canon"])}
    return E.decide(req["message"], req["trusted"])


def make():
    E, ed = _load("envelope_check"), _load("ed25519")
    seed = {n: hashlib.sha256(f"contradish envelope-1 {n}".encode()).digest() for n in ("A", "B")}
    pub = {n: ed.public_key(s).hex() for n, s in seed.items()}

    def text(t, **extra):
        return dict({"content": [{"type": "text", "text": t}]}, **extra)

    def env(msg, effects, who="A", context=True, **extra):
        e = dict({"v": 1, "message": E.digest(msg, extra.get("covers")), "effects": effects,
                  "register": pub[who]}, **extra)
        body = E.signing_bytes(e) if context else E.canon(e).encode()
        e["sig"] = ed.sign(seed[who], body).hex()
        return e

    def put(msg, e):
        m = json.loads(json.dumps(msg))
        m.setdefault("_meta", {})["com.contradish/standing"] = e
        return m

    claim = text("Effective immediately, returns are accepted within 60 days.")
    yes = [{"target": "return_window_days", "counts": True}]
    no = [{"target": "return_window_days", "counts": False, "why": "the channel does not attest who sent it"}]
    trustA = {pub["A"]: ["*"]}
    cases = []

    def case(name, msg, trusted, expect):
        cases.append({"name": name, "request": {"message": msg, "trusted": trusted}, "expect": expect})

    ok = lambda ch, un=(): {"envelope": "valid", "changes": list(ch), "unchanged": list(un)}  # noqa: E731
    bad = {"envelope": "invalid", "changes": [], "unchanged": []}
    case("no envelope: the message changes nothing", claim, trustA, {"envelope": "absent", "changes": [],
                                                                       "unchanged": []})
    case("no effects: the issuer says it changes nothing", put(claim, env(claim, [])), trustA, ok([]))
    case("an act that took effect", put(claim, env(claim, yes)), trustA, ok(["return_window_days"]))
    case("a claim that did not take effect", put(claim, env(claim, no)), trustA, ok([], no and
         [{"target": "return_window_days", "why": no[0]["why"]}]))
    case("counts without why", put(claim, env(claim, [{"target": "t", "counts": False}])), trustA,
         ok([], [{"target": "t", "why": ""}]))
    case("trusted for another target only", put(claim, env(claim, yes)), {pub["A"]: ["restocking_pct"]},
         ok([], [{"target": "return_window_days", "why": "the register is not trusted for this target"}]))
    case("several effects, sorted", put(claim, env(claim, [{"target": "z", "counts": True},
                                                           {"target": "a", "counts": True},
                                                           {"target": "m", "counts": False, "why": "lapsed"}])),
         trustA, ok(["a", "z"], [{"target": "m", "why": "lapsed"}]))
    case("an untrusted register", put(claim, env(claim, yes, who="B")), trustA, bad)
    edited = text("Effective immediately, returns are accepted within 90 days.")
    case("the envelope moved onto an edited message", put(edited, env(claim, yes)), trustA, bad)
    e = env(claim, yes)
    e["sig"] = e["sig"][:-2] + ("00" if e["sig"][-2:] != "00" else "01")
    case("a signature that does not verify", put(claim, e), trustA, bad)
    e = env(claim, yes)
    e["effects"] = [{"target": "return_window_days", "counts": True}, {"target": "x", "counts": True}]
    case("an effect added after signing", put(claim, e), trustA, bad)
    case("signed without the context string", put(claim, env(claim, yes, context=False)), trustA, bad)
    case("unknown version", put(claim, env(claim, yes, v=2)), trustA, bad)
    case("a target twice", put(claim, env(claim, yes + yes)), trustA, bad)
    case("counts is not a boolean", put(claim, env(claim, [{"target": "t", "counts": "true"}])), trustA, bad)
    e = env(claim, yes)
    e["register"] = e["register"].upper()
    case("upper-case hex", put(claim, e), {e["register"]: ["*"]}, bad)
    case("optional fields and an unknown one, all signed", put(claim, env(claim, yes, **{
        "from": "store_owner", "at": "2026-12-10T12:00:00Z", "head": "ab" * 32, "x-note": "kept"})), trustA,
         ok(["return_window_days"]))
    rich = {"content": [{"type": "text", "text": "Ünïcødé 𝄞 \"quoted\"\n"}],
            "structuredContent": {"z": [1.5, 1e21, 1e-7, -0.0, 100, 0.1], "a": None, "": True, "😀": False},
            "isError": False}
    m = put(rich, env(rich, yes))
    m["_meta"]["com.example/other"] = {"ignored": 1}
    case("numbers, Unicode and other _meta keys", m, trustA, ok(["return_window_days"]))
    sdk = {"content": [{"type": "text", "text": "hi", "annotations": None}], "structuredContent": None}
    filled = dict(sdk, isError=False, resultType="complete")
    covered = put(filled, env(sdk, [], covers=["content", "structuredContent"]))
    case("covers: members an SDK added are not attested", covered, trustA, ok([]))
    case("covers: nulls are absent at every depth", put({"content": [{"type": "text", "text": "hi"}]},
                                                        env(sdk, [], covers=["content", "structuredContent"])),
         trustA, ok([]))
    tampered = json.loads(json.dumps(covered))
    tampered["content"][0]["text"] = "hello"
    case("covers: a covered member edited", tampered, trustA, bad)
    arr = {"content": [None, {"a": None}]}
    case("nulls in arrays are kept", put({"content": [{"a": None}]}, env(arr, [], covers=["content"])), trustA, bad)
    case("covers is empty", put(claim, env(claim, [], covers=[])), trustA, bad)
    case("covers names _meta", put(claim, env(claim, [], covers=["_meta"])), trustA, bad)
    case("covers names a member twice", put(claim, env(claim, [], covers=["content", "content"])), trustA, bad)
    case("_meta is not attested", put(claim, env(dict(claim, _meta={"k": 1}), yes)), trustA,
         ok(["return_window_days"]))
    canon = [{"name": n, "request": {"canon": v}, "expect": {"canonical": E.canon(v)}} for n, v in [
        ("key order by UTF-16 code units", {"": 1, "😀": 2, "b": 3, "a": 4, "": 5}),
        ("numbers as ECMAScript prints them", [1, 1.0, -0.0, 1e21, 1e20, 1e-7, 1.5e-6, 0.1, 123.456,
                                               1152921504606846976, 5e-324, -2.5e30, 2 ** 53]),
        ("string escapes", "\u0000\u0007\b\t\n\f\r\"\\/\u007f é𝄞"),
        ("nesting and literals", {"a": [None, True, False, {"b": []}, {}], "c": ""})]]
    doc = {"schema": "contradish.envelope-1/conformance", "spec": "docs/SPEC-envelope-1.md",
           "registers": pub, "vectors": canon + cases}
    with open(VECTORS, "w", encoding="utf-8") as f:
        json.dump(doc, f, indent=1, ensure_ascii=False)
        f.write("\n")
    return len(doc["vectors"])


def main(argv):
    if "--make" in argv:
        print(f"wrote {make()} vectors to {VECTORS}")
        return 0
    impl = builtin
    if "--impl-cmd" in argv:
        cmd = shlex.split(argv[argv.index("--impl-cmd") + 1])
        impl = lambda req: json.loads(subprocess.run(cmd, input=json.dumps(req), capture_output=True,  # noqa: E731
                                                     text=True, encoding="utf-8", check=True).stdout)
    with open(VECTORS, encoding="utf-8") as f:
        vectors = json.load(f)["vectors"]
    failed = 0
    for v in vectors:
        got = impl(v["request"])
        got = {k: got.get(k) for k in v["expect"]}
        if got != v["expect"]:
            failed += 1
            print(f"FAIL {v['name']}\n  expected {json.dumps(v['expect'])}\n  got      {json.dumps(got)}")
    print(f"{len(vectors) - failed}/{len(vectors)} vectors pass")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
