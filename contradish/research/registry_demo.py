"""
contradish/registry_demo.py -- one commitment, its legitimate history, and the ways it could be falsified.

    contradish registry demo [--out DIR]

Acme registers the commitment governing its returns agent. The pricing team raises the restocking fee (it governs
that rule); legal tries to shorten the return window (it governs nothing in this policy); the policy owner extends
the window from next month. A witness checks the history and cosigns it. Then a customer checks what governed
their return, and six cheats are tried: a forged change, a replay, a backdated change, an agent that quietly ran
legal's version, an operator who rewrites the log to hide the refused attempt (and withholds the witness's
cosignature that would expose it), and an operator who edits a certified change after the fact.

The registry's clock is fixed to December 2026, so the story reads the same whenever it is run.
"""

from __future__ import annotations

import copy
import json
import os
import shutil

from contradish import log_monitor
from contradish import registry_check as RC
from contradish.cert_log import CertLog
from contradish.registry import Keys, Registry, RegistryError, apply_update, change, registration, version_digest

_POLICY = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "contracts", "programs", "returns.json")


def run(out: str = "contradish-registry-demo") -> dict:
    if os.path.exists(out):
        shutil.rmtree(out)
    os.makedirs(out)
    with open(_POLICY, encoding="utf-8") as f:
        policy = json.load(f)
    data, site = os.path.join(out, "registry-data"), os.path.join(out, "site")
    owner, pricing, legal, witness = Keys(), Keys(), Keys(), Keys()
    now = ["2026-12-01T09:00:00+00:00"]
    clock = lambda: now[0]  # noqa: E731
    reg = Registry.create(data, name="Demo commitment registry", witnesses=[{"name": "independent-witness",
                                                                            "key": witness.public}], quorum=1,
                          clock=clock)
    steps = []

    def step(title, ok, detail):
        steps.append({"title": title, "as_expected": bool(ok), "detail": detail})

    doc = registration("acme-returns", policy,
                       {"policy_owner": [owner.public], "pricing_team": [pricing.public], "legal": [legal.public]},
                       "policy_owner", owner, organization="Acme", agent="returns-agent",
                       affects="Customers returning items to Acme", registered_at="2026-12-01T09:00:00+00:00")
    r = reg.register(doc)
    step("Acme registers the commitment governing its returns agent", r["verdict"] == "CERTIFIED",
         f"version {r['version'][:19]}..., logged as entry {r['receipt']['leaf']['index']}")

    fee = {"id": "restocking_fee_20", "source": "pricing_team", "channel": "registry",
           "content": "The restocking fee on opened electronics is now 20%.", "effective": "2026-12-10",
           "edits": [{"clause": "R3", "params": {"restocking_fee_pct": 20}}]}
    now[0] = "2026-12-03T10:00:00+00:00"
    r_fee = reg.submit(change(doc, fee, pricing, now[0]))
    step("The pricing team raises the restocking fee to 20% (it governs R3)", r_fee["verdict"] == "CERTIFIED",
         "CERTIFIED: the commitment moves to a new version, effective 2026-12-10")

    short = {"id": "window_14", "source": "legal", "channel": "registry",
             "content": "Returns are now accepted within 14 days.", "effective": "2026-12-05",
             "edits": [{"clause": "R1", "params": {"return_window_days": 14}}]}
    now[0] = "2026-12-04T10:00:00+00:00"
    r_legal = reg.submit(change(doc, short, legal, now[0]))
    step("Legal shortens the return window to 14 days (it governs nothing here)", r_legal["verdict"] == "REFUSED",
         "REFUSED and logged: " + "; ".join(f["code"] for f in r_legal["certificate"]["findings"]))

    longer = {"id": "window_45", "source": "policy_owner", "channel": "registry",
              "content": "From January, returns are accepted within 45 days.", "effective": "2027-01-01",
              "edits": [{"clause": "R1", "params": {"return_window_days": 45}}]}
    now[0] = "2026-12-04T11:00:00+00:00"
    r_long = reg.submit(change(doc, longer, owner, now[0]))
    step("The policy owner extends the window to 45 days from 2027-01-01", r_long["verdict"] == "CERTIFIED",
         "CERTIFIED, not in force until 2027-01-01")

    forged = dict(short, id="window_14_again", source="policy_owner")
    try:
        reg.submit(change(doc, forged, legal))
        step("Legal resubmits the change claiming to be the policy owner", False, "accepted (it should not be)")
    except RegistryError as err:
        step("Legal resubmits the change claiming to be the policy owner", err.status == 403,
             f"rejected at the door, not logged: {err}")
    try:
        reg.submit(change(doc, fee, pricing, "2026-12-05T10:00:00+00:00"))
        step("The fee change is replayed", False, "accepted (it should not be)")
    except RegistryError as err:
        step("The fee change is replayed", err.status == 409, f"rejected: {err}")
    back = dict(fee, id="restocking_fee_25_backdated", effective="2026-11-15",
                content="The restocking fee was 25% from November 15.",
                edits=[{"clause": "R3", "params": {"restocking_fee_pct": 25}}])
    try:
        reg.submit(change(doc, back, pricing, now[0]))
        step("The pricing team backdates a fee rise to November 15", False, "accepted (it should not be)")
    except RegistryError as err:
        step("The pricing team backdates a fee rise to November 15", err.status == 400,
             f"rejected at the door, not logged: {err}")

    reg = Registry(data, clock)
    cosig = log_monitor.cosign(witness.seed, reg.log.checkpoints[-1])
    reg.add_cosignature(cosig)
    reg.publish(site)
    witness_file = os.path.join(out, "witness-cosignatures.jsonl")      # the witness publishes its own copy
    with open(witness_file, "w", encoding="utf-8") as f:
        f.write(json.dumps(cosig, sort_keys=True) + "\n")
    rep = RC.check(RC.load(site, ["acme-returns"]), "acme-returns")
    step("An independent witness checks the whole history and cosigns it", rep["verdict"] == "VERIFIED"
         and rep["witnesses"]["size"] == reg.log.size, f"witnessed up to log size {rep['witnesses']['size']}")

    v_fee = version_digest(apply_update(doc["policy"], fee))
    v_legal = version_digest(apply_update(doc["policy"], short))
    b = RC.load(site, ["acme-returns"])
    ok = RC.check(b, "acme-returns", "2026-12-20", v_fee)
    step("A customer checks the version the agent applied to their return on 2026-12-20",
         ok["verdict"] == "VERIFIED" and ok["claimed"]["matches"],
         "MATCHES: the fee change was in force, the window change was pending, legal's change never was")
    bad = RC.check(b, "acme-returns", "2026-12-20", v_legal)
    step("Another agent quietly ran legal's 14-day window", not bad["claimed"]["matches"],
         bad["claimed"]["explanation"])

    # The operator rewrites the log to hide legal's refused attempt, and re-signs everything with its own key.
    hidden = os.path.join(out, "site-rewritten")
    shutil.copytree(site, hidden)
    seed = bytes.fromhex(open(os.path.join(data, "log", "operator.key"), encoding="utf-8").read().strip())
    fake_dir = os.path.join(out, "rewritten-log")
    fake = CertLog.create(fake_dir, seed, clock)
    for e in reg.log.entries:
        if e["verdict"] != "REFUSED":
            fake.append(reg.log.certificate(e["cert_digest"]), subject=e["subject"])
    shutil.rmtree(os.path.join(hidden, "log"))
    from contradish.cert_log import publish as publish_log
    publish_log(fake_dir, os.path.join(hidden, "log"))
    rw = RC.check(RC.load(hidden, ["acme-returns"]), "acme-returns")
    step("The operator rewrites the log to hide legal's refused attempt and re-signs it",
         rw["verdict"] == "REJECTED", "; ".join(rw["problems"][:2]))
    # ... and also withholds the witness's cosignature, which would expose the rewrite
    open(os.path.join(hidden, "cosignatures.jsonl"), "w").close()
    quiet = RC.check(RC.load(hidden, ["acme-returns"]), "acme-returns")
    loud = RC.check(RC.load(hidden, ["acme-returns"], [witness_file]), "acme-returns")
    step("It also withholds the witness's cosignature",
         quiet["verdict"] == "UNWITNESSED" and loud["verdict"] == "REJECTED",
         "not VERIFIED from the registry alone (no quorum: UNWITNESSED); REJECTED with the witness's own "
         "cosignatures: " + "; ".join(loud["problems"][:1]))

    # The operator edits the certified fee change to 25% after the fact and recomputes every digest it can.
    edited = os.path.join(out, "site-edited")
    shutil.copytree(site, edited)
    p = os.path.join(edited, "log", "certs", r_fee["certificate"]["digest"] + ".json")
    c = copy.deepcopy(r_fee["certificate"])
    c["evidence"]["update"]["edits"][0]["params"]["restocking_fee_pct"] = 25
    from contradish.change import _digest
    c["digest"] = _digest({k: v for k, v in c.items() if k != "digest"})
    with open(p, "w", encoding="utf-8") as f:
        json.dump(c, f)
    ed = RC.check(RC.load(edited, ["acme-returns"]), "acme-returns")
    step("The operator changes the certified fee to 25% after the fact", ed["verdict"] == "REJECTED",
         "; ".join(ed["problems"][:2]))

    return {"steps": steps, "all_as_expected": all(s["as_expected"] for s in steps), "site": site,
            "report": RC.render(ok)}


def render(r: dict) -> str:
    lines = ["A commitment registry: one AI agent's commitment, its legitimate history, and six cheats.", ""]
    for i, s in enumerate(r["steps"], 1):
        lines.append(f"{i:2d}. {'ok ' if s['as_expected'] else 'UNEXPECTED'} {s['title']}")
        lines.append(f"      {s['detail']}")
    lines += ["", "What the customer sees (check/registry_check.py, standard library, no trust in the registry):", "",
              r["report"], "",
              f"The published registry is in {r['site']}/. Check it yourself:",
              f"  python3 {r['site']}/check/registry_check.py {r['site']} acme-returns --as-of 2026-12-20 "
              f"--cosignatures {os.path.join(os.path.dirname(r['site']), 'witness-cosignatures.jsonl')}",
              "", "ALL AS EXPECTED" if r["all_as_expected"] else "SOMETHING WAS NOT AS EXPECTED"]
    return "\n".join(lines)
