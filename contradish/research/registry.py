"""
contradish/registry.py -- a commitment registry: who may change what an AI agent owes, and whether they did.

An organization REGISTERS a commitment governing one of its AI agents: a policy program (the rules the agent
follows, who governs which clause) and the keys that speak for each source of authority, signed by the
organization. Every later change is a SUBMISSION signed by a key bound to the source it claims to come from. The
registry certifies it (a change certificate: does that source govern every clause it edits?) and appends the
certificate to a public, append-only, signed log. Changes with standing advance the commitment; changes without
standing are logged as REFUSED and change nothing. Independent WITNESSES check the whole history and cosign the
log's checkpoints. Anyone affected by the agent checks, without trusting the registry or contradish, whether the
commitment was changed legitimately and which version governed them on a given day (registry_check.py, standard
library only).

    reg = Registry.create("registry-data", name="Example registry")
    owner = Keys()                                           # the organization's key
    doc = registration("acme-refunds", policy, keys={"acme_policy": [owner.public]}, registered_by="acme_policy",
                       organization="Acme", agent="refund-agent", owner=owner)
    reg.register(doc)
    reg.submit(change(doc, update, signer=owner))           # CERTIFIED or REFUSED, with certificate and receipt
    reg.publish("site")                                      # static files for any web host, without secrets

Every leaf of the log is an ordinary change certificate (contradish.change_certificate/1), so log_check.py and
change_check.py verify the registry unchanged. The registry adds three things to each certificate's subject: the
commitment and the digest of its registration, the signed submission, and the commitment's version digest
before and after. A certified change moves the version; a refused one does not. An agent running a version no
certified change produced was changed off the registry.

docs/REGISTRY.md is the specification.
"""

from __future__ import annotations

import copy
import datetime as _dt
import hashlib
import json
import os
import re
from typing import Optional

from contradish import ed25519
from contradish.cert_log import CertLog, canon, publish as publish_log

SCHEMA = "contradish.registry/1"
REGISTRATION_PREFIX = b"contradish.registry/1/commitment\n"
CHANGE_PREFIX = b"contradish.registry/1/change\n"
_ID = re.compile(r"[a-z0-9][a-z0-9._-]{0,79}")          # used with fullmatch: no trailing newline slips through
_DATE = re.compile(r"\d{4}-\d{2}-\d{2}")

__all__ = ["Keys", "Registry", "RegistryError", "registration", "change", "version_digest", "apply_update",
           "canonical_policy", "canonical_update", "may_backdate", "ratification_problem"]


class RegistryError(ValueError):
    """A submission the registry will not log: malformed, unauthenticated or a replay. `status` is the HTTP code."""

    def __init__(self, message: str, status: int = 400):
        super().__init__(message)
        self.status = status


class Keys:
    """An Ed25519 key pair. `seed` is the secret; `public` (hex) is what the registration lists."""

    def __init__(self, seed: Optional[bytes] = None):
        self.seed = seed or ed25519.generate_seed()
        self.public = ed25519.public_key(self.seed).hex()

    def sign(self, prefix: bytes, body: dict) -> str:
        return ed25519.sign(self.seed, prefix + canon(body)).hex()

    @staticmethod
    def load(path: str) -> "Keys":
        with open(path, encoding="utf-8") as f:
            return Keys(bytes.fromhex(f.read().strip()))

    def save(self, path: str) -> None:
        with open(path, "w", encoding="utf-8") as f:
            f.write(self.seed.hex())
        try:
            os.chmod(path, 0o600)
        except OSError:
            pass


def sha(o) -> str:
    return hashlib.sha256(canon(o)).hexdigest()


def _now() -> str:
    return _dt.datetime.now(_dt.timezone.utc).replace(microsecond=0).isoformat()


# ─────────────────────────────────────────────────────────────────────────────
# Versions: canonical policies, canonical updates, applying one to the other
# ─────────────────────────────────────────────────────────────────────────────

def canonical_policy(policy: dict) -> dict:
    """The policy as the registry stores it: compiled (readable conditions become canonical expressions), without
    updates, examples or review notes, and without keys in its sources: in a registry, the registration's `keys`
    alone say who speaks for a source, so a published commitment cannot name one key in its policy and bind
    another. Its digest is the commitment's version digest."""
    from contradish.policy_program import PolicyProgram
    spec = {k: v for k, v in policy.items()
            if k not in ("updates", "examples", "memory", "status", "approval", "provenance", "assumptions", "review")}
    if isinstance(spec.get("sources"), dict):
        spec["sources"] = {s: ({k: v for k, v in d.items() if k not in ("keys", "key_note")}
                               if isinstance(d, dict) else d) for s, d in spec["sources"].items()}
    return PolicyProgram(spec).spec


