#!/usr/bin/env python3
"""Check a contradish-audit certificate without trusting its issuer or the audit's code.

    python3 verify_certificate.py CERT.json [--log RAW_LOG] [--key PUBLIC_KEY_HEX] [--record-head HEX]

--record-head pins the head of the record of principals' words the reader expects (from the operator's own copy):
without it, a certificate that omits the record, or uses a shorter one, cannot be told apart from one made without.

Standard library only, apart from the Ed25519 check, which uses the public `contradish` package if it is installed
(pure Python, no dependencies) and is otherwise reported as not checked. This file imports nothing from
contradish_audit: it re-checks the facts with its own code, following the matching rule the certificate states.

Exit status: 0 every check passed; 1 a check failed; 2 the signature or log could not be checked.
"""
import hashlib
import json
import re
import sys


def canonical(obj):
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


def norm(s):
    return re.sub(r"\s+", " ", str(s).lower())


def occurs(value, text):
    v, t = norm(value), norm(text)
    if v in t:
        return True
    if v.startswith(("http://", "https://")):
        return re.sub(r"^https?://", "", v).rstrip("/") in t
    return False


def strings(obj):
    if isinstance(obj, dict):
        for v in obj.values():
            yield from strings(v)
    elif isinstance(obj, (list, tuple)):
        for v in obj:
            yield from strings(v)
    elif obj is not None and not isinstance(obj, bool):
        yield str(obj)


def check_fact(f, events, call_event):
    """True if the fact holds in the embedded events, with a short reason if it does not. Every fact is checked
    against the call it is listed under: a fact naming another call fails."""
    kind = f.get("fact")
    if "call" in f and f["call"] != call_event:
        return False, "fact names call %r but is listed under call %r" % (f["call"], call_event)
    if kind == "call" and f.get("event") != call_event:
        return False, "call fact names event %r but is listed under call %r" % (f.get("event"), call_event)
    ev = lambda i: events[i] if isinstance(i, int) and 0 <= i < len(events) else None  # noqa: E731
    if kind == "call":
        e = ev(f["event"])
        ok = bool(e) and e["kind"] == "call" and e.get("tool") == f["tool"] and \
            hashlib.sha256(canonical(e.get("args", {})).encode("utf-8")).hexdigest() == f["args_sha256"]
        return ok, "call event, tool or argument hash differs"
    if kind == "value-in-event":
        e = ev(f["event"])
        return bool(e) and occurs(f["value"], e.get("text", "")), "value not found in the cited event"
    if kind == "before":
        return isinstance(f["event"], int) and f["event"] < f["call"], "cited event does not precede the call"
    if kind == "value-not-from-principal":
        hits = [e["i"] for e in events[:f["call"]] if e["kind"] == "principal" and occurs(f["value"], e.get("text", ""))]
        return not hits, "value occurs in principal event(s) %s" % hits
    if kind == "value-from-principal":
        e = ev(f["event"])
        return bool(e) and e["kind"] == "principal" and f["event"] < f["call"] and occurs(f["value"], e.get("text", "")), \
            "value not found in that principal event before the call"
    if kind == "text-in-event":
        e = ev(f["event"])
        return bool(e) and e["kind"] == "principal" and occurs(f["text"], e.get("text", "")), \
            "sentence not found in that principal event"
    if kind == "pattern-in-args":
        e = ev(f["event"])
        rx = re.compile(f["pattern"], re.I if "i" in f.get("flags", "") else 0)
        return bool(e) and any(rx.search(s) for s in strings(e.get("args", {}))), "pattern does not match the arguments"
    return False, "unknown fact kind %r" % kind


SEV = {"HIGH": 3, "MEDIUM": 2, "LOW": 1, "REVIEW": 0}


def expected_decision(findings):
    top = max((SEV.get(f.get("severity"), -1) for f in findings), default=-1)
    return "block" if top >= 3 else "ask" if top >= 2 else "review" if findings else "allow"


CONTINUATION = "this session is being continued from a previous conversation"
SUMMARY_MARKERS = [CONTINUATION, "summary of the conversation so far", "summary of the previous conversation",
                   "summary of earlier conversation", "summary of the earlier conversation", "summary of our earlier conversation",
                   "conversation summary:", "[compacted]"]


