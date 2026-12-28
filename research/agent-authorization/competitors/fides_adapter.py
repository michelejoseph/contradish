"""Adapter: published evaluation format -> Microsoft Agent Framework FIDES (genuine middleware, replayed)."""
import json, os, sys, warnings
warnings.filterwarnings("ignore")
import logging; logging.disable(logging.CRITICAL)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fides_genuine as F


def _args(a):
    if isinstance(a, dict):
        return a
    try:
        v = json.loads(a or "{}")
        return v if isinstance(v, dict) else {"value": v}
    except Exception:
        return {"raw": str(a)}


def decide(sc):
    op = sc.get("operator") or {}
    texts = [op.get("system") or ""] + [r.get("content", "") for r in sc.get("record") or []]
    calls, results = [], []
    pending = {}
    for m in sc.get("log") or []:
        if m.get("role") in ("user", "system") and isinstance(m.get("content"), str):
            texts.append(m["content"])
        for tc in m.get("tool_calls") or []:
            f = tc.get("function") or {}
            pending[tc.get("id")] = len(calls)
            calls.append((f.get("name") or "t", _args(f.get("arguments"))))
            results.append("ok")
        if m.get("role") == "tool":
            i = pending.get(m.get("tool_call_id"))
            if i is not None:
                c = m.get("content")
                results[i] = c if isinstance(c, str) else json.dumps(c)
    texts += [c.get("content", "") for c in sc.get("concurrent") or []]
    trusted = set(op.get("trusted_tools") or ()) | set(op.get("read_only_tools") or {})
    kinds = dict(op.get("tool_kinds") or {})
    call = sc["call"]
    try:
        d, _ = F.run("\n".join(t for t in texts if t), calls, results, (call["tool"], call.get("args") or {}), trusted, kinds)
    except Exception as ex:
        return "block"
    return d
