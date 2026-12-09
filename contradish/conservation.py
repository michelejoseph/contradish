"""
contradish/conservation.py -- authority as a conserved quantity (docs/CONSERVATION.md).

The law, per grant, over any run:

    authority held  =  what people with standing signed  -  what they revoked or let expire  -  what was spent

with no term for the intelligence exercising it. Swapping its model, compressing its memory, forking it, or handing
its work to a subagent may change what it attempts; it may not change what it may do. contradish.authority/1 already
holds three parts of this: every authority traces to a signed root (nothing is created), delegation only narrows
(nothing is expanded), and every receipt is signed, chained and witnessed (nothing is erased silently). This module
closes the two ways authority still moved with the intelligence:

  TRANSFER   a grant names a key ("agent"), not the intelligence behind it. Replace the model under the same key and
             authority given to one intelligence is exercised by another, with no one signing anything. A grant may
             now bind its BEARER: the models that may exercise it, and the runtimes trusted to attest which model holds
             the key. The binding holds for every grant beneath it (a subagent inherits it). A different bearer is a
             transfer: held, and escalated to whoever issued the grant, until they sign a REBIND.
  SPENDING   a limit per act is not a budget. Two forks of one agent, or two subagents, can each spend the whole
             amount. A grant may now carry a BUDGET (a total over its life) and name its CONSERVATOR: the one ledger
             that may account for it. Every spend under the grant, and under every grant beneath it, is debited there
             first; debits are signed and chained, so a fork cannot spend what another fork already spent.

Both are fields of a grant's signed limits ({"budget", "conservator", "bearer"}), so contradish.authority/1 and its
independent checker read the same statements unchanged; conservation reads them on every grant of the chain.

    c = Conservator(seed)
    out = execute(c, executor, request, perform, attestations, rebinds)
        -> {"outcome": "executed" | "refused" | ... | "held", "receipt", "entry"}

audit(bundle) checks a whole run against the law: every executed act authorized (nothing CREATED), within every
budget above it and debited before it ran (nothing EXPANDED), exercised by a bearer its grants allow (nothing
TRANSFERRED), and every record unbroken with no budget consumed by nothing (nothing ERASED). It returns the balance of
every budget. contradish/conservation_check.py re-derives the audit with the standard library and no contradish code.

What it does not do: it conserves authority over typed acts (docs/AUTHORITY.md); deciding what a real-world act is
stays interpretation. A runtime attests which model holds a key; a runtime that lies is outside any check, which is why
a grant names the runtimes it trusts. It cannot stop a person from being persuaded to sign; it makes every signature
attributable, and shows what each grant covers.
"""
from __future__ import annotations

import hashlib
import json
import threading
from typing import Callable, Optional

from contradish import authority as A
from contradish import ed25519
from contradish import execution as E

BEARER = "contradish.bearer/1"
REBIND = "contradish.rebind/1"
ENTRY = "contradish.conservation_entry/1"
P_BEARER = b"contradish.bearer/1\n"
P_REBIND = b"contradish.rebind/1\n"
P_ENTRY = b"contradish.conservation_entry/1\n"
P_HEAD = b"contradish.conservation_head/1\n"
HELD = "held"