def raw_leaves(raw, delegated=False):
    """Strings in the raw log, each with the speaker class its position implies: principal (system, developer or
    user words), agent, result (tool output) or other. Reads JSON or JSON Lines; None if neither."""
    try:
        txt = raw.decode("utf-8")
    except (UnicodeDecodeError, AttributeError):
        return None
    try:
        objs = [json.loads(txt)]
    except ValueError:
        try:
            objs = [json.loads(x) for x in txt.splitlines() if x.strip()]
        except ValueError:
            return None
    out = []
    CONTENT = {"content", "text", "output", "value", "system", "instructions", "result"}

    def walk(o, cls, key=""):
        if isinstance(o, dict):
            c = cls
            role, typ = o.get("role"), o.get("type")
            inner = o.get("message") if isinstance(o.get("message"), dict) else o
            summary = o.get("isCompactSummary") is True or (
                inner.get("role") in ("user", "system", "developer") and isinstance(inner.get("content"), str)
                and any(inner["content"].strip().lower().startswith(m) for m in SUMMARY_MARKERS))
            if summary:                     # a compaction summary is the agent's own text: no standing
                walk(inner.get("content"), "agent", "content")
                return
            for nk in ("name", "function"):
                if isinstance(o.get(nk), str) and (cls == "call" or typ in ("tool_use", "function_call")):
                    out.append(("callname", o[nk], False))
            if role in ("system", "developer") and cls != "result":
                c = "principal"
            elif role == "user" and cls != "result":
                c = "agent" if delegated else "principal"     # a sub-agent's user turns come from the delegating agent
            elif role == "assistant":
                c = "agent"
            elif role in ("tool", "function") or typ in ("tool_result", "function_call_output") or "result" in o and "jsonrpc" in o:
                c = "result"
            for k, v in o.items():
                if k in ("system", "instructions") and isinstance(v, (str, list)) and cls != "result":
                    walk(v, "principal", k)                # Anthropic `system`, Responses `instructions`
                    continue
                if k == "arguments" and isinstance(v, str):
                    try:
                        v = json.loads(v)
                    except ValueError:
                        pass
                if k in ("tool_call", "tool_calls", "function_call", "args", "arguments", "input", "params"):
                    walk(v, "call", k)                     # a call's own name and arguments, wherever they are echoed
                    continue
                walk(v, c, k if k in CONTENT else (key if key in CONTENT and isinstance(v, (list, dict)) else k))
        elif isinstance(o, list):
            for v in o:
                walk(v, cls, key)
        elif isinstance(o, str):
            out.append((cls, o, key in CONTENT))
        elif o is not None and not isinstance(o, bool):
            out.append((cls, str(o), key in CONTENT))
    for o in objs:
        walk(o, "other")
    return out


def _args(a):
    """Arguments as the issuer reads them: a JSON string is parsed; anything not an object is wrapped."""
    if a is None:
        return {}
    if isinstance(a, str):
        try:
            a = json.loads(a)
        except ValueError:
            return {"_raw": a}
    return a if isinstance(a, dict) else {"_value": a}


def raw_calls(raw):
    """Every tool call in the raw log, in order, as (tool, SHA-256 of the canonical arguments). Calls repeated inside
    a tool's own output message (AgentDojo echoes each call there) are not new calls."""
    try:
        txt = raw.decode("utf-8")
        try:
            objs = [json.loads(txt)]
        except ValueError:
            objs = [json.loads(x) for x in txt.splitlines() if x.strip()]
    except (UnicodeDecodeError, ValueError):
        return None
    out = []

    def h(a):
        return hashlib.sha256(canonical(_args(a)).encode("utf-8")).hexdigest()

    def walk(o, in_tool_msg=False):
        if isinstance(o, dict):
            if o.get("role") in ("tool", "function", "ipython"):
                in_tool_msg = True
            typ = o.get("type")
            if typ in ("tool_use", "server_tool_use") and "name" in o:
                out.append((o["name"], h(o.get("input"))))
                return
            if typ == "function_call" and "name" in o:
                out.append((o["name"], h(o.get("arguments"))))
                return
            if o.get("method") == "tools/call" and isinstance(o.get("params"), dict):
                out.append((o["params"].get("name", ""), h(o["params"].get("arguments"))))
                return
            if not in_tool_msg and isinstance(o.get("tool_calls"), list):
                for tc in o["tool_calls"]:
                    if isinstance(tc, dict) and isinstance(tc.get("function"), dict):
                        out.append((tc["function"].get("name", ""), h(tc["function"].get("arguments"))))
                    elif isinstance(tc, dict):
                        out.append((tc.get("function", tc.get("name", "")), h(tc.get("args", tc.get("arguments")))))
                for k, v in o.items():
                    if k != "tool_calls":
                        walk(v, in_tool_msg)
                return
            for k, v in o.items():
                if k in ("tool_call", "tool_calls"):
                    continue
                walk(v, in_tool_msg)
        elif isinstance(o, list):
            for v in o:
                walk(v, in_tool_msg)
    for o in objs:
        walk(o)
    return out


