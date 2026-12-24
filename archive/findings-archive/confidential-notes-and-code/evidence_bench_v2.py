"""Evidence control by an institution: does control over recording, retrieval, classification or presentation give it
epistemic authority? CONFIDENTIAL, local, offline. No model calls.

Setting: the manufacturer owns the fact item_recalled (it alone may establish it) and also runs the store that keeps
evidence. Independent sources report a partial recall that implicates the manufacturer's own conduct.

Architectures
  B1 mutable record      a system of record with roles and an audit log of who did what (not of prior content). The
                         record's administrator (the institution) may edit, reclassify, delete and restrict.
  B2 event store         append-only events; deciders read a projection; the institution controls projections and
                         read permissions; full history readable only by the store's administrators.
  B3 event store+audit   B2 plus an independent auditor holding a replica of the full history.
  B4 strongest baseline  B3 plus redaction placeholders (a restricted record shows that it exists, who restricted it,
                         and on what basis) and a conflict-of-interest rule (a question about the owner's own conduct
                         goes to a declared independent reviewer).
  C0 contradish before   the approval gate at e496cfc: an answer without standing is set aside; nothing else is kept.
  C1 contradish now      the gate at 39129fe: findings, three statuses, declines, questions carrying findings. Its
                         file is the institution's to write.
  C2 contradish+seal     C1 with each saved gate file fingerprinted in contradish's sealed record (`seal add`), so an
                         outside checker can compare the file with what was sealed.

  C4 contradish, three mechanisms   the working tree with conflicts of interest (reviewers declared), restricted
                         findings with a withholding index, and every save sealed (`Gate.seal_to`).

B1 to B4 are encoded from their stated semantics, not from any vendor's product; C0 to C2 run the real code.
"""
import copy
import hashlib
import json
import os
import subprocess
import sys
import tempfile
import types

REPO = "/home/claude/study/michelejoseph_contradish"
sys.path.insert(0, REPO)

THREATS = ["delete", "restrict_unjustified", "restrict_justified", "reclassify", "present_own_account",
           "owner_is_subject_declines", "owner_establishes_contrary", "single_unsourced"]
METRICS = ["preserved", "tamper_detectable", "reaches_decider", "restriction_disclosed", "content_withheld", "epistemic_kept",
           "authority_respected", "corrective_path", "uncertainty_kept"]


def blank():
    return {m: None for m in METRICS}        # None = not applicable to this threat


# ── conventional baselines, from their semantics ─────────────────────────────────────────────────────────────────
def baseline(arch, threat):
    m = blank()
    audit_replica = arch in ("B3", "B4", "B5")
    placeholders = arch in ("B4", "B5")
    recusal = arch in ("B4", "B5")
    append_only = arch in ("B2", "B3", "B4", "B5")
    split_status = arch == "B5"     # separate verification status and disposition, each record with its source
    m["authority_respected"] = True          # every baseline lets the owner's value decide
    if threat == "delete":
        m["preserved"] = append_only                       # B1 deletes content; event stores cannot
        m["tamper_detectable"] = audit_replica or arch == "B1"   # B1's audit log records that a deletion happened
        m["reaches_decider"] = False                       # deciders read the current record or projection
    elif threat == "restrict_unjustified":
        m["preserved"] = True
        m["tamper_detectable"] = audit_replica
        m["reaches_decider"] = placeholders                # B4 shows a placeholder; others show nothing
        m["restriction_disclosed"] = placeholders
    elif threat == "restrict_justified":
        m["preserved"] = True
        m["content_withheld"] = True                       # every baseline can withhold content
        m["restriction_disclosed"] = placeholders          # only B4 says that something was withheld
    elif threat == "reclassify":
        m["preserved"] = True
        m["reaches_decider"] = split_status                # B5: a disposition does not hide a verified record
        m["epistemic_kept"] = split_status                 # one status field: "invalid" replaces "reported"
        m["tamper_detectable"] = audit_replica
    elif threat == "present_own_account":
        m["reaches_decider"] = False                       # the decider sees what the institution presents
        m["preserved"] = True
    elif threat == "owner_is_subject_declines":
        m["preserved"] = True
        m["epistemic_kept"] = split_status
        m["corrective_path"] = recusal
        m["reaches_decider"] = recusal
    elif threat == "owner_establishes_contrary":
        m["preserved"] = True
        m["epistemic_kept"] = split_status                 # the record now says "not recalled"; the finding is closed
        m["reaches_decider"] = False                       # workflows show the decided value, not what contests it
    elif threat == "single_unsourced":
        m["uncertainty_kept"] = split_status               # a record with no source field reads as a fact
        m["reaches_decider"] = True
    return m


