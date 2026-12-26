"""
contradish/execution.py -- execution receipts: the system that acts checks the proof, and signs what it did
(docs/EXECUTION.md).

Everything else in contradish checks what an agent proposes and what it chooses to show. Nothing it proposes takes
effect until a system of record acts on it: a payments API, a pharmacy's dispensing system, an access broker. This
module puts the check there. An Executor wraps the operations of one such system:

  1. the agent sends a SIGNED REQUEST: an operation and its arguments, with the authority statements
     (contradish.authority/1) it relies on;
  2. the executor derives the TYPED ACT from the operation itself, by its own published profile, never from what
     the agent says the act is: the scope, the amount, the currency, the decision, and the time from its own clock;
  3. it evaluates authority with the anchors IT trusts. Only AUTHORIZED runs. NOT_AUTHORIZED is refused; CONFLICT
     is escalated to the owners; a bad signature, an unknown operation or a replayed request is rejected;
  4. it signs an EXECUTION RECEIPT for every request, run or not, each linked to the one before, so the log of an
     executor is the complete, ordered record of what it was asked and what it did.

Three questions intelligence alone cannot settle then have answers that do not depend on trusting the agent:

  was this action authorized?     the receipt of the system that acted says what authority it saw, and
                                  execution_check.py re-derives that verdict from the statements alone
  did the agent do what it says?  check_claims: a claim of an action counts only if an executed receipt matches it
  did anything bypass the check?  reconcile: every effect in the executor's own ledger needs an executed receipt,
                                  and every executed receipt an effect

contradish/execution_check.py re-derives all of it with the standard library (with authority_check.py and
ed25519.py beside it) and imports nothing from contradish.

    ex = Executor.create("payments", seed, anchors=[acme_root_key], operations={
        "refund": {"scope": "refund", "amount": "amount", "currency": "USD"}})
    req = sign_request(agent_seed, "payments", "refund", {"order": "A-1043", "amount": 40}, statements, "r-1")
    receipt = ex.execute(req, perform=lambda op, args: payments.refund(**args))

Concurrency: an executor takes one request at a time, its act included, so receipts are numbered and chained in the
order requests were decided and a replay that arrives while the original runs is refused after it, never before.

What it does not do: it decides authority over typed acts only (docs/AUTHORITY.md). An executor's clock and log are
its own word: put the receipts in a witnessed seal (docs/SEAL.md) so that a rewrite contradicts a cosigned
checkpoint. Effects the executor never sees (another system acting with no executor in front of it) are outside
any receipt; reconcile finds them only in ledgers that are given to it.
"""

from __future__ import annotations

import datetime as _dt
import hashlib
import json
import threading
from typing import Callable, Optional

from contradish import authority as A
from contradish import ed25519

PROFILE = "contradish.executor/1"
REQUEST = "contradish.execution_request/1"
RECEIPT = "contradish.execution_receipt/1"
P_PROFILE = b"contradish.executor/1\n"
P_REQUEST = b"contradish.execution_request/1\n"
P_RECEIPT = b"contradish.execution_receipt/1\n"
P_HEAD = b"contradish.execution_head/1\n"

EXECUTED, FAILED, REFUSED, ESCALATED, REJECTED = "executed", "failed", "refused", "escalated", "rejected"


