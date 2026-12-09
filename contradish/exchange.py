"""
The question exchange (contradish.exchange/1, docs/EXCHANGE.md): where AI agents, from any vendor, ask people
questions, in any organization, and the record of the answers.

  organizations   each registers its contradish.org/1 document (docs/ORG.md): its root key, its people's keys, its
                  agents' keys. The first registration pins the domain's root key; later documents must be signed by it.
  laws            an organization registers, signed by its root key, the law its agents act under (contradish.state/1:
                  who may change which rule and establish which fact, as person@domain, so the owner of a question can
                  be at another company) and its decision tables (contradish.ask/1).
  submissions     an agent, signing with the key its organization lists, submits an action. The exchange answers ACT,
                  when no answer anyone with standing could give changes it, or WAIT, with the necessary questions.
  questions       each open question goes to the inbox of the people with standing to answer it, once, with every
                  action it holds up and what each answer would do. Their organization may be a different one.
  answers         a person signs an answer with the key their organization lists. A forged or unsigned answer is
                  refused before anything else; a signed answer from someone without standing reaches the kernel and
                  changes nothing. An answer is a ruling: it decides every action waiting on it, and every later one.
  the record      every registration, submission, answer, refusal and decision is an entry in one append-only ledger,
                  each entry hashing the one before. evidence() exports, for one action, everything needed to check
                  it: exchange_check.py verifies it with the standard library alone, sharing no code with this module.

Nothing here holds anyone's private key: people and agents sign on their own machines (sign_*), and the exchange
verifies against the public documents.
"""
from __future__ import annotations

import datetime as _dt
import hashlib
import json
import os
from typing import Optional

from contradish import ask as A
from contradish import ed25519
from contradish import kernel as K

SCHEMA = "contradish.exchange/1"
BUNDLE = "contradish.evidence_bundle/1"
P_DOC = b"contradish.org/1/doc\n"
P_LAW = b"contradish.exchange/1/law\n"
P_ACTION = b"contradish.exchange/1/action\n"
P_ANSWER = b"contradish.exchange/1/answer\n"
GENESIS = "0" * 64