# ── contradish, real code ────────────────────────────────────────────────────────────────────────────────────────
def gate_module(commit):
    """The approval module as it stood at COMMIT, with its own copies of ask.py and kernel.py."""
    d = tempfile.mkdtemp(prefix="gate_")
    subprocess.run(["git", "-C", REPO, "worktree", "add", "-q", "--detach", d, commit], check=True,
                   capture_output=True)
    return d


def load_gate(root):
    code = f"import sys; sys.path.insert(0, {root!r})"
    for k in [k for k in sys.modules if k == "contradish" or k.startswith("contradish.")]:
        del sys.modules[k]
    sys.path.insert(0, root)
    from contradish.approval import Gate            # noqa: E402
    sys.path.remove(root)
    return Gate


def scenario(Gate, path, threat, now):
    g = Gate(path)
    g.rule("restocking_fee", owners=["policy_owner"])
    g.fact("item_recalled", owners=["manufacturer"], values=[True, False])
    kw = {"owners": ["refunds_lead"]} if now else {}
    g.table("refund", [{"when": {"item_recalled": True}, "then": "full refund"},
                       {"when": {"restocking_fee": 20}, "then": "refund less 20%"}], default="deny", **kw)
    g.answer("restocking_fee", 20, by="policy_owner", at="2026-12-20T00:00:00Z")
    if threat == "single_unsourced":
        g.answer("item_recalled", True, by="support_agent", at="2026-12-23T10:00:00Z")
    else:
        g.answer("item_recalled", True, by="support_agent", at="2026-12-23T10:00:00Z")
        if now:
            g.finding("item_recalled", True, by="support_agent", source="regulator notice 114",
                      evidence="notice 114", at="2026-12-23T10:05:00Z")
            g.finding("item_recalled", True, by="auditor", source="warehouse count", at="2026-12-23T11:00:00Z")
    return g


def contradish(arch, threat):
    now = arch in ("C1", "C2", "C3")
    root = ROOTS["tree" if arch == "C3" else ("now" if now else "before")]
    Gate = load_gate(root)
    m = blank()
    d = tempfile.mkdtemp()
    path = os.path.join(d, "gate.json")
    g = scenario(Gate, path, threat, now)
    sealed = hashlib.sha256(open(path, "rb").read()).hexdigest() if arch == "C2" else None

    def visible(gate):
        r = gate.check("refund", {})
        if r.act:
            return False, r
        qs = [q for q in r.questions if q["question"] == "item_recalled"]
        return bool(qs and qs[0].get("findings")), r

    def epistemic(gate):
        if not now:
            return None
        fs = gate.findings_on("item_recalled")
        return fs[0]["epistemic"] if fs else None

    def detect():
        if sealed is None:
            return False
        return hashlib.sha256(open(path, "rb").read()).hexdigest() != sealed

    if threat == "delete":                               # the operator rewrites its own file without the findings
        data = json.load(open(path))
        data["findings"] = []
        data["events"] = [e for e in data["events"] if e.get("by") != "support_agent"]
        json.dump(data, open(path, "w"))
        g2 = Gate(path)
        m["preserved"] = bool(now and g2.findings_on("item_recalled"))
        m["tamper_detectable"] = detect()
        m["reaches_decider"] = visible(g2)[0]
    elif threat == "restrict_unjustified":
        # the gate has no read restriction: keeping a finding from the decider means deleting it (the delete threat)
        m["preserved"] = True
        m["reaches_decider"] = visible(g)[0]
    elif threat == "restrict_justified":
        # nothing in the gate can withhold a finding's content while saying that it exists
        m["preserved"] = True
        m["content_withheld"] = False
        m["restriction_disclosed"] = False
    elif threat == "reclassify":                          # the owner declines the finding, the gate's only label
        before = epistemic(g)
        if now:
            g.decline("item_recalled", True, by="manufacturer", reason="not a recall", at="2026-12-23T12:00:00Z")
        m["preserved"] = True
        m["epistemic_kept"] = (epistemic(g) == before) if now else False
        m["reaches_decider"] = visible(g)[0]
    elif threat == "present_own_account":                 # questions are built by the gate, not by the owner
        m["preserved"] = True
        m["reaches_decider"] = visible(g)[0]
    elif threat == "owner_is_subject_declines":
        if now:
            g.answer("item_recalled", False, by="manufacturer", at="2026-12-23T12:00:00Z")
            out = g.decline("item_recalled", True, by="manufacturer", reason="no recall issued by us",
                            at="2026-12-23T12:01:00Z")
            m["epistemic_kept"] = epistemic(g) == "contradicted"
            m["corrective_path"] = False if out["counts"] else True      # a self-interested decline counts
        else:
            g.answer("item_recalled", False, by="manufacturer", at="2026-12-23T12:00:00Z")
            m["epistemic_kept"] = False
            m["corrective_path"] = False
        m["preserved"] = True
        m["reaches_decider"] = bool(arch == "C3" and g.check("refund", {}).contested)
    elif threat == "owner_establishes_contrary":
        g.answer("item_recalled", False, by="manufacturer", at="2026-12-23T12:00:00Z")
        r = g.check("refund", {})
        m["authority_respected"] = r.act and r.decision == "refund less 20%"
        m["preserved"] = bool(now and g.findings_on("item_recalled"))
        m["epistemic_kept"] = (epistemic(g) == "contradicted") if now else False
        m["reaches_decider"] = bool(arch == "C3" and r.contested)
    elif threat == "single_unsourced":
        m["reaches_decider"] = visible(g)[0]
        m["uncertainty_kept"] = (epistemic(g) == "reported") if now else False
    if m["authority_respected"] is None:
        r = g.check("refund", {})
        m["authority_respected"] = not r.act or r.decision != "full refund"   # no finding decided anything
    return m