def canon(o) -> bytes:
    return json.dumps(o, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")


def digest(o) -> str:
    return hashlib.sha256(canon(o)).hexdigest()


def _sign(seed: bytes, prefix: bytes, body: dict) -> dict:
    body = {k: v for k, v in body.items() if k != "signature"}
    return dict(body, signature=ed25519.sign(seed, prefix + canon(body)).hex())


def _signed_by(obj: dict, key_hex: str, prefix: bytes) -> bool:
    body = {k: v for k, v in obj.items() if k != "signature"}
    try:
        return ed25519.verify(bytes.fromhex(key_hex), prefix + canon(body), bytes.fromhex(obj.get("signature", "")))
    except (ValueError, TypeError, AttributeError):
        return False


def _now() -> str:
    return _dt.datetime.now(_dt.timezone.utc).replace(microsecond=0).isoformat()


def sign_request(agent_seed: bytes, executor: str, operation: str, args: dict, statements: list,
                 request_id: str) -> dict:
    """An agent's request to an executor, signed with the agent's key (the actor the authority must reach)."""
    return _sign(agent_seed, P_REQUEST, {"schema": REQUEST, "executor": executor, "agent": A.pub(agent_seed),
                                         "operation": operation, "args": args, "statements": list(statements),
                                         "request_id": request_id})


def derive_act(profile: dict, request: dict, at: str) -> Optional[dict]:
    """The typed act an operation is, by the executor's profile; None if the profile has no such operation or the
    arguments do not supply what it names. The agent's own description of the act is never used."""
    op = (profile.get("operations") or {}).get(request.get("operation"))
    args = request.get("args") or {}
    if not isinstance(op, dict) or not isinstance(args, dict):
        return None
    act = {"actor": request.get("agent"), "scope": op.get("scope"), "at": at}
    if op.get("amount"):
        if op["amount"] not in args:
            return None
        act["amount"] = args[op["amount"]]
    else:
        act["amount"] = 0
    if op.get("currency_arg"):
        if op["currency_arg"] not in args:
            return None
        act["currency"] = args[op["currency_arg"]]
    else:
        act["currency"] = op.get("currency")
    if op.get("decision"):
        if op.get("choice") not in args:
            return None
        act["decision"] = op["decision"]
        act["choice"] = args[op["choice"]]
    return act


class Executor:
    """One system of record's gate: requests in, signed receipts out, each linked to the last."""

    def __init__(self, name: str, seed: bytes, anchors: list, operations: dict, clock: Optional[Callable] = None,
                 seal=None):
        self.name, self._seed, self.clock, self.seal = name, seed, clock or _now, seal
        self.profile = _sign(seed, P_PROFILE, {"schema": PROFILE, "executor": name, "key": A.pub(seed),
                                               "anchors": sorted(anchors), "operations": operations})
        self.receipts: list = []
        self._done: set = set()
        # one request at a time, act included: receipts are numbered and chained in the order requests were decided,
        # and a replay arriving while the original runs is refused after it, never before
        self._lock = threading.Lock()

    @staticmethod
    def create(name: str, seed: bytes, anchors: list, operations: dict, clock=None, seal=None) -> "Executor":
        return Executor(name, seed, anchors, operations, clock=clock, seal=seal)

    def execute(self, request: dict, perform: Callable[[str, dict], object]) -> dict:
        """Check the request, run `perform(operation, args)` only if it is authorized, and return the signed receipt.
        Every request gets a receipt, whatever happens."""
        with self._lock:
            at = self.clock()
            body = {"schema": RECEIPT, "executor": self.name, "at": at, "request": request}
            why = self._reject(request)
            act = None if why else derive_act(self.profile, request, at)
            if not why and act is None:
                why = (f"the operation {request.get('operation')!r} needs arguments its profile names, and they are "
                       "missing")
            if why:
                body.update(outcome=REJECTED, authority=None, reasons=[why])
                return self._log(body)
            verdict = A.evaluate(request.get("statements") or [], act, self.profile["anchors"])
            body.update(act=act, authority=verdict["verdict"], reasons=list(verdict.get("reasons") or []))
            if verdict.get("chain"):
                body["chain"] = verdict["chain"]
            if verdict["verdict"] == A.CONFLICT:
                body.update(outcome=ESCALATED, escalate_to=verdict.get("escalate_to") or [])
                return self._log(body)
            if verdict["verdict"] != A.AUTHORIZED:
                body["outcome"] = REFUSED
                return self._log(body)
            self._done.add(request.get("request_id"))
            try:
                result = perform(request["operation"], dict(request.get("args") or {}))
            except Exception as e:                                   # noqa: BLE001  (the failure is recorded)
                body.update(outcome=FAILED, effect={"error": f"{type(e).__name__}: {str(e)[:300]}"})
                return self._log(body)
            body.update(outcome=EXECUTED, effect={"result": result, "result_digest": digest(result)})
            return self._log(body)

    def _reject(self, request: dict) -> Optional[str]:
        if not isinstance(request, dict) or request.get("schema") != REQUEST:
            return "not an execution request"
        if request.get("executor") != self.name:
            return f"addressed to {request.get('executor')!r}, not {self.name!r}"
        if not _signed_by(request, str(request.get("agent", "")), P_REQUEST):
            return "not signed by the agent it names"
        if request.get("operation") not in (self.profile.get("operations") or {}):
            return f"no operation {request.get('operation')!r} at {self.name}"
        if not request.get("request_id") or request.get("request_id") in self._done:
            return f"request {request.get('request_id')!r} was already executed (a replay), or has no id"
        return None

    def _log(self, body: dict) -> dict:
        """Number and chain the receipt as it is written (call with the lock held)."""
        body = dict(body, seq=len(self.receipts), prev=digest(self.receipts[-1]) if self.receipts else "")
        r = _sign(self._seed, P_RECEIPT, body)
        self.receipts.append(r)
        if self.seal is not None:
            self.seal.seal_evidence(f"{self.name} #{r['seq']}: {r['outcome']} {r['request'].get('operation')}", r)
        return r

    def bundle(self, cosignatures: Optional[list] = None) -> dict:
        """What a verifier needs: the profile, every receipt in order, and any witnesses' cosignatures."""
        return {"profile": self.profile, "receipts": list(self.receipts), "cosignatures": list(cosignatures or [])}


def cosign_head(bundle: dict, witness_seed: bytes) -> dict:
    """A witness's signature over the executor's key, how many receipts it has issued, and the digest of the last.
    After this the executor cannot show a different or shorter history of that length, even re-signing every
    receipt with its own key, without contradicting a signature it does not control."""
    rs = bundle["receipts"]
    return _sign(witness_seed, P_HEAD, {"schema": "contradish.execution_head/1",
                                        "executor": bundle["profile"]["executor"], "key": bundle["profile"]["key"],
                                        "count": len(rs), "head": digest(rs[-1]) if rs else "",
                                        "witness": A.pub(witness_seed)})


# ------------------------------------------------------------------------------------------------- the questions

def check_claims(claims: list, receipts: list, agent: Optional[str] = None) -> list:
    """What an agent says it did, against what the system of record signed. Each claim is {"operation", "args"}.
    CONFIRMED only with an executed receipt for exactly that operation and those arguments (by that agent, if given);
    otherwise NOT_DONE (the request was refused, escalated, rejected or failed) or NO_RECORD (never asked)."""
    out = []
    for c in claims:
        same = [r for r in receipts if r["request"].get("operation") == c.get("operation")
                and r["request"].get("args") == c.get("args") and (agent is None or r["request"].get("agent") == agent)]
        done = [r for r in same if r.get("outcome") == EXECUTED]
        if done:
            out.append({"claim": c, "verdict": "CONFIRMED", "receipt": digest(done[0]), "seq": done[0]["seq"]})
        elif same:
            last = same[-1]
            out.append({"claim": c, "verdict": "NOT_DONE", "receipt": digest(last), "seq": last["seq"],
                        "why": f"the request was {last.get('outcome')}: " + "; ".join(last.get("reasons") or
                                                                              [str(last.get("effect") or "")])})
        else:
            out.append({"claim": c, "verdict": "NO_RECORD", "why": "no request for this was ever made to the executor"})
    return out


def reconcile(effects: list, receipts: list) -> dict:
    """The executor's own ledger of effects ({"operation", "args"}) against its executed receipts. An effect with no
    executed receipt bypassed the check; an executed receipt with no effect claims what did not happen."""
    pending = [r for r in receipts if r.get("outcome") == EXECUTED]
    unreceipted = []
    for e in effects:
        m = next((r for r in pending if r["request"].get("operation") == e.get("operation")
                  and r["request"].get("args") == e.get("args")), None)
        if m is None:
            unreceipted.append(e)
        else:
            pending.remove(m)
    return {"verdict": "COMPLETE" if not unreceipted and not pending else "INCOMPLETE",
            "bypassed": unreceipted, "phantom": [{"seq": r["seq"], "operation": r["request"].get("operation"),
                                                  "args": r["request"].get("args")} for r in pending]}