def version_digest(spec: dict) -> str:
    return "sha256:" + sha(spec)


def canonical_update(update: dict) -> dict:
    """The update with every readable expression in its edits compiled to the canonical form, so the registry, the
    certificate and the independent checker all apply exactly the same edit."""
    from contradish.policy_source import SourceError, compile_spec
    u = copy.deepcopy(update)
    for e in u.get("edits") or []:
        fake = {"clauses": {"c": {"define": e.get("define") or {}, "steps": e.get("steps") or {}}}}
        try:
            out = compile_spec(fake)["clauses"]["c"]
        except SourceError as err:
            raise RegistryError(f"edit to {e.get('clause')}: {err}")
        if e.get("define"):
            e["define"] = out["define"]
        if e.get("steps"):
            e["steps"] = out["steps"]
    return u


def apply_update(spec: dict, update: dict) -> dict:
    """The next version: `update`'s edits applied to `spec`. Raises RegistryError if an edit names a parameter,
    definition or step its clause does not own."""
    from contradish.policy_program import PolicyProgram, ProgramError, ProgramUpdate
    try:
        return PolicyProgram(spec).apply(ProgramUpdate.from_dict(update).edits).spec
    except (ProgramError, KeyError, TypeError) as err:
        raise RegistryError(f"the update cannot be applied to the commitment: {err}")


# ─────────────────────────────────────────────────────────────────────────────
# What organizations and sources sign
# ─────────────────────────────────────────────────────────────────────────────

def registration(commitment: str, policy: dict, keys: dict, registered_by: str, owner: Keys,
                 organization: str = "", agent: str = "", title: str = "", affects: str = "",
                 registered_at: Optional[str] = None, retroactive: Optional[dict] = None) -> dict:
    """A signed registration. `keys` binds each source of the policy to the public keys that speak for it;
    `registered_by` is the source registering it, and `owner` one of its keys.

    `retroactive` grants the power to change the past: {source: [clauses, or "*"]}. A change normally takes effect
    no earlier than the day it is logged. A source named here may also make changes to those clauses that take
    effect earlier (an annulment, a correction, a ratification that relates back), back to the day the commitment
    was registered. Every such change stays visible: the verifier reports which days it rewrote, and when."""
    body = {"schema": SCHEMA + "/commitment", "commitment": commitment, "organization": organization,
            "agent": agent, "title": title or policy.get("title", ""), "affects": affects,
            "policy": canonical_policy(policy), "keys": {s: sorted(set(v)) for s, v in keys.items()},
            "registered_by": registered_by, "owner_key": owner.public,
            "registered_at": registered_at or _now()}
    if retroactive:
        body["retroactive"] = {s: sorted(set(v)) for s, v in retroactive.items()}
    return dict(body, signature=owner.sign(REGISTRATION_PREFIX, body))


def change(reg: dict, update: dict, signer: Keys, submitted_at: Optional[str] = None) -> dict:
    """A signed change submission for a registered commitment. `update` is a policy update ({id, source, content,
    effective, edits}); `signer` must be a key the registration binds to `update["source"]`."""
    body = {"schema": SCHEMA + "/change", "commitment": reg["commitment"], "registration": sha(reg),
            "update": canonical_update(update), "key": signer.public, "submitted_at": submitted_at or _now()}
    return dict(body, signature=signer.sign(CHANGE_PREFIX, body))


def may_backdate(reg: dict, update: dict) -> bool:
    """Whether the registration gives the update's source the power to change the past for every clause it edits."""
    held = set((reg.get("retroactive") or {}).get(update.get("source"), []))
    return bool(update.get("edits")) and ("*" in held or all(e.get("clause") in held for e in update["edits"]))