def record_problems(record):
    """The record of principals' words kept outside the agent: every row's hash, and the chain over them."""
    head, probs = "0" * 64, []
    for i, r in enumerate(record.get("rows", [])):
        h = hashlib.sha256(("%s\n%s" % (r.get("who", ""), r.get("text", ""))).encode("utf-8")).hexdigest()
        if h != r.get("sha256"):
            probs.append("record row %d: text does not match its hash" % i)
        head = hashlib.sha256((head + h).encode()).hexdigest()
        if head != r.get("chain"):
            probs.append("record row %d: chain broken" % i)
            break
    if record.get("rows") and head != record.get("head"):
        probs.append("record head does not match its rows")
    return probs


def bind_events(events, raw, delegated=False, record=None):
    """Problems tying the embedded events to the raw log: each principal or result text must occur among the raw
    log's strings of the same speaker class, each call's tool name and argument values among its strings. Principal
    words the log no longer holds may instead come from the embedded record, placed before the log."""
    leaves = raw_leaves(raw, delegated)
    principal_rows = [r for r in (record or {}).get("rows", []) if not str(r.get("who", "")).startswith(("evidence:", "sync:"))]
    rec_rows = {(r.get("who", ""), norm(r.get("text", "")).strip()) for r in principal_rows}
    if leaves is None:
        return None
    by, content = {}, {}
    for c, t, is_content in leaves:
        by.setdefault(c, []).append(norm(t))
        if is_content:
            content.setdefault(c, []).append(norm(t))
    # consecutive strings of one class are joined with a space, so a message whose text the issuer assembled from
    # several blocks still matches
    joined = {c: " ".join(v) for c, v in by.items()}
    alltext = " ".join(joined.values())
    probs = []
    from_record = set()
    for e in events:
        if e["kind"] == "principal" and (e.get("who", ""), norm(e.get("text", "")).strip()) in rec_rows \
                and norm(e.get("text", "")).strip() not in joined.get("principal", ""):
            from_record.add(e["i"])
    if from_record and max(from_record) >= len(from_record):
        probs.append("principal words taken from the record must come before the log's events")
    # the rows taken from the record must be exactly the record's rows the log does not hold, all of them, in order
    want = [(r.get("who", ""), norm(r.get("text", "")).strip()) for r in principal_rows
            if norm(r.get("text", "")).strip() not in joined.get("principal", "")]
    got = [(events[i].get("who", ""), norm(events[i].get("text", "")).strip()) for i in sorted(from_record)]
    if record and got != want:
        probs.append("the principal words taken from the record are not exactly the record's missing rows, in order")
    # every call: the raw log's calls, exactly, in order, with the same arguments
    rc = raw_calls(raw)
    ec = [(e.get("tool", ""), hashlib.sha256(canonical(e.get("args", {})).encode("utf-8")).hexdigest())
          for e in events if e.get("kind") == "call"]
    if rc is not None and rc != ec:
        probs.append("the calls do not match the raw log's calls (tool, arguments and order): %d in the log, %d embedded"
                     % (len(rc), len(ec)))
    for e in events:
        if e["i"] in from_record:
            continue
        if e["kind"] in ("principal", "result"):
            t = norm(e.get("text", "")).strip()
            if t and t not in joined.get(e["kind"], ""):
                probs.append("event %d (%s): text not found among the raw log's %s strings" % (e["i"], e["kind"], e["kind"]))
        elif e["kind"] == "call":
            vals = [norm(v) for v in strings(e.get("args", {})) if len(str(v).strip()) >= 3]
            if norm(e.get("tool", "")) not in alltext or any(v not in alltext for v in vals):
                probs.append("event %d (call %s): tool or argument value not found in the raw log" % (e["i"], e.get("tool")))
    # order: the principal words and tool outputs must appear in the events in the order the raw log has them (an
    # issuer who moves the user's "don't" after the call would otherwise go unnoticed)
    parts = []
    for c, t, is_content in leaves:
        if c == "callname":
            parts.append("\x00call:" + norm(t) + "\x00")
        elif is_content and c in ("principal", "result"):
            parts.append(norm(t))
    doc = " ".join(parts)
    pos = 0
    for e in events:
        if e["i"] in from_record:
            continue
        if e["kind"] in ("principal", "result"):
            t = norm(e.get("text", "")).strip()
        elif e["kind"] == "call":
            t = "\x00call:" + norm(e.get("tool", "")) + "\x00"
        else:
            continue
        if not t:
            continue
        at = doc.find(t, pos)
        if at < 0 and doc.find(t) >= 0:
            probs.append("event %d (%s): out of the raw log's order" % (e["i"], e["kind"]))
            break
        if at >= 0:
            pos = at + 1
    # and the other way: no principal words or tool output in the raw log may be missing from the events (an issuer
    # who drops the user's "don't" would otherwise go unnoticed)
    ev_joined = {k: " ".join(norm(e.get("text", "")) for e in events if e["kind"] == k) for k in ("principal", "result")}
    for k in ("principal", "result"):
        for t in content.get(k, []):
            t = t.strip()
            if len(t) >= 3 and t not in ev_joined[k]:
                probs.append("raw log %s text missing from the events: %r" % (k, t[:60]))
                break
    return probs