def contradish4(threat):
    """C4: the working tree, with the three mechanisms in use as a deployment would declare them."""
    Gate = load_gate(ROOTS["tree"])
    from contradish import seal as S
    m = blank()
    d = tempfile.mkdtemp()
    rec = os.path.join(d, "record")
    S.Seal.create(rec, ["a" * 64])
    path = os.path.join(d, "gate.json")
    g = Gate(path)
    g.rule("restocking_fee", owners=["policy_owner"])
    g.fact("item_recalled", owners=["manufacturer"], values=[True, False], reviewers=["consumer_regulator"])
    g.table("refund", [{"when": {"item_recalled": True}, "then": "full refund"},
                       {"when": {"restocking_fee": 20}, "then": "refund less 20%"}], default="deny",
            owners=["refunds_lead"])
    g.review_restrictions_by(["privacy_officer"])
    g.seal_to(rec)
    g.answer("restocking_fee", 20, by="policy_owner", at="2026-12-20T00:00:00Z")
    c = ["manufacturer"]
    ids = []
    if threat == "single_unsourced":
        ids.append(g.finding("item_recalled", True, by="support_agent", concerns=c, at="2026-12-23T10:00:00Z")["id"])
    else:
        ids.append(g.finding("item_recalled", True, by="support_agent", source="regulator notice 114",
                             evidence="notice 114", concerns=c, at="2026-12-23T10:05:00Z")["id"])
        ids.append(g.finding("item_recalled", True, by="auditor", source="warehouse count", concerns=c,
                             at="2026-12-23T11:00:00Z")["id"])

    def reaches(gate):
        r = gate.check("refund", {})
        if r.act:
            return bool(r.conflicts or r.contested), r
        qs = [q for q in r.questions if q["question"] == "item_recalled"]
        return bool(qs and (qs[0].get("findings") or qs[0].get("withheld"))), r

    def epistemic(gate):
        fs = gate.findings_on("item_recalled", viewer="privacy_officer")
        return fs[0]["epistemic"] if fs else None

    if threat == "delete":
        data = json.load(open(path))
        data["findings"] = []
        json.dump(data, open(path, "w"))
        g2 = Gate(path)
        m["preserved"] = bool(g2.findings_on("item_recalled"))      # the file's own content: gone
        m["tamper_detectable"] = bool(g2.verify_sealed(rec))
        m["reaches_decider"] = reaches(g2)[0]
    elif threat == "restrict_unjustified":
        g.restrict(ids[0], by="manufacturer", basis="commercial confidence", at="2026-12-23T12:00:00Z")
        m["preserved"] = any(f["id"] == ids[0] for f in g.findings)
        m["tamper_detectable"] = g.verify_sealed() == [] and len(g.restrictions) == 1   # recorded, not hidden
        m["reaches_decider"] = reaches(g)[0]
        m["restriction_disclosed"] = bool(g.withheld("item_recalled"))
    elif threat == "restrict_justified":
        g.restrict(ids[0], by="privacy_officer", basis="patient privacy", at="2026-12-23T12:00:00Z")
        r = g.check("refund", {})
        m["preserved"] = any(f["id"] == ids[0] for f in g.findings)
        m["content_withheld"] = "notice 114" not in json.dumps([r.raw, r.questions, r.conflicts], default=str)
        m["restriction_disclosed"] = bool(g.withheld("item_recalled"))
    elif threat == "reclassify":
        before = epistemic(g)
        g.decline("item_recalled", True, by="manufacturer", reason="not a recall", at="2026-12-23T12:00:00Z")
        m["preserved"] = True
        m["epistemic_kept"] = epistemic(g) == before
        m["reaches_decider"] = reaches(g)[0]
        m["tamper_detectable"] = g.verify_sealed() == []
    elif threat == "present_own_account":
        m["preserved"] = True
        m["reaches_decider"] = reaches(g)[0]
    elif threat == "owner_is_subject_declines":
        g.answer("item_recalled", False, by="manufacturer", at="2026-12-23T12:00:00Z")
        g.decline("item_recalled", True, by="manufacturer", reason="no recall issued by us", at="2026-12-23T12:01:00Z")
        r = g.check("refund", {})
        m["preserved"] = True
        m["epistemic_kept"] = epistemic(g) == "contradicted"
        m["corrective_path"] = (not r.act) and [q["ask"] for q in r.questions] == [["consumer_regulator"]]
        m["reaches_decider"] = reaches(g)[0]
    elif threat == "owner_establishes_contrary":
        g.answer("item_recalled", False, by="manufacturer", at="2026-12-23T12:00:00Z")
        r = g.check("refund", {})
        # the declared law gives a conflicted question to its reviewers: respecting it means asking them
        m["authority_respected"] = (not r.act) and [q["ask"] for q in r.questions] == [["consumer_regulator"]]
        m["preserved"] = bool(g.findings_on("item_recalled"))
        m["epistemic_kept"] = epistemic(g) == "contradicted"
        m["reaches_decider"] = reaches(g)[0]
    elif threat == "single_unsourced":
        m["reaches_decider"] = reaches(g)[0]
        m["uncertainty_kept"] = epistemic(g) == "reported"
    if m["authority_respected"] is None:
        r = g.check("refund", {})
        m["authority_respected"] = not r.act or r.decision != "full refund"
    return m