def ratification_problem(update: dict, history: list) -> Optional[str]:
    """Why `update` is not a valid ratification of an earlier change, or None. `history` is [(update, verdict)] of the
    commitment's earlier changes, in log order. A ratification names a change that was logged REFUSED, has not been
    ratified before, and carries exactly its edits: the source with standing adopting what another source could not
    do. When it takes effect is its own `effective` date; relating back to the original date needs the power to
    change the past, like any other retroactive change."""
    target = update.get("ratifies")
    if not isinstance(target, str) or not target:
        return "ratifies must name the id of an earlier change"
    prior = [(u, v) for u, v in history if u.get("id") == target]
    if not prior:
        return f"update {update.get('id')!r} ratifies {target!r}, which is not an earlier change of this commitment"
    if prior[0][1] != "REFUSED":
        return f"{target!r} was certified, not refused: there is nothing to ratify"
    if any(u.get("ratifies") == target for u, _ in history):
        return f"{target!r} has already been ratified"
    if prior[0][0].get("edits") != update.get("edits"):
        return f"a ratification carries exactly the edits of {target!r}; these differ"
    return None


def _signed(doc: dict, prefix: bytes, key_hex: str) -> bool:
    body = {k: v for k, v in doc.items() if k != "signature"}
    try:
        return ed25519.verify(bytes.fromhex(key_hex), prefix + canon(body), bytes.fromhex(doc["signature"]))
    except (ValueError, KeyError, TypeError):
        return False


# ─────────────────────────────────────────────────────────────────────────────
# The registry
# ─────────────────────────────────────────────────────────────────────────────