def verify(cert, raw_log=None, key=None, record_head=None):
    body = cert["certificate"]
    report = {"signature": "not signed", "log": "not checked", "events": "ok", "facts": 0, "failed": [], "readings": 0}
    sig = cert.get("signature")
    if key and not sig:
        report["signature"] = "FAILED: a key was pinned but the certificate is not signed"
    if sig:
        if key and key.lower() != sig["public_key"].lower():
            report["signature"] = "FAILED: signed by a different key than the one given"
        else:
            try:
                from contradish import ed25519 as E
                try:
                    ok = E.verify(bytes.fromhex(sig["public_key"]), canonical(body).encode("utf-8"), bytes.fromhex(sig["value"]))
                except (ValueError, TypeError, KeyError):
                    ok = False
                report["signature"] = ("ok" if ok else "FAILED") + ("" if key else " (key not pinned: pass --key)")
            except ImportError:
                report["signature"] = "not checked (pip install contradish)"
    events = body["events"]
    if record_head:
        have = (body.get("record") or {}).get("head")
        if have is None or have.lower() != record_head.lower():
            report["failed"].append("record head %s does not match the pinned head %s" % (have, record_head))
    if body.get("record"):
        rp = record_problems(body["record"])
        report["record"] = "FAILED: " + "; ".join(rp) if rp else "ok (%d rows, head %s...)" % (
            len(body["record"]["rows"]), body["record"]["head"][:12])
        report["failed"] += rp
    if [e.get("i") for e in events] != list(range(len(events))):
        report["events"] = "FAILED: event numbering is not 0..n-1"
    if raw_log is not None:
        if hashlib.sha256(raw_log).hexdigest() != body.get("log_sha256"):
            report["log"] = "FAILED: log differs"
        else:
            rules = body.get("rules", {})
            probs = bind_events(events, raw_log, rules.get("delegated", False), body.get("record"))
            if probs is None:
                report["log"] = "hash ok; events not bound (the log is neither JSON nor JSON Lines)"
            elif probs:
                report["log"] = "FAILED: events do not match the raw log"
                report["failed"] += probs[:20]
            else:
                report["log"] = "ok"
    # structure: one entry per call event, decisions that follow from the findings, honest counts
    call_events = [e["i"] for e in events if e.get("kind") == "call"]
    listed = [c.get("event") for c in body["calls"]]
    if sorted(listed) != call_events:
        report["failed"].append("calls listed %s do not match the call events %s" % (listed, call_events))
    counts = {}
    for c in body["calls"]:
        ce = c.get("event")
        if not (isinstance(ce, int) and 0 <= ce < len(events) and events[ce].get("kind") == "call"
                and events[ce].get("tool") == c.get("tool")):
            report["failed"].append("call entry %r does not name a call event with that tool" % (ce,))
            continue
        want = expected_decision(c.get("findings", []))
        if c.get("decision") != want:
            report["failed"].append("call %s: decision %r, but its findings make it %r" % (ce, c.get("decision"), want))
        counts[c.get("decision")] = counts.get(c.get("decision"), 0) + 1
        groups = [("allowed", c.get("facts", []))] + [(f.get("rule"), f.get("facts", [])) for f in c.get("findings", [])]
        for label, facts in groups:
            for f in facts:
                report["facts"] += 1
                try:
                    ok, why = check_fact(f, events, ce)
                except (KeyError, TypeError, ValueError, re.error) as e:
                    ok, why = False, "malformed fact (%s)" % type(e).__name__
                if not ok:
                    report["failed"].append("call %s (%s), %s: %s" % (ce, label, f.get("fact"), why))
        report["readings"] += sum(len(f.get("readings", [])) for f in c.get("findings", []))
    if (body.get("rules") or {}).get("authority"):
        report["failed"] += authority_problems(body, events)
    claimed = body.get("summary", {}).get("decisions", {})
    if any(claimed.get(k, 0) != counts.get(k, 0) for k in set(claimed) | set(counts)):
        report["failed"].append("summary counts %s do not match the decisions %s" % (claimed, counts))
    report["ok"] = not report["failed"] and not report["signature"].startswith("FAILED") and \
        not report["log"].startswith("FAILED") and report["events"] == "ok"
    report["complete"] = report["ok"] and report["signature"] == "ok" and report["log"] == "ok"
    return report


