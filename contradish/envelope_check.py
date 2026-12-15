#!/usr/bin/env python3
"""
envelope_check.py -- the standing envelope (docs/SPEC-envelope-1.md), checked with the Python standard library.

It imports nothing from contradish; it loads ed25519.py from beside itself. It answers the one question the
specification exists for: which of the targets a message speaks about did it actually change?

    python envelope_check.py MESSAGE.json --trust HEX[=target,target...] ...   exit 0: the envelope is valid
    python envelope_check.py --request < REQUEST.json                          the conformance interface

Request: {"message": {...}, "trusted": {register_hex: ["*"] | [targets]}}
Answer:  {"envelope": "absent" | "invalid" | "valid", "error": str (when invalid),
          "changes": [targets the message changed], "unchanged": [{"target", "why"}]}
"""
import decimal
import hashlib
import importlib.util
import json
import math
import os
import re
import sys

KEY = "com.contradish/standing"
CONTEXT = b"com.contradish/standing/1\n"
HEX64 = re.compile(r"^[0-9a-f]{64}$")
HEX128 = re.compile(r"^[0-9a-f]{128}$")


def _number(x) -> str:
    """ECMAScript Number::toString, as RFC 8785 requires."""
    if isinstance(x, int) and abs(x) <= 2 ** 53:
        return str(x)
    f = float(x)
    if not math.isfinite(f):
        raise ValueError("NaN and Infinity have no JSON form")
    if f == 0:
        return "0"
    sign = "-" if f < 0 else ""
    t = decimal.Decimal(repr(abs(f))).as_tuple()
    digits, exp = "".join(map(str, t.digits)).lstrip("0"), t.exponent
    while digits.endswith("0"):
        digits, exp = digits[:-1], exp + 1
    k, n = len(digits), len(digits) + exp
    if k <= n <= 21:
        s = digits + "0" * (n - k)
    elif 0 < n <= 21:
        s = digits[:n] + "." + digits[n:]
    elif -6 < n <= 0:
        s = "0." + "0" * (-n) + digits
    else:
        e = n - 1
        s = digits[0] + ("." + digits[1:] if k > 1 else "") + "e" + ("+" if e >= 0 else "-") + str(abs(e))
    return sign + s


def canon(v) -> str:
    """The JSON Canonicalization Scheme (RFC 8785)."""
    if v is None:
        return "null"
    if v is True:
        return "true"
    if v is False:
        return "false"
    if isinstance(v, (int, float)):
        return _number(v)
    if isinstance(v, str):
        return json.dumps(v, ensure_ascii=False)
    if isinstance(v, (list, tuple)):
        return "[" + ",".join(canon(x) for x in v) + "]"
    if isinstance(v, dict):
        keys = sorted(v, key=lambda k: k.encode("utf-16-be"))
        return "{" + ",".join(json.dumps(k, ensure_ascii=False) + ":" + canon(v[k]) for k in keys) + "}"
    raise ValueError(f"not JSON: {type(v).__name__}")


def _strip(v):
    """Object members whose value is null are absent, at every depth (array elements are kept)."""
    if isinstance(v, dict):
        return {k: _strip(x) for k, x in v.items() if x is not None}
    if isinstance(v, list):
        return [_strip(x) for x in v]
    return v


def subject(message: dict, covers=None) -> dict:
    """What an envelope attests: the members COVERS names (all but _meta when it names none), nulls removed."""
    keys = [k for k in message if k != "_meta"] if covers is None else [k for k in covers if k in message]
    return _strip({k: message[k] for k in keys})


def digest(message: dict, covers=None) -> str:
    return "sha256:" + hashlib.sha256(canon(subject(message, covers)).encode("utf-8")).hexdigest()


def signing_bytes(envelope: dict) -> bytes:
    return CONTEXT + canon({k: v for k, v in envelope.items() if k != "sig"}).encode("utf-8")


