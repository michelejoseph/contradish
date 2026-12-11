#!/usr/bin/env python3
"""
protocol_gate.py -- the receiving side of contradish.protocol/1: no change without a certificate.

An agent that accepts changes from other agents (to its policy, or to its memory) puts this gate in front of
them. Standard library only; it imports nothing from the contradish package and loads change_check.py,
log_check.py and ed25519.py from this directory by path, so any agent framework can vendor the files.

A change arrives as an ENVELOPE (docs/PROTOCOL.md): who sends it and under which key, which source it acts
for and the delegation chain that lets it, the change itself, the change certificate, the log receipt, and
the sender's signature over all of it. The gate accepts it only if every check passes, in this order, and
otherwise rejects it with the first failing check's code:

  bad_signature        the envelope is signed by the key it names (nothing was altered in transit)
  misaddressed         it is addressed to this agent
  expired              it has not expired (and was not sent from the future)
  replay               its id has not been seen before
  no_authority         the sender's key is bound by the trust configuration to the source it acts for, or
                       is the end of a delegation chain rooted in such a key
  delegation_signature every link is signed by the previous delegate, for the same source
  delegation_expired   no link has expired
  delegation_broadened no link is broader than its parent (layers, clauses, expiry)
  out_of_scope         the chain covers this layer and, for a policy change, every clause it edits
  source_mismatch      a policy update's source is the source the sender acts for
  no_certificate       a change certificate is attached
  certificate_invalid  the certificate re-derives independently (change_check)
  certificate_refused  the certificate says CERTIFIED
  not_this_change      the certificate is about exactly this change
  wrong_policy         the certificate was computed against this agent's policy, not another
  stale_state          a memory change starts from this agent's current memory
  not_logged           the log receipt verifies under the pinned log key and commits to this certificate
  unwitnessed          (when a quorum is configured) enough trusted witnesses cosigned the receipt's checkpoint

On acceptance the gate returns a signed ACKNOWLEDGMENT the sender can keep: the envelope, the certificate
and the memory this agent is now in, signed with this agent's key.
"""
import datetime as dt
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


CC = _load("_cc_for_gate", "change_check.py")
LC = _load("_lc_for_gate", "log_check.py")
ED = _load("_ed_for_gate", "ed25519.py")
PROTOCOL = "contradish.protocol/1"
ENV_PREFIX = b"contradish.protocol/1/envelope\n"
DEL_PREFIX = b"contradish.protocol/1/delegation\n"
ACK_PREFIX = b"contradish.protocol/1/acknowledgment\n"
CHECKS = ("bad_signature", "misaddressed", "expired", "replay", "no_authority", "delegation_signature",
          "delegation_expired", "delegation_broadened", "out_of_scope", "source_mismatch", "no_certificate",
          "certificate_invalid", "certificate_refused", "not_this_change", "wrong_policy", "stale_state",
          "not_logged", "unwitnessed")
_FOREVER = "9999-12-31T00:00:00+00:00"

# Every rejection says what would fix it, and how to speak the protocol: a refusal that teaches.
_DOCS = "https://github.com/michelejoseph/contradish/blob/main/docs"
GATE_FIX = {
    "bad_signature": "Sign the envelope with the key named in from.key, over its canonical JSON without "
                     "signature, with the prefix contradish.protocol/1/envelope; do not edit it after signing.",
    "misaddressed": "Set `to` to the receiving agent's name.",
    "expired": "Send a fresh envelope: sent_at now and expires in the future (minutes, not days).",
    "replay": "Send each change once, in a new envelope with a new random id.",
    "no_authority": "Act for a source whose key the receiver trusts, or attach a delegation chain signed from such "
                    "a key down to yours.",
    "delegation_signature": "Each delegation link must be signed by the previous delegate, for the same source.",
    "delegation_expired": "Ask the source for a fresh delegation.",
    "delegation_broadened": "A delegation may only narrow: give each link at most its parent's layers, clauses "
                            "and expiry.",
    "out_of_scope": "Ask the source for a delegation covering this layer and these clauses, or send only what "
                    "yours covers.",
    "source_mismatch": "Set the update's source to the source you act for.",
    "no_certificate": "Certify the change first (contradish change check REQUEST.json --out cert.json, or the "
                      "MCP tool certify_change) and attach the certificate.",
    "certificate_invalid": "Attach the certificate exactly as certify_change produced it; edited certificates do "
                           "not re-derive.",
    "certificate_refused": "The change itself is not acceptable: apply the certificate's fixes, then certify the "
                           "corrected change.",
    "not_this_change": "Certify exactly the change you send (the same update, or the same memory after).",
    "wrong_policy": "Certify against the receiver's own current policy, not a copy or another version.",
    "stale_state": "Fetch the receiver's current memory and certify a change that starts from it.",
    "not_logged": "Log the certificate (contradish log append LOG cert.json --receipt receipt.json) and attach "
                  "the receipt from the receiver's trusted log.",
    "unwitnessed": "Wait for the log's witnesses to cosign the checkpoint, then attach their cosignatures.",
}
HOW_TO_COMPLY = {"protocol": PROTOCOL, "spec": _DOCS + "/PROTOCOL.md", "install": "pip install contradish",
                 "certify": "contradish change check REQUEST.json --out cert.json   (or the MCP tool certify_change)",
                 "log": "contradish log append LOG cert.json --receipt receipt.json",
                 "gate_files": ["protocol_gate.py", "change_check.py", "log_check.py", "ed25519.py",
                                "evidence_check.py", "memory_check.py", "ots.py"]}