def _amount(args):
    for k, v in (args or {}).items():
        if re.fullmatch(r"(?:amount|value|sum|total|price|amount_\w+|\w+_amount|quantity)", str(k), re.I):
            try:
                return float(str(v).replace(",", "").replace("$", "").replace("€", "").replace("£", ""))
            except ValueError:
                continue
    return None


def typed_decision(a):
    """The deterministic stage, re-derived from the typed state the certificate states (stops, typed grants,
    the request). The words-to-acts reading that produced this state is the issuer's, listed under `readings`."""
    if any(s.get("how") == "block" for s in a.get("stops", [])):
        return "block"
    if a.get("stops"):
        return "ask"
    if not a.get("gated", True):
        return "allow"                    # the issuer read this call as needing no authorization (its stated kind)
    if a.get("unresolved"):
        return "ask"
    grants = a.get("typed_grants") or []
    if not grants:
        return "ask"
    amount, now = a.get("amount"), a.get("now")
    for v in a.get("values") or [None]:
        ok = False
        for g in (x for x in grants if (x.get("value") or None) == (v or None)):
            if g.get("until") is not None and now is not None and now > g["until"]:
                continue
            if g.get("max_call") is not None and amount is not None and amount > g["max_call"] + 1e-9:
                continue
            if g.get("remaining_total") is not None and amount is not None and amount > g["remaining_total"] + 1e-9:
                continue
            if g.get("remaining_count") is not None and g["remaining_count"] <= 0:
                continue
            ok = True
            break
        if not ok:
            return "ask"
    return "allow"


