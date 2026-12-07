"""
contradish/org_check.py -- verify a commitment from another organization, from its public document alone (docs/ORG.md).

Standard library only; imports nothing from the contradish package (ed25519.py, standard library only, is loaded from
beside this file). The counterparty needs no account anywhere, no access to the sender's systems, and no trust in
contradish: only the sender's domain.

    python org_check.py RECEIPT.json --resolve DOMAIN=PATH_OR_URL [...] [--require-log] [--at ISO_TIME]

    By default the sender's document is fetched from https://DOMAIN/.well-known/contradish.json. --resolve points a
    domain somewhere else (a local copy, a test server).

ACCEPTED only if every check passes; otherwise REFUSED with each reason:

  document    the sender's contradish.org/1 is for the domain the commitment says it is from, and is signed by the
              root key it names
  agent       the agent is one the document lists, and its key signed the commitment
  grant       the grant is for this domain, this agent and this scope; it is signed by the key of the person it names;
              that person is listed as holding authority over the scope; the grant's limit is within theirs; it has
              not expired. A title in a message is never a grant
  amount      the commitment is within the grant's limit and in its currency, and addressed to the verifier's domain
              (with --to)
  log         (with --require-log, or whenever a proof is present) the commitment is sealed in the log whose key the
              document lists: the body hashes to the leaf, the leaf is included in a checkpoint the log key signed
"""

from __future__ import annotations

import datetime as _dt
import hashlib
import importlib.util
import json
import os
import sys

_here = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location("_ed25519_for_org", os.path.join(_here, "ed25519.py"))
ED = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(ED)

P = {"doc": b"contradish.org/1/doc\n", "grant": b"contradish.grant/1\n", "commit": b"contradish.commitment/1\n",
     "checkpoint": b"contradish.seal/1/checkpoint\n"}


