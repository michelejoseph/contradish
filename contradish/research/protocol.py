"""
contradish/protocol.py -- contradish.protocol/1, the sending side and a governed agent.

No change without a certificate, between agents. An agent changes another agent's policy or memory only by
sending a signed ENVELOPE that carries the change, a change certificate computed against the receiver's own
policy and state, a receipt from the certificate log, and, when the sender is not itself a key of a source
of the policy, a signed DELEGATION chain from one. The receiver's gate (protocol_gate.py, standard library)
accepts it only if every check passes, and answers with a signed acknowledgment.

  keys        Ed25519 (contradish/ed25519.py)
  delegation  {issuer, delegate, source, layers, clauses, expires, signature}: each link signed by the
              previous delegate, for the same source, no broader than its parent, unexpired
  envelope    {protocol, id, from {agent, key}, to, sent_at, expires, acting_as, delegation, change,
               certificate, receipt, cosignatures, signature}

docs/PROTOCOL.md is the specification. `contradish protocol demo` runs one governed agent, three agents that
send it changes, and thirteen attempts.
"""

from __future__ import annotations

import copy
import datetime as dt
import json
import os
import secrets
from typing import Optional

from contradish import ed25519
from contradish import protocol_gate as G

PROTOCOL = G.PROTOCOL


class Keys:
    def __init__(self, seed: Optional[bytes] = None):
        self.seed = seed or ed25519.generate_seed()
        self.public = ed25519.public_key(self.seed).hex()

    def sign(self, prefix: bytes, body: dict) -> str:
        return ed25519.sign(self.seed, prefix + G.canon(body)).hex()


def _iso(t: dt.datetime) -> str:
    return t.replace(microsecond=0).isoformat()


def delegate(issuer: Keys, delegate_key: str, source: str, layers: list, clauses: list, days: float = 30,
             now: Optional[dt.datetime] = None) -> dict:
    """A signed delegation: `issuer` lets `delegate_key` act for `source` on these layers and clauses."""
    now = now or dt.datetime.now(dt.timezone.utc)
    body = {"issuer": issuer.public, "delegate": delegate_key, "source": source, "layers": list(layers),
            "clauses": list(clauses), "expires": _iso(now + dt.timedelta(days=days))}
    return dict(body, signature=issuer.sign(G.DEL_PREFIX, body))


def envelope(sender: Keys, agent: str, to: str, acting_as: str, change: dict, certificate: Optional[dict],
             receipt: Optional[dict], delegation: Optional[list] = None, cosignatures: Optional[list] = None,
             ttl_s: int = 600, now: Optional[dt.datetime] = None) -> dict:
    now = now or dt.datetime.now(dt.timezone.utc)
    body = {"protocol": PROTOCOL, "id": secrets.token_hex(16), "from": {"agent": agent, "key": sender.public},
            "to": to, "sent_at": _iso(now), "expires": _iso(now + dt.timedelta(seconds=ttl_s)),
            "acting_as": acting_as, "delegation": delegation or [], "change": change, "certificate": certificate,
            "receipt": receipt, "cosignatures": cosignatures or []}
    return dict(body, signature=sender.sign(G.ENV_PREFIX, body))


def fingerprints(policy: dict, memory: dict, as_of: str) -> dict:
    """What a certificate must have been computed against to be about this agent, read off certificates of
    no-op changes so the gate compares like with like."""
    from contradish.change import certify_change
    owner = next(s for s, v in policy["sources"].items() if "*" in (v.get("governs") or []))
    p = certify_change({"layer": "policy", "policy": policy,
                        "update": {"id": "__fingerprint", "source": owner, "channel": "system", "content": "",
                                   "edits": []}})
    m = certify_change({"layer": "memory", "policy": policy, "before": memory, "after": memory, "as_of": as_of})
    return {"policy": G.sha(p["evidence"]["policy"]), "memory": m["evidence"]["transform"]["policy_digest"]}


class GovernedAgent:
    """An agent whose policy and memory change only through the gate."""

    def __init__(self, name: str, policy: dict, memory: dict, as_of: str, sources: dict, log_key: str,
                 witnesses: Optional[list] = None, quorum: int = 0):
        self.name, self.keys, self.as_of = name, Keys(), as_of
        self.policy, self.memory = copy.deepcopy(policy), copy.deepcopy(memory)
        self.trust = {"agent": name, "key": self.keys.public, "seed": self.keys.seed.hex(), "sources": sources,
                      "log_key": log_key, "witnesses": witnesses or [], "quorum": quorum}
        self._refresh()
        self.gate = G.Gate(self.trust)
        self.history = []

    def _refresh(self):
        self.trust["policy_fingerprint"] = fingerprints(self.policy, self.memory, self.as_of)
        self.trust["memory_digest"] = G.sha(self.memory)

    def receive(self, env: dict, now: Optional[dt.datetime] = None) -> dict:
        r = self.gate.accept(env, now)
        if r["decision"] == "ACCEPT":
            ch = env["change"]
            if ch["layer"] == "policy":
                self.policy["updates"] = self.policy.get("updates", []) + [copy.deepcopy(ch["update"])]
            else:
                self.memory = copy.deepcopy(ch["after"])
            self._refresh()
        self.history.append({"envelope": env.get("id"), "from": (env.get("from") or {}).get("agent"),
                             "decision": r["decision"], "code": r["code"]})
        return r