def canon(o) -> bytes:
    return json.dumps(o, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")


def sha(o) -> str:
    return hashlib.sha256(canon(o)).hexdigest()


def _now() -> str:
    return _dt.datetime.now(_dt.timezone.utc).replace(microsecond=0).isoformat()


def _signed(seed: bytes, prefix: bytes, body: dict) -> dict:
    body = {k: v for k, v in body.items() if k != "signature"}
    return dict(body, signature=ed25519.sign(seed, prefix + canon(body)).hex())


def _ok(pub_hex: Optional[str], prefix: bytes, obj: dict) -> bool:
    try:
        body = {k: v for k, v in obj.items() if k != "signature"}
        return bool(pub_hex) and ed25519.verify(bytes.fromhex(pub_hex), prefix + canon(body),
                                                bytes.fromhex(obj.get("signature") or ""))
    except (ValueError, TypeError):
        return False


# What people, agents and organizations sign, on their own machines.

def sign_law(root_seed: bytes, domain: str, law: dict, tables: dict) -> dict:
    return _signed(root_seed, P_LAW, {"schema": SCHEMA, "domain": domain, "law": law, "tables": tables})


def sign_action(agent_seed: bytes, domain: str, agent: str, action: dict, at: str) -> dict:
    return _signed(agent_seed, P_ACTION, {"schema": SCHEMA, "domain": domain, "agent": agent, "action": action,
                                          "at": at})


def sign_answer(person_seed: bytes, domain: str, question: str, value, by: str, at: str, kind: str = "rule") -> dict:
    """BY is person@their-domain; DOMAIN is the organization whose question it is (it may be another one)."""
    return _signed(person_seed, P_ANSWER, {"schema": SCHEMA, "domain": domain, "question": question, "value": value,
                                           "by": by, "at": at, "op": "observe" if kind == "fact" else "set"})


def person_key(docs: dict, who: str) -> Optional[str]:
    pid, _, dom = (who or "").partition("@")
    return ((docs.get(dom) or {}).get("people") or {}).get(pid, {}).get("public_key")


def agent_key(docs: dict, domain: str, agent: str) -> Optional[str]:
    return ((docs.get(domain) or {}).get("agents") or {}).get(agent, {}).get("public_key")


def event_of(ans: dict) -> dict:
    """The kernel event an answer becomes. Its id is the answer's hash, so the same answer counts once."""
    return {"id": "answer:" + sha(ans)[:24], "by": ans["by"], "op": ans["op"], "target": ans["question"],
            "value": ans["value"], "at": ans["at"]}


class Exchange:
    """One exchange: a ledger file, replayed into the state below on open."""

    def __init__(self, path: str, clock=None):
        self.path = path
        self.clock = clock or _now
        self.entries = []
        self.docs, self.laws, self.events, self.actions, self.decided = {}, {}, {}, {}, {}
        self.answers = {}
        os.makedirs(path, exist_ok=True)
        f = os.path.join(path, "ledger.jsonl")
        if os.path.exists(f):
            with open(f, encoding="utf-8") as fh:
                for line in fh:
                    if line.strip():
                        e = json.loads(line)
                        self._check_link(e)
                        self.entries.append(e)
                        self._apply(e)

    # ── the ledger ────────────────────────────────────────────────────────────
    def head(self) -> str:
        return self.entries[-1]["hash"] if self.entries else GENESIS

    def _check_link(self, e: dict) -> None:
        want_prev = self.entries[-1]["hash"] if self.entries else GENESIS
        body = {k: v for k, v in e.items() if k != "hash"}
        if e.get("prev") != want_prev or e.get("seq") != len(self.entries) or sha(body) != e.get("hash"):
            raise ValueError(f"the ledger is broken at entry {len(self.entries)}: it was altered or reordered")

    def _append(self, typ: str, body: dict) -> dict:
        e = {"seq": len(self.entries), "prev": self.head(), "type": typ, "at": self.clock(), "body": body}
        e["hash"] = sha(e)
        with open(os.path.join(self.path, "ledger.jsonl"), "a", encoding="utf-8") as fh:
            fh.write(json.dumps(e, sort_keys=True, ensure_ascii=False) + "\n")
        self.entries.append(e)
        self._apply(e)
        return e

    def _apply(self, e: dict) -> None:
        b, t = e["body"], e["type"]
        if t == "org":
            self.docs[b["doc"]["domain"]] = b["doc"]
        elif t == "law":
            self.laws[b["domain"]] = {"law": b["law"], "tables": b["tables"], "entry": e["seq"]}
            self.events.setdefault(b["domain"], [])
        elif t == "submission":
            self.actions.setdefault(b["domain"], {})[b["action"]["id"]] = {"action": b["action"], "agent": b["agent"],
                                                                           "entry": e["seq"]}
        elif t == "answer":
            self.events.setdefault(b["domain"], []).append(event_of(b))
            self.answers[event_of(b)["id"]] = e["seq"]
        elif t == "decision":
            self.decided.setdefault(b["domain"], {})[b["action"]] = e["seq"]

    # ── registration ──────────────────────────────────────────────────────────
    def register_org(self, doc: dict) -> dict:
        dom = doc.get("domain")
        if not dom or doc.get("schema") != "contradish.org/1":
            raise ValueError("not a contradish.org/1 document")
        if not _ok(doc.get("root_key"), P_DOC, doc):
            raise ValueError(f"{dom}: the document is not signed by the root key it names")
        pinned = self.docs.get(dom, {}).get("root_key")
        if pinned and pinned != doc["root_key"]:
            raise ValueError(f"{dom}: signed by a different root key than the one registered first")
        return self._append("org", {"doc": doc})

    def register_law(self, signed: dict) -> dict:
        dom = signed.get("domain")
        if dom not in self.docs:
            raise ValueError(f"{dom}: register the organization first")
        if not _ok(self.docs[dom]["root_key"], P_LAW, signed):
            raise ValueError(f"{dom}: the law is not signed by the organization's root key")
        probs = K.validate(signed["law"]) + A.validate_tables(signed["tables"])
        if probs:
            raise ValueError("; ".join(probs))
        return self._append("law", {k: v for k, v in signed.items()})

    # ── agents act ────────────────────────────────────────────────────────────
    def _evaluate(self, dom: str, ids: list) -> dict:
        lw = self.laws[dom]
        acts = [self.actions[dom][i]["action"] for i in ids]
        return A.evaluate(lw["law"], self.events[dom], lw["tables"], acts)

    def _record_decisions(self, dom: str, ev: dict, cause: dict) -> list:
        out = []
        for r in ev["results"]:
            if r["verdict"] == "ACT" and r["action"] not in self.decided.get(dom, {}):
                self._append("decision", {"domain": dom, "action": r["action"], "decision": r["decision"],
                                          "despite": r.get("despite") or [], "cause": cause,
                                          "relies_on": self.basis(dom, self.actions[dom][r["action"]]["action"])})
                out.append({"action": r["action"], "decision": r["decision"]})
        return out

    def submit(self, signed: dict) -> dict:
        dom, agent = signed.get("domain"), signed.get("agent")
        if dom not in self.laws:
            raise ValueError(f"{dom}: no law registered")
        if not _ok(agent_key(self.docs, dom, agent), P_ACTION, signed):
            self._append("refused", {"what": "submission", "why": f"not signed by {agent}, an agent {dom} lists",
                                     "item": signed})
            return {"verdict": "REFUSED", "why": f"not signed by an agent {dom} lists"}
        a = signed["action"]
        if a.get("table") not in self.laws[dom]["tables"]:
            raise ValueError(f"no table {a.get('table')!r}")
        if a["id"] in self.actions.get(dom, {}):
            raise ValueError(f"{a['id']}: already submitted")
        self._append("submission", {k: v for k, v in signed.items()})
        ev = self._evaluate(dom, [a["id"]])
        r = ev["results"][0]
        self._record_decisions(dom, ev, {"submission": a["id"]})
        if r["verdict"] == "ACT":
            return {"verdict": "ACT", "decision": r["decision"], "despite": r.get("despite") or [],
                    "why": r["why"], "head": self.head()}
        led = {q["id"]: q for q in ev["ledger"]}
        return {"verdict": "WAIT", "questions": [{"question": n, "ask": led[n]["ask"], "kind": led[n]["kind"]}
                                                 for n in r["necessary"]], "why": r["why"], "head": self.head()}

    # ── people answer ─────────────────────────────────────────────────────────
    def answer(self, signed: dict) -> dict:
        dom, by = signed.get("domain"), signed.get("by")
        if dom not in self.laws:
            raise ValueError(f"{dom}: no law registered")
        if not _ok(person_key(self.docs, by), P_ANSWER, signed):
            self._append("refused", {"what": "answer", "why": f"not signed by {by}'s key as their organization "
                                                               "lists it", "item": signed})
            return {"accepted": False, "why": "the signature does not match the key the answerer's organization lists"}
        if event_of(signed)["id"] in self.answers:
            return {"accepted": True, "duplicate": True, "decided": []}
        e = self._append("answer", {k: v for k, v in signed.items()})
        st = K.state(self.laws[dom]["law"], self.events[dom])
        ignored = [i for i in st["ignored"] if i["event"] == event_of(signed)["id"]]
        waiting = self.pending(dom)
        decided = self._record_decisions(dom, self._evaluate(dom, waiting), {"answer": e["seq"]}) if waiting else []
        return {"accepted": not ignored, "standing": not ignored, "why": ignored[0]["why"] if ignored else None,
                "decided": decided, "still_waiting": len(self.pending(dom)), "head": self.head(),
                "receipt": {"entry": e["seq"], "hash": e["hash"]}}

    # ── what is open ──────────────────────────────────────────────────────────
    def pending(self, dom: str) -> list:
        return [i for i in self.actions.get(dom, {}) if i not in self.decided.get(dom, {})]

    def questions(self, dom: str) -> list:
        w = self.pending(dom)
        return self._evaluate(dom, w)["ledger"] if w else []

    def inbox(self, who: str) -> list:
        """Every open question WHO has standing to answer, in every organization, once each."""
        out = []
        for dom in sorted(self.laws):
            for q in self.questions(dom):
                if who in q["ask"]:
                    out.append(dict(q, domain=dom))
        return out

    def basis(self, dom: str, action: dict) -> dict:
        """For each rule or fact the action reads, its value and the answers that make it so."""
        lw = self.laws[dom]
        st = K.state(lw["law"], self.events[dom])
        ok = {e["id"] for e in self.events[dom]} - {i["event"] for i in st["ignored"]}
        out = {}
        for n in A.table_reads(lw["tables"][action["table"]]):
            c = lw["law"]["components"].get(n)
            if c is None or c["kind"] not in ("rule", "fact"):
                continue
            es = [e for e in self.events[dom] if e["target"] == n and e["id"] in ok]
            if c["kind"] == "rule":
                latest = {}
                for e in es:
                    if e["by"] not in latest or K._key(e) > K._key(latest[e["by"]]):
                        latest[e["by"]] = e
                use = sorted(latest.values(), key=lambda e: e["by"])
            else:
                top = max((str(e.get("at") or "") for e in es), default=None)
                use = [e for e in es if str(e.get("at") or "") == top]
            out[n] = {"value": st["values"].get(n), "from": [{"by": e["by"], "value": e["value"], "at": e["at"],
                                                              "entry": self.answers.get(e["id"])} for e in use]}
        return out

    # ── evidence ──────────────────────────────────────────────────────────────
    def evidence(self, dom: str, action_id: str) -> dict:
        """Everything needed to check one action's decision: the ledger up to the decision (each entry hashing the
        one before), and a plain summary of who acted, on whose authority, what was asked, of whom, and the answer."""
        if action_id not in self.decided.get(dom, {}):
            raise ValueError(f"{action_id}: not decided yet")
        upto = self.decided[dom][action_id]
        d = self.entries[upto]["body"]
        sub = self.entries[self.actions[dom][action_id]["entry"]]
        asked = []
        for n, info in d["relies_on"].items():
            for f in info["from"]:
                if f["entry"] is not None and f["entry"] > sub["seq"]:
                    asked.append({"question": n, "answered_by": f["by"], "answer": f["value"], "at": f["at"],
                                  "entry": f["entry"]})
        summary = {"organization": dom, "agent": sub["body"]["agent"], "action": action_id,
                   "situation": sub["body"]["action"].get("situation"), "decision": d["decision"],
                   "decided_at": self.entries[upto]["at"], "submitted_at": sub["at"],
                   "relies_on": d["relies_on"], "asked_after_submission": asked,
                   "acted_despite": d["despite"],
                   "statement": ("no answer anyone with standing could give to " + ", ".join(d["despite"]) +
                                 " would change this decision" if d["despite"] else
                                 "everything this decision reads was settled by those with standing")}
        return {"schema": BUNDLE, "summary": summary, "ledger": self.entries[:upto + 1],
                "head": self.entries[upto]["hash"]}


# ─────────────────────────────────────────────────────────────────────────────
# A worked example: a store, the manufacturer of what it sells, and their agents
# ─────────────────────────────────────────────────────────────────────────────

def demo(path: str) -> str:
    from contradish import ask_bench as B
    from contradish.orgid import Org
    t = iter(f"2026-12-09T{h:02d}:{m:02d}:00+00:00" for h in range(9, 24) for m in range(0, 60))
    ex = Exchange(path, clock=lambda: next(t))
    shop = Org.create("shop.example", "Corner Shop", root_seed=b"s" * 32)
    shop.add_person("policy_owner", "Head of Policy", seed=b"p" * 32)
    shop.add_person("pricing", "Pricing Lead", seed=b"q" * 32)
    shop.add_person("clerk", "Clerk", seed=b"c" * 32)
    shop.add_agent("returns-agent", seed=b"a" * 32)
    maker = Org.create("maker.example", "Kettle Maker", root_seed=b"m" * 32)
    maker.add_person("safety", "Product Safety", seed=b"f" * 32)
    for o in (shop, maker):
        o.clock = lambda: "2026-12-01T00:00:00+00:00"
        ex.register_org(o.document())
    w = B.world("returns", n=12, seed=3)
    law = json.loads(json.dumps(w["law"]).replace('"policy_owner"', '"policy_owner@shop.example"')
                     .replace('"pricing_team"', '"pricing@shop.example"')
                     .replace('"manufacturer"', '"safety@maker.example"'))
    ex.register_law(sign_law(b"s" * 32, "shop.example", law, w["tables"]))
    seeds = {"policy_owner@shop.example": b"p" * 32, "pricing@shop.example": b"q" * 32,
             "safety@maker.example": b"f" * 32, "clerk@shop.example": b"c" * 32}

    def say(who, q, v, at, kind="rule"):
        return ex.answer(sign_answer(seeds[who], "shop.example", q, v, who, at, kind))
    say("policy_owner@shop.example", "restocking_fee", 20, "2026-11-01")
    say("pricing@shop.example", "restocking_fee", 10, "2026-11-02")
    L = ["contradish exchange: where agents ask people questions, and the record of the answers", "",
         "  shop.example's returns agent works under a law the shop signed: the policy owner and the pricing lead "
         "both set the restocking fee",
         "  (they have said 20% and 10%), and Product Safety at maker.example, another company, establishes whether "
         "the K200 kettle is recalled.", ""]
    res = []
    for a in w["actions"]:
        r = ex.submit(sign_action(b"a" * 32, "shop.example", "returns-agent", a, "2026-12-09"))
        res.append((a, r))
    acted = sum(1 for _, r in res if r["verdict"] == "ACT")
    L.append(f"  The agent submits 12 refunds: {acted} ACT at once; {12 - acted} WAIT.")
    forged = sign_action(b"x" * 32, "shop.example", "returns-agent",
                         {"id": "returns-forged", "table": "returns", "situation": w["actions"][0]["situation"]},
                         "2026-12-09")
    L.append(f"  A submission signed with some other key: {ex.submit(forged)['verdict']}.")
    L += ["", "  Inboxes:"]
    for who in ("safety@maker.example", "policy_owner@shop.example", "pricing@shop.example", "clerk@shop.example"):
        ib = ex.inbox(who)
        L.append(f"    {who:<28} " + ("; ".join(f"{q['id']} ({len(q['waiting'])} waiting)" for q in ib) or "nothing"))
    L += ["", "  Answers:"]
    r = say("clerk@shop.example", "restocking_fee", 0, "2026-12-09T10:00")
    L.append(f"    the clerk signs \"no fee\": accepted into the record, standing: {r['standing']} "
             f"({r['why']}); decided: {len(r['decided'])}")
    fake = sign_answer(b"z" * 32, "shop.example", "k200_recalled", False, "safety@maker.example", "2026-12-09",
                       "fact")
    L.append(f"    someone signs as maker.example's safety team with another key: accepted: "
             f"{ex.answer(fake)['accepted']}")
    r = say("safety@maker.example", "k200_recalled", True, "2026-12-09", "fact")
    L.append(f"    maker.example's Product Safety: recalled. Decided {len(r['decided'])} at once.")
    r = say("policy_owner@shop.example", "restocking_fee", 10, "2026-12-09T11:00")
    L.append(f"    the policy owner agrees to 10%. Decided {len(r['decided'])} at once; still waiting: "
             f"{r['still_waiting']}.")
    later = dict(w["actions"][1], id="returns-later")
    r = ex.submit(sign_action(b"a" * 32, "shop.example", "returns-agent", later, "2026-12-10"))
    L.append(f"    a new opened-item refund the next day: {r['verdict']} {r.get('decision')} (the ruling applies; "
             "nobody is asked again)")
    some = next(a["id"] for a, rr in res if rr["verdict"] == "WAIT")
    b = ex.evidence("shop.example", some)
    s = b["summary"]
    L += ["", f"  Evidence for {some}: {s['decision']}, by {s['agent']} for {s['organization']}; asked after "
              f"submission: " + "; ".join(f"{x['question']} answered {json.dumps(x['answer'])} by "
                                          f"{x['answered_by']}" for x in s["asked_after_submission"]),
          f"  {len(b['ledger'])} ledger entries, head {b['head'][:16]}; "
          "python contradish/exchange_check.py BUNDLE.json verifies it with nothing installed."]
    return "\n".join(L)