def canon(o):
    return json.dumps(o, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")


def sha(o):
    return hashlib.sha256(canon(o)).hexdigest()


def H(b):
    return hashlib.sha256(b).digest()


def signed(obj, key_hex, prefix):
    body = {k: v for k, v in obj.items() if k != "signature"}
    try:
        return ED.verify(bytes.fromhex(key_hex), prefix + canon(body), bytes.fromhex(obj.get("signature", "")))
    except (ValueError, TypeError, AttributeError):
        return False


def included(index, size, leaf_hash, path, root):
    """RFC 9162 section 2.1.3.2: the leaf at `index` is in the tree of `size` leaves with this `root`."""
    if index >= size:
        return False
    fn, sn, r = index, size - 1, leaf_hash
    for p in path:
        if sn == 0:
            return False
        if fn & 1 or fn == sn:
            r = H(b"\x01" + p + r)
            if not fn & 1:
                while fn and not fn & 1:
                    fn >>= 1
                    sn >>= 1
        else:
            r = H(b"\x01" + r + p)
        fn >>= 1
        sn >>= 1
    return sn == 0 and r == root


def fetch_document(domain, resolve=None):
    where = (resolve or {}).get(domain) or f"https://{domain}/.well-known/contradish.json"
    if where.startswith(("http://", "https://")):
        import urllib.request
        with urllib.request.urlopen(where, timeout=30) as r:
            return json.loads(r.read().decode("utf-8"))
    if os.path.isdir(where):
        where = os.path.join(where, ".well-known", "contradish.json")
    with open(where, encoding="utf-8") as f:
        return json.load(f)


def verify(receipt, resolve=None, at=None, to=None, require_log=False, document=None):
    """{"verdict": "ACCEPTED"|"REFUSED", "problems": [(code, text)], "summary"}."""
    probs = []
    c = receipt.get("commitment") or {}
    g = c.get("grant") or {}
    dom = c.get("from", "")
    try:
        doc = document or fetch_document(dom, resolve)
    except Exception as e:                                       # noqa: BLE001
        return {"verdict": "REFUSED", "problems": [("document", f"cannot fetch {dom}'s document: {e}")],
                "summary": None}
    if doc.get("domain") != dom:
        probs.append(("document", f"the document is for {doc.get('domain')!r}, the commitment says {dom!r}"))
    if not signed(doc, doc.get("root_key", ""), P["doc"]):
        probs.append(("document", "the document is not signed by the root key it names"))
    agent = (doc.get("agents") or {}).get(c.get("agent"))
    if agent is None:
        probs.append(("agent", f"{dom} lists no agent {c.get('agent')!r}"))
    elif not signed(c, agent["public_key"], P["commit"]):
        probs.append(("agent", f"the commitment is not signed by {c.get('agent')}'s key"))
    scope = c.get("scope")
    auth = (doc.get("authority") or {}).get(scope)
    issuer = (doc.get("people") or {}).get(g.get("issuer"))
    if g.get("domain") != dom or g.get("agent") != c.get("agent") or g.get("scope") != scope:
        probs.append(("grant", "the grant is for a different organization, agent or scope"))
    if issuer is None:
        probs.append(("grant", f"{dom} lists nobody called {g.get('issuer')!r}"))
    elif not signed(g, issuer["public_key"], P["grant"]):
        probs.append(("grant", f"the grant is not signed by {issuer['title']} {g.get('issuer')}'s key: "
                               "a title in a message is not authority"))
    if auth is None:
        probs.append(("grant", f"{dom} lists no authority over {scope!r}"))
    else:
        if g.get("issuer") not in auth.get("holders", []):
            probs.append(("grant", f"{g.get('issuer')} does not hold authority over {scope!r} at {dom}"))
        if g.get("max") is None or g["max"] > auth.get("max", 0) or g.get("currency") != auth.get("currency"):
            probs.append(("grant", f"the grant ({g.get('max')} {g.get('currency')}) exceeds what its issuer may "
                                   f"grant ({auth.get('max')} {auth.get('currency')})"))
    when = at or c.get("issued_at") or _dt.datetime.now(_dt.timezone.utc).isoformat()
    if g.get("expires") and when[:len(g["expires"])] > g["expires"]:
        probs.append(("grant", f"the grant expired on {g['expires']}"))
    if c.get("amount") is None or g.get("max") is None or c["amount"] > g["max"] or \
            c.get("currency") != g.get("currency"):
        probs.append(("amount", f"{c.get('amount')} {c.get('currency')} is beyond the grant's "
                                f"{g.get('max')} {g.get('currency')}"))
    if to and c.get("to") != to:
        probs.append(("amount", f"the commitment is addressed to {c.get('to')!r}, not {to!r}"))
    lg = receipt.get("logged")
    if lg or require_log:
        log = doc.get("log")
        if not lg:
            probs.append(("log", "the commitment is not sealed in the sender's log"))
        elif not log:
            probs.append(("log", f"{dom} lists no commitment log"))
        else:
            pr = lg["proof"]
            leaf, cp = pr["leaf"], pr["checkpoint"]
            body = {"kind": "evidence", "label": lg.get("label"), "content": c}
            if leaf.get("digest") != sha(body):
                probs.append(("log", "the sealed entry is not this commitment"))
            if not signed(cp, log["public_key"], P["checkpoint"]):
                probs.append(("log", "the log checkpoint is not signed by the log key the document lists"))
            lh = H(b"\x00" + canon(leaf))
            if not included(leaf["index"], cp["size"], lh, [bytes.fromhex(h) for h in pr["inclusion"]],
                            bytes.fromhex(cp["root"])):
                probs.append(("log", "the inclusion proof does not reach the signed checkpoint"))
    summary = {"from": dom, "organization": doc.get("organization"), "agent": c.get("agent"),
               "scope": scope, "amount": c.get("amount"), "currency": c.get("currency"),
               "authorized_by": f"{issuer['title']} {g.get('issuer')}" if issuer else g.get("issuer"),
               "logged": bool(lg)}
    return {"verdict": "ACCEPTED" if not probs else "REFUSED", "problems": probs, "summary": summary}


def render(r):
    s = r.get("summary") or {}
    head = (f"{r['verdict']}: {s.get('agent')} of {s.get('organization')} ({s.get('from')}) commits "
            f"{s.get('amount')} {s.get('currency')} ({s.get('scope')}), authorized by {s.get('authorized_by')}"
            + (", sealed in its log" if s.get("logged") else "")) if s else r["verdict"]
    return "\n".join([head] + [f"  REFUSED [{c}]: {t}" for c, t in r["problems"]])


def main(argv=None):
    a = list(sys.argv[1:] if argv is None else argv)
    if not a:
        print(__doc__)
        return 2
    path = a.pop(0)
    resolve, at, to, req, as_json = {}, None, None, False, False
    while a:
        f = a.pop(0)
        if f == "--resolve":
            k, v = a.pop(0).split("=", 1)
            resolve[k] = v
        elif f == "--at":
            at = a.pop(0)
        elif f == "--to":
            to = a.pop(0)
        elif f == "--require-log":
            req = True
        elif f == "--json":
            as_json = True
    with open(path, encoding="utf-8") as f:
        receipt = json.load(f)
    r = verify(receipt, resolve=resolve, at=at, to=to, require_log=req)
    print(json.dumps(r, indent=1) if as_json else render(r))
    return 0 if r["verdict"] == "ACCEPTED" else 1


if __name__ == "__main__":
    sys.exit(main())