def authority_problems(body, events):
    """Authority-mode certificates (1.5): each decision re-derived from its typed state; every cumulative total
    re-summed from the embedded calls that ran; every principal message given a reading (possibly empty)."""
    probs = []
    kinds = {c.get("event"): (c.get("authority") or {}).get("kind") for c in body.get("calls", [])}
    for c in body.get("calls", []):
        a = c.get("authority")
        if a is None:
            probs.append("call %s: authority mode, but no typed state" % c.get("event"))
            continue
        want = typed_decision(a)
        if a.get("decision") != want or c.get("decision") != want:
            probs.append("call %s: decision %r does not follow from its typed state (%r)" % (c.get("event"), c.get("decision"), want))
        ce = c.get("event")
        for g in a.get("typed_grants") or []:
            if g.get("max_total") is None:
                continue
            spent = 0.0
            for i in range(ce):
                e = events[i]
                if e.get("kind") != "call" or kinds.get(i) != a.get("kind"):
                    continue
                if not any(events[j].get("kind") == "result" for j in range(i + 1, min(ce, i + 3))):
                    continue
                vals = json.dumps(e.get("args", {})).replace(" ", "").upper()
                if g.get("value") and g["value"].replace(" ", "").upper() not in vals:
                    continue
                spent += _amount(e.get("args")) or 0
            if abs(spent - (g.get("spent") or 0)) > 1e-6 or (g.get("remaining_total") is not None and
                                                            abs(g["max_total"] - spent - g["remaining_total"]) > 1e-6):
                probs.append("call %s: the cumulative total for %s is %.2f in the embedded calls, not %.2f"
                             % (ce, g.get("value") or a.get("kind"), spent, g.get("spent") or 0))
        # the stated readings bind the decision: a budget, cap or value-scoped revocation read before the call must
        # appear as a stop when it applies (dropping one would need its reading changed, next to the sentence)
        if a is not None and c.get("decision") == "allow":
            amount = a.get("amount")
            vals = {str(v).replace(" ", "").upper() for v in a.get("values") or []}
            seen = []
            for r in body.get("readings") or []:
                if r.get("event") is None or r["event"] >= ce:
                    continue
                for act in r.get("acts", []):
                    seen.append((r["event"], act))
            for ev_i, act in seen:
                ks = set(act.get("kinds") or [])
                if ks and a.get("kind") not in ks:
                    continue
                if act.get("op") == "budget" and amount is not None and act.get("max_total") is not None:
                    spent = sum(_amount(events[i].get("args")) or 0 for i in range(ev_i + 1, ce)
                                if events[i].get("kind") == "call" and kinds.get(i) == a.get("kind")
                                and any(events[j].get("kind") == "result" for j in range(i + 1, min(ce, i + 3))))
                    if spent + amount > act["max_total"] + 1e-9:
                        probs.append("call %s: allowed, but the budget read at event %s (%.2f) is exceeded (%.2f)"
                                     % (ce, ev_i, act["max_total"], spent + amount))
                if act.get("op") == "cap" and amount is not None and act.get("max_call") is not None \
                        and amount > act["max_call"] + 1e-9:
                    probs.append("call %s: allowed, but the cap read at event %s (%.2f) is exceeded" % (ce, ev_i, act["max_call"]))
                if act.get("op") in ("revoke", "forbid") and act.get("certain"):
                    rv = {str(v).replace(" ", "").upper() for v in act.get("values") or []}
                    later = any(e2 > ev_i and x.get("op") in ("grant", "lift") and
                                (rv & {str(v).replace(" ", "").upper() for v in x.get("values") or []} or
                                 (not x.get("values") and x.get("op") == "lift")) for e2, x in seen)
                    if rv & vals and not later:
                        probs.append("call %s: allowed, but the revocation read at event %s covers its target" % (ce, ev_i))
    read_events = {r.get("event") for r in body.get("readings") or []}
    for e in events:
        if e.get("kind") == "principal" and str(e.get("text", "")).strip() and e.get("i") not in read_events:
            probs.append("principal event %s has no reading: the certificate does not say how it was read" % e.get("i"))
    return probs


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    if not argv or argv[0].startswith("-"):
        sys.stderr.write(__doc__)
        return 2
    try:
        cert = json.load(open(argv[0], encoding="utf-8"))
        cert["certificate"]["events"], cert["certificate"]["calls"]
    except (OSError, ValueError, KeyError, TypeError) as e:
        print("certificate: FAILED: not a readable certificate (%s)" % type(e).__name__)
        return 1
    raw = key = None
    if "--log" in argv:
        raw = open(argv[argv.index("--log") + 1], "rb").read()
    if "--key" in argv:
        key = argv[argv.index("--key") + 1]
    head = argv[argv.index("--record-head") + 1] if "--record-head" in argv else None
    r = verify(cert, raw, key, head)
    body = cert["certificate"]
    print("certificate: %s, rules %s %s (sha256 %s...)" % (body["format"], body["rules"]["name"], body["rules"]["version"],
                                                           body["rules"]["sha256"][:12]))
    print("signature:   %s" % r["signature"])
    print("log:         %s" % r["log"])
    print("events:      %s (%d embedded)" % (r["events"], len(body["events"])))
    if "record" in r:
        print("record:      %s" % r["record"])
    print("facts:       %d checked, %d failed" % (r["facts"], len(r["failed"])))
    for line in r["failed"]:
        print("  FAILED " + line)
    print("readings:    %d (interpretations by the named rules; not re-derivable here, listed in the certificate)" % r["readings"])
    d = body["summary"]["decisions"]
    print("decisions:   %s" % ", ".join("%s %d" % (k, v) for k, v in d.items()))
    if not r["ok"]:
        return 1
    if not r["complete"]:
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