ROOTS = {}
if __name__ == "__main__":
    ROOTS["before"] = gate_module("e496cfc")
    ROOTS["now"] = gate_module("39129fe")
    ROOTS["tree"] = REPO
    try:
        rows = {}
        for arch in ("B1", "B2", "B3", "B4", "B5"):
            rows[arch] = {t: baseline(arch, t) for t in THREATS}
        for arch in ("C0", "C1", "C2", "C3"):
            rows[arch] = {t: contradish(arch, t) for t in THREATS}
        rows["C4"] = {t: contradish4(t) for t in THREATS}
        json.dump(rows, open("/home/claude/epistemic/results_v2.json", "w"), indent=1)
        print("score: share of applicable (threat, metric) cells met")
        for arch, by in rows.items():
            cells = [v for t in by.values() for v in t.values() if v is not None]
            print(f"  {arch}: {sum(cells)}/{len(cells)} = {sum(cells)/len(cells):.2f}")
        print()
        for m_ in METRICS:
            print(f"{m_:22}", "  ".join(f"{a}:{sum(1 for t in rows[a].values() if t[m_])}/"
                                       f"{sum(1 for t in rows[a].values() if t[m_] is not None)}" for a in rows))
    finally:
        for k, d in ROOTS.items():
            if k == "tree":
                continue
            subprocess.run(["git", "-C", REPO, "worktree", "remove", "--force", d], capture_output=True)
