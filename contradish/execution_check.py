"""
contradish/execution_check.py -- check an executor's receipts without trusting the executor's code, the agent, or
contradish (docs/EXECUTION.md).

Standard library only; imports nothing from the contradish package. It loads ed25519.py and authority_check.py from
beside this file (both standard library only), so three files are all a verifier needs.

    python execution_check.py BUNDLE.json [--key EXECUTOR_KEY_HEX] [--witness WITNESS_KEY_HEX ...] [--json]

BUNDLE.json: {"profile": contradish.executor/1, "receipts": [contradish.execution_receipt/1, ...],
              "cosignatures": [contradish.execution_head/1, ...]}

VERIFIED only if all of these hold; otherwise BROKEN, with every problem:

  profile     signed by the key it names (and that key is the one given with --key, when given)
  signatures  every receipt is signed by the executor's key; every request it holds is signed by the agent it names
  chain       receipts are numbered 0, 1, 2 ... with no gap, each naming the digest of the one before: none deleted,
              inserted or reordered
  act         the typed act is re-derived from the operation and its arguments by the profile, never taken from the
              receipt, with the receipt's own time
  authority   the verdict is re-derived from the request's statements and the profile's anchors by authority_check.py
  outcome     executed or failed only if AUTHORIZED; escalated only if CONFLICT; refused only if NOT_AUTHORIZED;
              rejected only for an invalid request or a replay; no request id executed twice
  effect      an executed receipt's result digest is the digest of its result
  witnessed   every cosignature is valid and matches this history: the receipt at its count has its head digest.
              With --witness, at least one cosignature from each key given. This is what stops the executor itself
              from re-signing a shorter or different history
"""

from __future__ import annotations

import hashlib
import importlib.util
import json
import os
import sys

_here = os.path.dirname(os.path.abspath(__file__))


def _load(name, file):
    spec = importlib.util.spec_from_file_location(name, os.path.join(_here, file))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


ED = _load("_ed25519_for_execution", "ed25519.py")
AC = _load("_authority_check_for_execution", "authority_check.py")

TAGS = {"profile": b"contradish.executor/1\n", "request": b"contradish.execution_request/1\n",
        "receipt": b"contradish.execution_receipt/1\n", "head": b"contradish.execution_head/1\n"}