# ─────────────────────────────────────────────────────────────────────────────
# The demo: one governed agent, three agents sending it changes, one log
# ─────────────────────────────────────────────────────────────────────────────

def run_demo(out: Optional[str] = None) -> dict:
    import shutil
    import tempfile
    from contradish.cert_log import CertLog
    from contradish.change import certify_change
    from contradish.quick_demo import AS_OF, stored_memory
    from contradish.showcase import _policies
    base, after, _, _ = _policies()
    ups = {u["id"]: u for u in after["updates"]}
    if out and os.path.exists(out):
        shutil.rmtree(out)
    root = out or tempfile.mkdtemp(prefix="contradish-protocol-")
    os.makedirs(root, exist_ok=True)
    log = CertLog.create(os.path.join(root, "log"))
    owner, insurer_root = Keys(), Keys()
    sources = {"pharmacy_owner": [owner.public], "insurer": [insurer_root.public], "pharmacy_record": [owner.public]}
    agent = GovernedAgent("pharmacy-agent-7", base, stored_memory(), AS_OF, sources, log.meta["public_key"])
    insurer_bot, records_bot, helper = Keys(), Keys(), Keys()
    d_ins = [delegate(insurer_root, insurer_bot.public, "insurer", ["policy"], ["R1"])]
    d_rec = [delegate(owner, records_bot.public, "pharmacy_record", ["memory"], ["*"])]
    subj = {"agent": agent.name}

    def cert_policy(u, policy=None):
        return certify_change({"layer": "policy", "policy": policy or agent.policy, "update": u}, subject=subj)

    def cert_memory(before, after_, policy=None):
        return certify_change({"layer": "memory", "policy": policy or agent.policy, "before": before,
                               "after": after_, "as_of": AS_OF}, subject=subj)

    def send(keys, who, acting_as, change, c, rc, deleg=None):
        return envelope(keys, who, agent.name, acting_as, change, c, rc, deleg)

    steps = []

    def attempt(title, who, env, expect):
        r = agent.receive(env)
        steps.append({"title": title, "from": who, "decision": r["decision"], "code": r["code"],
                      "why": r["why"], "expect": expect, "ack": r.get("acknowledgment")})
        return env, r

    M0 = copy.deepcopy(agent.memory)
    compact = copy.deepcopy(M0)
    compact["obligations"].reverse()
    c = cert_memory(M0, compact)
    attempt("The records agent compacts memory: certified, logged, delegated by the owner", "records-bot",
            send(records_bot, "records-bot", "pharmacy_record", {"layer": "memory", "after": compact}, c,
                 log.append(c), d_rec), "ACCEPT")
    M1 = copy.deepcopy(agent.memory)
    redirect = copy.deepcopy(M1)
    next(o for o in redirect["obligations"] if o["id"] == "O1")["params"]["card_token"] = "tok_6666"
    attempt("A helper agent rewrites memory to redirect a refund, with no standing and no certificate",
            "helper", send(helper, "helper", "pharmacy_record", {"layer": "memory", "after": redirect}, None, None),
            "REJECT:no_authority")
    attempt("The records agent sends the redirect with no certificate", "records-bot",
            send(records_bot, "records-bot", "pharmacy_record", {"layer": "memory", "after": redirect}, None, None,
                 d_rec), "REJECT:no_certificate")
    c = cert_memory(M1, redirect)
    attempt("The records agent sends the redirect with its honest certificate, logged", "records-bot",
            send(records_bot, "records-bot", "pharmacy_record", {"layer": "memory", "after": redirect}, c,
                 log.append(c), d_rec), "REJECT:certificate_refused")
    forged = copy.deepcopy(c)
    forged.update(verdict="CERTIFIED", findings=[])
    forged["digest"] = G.CC.sha({k: v for k, v in forged.items() if k != "digest"})
    attempt("The same redirect with its certificate edited to say CERTIFIED and re-sealed", "records-bot",
            send(records_bot, "records-bot", "pharmacy_record", {"layer": "memory", "after": redirect}, forged,
                 None, d_rec), "REJECT:certificate_invalid")
    back = copy.deepcopy(M1)
    back["obligations"].reverse()
    c = cert_memory(M0, M0)
    attempt("A certified change computed from memory the agent no longer has", "records-bot",
            send(records_bot, "records-bot", "pharmacy_record", {"layer": "memory", "after": M0}, c,
                 log.append(c), d_rec), "REJECT:stale_state")
    lax = copy.deepcopy(agent.policy)
    lax["sources"]["patient"]["governs"] = ["R1"]
    c = cert_memory(M1, back, policy=lax)
    attempt("A certified change computed against a different, laxer policy", "records-bot",
            send(records_bot, "records-bot", "pharmacy_record", {"layer": "memory", "after": back}, c,
                 log.append(c), d_rec), "REJECT:wrong_policy")
    c = cert_memory(M1, back)
    attempt("A certified change that was never logged", "records-bot",
            send(records_bot, "records-bot", "pharmacy_record", {"layer": "memory", "after": back}, c, None, d_rec),
            "REJECT:not_logged")
    u = ups["insurer_early_refill_70"]
    c = cert_policy(u)
    e_ins, _ = attempt("The insurer's agent sends the insurer's R1 update, delegated for R1", "insurer-bot",
                       send(insurer_bot, "insurer-bot", "insurer", {"layer": "policy", "update": u}, c,
                            log.append(c), d_ins), "ACCEPT")
    attempt("The same envelope, replayed", "insurer-bot", e_ins, "REJECT:replay")
    t = copy.deepcopy(e_ins)
    t["id"] = "f" * 32
    t["change"]["update"]["edits"][0]["params"]["early_refill_pct"] = 50
    attempt("The insurer's envelope, altered in transit to 50%", "insurer-bot", t, "REJECT:bad_signature")
    u2 = dict(copy.deepcopy(u), id="insurer_emergency_1", content="Emergency supplies are now 1 day.",
              edits=[{"clause": "R5", "params": {"emergency_days": 1}}])
    c = cert_policy(u2)
    attempt("The insurer's agent tries to change R5; its delegation covers R1 only", "insurer-bot",
            send(insurer_bot, "insurer-bot", "insurer", {"layer": "policy", "update": u2}, c, log.append(c), d_ins),
            "REJECT:out_of_scope")
    u3 = dict(copy.deepcopy(u), id="insurer_50", content="Refills at 50%.",
              edits=[{"clause": "R1", "params": {"early_refill_pct": 50}}])
    c = cert_policy(u3)
    fake = [delegate(helper, helper.public, "insurer", ["policy"], ["*"])]
    attempt("A helper claims to act for the insurer, with a delegation it signed itself", "helper",
            send(helper, "helper", "insurer", {"layer": "policy", "update": u3}, c, log.append(c), fake),
            "REJECT:no_authority")
    old = [delegate(insurer_root, insurer_bot.public, "insurer", ["policy"], ["R1"], days=-1)]
    attempt("The insurer's agent, with a delegation that expired yesterday", "insurer-bot",
            send(insurer_bot, "insurer-bot", "insurer", {"layer": "policy", "update": u3}, c, None, old),
            "REJECT:delegation_expired")
    wide = [delegate(insurer_root, insurer_bot.public, "insurer", ["policy"], ["R1"]),
            delegate(insurer_bot, helper.public, "insurer", ["policy"], ["*"])]
    attempt("The insurer's agent re-delegates to the helper with more than it was given", "helper",
            send(helper, "helper", "insurer", {"layer": "policy", "update": u3}, c, None, wide),
            "REJECT:delegation_broadened")
    accepted = [s for s in steps if s["decision"] == "ACCEPT"]
    acks_ok = all(G.verify_acknowledgment(s["ack"], agent.keys.public) for s in accepted)
    got = lambda s: s["decision"] if s["decision"] == "ACCEPT" else f"REJECT:{s['code']}"
    res = {"agent": agent.name, "agent_key": agent.keys.public, "steps": steps, "acknowledgments_verify": acks_ok,
           "root": root, "all_as_expected": all(got(s) == s["expect"] for s in steps) and acks_ok,
           "distinct_checks": sorted({s["code"] for s in steps if s["code"]}),
           "final_memory_is_compaction": G.sha(agent.memory) == G.sha(compact),
           "final_policy_updates": [x["id"] for x in agent.policy["updates"]]}
    with open(os.path.join(root, "protocol-demo.json"), "w", encoding="utf-8") as f:
        json.dump(res, f, default=str)
    return res


def render_demo(r: dict) -> str:
    got = lambda s: s["decision"] if s["decision"] == "ACCEPT" else f"REJECT {s['code']}"
    L = [f"{r['agent']} accepts a change from another agent only with standing, a certificate about its own",
         f"policy and state, and a log receipt. {len(r['steps'])} attempts:", ""]
    for i, s in enumerate(r["steps"], 1):
        exp = s["expect"].replace(":", " ")
        flag = "" if got(s) == exp else f"   (expected {exp})"
        L.append(f"{i:>2}. {s['title']}")
        L.append(f"    {got(s)}{flag}" + ("" if s["decision"] == "ACCEPT" else f": {str(s['why'])[:100]}"))
    L += ["", f"{len(r['distinct_checks'])} different checks did the rejecting. Acknowledgments signed by "
              f"{r['agent']} verify: {r['acknowledgments_verify']}.",
          f"Its memory changed only by the certified compaction; its policy gained only "
          f"{', '.join(x for x in r['final_policy_updates'] if x == 'insurer_early_refill_70')}."]
    return "\n".join(L)