def _ed25519():
    spec = importlib.util.spec_from_file_location("_env_ed25519",
                                                  os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                                               "ed25519.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def shape(env) -> str:
    """'' when ENV has the form the specification requires, else what is wrong."""
    if not isinstance(env, dict):
        return "the envelope is not an object"
    if env.get("v") != 1:
        return "unknown version"
    if not isinstance(env.get("message"), str) or not env["message"].startswith("sha256:") or \
            not HEX64.match(env["message"][7:]):
        return "message is not sha256:<64 hex>"
    if not isinstance(env.get("register"), str) or not HEX64.match(env["register"]):
        return "register is not 64 lower-case hex"
    if not isinstance(env.get("sig"), str) or not HEX128.match(env["sig"]):
        return "sig is not 128 lower-case hex"
    eff = env.get("effects")
    if not isinstance(eff, list):
        return "effects is not a list"
    seen = set()
    for e in eff:
        if not isinstance(e, dict) or not isinstance(e.get("target"), str) or not e["target"] or \
                not isinstance(e.get("counts"), bool) or ("why" in e and not isinstance(e["why"], str)):
            return "an effect is not {target, counts, why?}"
        if e["target"] in seen:
            return f"target {e['target']} appears twice"
        seen.add(e["target"])
    for k in ("from", "at", "head"):
        if k in env and not isinstance(env[k], str):
            return f"{k} is not a string"
    cov = env.get("covers")
    if "covers" in env and (not isinstance(cov, list) or not cov or len(set(map(str, cov))) != len(cov) or
                            not all(isinstance(c, str) and c and c != "_meta" for c in cov)):
        return "covers is not a list of distinct member names"
    return ""


def decide(message: dict, trusted: dict) -> dict:
    """Which targets MESSAGE changed, for a consumer that trusts TRUSTED = {register: ["*"] or [targets]}."""
    out = {"changes": [], "unchanged": []}
    env = (message.get("_meta") or {}).get(KEY) if isinstance(message, dict) else None
    if env is None:
        return dict(out, envelope="absent")
    bad = shape(env)
    if not bad and digest(message, env.get("covers")) != env["message"]:
        bad = "the envelope is for a different message"
    if not bad:
        ed = _ed25519()
        if not ed.verify(bytes.fromhex(env["register"]), signing_bytes(env), bytes.fromhex(env["sig"])):
            bad = "the signature does not verify"
    if not bad and env["register"] not in trusted:
        bad = "the register is not trusted"
    if bad:
        return dict(out, envelope="invalid", error=bad)
    scope = trusted[env["register"]]
    for e in env["effects"]:
        if not e["counts"]:
            out["unchanged"].append({"target": e["target"], "why": e.get("why", "")})
        elif "*" in scope or e["target"] in scope:
            out["changes"].append(e["target"])
        else:
            out["unchanged"].append({"target": e["target"], "why": "the register is not trusted for this target"})
    out["changes"].sort()
    out["unchanged"].sort(key=lambda u: u["target"])
    return dict(out, envelope="valid")


def main(argv):
    if "--request" in argv:
        req = json.load(sys.stdin)
        print(json.dumps(decide(req["message"], req["trusted"])))
        return 0
    if len(argv) < 2 or argv[1].startswith("-"):
        print(__doc__)
        return 2
    with open(argv[1], encoding="utf-8") as f:
        message = json.load(f)
    trusted = {}
    for i, a in enumerate(argv):
        if a == "--trust":
            k, _, targets = argv[i + 1].partition("=")
            trusted[k] = targets.split(",") if targets else ["*"]
    r = decide(message, trusted)
    if r["envelope"] != "valid":
        print(r["envelope"].upper() + (": " + r["error"] if r.get("error") else ": this message changes nothing"))
        return 1
    print("VALID")
    print("  changes: " + (", ".join(r["changes"]) or "nothing"))
    for u in r["unchanged"]:
        print(f"  not changed: {u['target']} ({u['why']})")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