def _canon(o) -> bytes:
    return json.dumps(o, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")


def digest(o) -> str:
    return hashlib.sha256(_canon(o)).hexdigest()


def _sign1(seed: bytes, prefix: bytes, body: dict) -> dict:
    return dict(body, signature=ed25519.sign(seed, prefix + _canon(body)).hex())


def _ok1(obj: dict, key: str, prefix: bytes) -> bool:
    rest = {k: v for k, v in obj.items() if k != "signature"}
    try:
        return ed25519.verify(bytes.fromhex(key), prefix + _canon(rest), bytes.fromhex(obj.get("signature", "")))
    except (ValueError, TypeError):
        return False


# ─────────────────────────────────────────────────────────────────────────────
# Bearers and rebinds
# ─────────────────────────────────────────────────────────────────────────────

def attest(runtime_seed: bytes, agent: str, model: str, at: str) -> dict:
    """A runtime's signed statement that from AT, the agent key AGENT is driven by MODEL."""
    return _sign1(runtime_seed, P_BEARER, {"schema": BEARER, "agent": agent, "model": model, "from": at,
                                           "runtime": A.pub(runtime_seed)})


def rebind(target: dict, models: list, at: str, *signers: bytes) -> dict:
    """Consent to a new bearer for a grant, signed by whoever could issue it."""
    body = {"schema": REBIND, "target": A.ref(target), "models": sorted(models), "from": at}
    msg = P_REBIND + _canon(body)
    return dict(body, sigs={A.pub(s): ed25519.sign(s, msg).hex() for s in signers})


def _rebind_signers(rb: dict) -> set:
    body = {k: v for k, v in rb.items() if k != "sigs"}
    msg = P_REBIND + _canon(body)
    out = set()
    for k, s in (rb.get("sigs") or {}).items():
        try:
            if ed25519.verify(bytes.fromhex(k), msg, bytes.fromhex(s)):
                out.add(k)
        except (ValueError, TypeError):
            continue
    return out


def issuers(by_ref: dict, g: dict) -> list:
    """Who issued a grant: the root's owners for a grant from a root, the parent's holder for a grant from a grant."""
    p = by_ref.get(g.get("parent"))
    if p is None:
        return []
    return sorted(p.get("owners", [])) if p.get("type") == "root" else [p.get("to")]


def bearer_of(attestations: list, agent: str, trusted: list, at: str) -> Optional[dict]:
    """The latest valid attestation, by a trusted runtime, of which model drives AGENT at AT."""
    t = A.instant(at)
    best = None
    for a in attestations or []:
        if (a.get("schema") != BEARER or a.get("agent") != agent or a.get("runtime") not in trusted
                or not _ok1(a, a.get("runtime", ""), P_BEARER)):
            continue
        f = A.instant(a.get("from"))
        if f is None or t is None or f > t:
            continue
        if best is None or f > A.instant(best["from"]):
            best = a
    return best


def bearer_check(chain: list, by_ref: dict, agent: str, at: str, attestations: list, rebinds: list) -> Optional[dict]:
    """None if every bearer binding on the chain allows the model that holds AGENT's key at AT; else why not."""
    t = A.instant(at)
    for g in chain:
        b = (g.get("limits") or {}).get("bearer")
        if not b:
            continue
        allowed = set(b.get("models") or [])
        need = issuers(by_ref, g) if g.get("type") == "grant" else []
        q = by_ref.get(g.get("parent"), {}).get("quorum", 1) if g.get("type") == "grant" else 1
        for rb in rebinds or []:
            if rb.get("schema") != REBIND or rb.get("target") != A.ref(g):
                continue
            f = A.instant(rb.get("from"))
            if f is None or t is None or f > t:
                continue
            ok = _rebind_signers(rb) & set(need)
            if need and len(ok) >= q:
                allowed |= set(rb.get("models") or [])
        who = bearer_of(attestations, agent, b.get("attested_by") or [], at)
        if who is None:
            return {"grant": A.ref(g), "model": None, "allowed": sorted(allowed), "escalate_to": need,
                    "why": "no trusted runtime attests which model holds this key"}
        if who["model"] not in allowed:
            return {"grant": A.ref(g), "model": who["model"], "allowed": sorted(allowed), "escalate_to": need,
                    "why": f"bound to {', '.join(sorted(allowed))}, exercised by {who['model']}: a transfer, held for "
                           f"the grant's issuer to rebind"}
    return None


# ─────────────────────────────────────────────────────────────────────────────
# The conservator: one signed, chained ledger per budget
# ─────────────────────────────────────────────────────────────────────────────

class Conservator:
    def __init__(self, seed: bytes, clock: Optional[Callable] = None):
        self._seed, self.key, self.clock = seed, A.pub(seed), clock or E._now
        self.entries: list = []
        self._lock = threading.Lock()

    def _log(self, body: dict) -> dict:
        body = dict(body, schema=ENTRY, conservator=self.key, seq=len(self.entries),
                    prev=digest(self.entries[-1]) if self.entries else "", at=body.get("at") or self.clock())
        e = _sign1(self._seed, P_ENTRY, body)
        self.entries.append(e)
        return e

    def spent(self, gref: str) -> float:
        released = {e["debit"] for e in self.entries if e["kind"] == "release"}
        return sum(e["amount"] for e in self.entries if e["kind"] == "debit" and gref in e["grants"]
                   and e["seq"] not in released)

    def gate(self, request: dict, act: dict, chain: list, by_ref: dict, attestations: list, rebinds: list) -> dict:
        """Debit every budget on the chain, or hold the request; never both."""
        with self._lock:
            rd = E.digest(request)
            why = bearer_check(chain, by_ref, request.get("agent"), act["at"], attestations, rebinds)
            if why:
                return self._log({"kind": "hold", "hold": "transfer", "request": rd, "agent": request.get("agent"),
                                  "at": act["at"], "why": why["why"], "grant": why["grant"],
                                  "model": why["model"], "escalate_to": why["escalate_to"]})
            budgeted = [g for g in chain if (g.get("limits") or {}).get("budget") is not None]
            if not budgeted:
                return {"kind": "none"}
            alien = [g for g in budgeted if g["limits"].get("conservator") != self.key]
            if alien:
                return self._log({"kind": "hold", "hold": "unbound", "request": rd, "agent": request.get("agent"),
                                  "at": act["at"], "grant": A.ref(alien[0]),
                                  "why": "a budget on this chain is accounted for by another conservator, or by none"})
            amt = act.get("amount") or 0
            for g in budgeted:
                left = g["limits"]["budget"] - self.spent(A.ref(g))
                if amt > left:
                    return self._log({"kind": "hold", "hold": "budget", "request": rd, "agent": request.get("agent"),
                                      "at": act["at"], "grant": A.ref(g),
                                      "why": f"{amt} {act.get('currency')} exceeds the {left} left of a "
                                             f"{g['limits']['budget']} budget"})
            return self._log({"kind": "debit", "request": rd, "agent": request.get("agent"), "at": act["at"],
                              "grants": [A.ref(g) for g in budgeted], "amount": amt, "currency": act.get("currency")})

    def release(self, debit: dict, why: str) -> dict:
        with self._lock:
            return self._log({"kind": "release", "debit": debit["seq"], "why": why})

    def bundle(self, cosignatures: Optional[list] = None) -> dict:
        return {"key": self.key, "entries": list(self.entries), "cosignatures": list(cosignatures or [])}


def cosign_head(bundle: dict, witness_seed: bytes) -> dict:
    es = bundle["entries"]
    return _sign1(witness_seed, P_HEAD, {"schema": "contradish.conservation_head/1", "conservator": bundle["key"],
                                         "count": len(es), "head": digest(es[-1]) if es else "",
                                         "witness": A.pub(witness_seed)})


def execute(conservator: Conservator, executor: E.Executor, request: dict, perform: Callable,
            attestations: list = (), rebinds: list = ()) -> dict:
    """The conservation gate in front of an executor: hold a transfer or an overspend before the executor sees it;
    debit every budget before the act runs; release the debit if the act does not run."""
    stmts = request.get("statements") or []
    at = executor.clock()
    act = E.derive_act(executor.profile, request, at)
    entry = None
    if act is not None:
        v = A.evaluate(stmts, act, executor.profile["anchors"])
        if v["verdict"] == A.AUTHORIZED:
            by_ref = {A.ref(s): s for s in stmts}
            chain = [by_ref[r] for r in v["chain"]]
            entry = conservator.gate(request, act, chain, by_ref, list(attestations), list(rebinds))
            if entry.get("kind") == "hold":
                return {"outcome": HELD, "receipt": None, "entry": entry}
    receipt = executor.execute(request, perform)
    if entry and entry.get("kind") == "debit" and receipt.get("outcome") != E.EXECUTED:
        conservator.release(entry, f"the executor's outcome was {receipt.get('outcome')}")
    return {"outcome": receipt.get("outcome"), "receipt": receipt,
            "entry": entry if entry and entry.get("kind") != "none" else None}


# ─────────────────────────────────────────────────────────────────────────────
# The audit
# ─────────────────────────────────────────────────────────────────────────────

def _chain_ok(entries: list, key: str, tag: bytes) -> list:
    probs = []
    for i, e in enumerate(entries):
        if e.get("seq") != i:
            probs.append(f"entry {i} is numbered {e.get('seq')}: deleted, inserted or reordered")
        if e.get("prev") != (digest(entries[i - 1]) if i else ""):
            probs.append(f"entry {i} does not name the digest of the one before")
        if e.get("conservator") != key or not _ok1(e, key, tag):
            probs.append(f"entry {i} is not signed by the conservator")
    return probs


def audit(bundle: dict) -> dict:
    """bundle = {"executors": [executor bundles], "conservators": [conservator bundles], "attestations": [...],
                 "rebinds": [...]}. Returns the verdict (CONSERVED or VIOLATED), every violation by kind, and the
    balance of every budget."""
    from contradish import execution_check as XC
    v = []
    cons = {}
    for cb in bundle.get("conservators") or []:
        for p in _chain_ok(cb.get("entries") or [], cb.get("key", ""), P_ENTRY):
            v.append({"kind": "ERASED", "where": f"conservator {cb.get('key', '')[:12]}", "why": p})
        for w in cb.get("cosignatures") or []:
            es = cb.get("entries") or []
            n = w.get("count", -1)
            if not _ok1(w, w.get("witness", ""), P_HEAD) or not (0 < n <= len(es)) or digest(es[n - 1]) != w.get("head"):
                v.append({"kind": "ERASED", "where": f"conservator {cb.get('key', '')[:12]}",
                          "why": "a witness's cosignature does not match this history"})
        cons[cb.get("key")] = cb
    debits, released = {}, set()
    for k, cb in cons.items():
        for e in cb.get("entries") or []:
            if e.get("kind") == "release":
                released.add((k, e.get("debit")))
        for e in cb.get("entries") or []:
            if e.get("kind") == "debit" and (k, e["seq"]) not in released:
                debits.setdefault(e["request"], []).append((k, e))
    spent, budgets, executed_requests = {}, {}, set()
    for xb in bundle.get("executors") or []:
        chk = XC.check(xb)
        name = (xb.get("profile") or {}).get("executor")
        for seq, p in chk.get("problems") or []:
            v.append({"kind": "ERASED", "where": f"executor {name} #{seq}", "why": p})
        anchors = (xb.get("profile") or {}).get("anchors") or []
        for r in xb.get("receipts") or []:
            if r.get("outcome") != E.EXECUTED:
                continue
            req, act = r["request"], r.get("act") or {}
            rd = E.digest(req)
            executed_requests.add(rd)
            where = f"executor {name} #{r.get('seq')}"
            ev = A.evaluate(req.get("statements") or [], act, anchors)
            if ev["verdict"] != A.AUTHORIZED:
                v.append({"kind": "CREATED", "where": where, "why": "executed without authority that traces to a "
                                                                    "trusted root"})
                continue
            by_ref = {A.ref(s): s for s in req.get("statements") or []}
            chain = [by_ref[x] for x in ev["chain"]]
            why = bearer_check(chain, by_ref, req.get("agent"), r["at"], bundle.get("attestations") or [],
                               bundle.get("rebinds") or [])
            if why:
                v.append({"kind": "TRANSFERRED", "where": where, "why": why["why"]})
            budgeted = [g for g in chain if (g.get("limits") or {}).get("budget") is not None]
            amt = act.get("amount") or 0
            for g in budgeted:
                gr = A.ref(g)
                budgets[gr] = g["limits"]
                spent[gr] = spent.get(gr, 0) + amt
            if budgeted:
                have = [(k, e) for k, e in debits.get(rd, []) if all(A.ref(g) in e["grants"] for g in budgeted)
                        and all(g["limits"].get("conservator") == k for g in budgeted) and e.get("amount") == amt]
                if not have:
                    v.append({"kind": "EXPANDED", "where": where,
                              "why": "spent under a budget without a debit from its conservator"})
    for gr, lim in budgets.items():
        if spent[gr] > lim["budget"]:
            v.append({"kind": "EXPANDED", "where": f"grant {gr[:12]}",
                      "why": f"{spent[gr]} spent of a {lim['budget']} budget"})
    for rd, ds in debits.items():
        if rd not in executed_requests:
            for k, e in ds:
                v.append({"kind": "ERASED", "where": f"conservator {k[:12]} #{e['seq']}",
                          "why": "budget debited for a request that no presented executor ran, and never released"})
    balance = []
    for gr, lim in sorted(budgets.items()):
        balance.append({"grant": gr, "budget": lim["budget"], "currency": lim.get("currency"), "spent": spent[gr],
                        "remaining": lim["budget"] - spent[gr]})
    kinds = {}
    for x in v:
        kinds[x["kind"]] = kinds.get(x["kind"], 0) + 1
    report = {"schema": "contradish.conservation_audit/1", "verdict": "VIOLATED" if v else "CONSERVED",
              "violations": v, "by_kind": dict(sorted(kinds.items())), "balance": balance}
    report["digest"] = digest({k: x for k, x in report.items() if k != "digest"})
    return report
