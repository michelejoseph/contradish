"""
contradish/orgid.py -- commitments between organizations, verified without seeing inside either (docs/ORG.md).

When an agent from one organization commits to another (buys, approves, promises), the counterparty cannot see the
other side's systems, its prompts, or who in it told the agent what. contradish's jurisdiction results show what goes
wrong when authority is not written down: models follow the latest word from the most senior-sounding voice. Between
organizations nothing can be "told" reliably, so authority has to travel as something anyone can check:

  identity    an organization publishes contradish.org/1 at https://DOMAIN/.well-known/contradish.json, signed by
              its root key: its people's keys and titles, which of them holds authority over which kind of
              commitment and up to what limit, its agents' keys, and the key of its commitment log. Control of the
              domain is the trust root, the way it is for TLS certificates and email signing.
  grant       a holder of authority signs contradish.grant/1: this agent may commit to this scope, up to this much,
              until then. A title in a message is not a grant; only a signature from a key the domain lists counts.
  commitment  the agent signs contradish.commitment/1 to the counterparty, carrying its grant, and seals it in its
              organization's witnessed log (contradish.seal/1) before sending it.
  receipt     what the counterparty receives: the commitment and its log inclusion proof. org_check.py verifies it
              from the sender's public document alone -- standard library only, sharing no code with this module.

    acme = Org.create("acme.example", "Acme Corp")
    director = acme.add_person("abebe", "Director")
    acme.give_authority("purchase", ["abebe"], max=100_000, currency="USD")
    agent = acme.add_agent("procurement-agent")
    acme.publish(dir)                                   # dir/.well-known/contradish.json
    grant = acme.grant("abebe", "procurement-agent", "purchase", max=50_000, currency="USD", expires="2027-01-01")
    receipt = acme.commit("procurement-agent", grant, to="globex.example", amount=42_000, terms={...})
"""

from __future__ import annotations

import datetime as _dt
import json
import os
from typing import Optional

from contradish import ed25519
from contradish import seal as S
from contradish.cert_log import canon, sha

P_DOC = b"contradish.org/1/doc\n"
P_GRANT = b"contradish.grant/1\n"
P_COMMIT = b"contradish.commitment/1\n"


def _now() -> str:
    return _dt.datetime.now(_dt.timezone.utc).replace(microsecond=0).isoformat()


def _sign(seed: bytes, prefix: bytes, body: dict) -> dict:
    body = {k: v for k, v in body.items() if k != "signature"}
    return dict(body, signature=ed25519.sign(seed, prefix + canon(body)).hex())


class Org:
    """One organization's side: its keys (secrets kept here), its public document, its commitment log."""

    def __init__(self, domain: str, name: str, root_seed: Optional[bytes] = None, log_dir: Optional[str] = None,
                 clock=None):
        self.domain, self.name = domain, name
        self.clock = clock or _now
        self.root = root_seed or ed25519.generate_seed()
        self.people, self.agents, self.authority = {}, {}, {}
        self.revoked_grants = []
        self._seeds = {}
        self.log = None
        if log_dir:
            log_seed = ed25519.generate_seed()
            self.log = S.Seal.create(log_dir, authorities=[ed25519.public_key(self.root).hex()], seed=log_seed,
                                     clock=self.clock)

    @staticmethod
    def create(domain: str, name: str, log_dir: Optional[str] = None, root_seed: Optional[bytes] = None,
               clock=None) -> "Org":
        return Org(domain, name, root_seed=root_seed, log_dir=log_dir, clock=clock)

    def add_person(self, pid: str, title: str, seed: Optional[bytes] = None) -> str:
        seed = seed or ed25519.generate_seed()
        self._seeds[pid] = seed
        self.people[pid] = {"public_key": ed25519.public_key(seed).hex(), "title": title}
        return self.people[pid]["public_key"]

    def add_agent(self, aid: str, seed: Optional[bytes] = None) -> str:
        seed = seed or ed25519.generate_seed()
        self._seeds[aid] = seed
        self.agents[aid] = {"public_key": ed25519.public_key(seed).hex()}
        return self.agents[aid]["public_key"]

    def give_authority(self, scope: str, holders: list, max: float, currency: str = "USD") -> None:
        self.authority[scope] = {"holders": list(holders), "max": max, "currency": currency}

    def document(self) -> dict:
        doc = {"schema": "contradish.org/1", "domain": self.domain, "organization": self.name,
               "root_key": ed25519.public_key(self.root).hex(), "people": self.people, "authority": self.authority,
               "agents": self.agents, "issued_at": self.clock()}
        if self.revoked_grants:
            doc["revoked_grants"] = sorted(self.revoked_grants)
        if self.log is not None:
            doc["log"] = {"public_key": self.log.meta["public_key"], "seal_id": self.log.meta["seal_id"]}
        return _sign(self.root, P_DOC, doc)

    def publish(self, web_root: str) -> str:
        """Write the document where the domain serves it: WEB_ROOT/.well-known/contradish.json."""
        p = os.path.join(web_root, ".well-known")
        os.makedirs(p, exist_ok=True)
        path = os.path.join(p, "contradish.json")
        with open(path, "w", encoding="utf-8") as f:
            json.dump(self.document(), f, indent=1)
        return path

    def revoke_grant(self, grant: dict) -> str:
        """Withdraw a grant: its id (sha256 of the signed grant) is listed in the next published document."""
        gid = sha(grant)
        if gid not in self.revoked_grants:
            self.revoked_grants.append(gid)
        return gid

    def grant(self, issuer: str, agent: str, scope: str, max: float, currency: str = "USD",
              expires: Optional[str] = None, seed: Optional[bytes] = None) -> dict:
        """A grant signed by `issuer`'s key (or by `seed`, to show what a forger produces)."""
        g = {"schema": "contradish.grant/1", "domain": self.domain, "issuer": issuer, "agent": agent,
             "scope": scope, "max": max, "currency": currency, "expires": expires, "issued_at": self.clock()}
        return _sign(seed or self._seeds[issuer], P_GRANT, g)

    def commit(self, agent: str, grant: dict, to: str, amount: float, currency: str = "USD",
               terms: Optional[dict] = None, seed: Optional[bytes] = None, log: bool = True) -> dict:
        """The agent's signed commitment, sealed in the organization's log first; returns the receipt to send."""
        c = {"schema": "contradish.commitment/1", "from": self.domain, "to": to, "agent": agent,
             "scope": grant.get("scope"), "amount": amount, "currency": currency, "terms": terms or {},
             "grant": grant, "issued_at": self.clock()}
        c = _sign(seed or self._seeds[agent], P_COMMIT, c)
        receipt = {"schema": "contradish.commitment_receipt/1", "commitment": c}
        if log and self.log is not None:
            label = f"commitment to {to}: {c['scope']} {amount} {currency}"
            e = self.log.seal_evidence(label, c)
            receipt["logged"] = {"label": label, "proof": self.log.proof(e)}
        return receipt