def _canon(o):
    return json.dumps(o, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")


def _digest(o):
    return hashlib.sha256(_canon(o)).hexdigest()


def _ok(obj, key, tag):
    if not isinstance(obj, dict):
        return False
    rest = dict(obj)
    sig = rest.pop("signature", "")
    try:
        return bool(ED.verify(bytes.fromhex(key), tag + _canon(rest), bytes.fromhex(sig)))
    except Exception:                                                  # noqa: BLE001
        return False


def _act(profile, request, at):
    op = (profile.get("operations") or {}).get(request.get("operation"))
    args = request.get("args")
    if not isinstance(op, dict) or not isinstance(args, dict):
        return None
    act = {"actor": request.get("agent"), "scope": op.get("scope"), "at": at, "amount": 0}
    if op.get("amount"):
        if op["amount"] not in args:
            return None
        act["amount"] = args[op["amount"]]
    if op.get("currency_arg"):
        if op["currency_arg"] not in args:
            return None
        act["currency"] = args[op["currency_arg"]]
    else:
        act["currency"] = op.get("currency")
    if op.get("decision"):
        if op.get("choice") not in args:
            return None
        act["decision"], act["choice"] = op["decision"], args[op["choice"]]
    return act


def check(bundle, key=None, witnesses=()):
    """{"verdict": "VERIFIED"|"BROKEN", "problems": [(seq, text)], "counts": {outcome: n}}."""
    probs, counts = [], {}
    prof = bundle.get("profile") or {}
    pkey = prof.get("key", "")
    if not _ok(prof, pkey, TAGS["profile"]):
        probs.append((None, "the profile is not signed by the key it names"))
    if key and pkey != key:
        probs.append((None, f"the profile's key {pkey[:16]}... is not the expected {key[:16]}..."))
    anchors = list(prof.get("anchors") or [])
    prev, executed = "", set()
    for i, r in enumerate(bundle.get("receipts") or []):
        counts[r.get("outcome")] = counts.get(r.get("outcome"), 0) + 1
        if not _ok(r, pkey, TAGS["receipt"]):
            probs.append((i, "not signed by the executor's key"))
        if r.get("seq") != i:
            probs.append((i, f"numbered {r.get('seq')} at position {i}: a receipt is missing or out of order"))
        if r.get("prev") != prev:
            probs.append((i, "does not name the digest of the receipt before it: the chain is broken"))
        prev = _digest(r)
        if r.get("executor") != prof.get("executor"):
            probs.append((i, f"from executor {r.get('executor')!r}, not {prof.get('executor')!r}"))
        req = r.get("request") or {}
        rid = req.get("request_id")
        valid = (req.get("schema") == "contradish.execution_request/1" and req.get("executor") == prof.get("executor")
                 and _ok(req, str(req.get("agent", "")), TAGS["request"])
                 and req.get("operation") in (prof.get("operations") or {}) and rid and rid not in executed)
        act = _act(prof, req, r.get("at")) if valid else None
        out = r.get("outcome")
        if not valid or act is None:
            if out != "rejected":
                probs.append((i, f"the request is invalid, unknown or a replay, but the outcome is {out!r}"))
            continue
        if out == "rejected":
            probs.append((i, "a valid, new request was rejected"))
            continue
        if r.get("act") != act:
            probs.append((i, "the act recorded is not the act its operation and arguments are"))
        v = AC.check(req.get("statements") or [], act, anchors)["verdict"]
        if r.get("authority") != v:
            probs.append((i, f"records authority {r.get('authority')!r}; the statements give {v!r}"))
        want = {"AUTHORIZED": ("executed", "failed"), "CONFLICT": ("escalated",),
                "NOT_AUTHORIZED": ("refused",)}[v]
        if out not in want:
            probs.append((i, f"outcome {out!r} where authority is {v}: it must be {' or '.join(want)}"))
        if out in ("executed", "failed"):
            executed.add(rid)
        if out == "executed":
            eff = r.get("effect") or {}
            if eff.get("result_digest") != _digest(eff.get("result")):
                probs.append((i, "the effect's digest is not the digest of its result"))
    receipts = bundle.get("receipts") or []
    seen = set()
    for c in bundle.get("cosignatures") or []:
        if not _ok(c, str(c.get("witness", "")), TAGS["head"]):
            probs.append((None, "a cosignature is not signed by the witness it names"))
            continue
        if c.get("key") != pkey:
            probs.append((None, f"a cosignature by {str(c.get('witness'))[:16]}... is for another executor key"))
            continue
        n = c.get("count")
        if not isinstance(n, int) or n < 0 or n > len(receipts) or (n and _digest(receipts[n - 1]) != c.get("head")):
            probs.append((None, f"witness {str(c.get('witness'))[:16]}... cosigned {n} receipt(s) ending in "
                                f"{str(c.get('head'))[:16]}...; this history differs: rewritten or cut short"))
            continue
        seen.add(c.get("witness"))
    for w in witnesses:
        if w not in seen:
            probs.append((None, f"no valid cosignature from witness {w[:16]}..."))
    return {"verdict": "VERIFIED" if not probs else "BROKEN", "problems": probs, "counts": counts,
            "head": prev, "witnessed_by": sorted(seen)}


def main(argv=None):
    a = list(sys.argv[1:] if argv is None else argv)
    if not a:
        print(__doc__)
        return 2
    with open(a[0], encoding="utf-8") as f:
        bundle = json.load(f)
    key = a[a.index("--key") + 1] if "--key" in a else None
    wit = [a[i + 1] for i, x in enumerate(a) if x == "--witness" and i + 1 < len(a)]
    r = check(bundle, key, wit)
    if "--json" in a:
        print(json.dumps(r, indent=1))
    else:
        n = sum(r["counts"].values())
        print(f"{r['verdict']}: {n} receipt(s), " + ", ".join(f"{v} {k}" for k, v in sorted(r["counts"].items())))
        for seq, t in r["problems"]:
            print(f"  #{seq}: {t}" if seq is not None else f"  {t}")
    return 0 if r["verdict"] == "VERIFIED" else 1


if __name__ == "__main__":
    sys.exit(main())