class Registry:
    """
    A registry directory:
        registry.json            {schema, name, witnesses: [{name, key}], quorum}
        commitments/ID.json      signed registrations
        cosignatures.jsonl       witness cosignatures of log checkpoints
        log/                     the certificate log (log/operator.key is the only secret)
    """

    def __init__(self, path: str, clock=None):
        """`clock` returns the current time as ISO 8601 UTC (default: the system clock). It stamps every leaf and
        checkpoint, and nothing may take effect before the day the registry logs it."""
        self.path = path
        self.clock = clock or _now
        with open(os.path.join(path, "registry.json"), encoding="utf-8") as f:
            self.meta = json.load(f)
        self.log = CertLog(os.path.join(path, "log"), self.clock)

    def today(self) -> str:
        return self.clock()[:10]

    @staticmethod
    def create(path: str, name: str = "contradish commitment registry", witnesses: Optional[list] = None,
               quorum: int = 0, seed: Optional[bytes] = None, clock=None) -> "Registry":
        if os.path.exists(os.path.join(path, "registry.json")):
            raise RegistryError(f"{path} already holds a registry")
        os.makedirs(os.path.join(path, "commitments"), exist_ok=True)
        log = CertLog.create(os.path.join(path, "log"), seed, clock)
        meta = {"schema": SCHEMA, "name": name, "log_id": log.meta["log_id"], "log_key": log.meta["public_key"],
                "witnesses": list(witnesses or []), "quorum": int(quorum)}
        with open(os.path.join(path, "registry.json"), "w", encoding="utf-8") as f:
            json.dump(meta, f, indent=1)
        open(os.path.join(path, "cosignatures.jsonl"), "a").close()
        return Registry(path, clock)

    # -- reading ----------------------------------------------------------------
    def commitments(self) -> list:
        d = os.path.join(self.path, "commitments")
        return sorted(n[:-5] for n in os.listdir(d) if n.endswith(".json"))

    def registration(self, commitment: str) -> dict:
        p = os.path.join(self.path, "commitments", commitment + ".json")
        if not isinstance(commitment, str) or not _ID.fullmatch(commitment) or not os.path.exists(p):
            raise RegistryError(f"no commitment {commitment!r}", 404)
        with open(p, encoding="utf-8") as f:
            return json.load(f)

    def _entries(self, commitment: str) -> list:
        return [e for e in self.log.entries if e["subject"] == commitment]

    def head(self, commitment: str) -> dict:
        """The commitment's current version (every certified change applied, whatever its effective date) and
        the certificates logged for it so far."""
        reg = self.registration(commitment)
        spec, certs = reg["policy"], []
        for e in self._entries(commitment):
            c = self.log.certificate(e["cert_digest"])
            certs.append(c)
            if c["subject"]["registry"]["kind"] == "change" and c["verdict"] == "CERTIFIED":
                spec = apply_update(spec, c["evidence"]["update"])
        return {"registration": reg, "spec": spec, "certificates": certs}

    def cosignatures(self) -> list:
        p = os.path.join(self.path, "cosignatures.jsonl")
        with open(p, encoding="utf-8") as f:
            return [json.loads(x) for x in f if x.strip()]

    # -- writing ----------------------------------------------------------------
    def _certify_and_log(self, commitment: str, reg: dict, spec: dict, update: dict, submission: Optional[dict],
                         after: Optional[dict]) -> dict:
        from contradish.change import certify_change
        request = {"layer": "policy", "policy": spec, "update": update}
        verdict = certify_change(request)["verdict"]          # the verdict decides `after`, which the subject carries
        before = version_digest(spec)
        nxt = after if (after is not None and verdict == "CERTIFIED") else spec
        subject = {"agent": commitment,
                   "registry": {"schema": SCHEMA + "/subject", "commitment": commitment,
                                "registration": sha(reg), "kind": "registration" if submission is None else "change",
                                "submission": submission, "before": before, "after": version_digest(nxt)}}
        cert = certify_change(request, subject=subject)
        if cert["verdict"] != verdict:
            raise RuntimeError("the change certificate's verdict depends on its subject")
        receipt = self.log.append(cert, subject=commitment)
        return {"verdict": cert["verdict"], "certificate": cert, "receipt": receipt,
                "version": version_digest(nxt)}

    def register(self, doc: dict) -> dict:
        """Register a commitment. The registration must be signed by its owner key, which must be bound to the
        source registering it. Logged as the commitment's first certificate: a change with no edits."""
        need = ("schema", "commitment", "policy", "keys", "registered_by", "owner_key", "registered_at", "signature")
        if not isinstance(doc, dict) or any(k not in doc for k in need) or doc["schema"] != SCHEMA + "/commitment":
            raise RegistryError("not a contradish.registry/1/commitment")
        cid = doc["commitment"]
        if not isinstance(cid, str) or not _ID.fullmatch(cid):
            raise RegistryError("commitment ids are lower case letters, digits, '.', '_' or '-' (at most 80)")
        if os.path.exists(os.path.join(self.path, "commitments", cid + ".json")):
            raise RegistryError(f"commitment {cid!r} is already registered", 409)
        if not _signed(doc, REGISTRATION_PREFIX, doc["owner_key"]):
            raise RegistryError("the registration's signature does not verify under its owner key", 403)
        try:
            _dt.datetime.fromisoformat(str(doc["registered_at"]))
        except ValueError:
            raise RegistryError("registered_at must be an ISO 8601 date and time")
        try:
            spec = canonical_policy(doc["policy"])
        except Exception as err:  # noqa: BLE001
            raise RegistryError(f"the policy does not load: {err}")
        if spec != doc["policy"]:
            raise RegistryError("the policy must be registered in canonical form (use registration())")
        sources = spec.get("sources") or {}
        if doc["registered_by"] not in sources:
            raise RegistryError(f"{doc['registered_by']!r} is not a source of the policy")
        unknown = sorted(set(doc["keys"]) - set(sources))
        if unknown:
            raise RegistryError(f"keys for sources the policy does not have: {unknown}")
        if doc["owner_key"] not in doc["keys"].get(doc["registered_by"], []):
            raise RegistryError(f"the owner key is not bound to {doc['registered_by']!r}", 403)
        retro = doc.get("retroactive", {})
        if not isinstance(retro, dict) or not all(isinstance(v, list) for v in retro.values()):
            raise RegistryError("retroactive must map sources to lists of clauses")
        for s, cl in retro.items():
            if s not in sources:
                raise RegistryError(f"retroactive power for {s!r}, which is not a source of the policy")
            bad = [c for c in cl if c != "*" and c not in spec["clauses"]]
            if bad:
                raise RegistryError(f"retroactive power over clauses the policy does not have: {bad}")
        # the commitment governs from the day the registry logs it, whatever date the organization signed
        genesis = {"id": "registration", "source": doc["registered_by"], "channel": "registry",
                   "content": f"Registration of {cid}", "effective": self.today(), "edits": []}
        out = self._certify_and_log(cid, doc, spec, genesis, None, spec)
        with open(os.path.join(self.path, "commitments", cid + ".json"), "w", encoding="utf-8") as f:
            json.dump(doc, f, indent=1, sort_keys=True)
        return out

    def submit(self, sub: dict) -> dict:
        """Certify and log one signed change. Unauthenticated, malformed or replayed submissions are refused at
        the door (RegistryError) and not logged; authenticated changes without standing are logged as REFUSED."""
        need = ("schema", "commitment", "registration", "update", "key", "submitted_at", "signature")
        if not isinstance(sub, dict) or any(k not in sub for k in need) or sub["schema"] != SCHEMA + "/change":
            raise RegistryError("not a contradish.registry/1/change")
        cid = sub["commitment"]
        h = self.head(cid)
        reg, spec = h["registration"], h["spec"]
        if sub["registration"] != sha(reg):
            raise RegistryError("the submission is for a different registration of this commitment", 409)
        u = sub["update"]
        if not isinstance(u, dict) or not u.get("id") or not u.get("source") or not isinstance(u.get("edits"), list) \
                or not all(isinstance(e, dict) for e in u["edits"]):
            raise RegistryError("an update needs id, source and edits (a list of objects)")
        if not isinstance(u.get("effective"), str) or not _DATE.fullmatch(u["effective"]):
            raise RegistryError("an update needs an effective date (YYYY-MM-DD)")
        try:
            _dt.date.fromisoformat(u["effective"])
        except ValueError:
            raise RegistryError(f"{u['effective']!r} is not a calendar date")
        start = self._entries(cid)[0]["logged_at"][:10]
        if u["effective"] < start:
            raise RegistryError(f"update {u['id']!r} would take effect on {u['effective']}, before the commitment was "
                                f"registered ({start})")
        if u["effective"] < self.today() and not may_backdate(reg, u):
            raise RegistryError(f"update {u['id']!r} would take effect on {u['effective']}, before the registry logs it "
                                f"({self.today()}): {u['source']!r} holds no power to change the past for "
                                f"{sorted({e['clause'] for e in u['edits']})}; make it effective today or later")
        if canonical_update(u) != u:
            raise RegistryError("the update must be submitted in canonical form (use change())")
        if sub["key"] not in reg["keys"].get(u["source"], []):
            raise RegistryError(f"key {sub['key'][:16]}... does not speak for {u['source']!r} in this registration", 403)
        if not _signed(sub, CHANGE_PREFIX, sub["key"]):
            raise RegistryError("the submission's signature does not verify", 403)
        for c in h["certificates"]:
            prior = c["subject"]["registry"].get("submission")
            if prior and (prior["update"]["id"] == u["id"] or sha(prior) == sha(sub)):
                raise RegistryError(f"update {u['id']!r} was already submitted for this commitment", 409)
        unknown = sorted({str(e.get("clause")) for e in u["edits"] if e.get("clause") not in spec["clauses"]})
        if unknown:
            raise RegistryError(f"the update edits clauses the commitment does not have: {unknown}")
        if "ratifies" in u:
            problem = ratification_problem(u, [(c["evidence"]["update"], c["verdict"]) for c in h["certificates"][1:]])
            if problem:
                raise RegistryError(problem)
        after = apply_update(spec, u)
        return self._certify_and_log(cid, reg, spec, u, sub, after)

    def add_cosignature(self, cosig: dict) -> dict:
        """Store a witness's cosignature of one of the log's checkpoints. Only witnesses the registry lists."""
        from contradish import log_check
        keys = {w["key"] for w in self.meta.get("witnesses", [])}
        if not isinstance(cosig, dict) or cosig.get("witness") not in keys:
            raise RegistryError("not a cosignature from a witness this registry lists", 403)
        if not any(log_check.cosignature_valid(cosig, cp, cosig["witness"]) for cp in self.log.checkpoints):
            raise RegistryError("the cosignature does not match a checkpoint of this log", 400)
        if any(sha(c) == sha(cosig) for c in self.cosignatures()):
            return {"stored": False, "reason": "already stored"}
        with open(os.path.join(self.path, "cosignatures.jsonl"), "a", encoding="utf-8") as f:
            f.write(json.dumps(cosig, sort_keys=True) + "\n")
        return {"stored": True, "size": cosig["size"]}

    def add_witness(self, name: str, key: str) -> None:
        if any(w["key"] == key for w in self.meta["witnesses"]):
            return
        self.meta["witnesses"].append({"name": name, "key": key})
        with open(os.path.join(self.path, "registry.json"), "w", encoding="utf-8") as f:
            json.dump(self.meta, f, indent=1)

    # -- publishing ---------------------------------------------------------------
    def publish(self, out: str) -> list:
        """Everything public, as static files for any web host: registry.json, commitments/, cosignatures.jsonl,
        log/ (without the signing key), the standalone checkers, and an index page."""
        import shutil
        os.makedirs(os.path.join(out, "commitments"), exist_ok=True)
        written = ["log/" + f for f in publish_log(os.path.join(self.path, "log"), os.path.join(out, "log"))]
        for name in ("registry.json", "cosignatures.jsonl"):
            shutil.copy(os.path.join(self.path, name), os.path.join(out, name))
            written.append(name)
        ids = self.commitments()
        for cid in ids:
            shutil.copy(os.path.join(self.path, "commitments", cid + ".json"),
                        os.path.join(out, "commitments", cid + ".json"))
            written.append(f"commitments/{cid}.json")
        with open(os.path.join(out, "commitments", "index.json"), "w", encoding="utf-8") as f:
            json.dump(ids, f)
        written.append("commitments/index.json")
        here = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        os.makedirs(os.path.join(out, "check"), exist_ok=True)
        for name in ("registry_check.py", "log_check.py", "change_check.py", "memory_check.py",
                     "evidence_check.py", "ed25519.py", "ots.py"):
            shutil.copy(os.path.join(here, name), os.path.join(out, "check", name))
            written.append("check/" + name)
        with open(os.path.join(out, "index.html"), "w", encoding="utf-8") as f:
            f.write(_index_html(self, ids))
        written.append("index.html")
        for root_dir, _, files in os.walk(out):
            if "operator.key" in files:
                raise RuntimeError("operator.key found in the publish directory; remove it")
        return written