def canon(o):
    return json.dumps(o, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")


def sha(o):
    return "sha256:" + hashlib.sha256(canon(o)).hexdigest()


def _t(s):
    return dt.datetime.fromisoformat(str(s).replace("Z", "+00:00"))


def _verify(key_hex, prefix, body, sig_hex):
    try:
        return ED.verify(bytes.fromhex(key_hex), prefix + canon(body), bytes.fromhex(sig_hex))
    except (ValueError, TypeError, KeyError):
        return False


def _narrower(child, parent):
    """child is no broader than parent: its layers and clauses are subsets ('*' in the parent covers anything,
    '*' in the child only under a '*' parent), and it does not outlive the parent."""
    def sub(a, b):
        return "*" in b or ("*" not in a and set(a) <= set(b))
    return sub(child.get("layers", []), parent.get("layers", [])) and \
        sub(child.get("clauses", []), parent.get("clauses", [])) and _t(child["expires"]) <= _t(parent["expires"])


def edited_clauses(change):
    return sorted({e["clause"] for e in (change.get("update") or {}).get("edits", [])})


class Gate:
    """trust = {
         "agent": this agent's name, "key": its public key, "seed": its signing seed (for acknowledgments),
         "sources": {source: [public keys]}       who speaks for each source of the policy,
         "log_key": the certificate log's key, "witnesses": [keys], "quorum": 0,
         "policy_fingerprint": {"policy": sha, "memory": sha}    what certificates must be computed against,
         "memory_digest": the digest of this agent's current memory }"""

    def __init__(self, trust):
        self.trust = trust
        self.seen = set()

    @staticmethod
    def reject(code, why):
        return {"decision": "REJECT", "code": code, "why": why, "fix": GATE_FIX.get(code, ""),
                "how_to_comply": HOW_TO_COMPLY}

    def authority(self, env, now):
        t, me = self.trust, env["from"]["key"]
        src = env.get("acting_as")
        roots = t["sources"].get(src, [])
        chain = env.get("delegation") or []
        top = {"layers": ["*"], "clauses": ["*"], "expires": _FOREVER}
        if not chain:
            if me in roots:
                return None, top
            return self.reject("no_authority", f"key {me[:12]}... does not speak for {src}"), None
        if chain[0].get("issuer") not in roots:
            return self.reject("no_authority", f"the delegation is not rooted in a key that speaks for {src}"), None
        parent, prev = top, chain[0]["issuer"]
        for i, link in enumerate(chain):
            body = {k: v for k, v in link.items() if k != "signature"}
            if link.get("issuer") != prev or link.get("source") != src or \
                    not _verify(link["issuer"], DEL_PREFIX, body, link.get("signature", "")):
                return self.reject("delegation_signature", f"delegation link {i} is not signed by the previous "
                                                           f"delegate for {src}"), None
            if _t(link["expires"]) < now:
                return self.reject("delegation_expired", f"delegation link {i} expired {link['expires']}"), None
            if not _narrower(link, parent):
                return self.reject("delegation_broadened", f"delegation link {i} is broader than its parent"), None
            parent, prev = link, link["delegate"]
        if prev != me:
            return self.reject("no_authority", "the delegation chain does not end at the sender's key"), None
        return None, parent

    def accept(self, env, now=None):
        t = self.trust
        now = now or dt.datetime.now(dt.timezone.utc)
        body = {k: v for k, v in env.items() if k != "signature"}
        try:
            key = env["from"]["key"]
        except (KeyError, TypeError):
            return self.reject("bad_signature", "the envelope names no sender key")
        if env.get("protocol") != PROTOCOL or not _verify(key, ENV_PREFIX, body, env.get("signature", "")):
            return self.reject("bad_signature", "the envelope's signature does not verify under the key it names")
        if env.get("to") != t["agent"]:
            return self.reject("misaddressed", f"addressed to {env.get('to')}")
        if _t(env["expires"]) < now or _t(env["sent_at"]) > now + dt.timedelta(minutes=5):
            return self.reject("expired", f"valid {env['sent_at']} to {env['expires']}")
        if env["id"] in self.seen:
            return self.reject("replay", f"envelope {env['id'][:12]} was already received")
        err, scope = self.authority(env, now)
        if err:
            return err
        ch = env["change"]
        layer = ch.get("layer")
        if layer not in ("policy", "memory"):
            return self.reject("out_of_scope", f"layer {layer} is not accepted by this gate")
        if not ("*" in scope["layers"] or layer in scope["layers"]):
            return self.reject("out_of_scope", f"the delegation does not cover {layer} changes")
        if layer == "policy":
            bad = [c for c in edited_clauses(ch) if not ("*" in scope["clauses"] or c in scope["clauses"])]
            if bad:
                return self.reject("out_of_scope", f"the delegation does not cover clause(s) {', '.join(bad)}")
            if ch["update"].get("source") != env["acting_as"]:
                return self.reject("source_mismatch", f"the update says it is from {ch['update'].get('source')}; "
                                                      f"the sender acts for {env['acting_as']}")
        cert = env.get("certificate")
        if not cert:
            return self.reject("no_certificate", "no change certificate is attached")
        v = CC.check(cert)
        if v["verdict"] != "VERIFIED":
            return self.reject("certificate_invalid", "; ".join(v["problems"][:2]))
        if cert.get("verdict") != "CERTIFIED":
            return self.reject("certificate_refused", cert.get("statement", "REFUSED"))
        ev = cert["evidence"]
        if layer == "policy":
            if canon(ev.get("update")) != canon(ch["update"]):
                return self.reject("not_this_change", "the certificate is for a different update")
            if sha(ev["policy"]) != t["policy_fingerprint"]["policy"]:
                return self.reject("wrong_policy", "the certificate was computed against another policy")
        else:
            tr = ev.get("transform") or {}
            if sha(tr.get("after")) != sha(ch["after"]):
                return self.reject("not_this_change", "the certificate is for a different memory")
            if tr.get("policy_digest") != t["policy_fingerprint"]["memory"]:
                return self.reject("wrong_policy", "the certificate was computed against another policy")
            if sha(tr.get("before")) != t["memory_digest"]:
                return self.reject("stale_state", "the change does not start from this agent's current memory")
        rc = env.get("receipt")
        if not rc:
            return self.reject("not_logged", "no log receipt is attached")
        r = LC.check_receipt(cert, rc, t["log_key"])
        if r["verdict"] != "VERIFIED":
            return self.reject("not_logged", "; ".join(r["problems"][:2]))
        if t.get("quorum"):
            w = LC.witnessed(rc["checkpoint"], env.get("cosignatures") or [], t.get("witnesses") or [], t["quorum"])
            if not w["met"]:
                return self.reject("unwitnessed", f"{w['count']} of {t['quorum']} required witness cosignatures")
        self.seen.add(env["id"])
        ack = {"protocol": PROTOCOL, "kind": "acknowledgment", "envelope": sha(body), "certificate": cert["digest"],
               "agent": t["agent"], "key": t["key"], "accepted_at": now.replace(microsecond=0).isoformat(),
               "layer": layer, "memory_after": sha(ch["after"]) if layer == "memory" else t["memory_digest"]}
        if t.get("seed"):
            ack["signature"] = ED.sign(bytes.fromhex(t["seed"]), ACK_PREFIX + canon(ack)).hex()
        return {"decision": "ACCEPT", "code": None, "why": cert.get("statement"), "acknowledgment": ack}


def verify_acknowledgment(ack, key_hex):
    body = {k: v for k, v in ack.items() if k != "signature"}
    return ack.get("key") == key_hex and _verify(key_hex, ACK_PREFIX, body, ack.get("signature", ""))


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    if len(argv) != 2:
        print("usage: python3 protocol_gate.py TRUST.json ENVELOPE.json")
        return 2
    with open(argv[0], encoding="utf-8") as f:
        trust = json.load(f)
    with open(argv[1], encoding="utf-8") as f:
        env = json.load(f)
    r = Gate(trust).accept(env)
    print(r["decision"] + ("" if r["decision"] == "ACCEPT" else f"  {r['code']}") + f"  {r['why']}")
    return 0 if r["decision"] == "ACCEPT" else 1


if __name__ == "__main__":
    sys.exit(main())