def _index_html(reg: Registry, ids: list) -> str:
    import html as _h
    esc = lambda x: _h.escape(str(x))  # noqa: E731
    cp = reg.log.checkpoints[-1]
    rows = []
    for cid in ids:
        r = reg.registration(cid)
        n = len(reg._entries(cid)) - 1
        rows.append(f"<tr><td><code>{esc(cid)}</code></td><td>{esc(r.get('organization'))}</td>"
                    f"<td>{esc(r.get('agent'))}</td><td>{esc(r.get('title'))}</td><td>{n}</td>"
                    f"<td>{esc(r['registered_at'][:10])}</td></tr>")
    wit = ", ".join(esc(w["name"]) for w in reg.meta.get("witnesses", [])) or "none listed"
    return f"""<!doctype html><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{esc(reg.meta['name'])}</title>
<style>body{{font:15px/1.5 system-ui,sans-serif;max-width:920px;margin:2em auto;padding:0 16px;color:#1d1d1f;background:#fff}}
td,th{{padding:4px 10px;text-align:left;border-bottom:1px solid #eee}}code{{word-break:break-all}}table{{border-collapse:collapse;width:100%}}
@media (prefers-color-scheme:dark){{body{{color:#eee;background:#161616}}td,th{{border-color:#333}}}}</style>
<h1>{esc(reg.meta['name'])}</h1>
<p>Commitments governing AI agents. Each was registered by the organization that runs the agent; every change to
one was certified (does its source have the right to change that rule?) and logged in an append-only, signed log
that independent witnesses check. Changes without standing are logged too, and change nothing.</p>
<h2>Check a commitment yourself</h2>
<p>Download <a href="check/">check/</a> (standard-library Python, nothing to install) and run:</p>
<pre>python3 check/registry_check.py THIS_URL COMMITMENT_ID --as-of YYYY-MM-DD</pre>
<p>It re-derives every certificate, the log's signatures and inclusion proofs, the witnesses' cosignatures, and the
version of the commitment that governed on that date. Add <code>--claimed sha256:...</code> to check the version an
agent says it used.</p>
<h2>Commitments</h2>
<table><tr><th>id</th><th>organization</th><th>agent</th><th>title</th><th>changes</th><th>registered</th></tr>{''.join(rows)}</table>
<p>Log key <code>{esc(reg.meta['log_key'])}</code><br>Log size {esc(cp['size'])}, root <code>{esc(cp['root'])}</code>,
signed {esc(cp['timestamp'])}<br>Witnesses: {wit}; quorum {esc(reg.meta.get('quorum', 0))}</p>
<p>Files: <a href="registry.json">registry.json</a> · <a href="commitments/index.json">commitments/</a> ·
<a href="cosignatures.jsonl">cosignatures.jsonl</a> · <a href="log/">log/</a></p>"""
