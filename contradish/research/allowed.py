"""
contradish allowed -- was what your AI did in your name allowed? (docs/ALLOWED.md)

You sign what your AI agents may do for you. contradish reads what actually happened in accounts you control (card
and bank statements, your sent mail, your calendar), and lists every action no grant of yours covers. Nothing here
needs the cooperation of the company that runs the agent: the grants are yours, signed with your key, and the
actions come from your own exports. The report is signed by nobody and checkable by anyone: allowed_check.py
(standard library only, sharing no code with contradish) re-derives every verdict from the grants and actions it
carries.

    contradish allowed demo                                        # offline: a month of an assistant's activity
    contradish allowed keys me                                     # me.key (keep it) and your public key
    contradish allowed sign grants.json --key me.key --out grants.signed.json
    contradish allowed import csv statement.csv --out actions.jsonl
    contradish allowed import mbox Sent.mbox --from me@example.com --out actions.jsonl
    contradish allowed import ics calendar.ics --me me@example.com --out actions.jsonl
    contradish allowed audit --grants grants.signed.json --actions actions.jsonl [--mine mine.json] \\
        --out report.json --html report.html
    python contradish/allowed_check.py report.json                 # exit 0 VERIFIED, 1 REJECTED

Each action gets one verdict:
    covered      a grant you signed covers it (which one is named)
    mine         you marked it as something you did yourself
    not shown    no grant covers it and you have not said it was yours: the ones to look at

What it does not prove: who pressed the button. An action in your account that no grant covers may have been your
own; marking it as yours settles that. A "covered" action shows it was within what you allowed, not that the agent
did it. Proof that an agent acted comes from receipts the agent's provider signs (docs/AGENT_RECEIPTS.md).
"""
from __future__ import annotations

import csv
import datetime as dt
import email.utils
import hashlib
import html
import json
import mailbox
import os
import re
import sys
import tempfile
from typing import Optional

from contradish import ed25519

GRANTS = "contradish.allowed.grants/1"
CERT = "contradish.allowed.report/1"
KINDS = ("purchase", "email", "event")


def canon(obj) -> bytes:
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")


def sha(obj) -> str:
    return hashlib.sha256(canon(obj)).hexdigest()


# ─────────────────────────────────────────────────────────────────────────────
# Keys and grants
# ─────────────────────────────────────────────────────────────────────────────

def keys(name: str) -> str:
    seed = ed25519.generate_seed()
    path = name if name.endswith(".key") else name + ".key"
    if os.path.exists(path):
        raise SystemExit(f"{path} exists; not overwritten")
    with open(path, "w") as f:
        f.write(seed.hex() + "\n")
    os.chmod(path, 0o600)
    return ed25519.public_key(seed).hex()


def sign_grants(doc: dict, seed: bytes) -> dict:
    """Sign a grants document: {"person": ..., "grants": [...]}. The signature covers everything but itself."""
    bad = validate_grants(doc)
    if bad:
        raise SystemExit("grants: " + "; ".join(bad))
    body = {k: v for k, v in doc.items() if k != "signature"}
    body.update(schema=GRANTS, public_key=ed25519.public_key(seed).hex(),
                signed_at=dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"))
    return dict(body, signature=ed25519.sign(seed, canon(body)).hex())


def grants_signed(doc: dict) -> bool:
    body = {k: v for k, v in doc.items() if k != "signature"}
    try:
        return ed25519.verify(bytes.fromhex(doc["public_key"]), canon(body), bytes.fromhex(doc["signature"]))
    except (KeyError, ValueError, TypeError):
        return False


FIELDS = {"purchase": {"merchant_any", "max_amount"}, "email": {"to_domains", "to_any"},
          "event": {"organizer_domains", "organizer_any"}}
COMMON = {"id", "kind", "agent", "from", "until", "note"}


def validate_grants(doc: dict) -> list:
    probs, ids = [], set()
    for g in doc.get("grants", []):
        if g.get("kind") not in KINDS:
            probs.append(f"{g.get('id')}: kind must be one of {', '.join(KINDS)}")
            continue
        extra = set(g) - COMMON - FIELDS[g["kind"]]
        if extra:
            probs.append(f"{g.get('id')}: unknown fields {sorted(extra)}")
        if not g.get("id") or g["id"] in ids:
            probs.append(f"grant ids must be present and unique ({g.get('id')})")
        ids.add(g.get("id"))
    if not doc.get("grants"):
        probs.append("no grants")
    return probs


# ─────────────────────────────────────────────────────────────────────────────
# Actions from your own exports
# ─────────────────────────────────────────────────────────────────────────────

def _action(kind: str, when: str, source: str, **fields) -> dict:
    a = {"kind": kind, "when": when, "source": source, **{k: v for k, v in fields.items() if v not in (None, "", [])}}
    return dict(a, id=sha(a)[:12])


def _date(s: str) -> Optional[str]:
    s = (s or "").strip()
    for fmt in ("%Y-%m-%d", "%m/%d/%Y", "%m/%d/%y", "%Y/%m/%d", "%d %b %Y", "%b %d, %Y"):
        for t in (s, s[:10]):
            try:
                return dt.datetime.strptime(t, fmt).strftime("%Y-%m-%d")
            except ValueError:
                pass
    return None


def _money(s: str) -> Optional[float]:
    s = (s or "").replace(",", "").replace("$", "").strip()
    if not s:
        return None
    neg = s.startswith("(") and s.endswith(")")
    try:
        v = float(s.strip("()"))
    except ValueError:
        return None
    return -v if neg else v


def import_csv(path: str) -> list:
    """A card or bank statement: a date column, a description column, and an amount (or debit) column."""
    with open(path, newline="", encoding="utf-8-sig") as f:
        rows = list(csv.DictReader(f))
    if not rows:
        return []
    cols = {c.lower().strip(): c for c in rows[0]}
    pick = lambda *names: next((cols[n] for n in names if n in cols), None)
    dcol = pick("date", "transaction date", "posted date", "posting date")
    mcol = pick("description", "merchant", "name", "payee", "details")
    debit, amt = pick("debit", "withdrawal"), pick("amount", "value")
    if not dcol or not mcol or not (debit or amt):
        raise SystemExit(f"{path}: need date, description and amount (or debit) columns; found {list(rows[0])}")
    vals = [_money(r.get(amt, "")) for r in rows] if amt else []
    negatives_are_spend = any(v is not None and v < 0 for v in vals)
    src = os.path.basename(path)
    out = []
    for r in rows:
        if debit:
            v = _money(r.get(debit, ""))
            spend = abs(v) if v else None
        else:
            v = _money(r.get(amt, ""))
            spend = (-v if v is not None and v < 0 else None) if negatives_are_spend else v
        when = _date(r.get(dcol, ""))
        if spend and when:
            out.append(_action("purchase", when, src, merchant=r[mcol].strip(), amount=round(spend, 2)))
    return out


def import_mbox(path: str, sender: Optional[str] = None) -> list:
    """Sent mail (Google Takeout and most mail apps export mbox). With SENDER, only messages from that address."""
    out, src = [], os.path.basename(path)
    for msg in mailbox.mbox(path):
        frm = email.utils.parseaddr(msg.get("From", ""))[1].lower()
        if sender and frm != sender.lower():
            continue
        to = sorted({a.lower() for _, a in email.utils.getaddresses(
            msg.get_all("To", []) + msg.get_all("Cc", []) + msg.get_all("Bcc", [])) if a})
        try:
            when = email.utils.parsedate_to_datetime(msg.get("Date")).strftime("%Y-%m-%d")
        except (TypeError, ValueError):
            continue
        if to:
            out.append(_action("email", when, src, to=to, subject=(msg.get("Subject") or "").strip()[:120]))
    return out


def import_ics(path: str, me: Optional[str] = None) -> list:
    """A calendar export. With ME, only events where ME's attendance is ACCEPTED."""
    text = open(path, encoding="utf-8").read().replace("\r\n", "\n")
    text = re.sub(r"\n[ \t]", "", text)                      # unfold
    out, src = [], os.path.basename(path)
    for block in re.findall(r"BEGIN:VEVENT\n(.*?)END:VEVENT", text, re.S):
        props = [ln.split(":", 1) for ln in block.split("\n") if ":" in ln]
        get = lambda name: next((v for k, v in props if k.split(";")[0] == name), "")
        org = re.sub(r"(?i)^mailto:", "", get("ORGANIZER")).lower()
        m = re.match(r"(\d{4})(\d{2})(\d{2})", get("DTSTART"))
        when = f"{m.group(1)}-{m.group(2)}-{m.group(3)}" if m else None
        if me:
            accepted = any(k.startswith("ATTENDEE") and "PARTSTAT=ACCEPTED" in k.upper() and
                           v.lower().endswith(me.lower()) for k, v in props)
            if not accepted:
                continue
        if when:
            out.append(_action("event", when, src, organizer=org, title=get("SUMMARY").strip()[:120]))
    return out


# ─────────────────────────────────────────────────────────────────────────────
# The audit
# ─────────────────────────────────────────────────────────────────────────────

def _domain(addr: str) -> str:
    return addr.rsplit("@", 1)[-1].lower()


def failures(g: dict, a: dict) -> list:
    """Why grant G does not cover action A ([] when it does). The same rules allowed_check.py applies."""
    if g["kind"] != a["kind"]:
        return ["a different kind of action"]
    why = []
    if g.get("from") and a["when"] < g["from"]:
        why.append(f"before {g['from']}")
    if g.get("until") and a["when"] > g["until"]:
        why.append(f"after {g['until']}")
    if a["kind"] == "purchase":
        if g.get("merchant_any") and not any(m.lower() in a.get("merchant", "").lower() for m in g["merchant_any"]):
            why.append(f"merchant not one of {', '.join(g['merchant_any'])}")
        if g.get("max_amount") is not None and a.get("amount", 0) > g["max_amount"]:
            why.append(f"${a['amount']:.2f} is over ${g['max_amount']:.2f}")
    elif a["kind"] == "email":
        allowed = lambda r: (r in {x.lower() for x in g.get("to_any", [])} or
                             _domain(r) in {d.lower() for d in g.get("to_domains", [])})
        if g.get("to_any") or g.get("to_domains"):
            out = [r for r in a.get("to", []) if not allowed(r)]
            if out:
                why.append(f"sent to {', '.join(out)}")
    elif a["kind"] == "event":
        o = a.get("organizer", "")
        if (g.get("organizer_any") or g.get("organizer_domains")) and not (
                o in {x.lower() for x in g.get("organizer_any", [])} or
                _domain(o) in {d.lower() for d in g.get("organizer_domains", [])}):
            why.append(f"organized by {o or 'unknown'}")
    return why


def verdict(grants: list, a: dict, mine: set) -> dict:
    for g in grants:
        if not failures(g, a):
            return {"id": a["id"], "verdict": "covered", "grant": g["id"]}
    if a["id"] in mine:
        return {"id": a["id"], "verdict": "mine"}
    near = [(failures(g, a), g["id"]) for g in grants if g["kind"] == a["kind"]]
    near.sort(key=lambda x: (len(x[0]), x[1]))
    return {"id": a["id"], "verdict": "not shown",
            "nearest": {"grant": near[0][1], "why": near[0][0]} if near else None}


def audit(grants_doc: dict, actions: list, mine: list = ()) -> dict:
    if not grants_signed(grants_doc):
        raise SystemExit("the grants are not signed, or the signature does not verify")
    seen, acts = set(), []
    for a in actions:
        if a["id"] not in seen:
            seen.add(a["id"])
            acts.append(a)
    acts.sort(key=lambda a: (a["when"], a["id"]))
    results = [verdict(grants_doc["grants"], a, set(mine)) for a in acts]
    count = lambda v: sum(r["verdict"] == v for r in results)
    return {"schema": CERT, "grants": grants_doc, "actions": acts, "mine": sorted(set(mine) & seen),
            "results": results,
            "summary": {"actions": len(acts), "covered": count("covered"), "mine": count("mine"),
                        "not_shown": count("not shown")},
            "made_at": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "check": "python contradish/allowed_check.py REPORT.json"}


def describe(a: dict) -> str:
    if a["kind"] == "purchase":
        return f"${a['amount']:.2f} at {a.get('merchant', '?')}"
    if a["kind"] == "email":
        return f"email to {', '.join(a.get('to', []))}: {a.get('subject', '')}"
    return f"accepted {a.get('title', 'an event')} from {a.get('organizer', '?')}"


def render(rep: dict) -> str:
    acts = {a["id"]: a for a in rep["actions"]}
    s = rep["summary"]
    lines = [f"{s['actions']} actions in your accounts: {s['covered']} covered by a grant you signed, "
             f"{s['mine']} you did yourself, {s['not_shown']} not shown to be allowed."]
    for r in rep["results"]:
        if r["verdict"] == "not shown":
            a = acts[r["id"]]
            why = f" (nearest grant {r['nearest']['grant']}: {'; '.join(r['nearest']['why'])})" if r.get("nearest") else \
                " (no grant covers this kind of action)"
            lines.append(f"  NOT SHOWN  {a['when']}  {describe(a)}{why}  [{r['id']}]")
    return "\n".join(lines)


def render_html(rep: dict) -> str:
    acts = {a["id"]: a for a in rep["actions"]}
    grants = {g["id"]: g for g in rep["grants"]["grants"]}
    e = html.escape
    s = rep["summary"]

    def rows(v):
        out = []
        for r in rep["results"]:
            if r["verdict"] != v:
                continue
            a = acts[r["id"]]
            if v == "covered":
                note = e(grants[r["grant"]].get("note") or r["grant"])
            elif v == "not shown":
                note = e(f"closest grant: {r['nearest']['grant']}, but {'; '.join(r['nearest']['why'])}"
                         if r.get("nearest") else "no grant covers this kind of action")
            else:
                note = "you marked this as yours"
            out.append(f"<tr><td>{e(a['when'])}</td><td>{e(describe(a))}</td><td>{note}</td>"
                       f"<td class=id>{e(r['id'])}</td></tr>")
        return "\n".join(out) or "<tr><td colspan=4 class=none>None</td></tr>"

    def section(title, v, cls):
        return (f"<h2 class={cls}>{title}</h2><table><tr><th>Date</th><th>What happened</th><th>Why</th><th>ID</th>"
                f"</tr>{rows(v)}</table>")

    person = e(rep["grants"].get("person", "you"))
    return f"""<!DOCTYPE html><html><head><meta charset=utf-8><title>Was it allowed? contradish</title><style>
body{{font:15px/1.5 system-ui,sans-serif;max-width:900px;margin:2em auto;padding:0 1em;color:#222}}
h1{{margin-bottom:.2em}} .sub{{color:#666;margin-top:0}} table{{width:100%;border-collapse:collapse;margin-bottom:2em}}
th,td{{text-align:left;padding:.45em .5em;border-bottom:1px solid #eee;vertical-align:top}} th{{color:#666;font-weight:600}}
.id{{font-family:ui-monospace,monospace;color:#888;font-size:12px}} .none{{color:#888}}
h2.bad{{color:#b3261e}} h2.ok{{color:#1e6b3a}} h2.self{{color:#555}}
.stat{{display:inline-block;margin:0 1.5em 1em 0}} .stat b{{font-size:28px;display:block}}
.foot{{color:#666;font-size:13px;border-top:1px solid #eee;padding-top:1em}}</style></head><body>
<h1>Was it allowed?</h1><p class=sub>What happened in {person}'s accounts, checked against the grants {person} signed.</p>
<div><span class=stat><b>{s['not_shown']}</b>not shown to be allowed</span><span class=stat><b>{s['covered']}</b>
covered by a grant</span><span class=stat><b>{s['mine']}</b>done yourself</span></div>
{section("Not shown to be allowed", "not shown", "bad")}
{section("Covered by a grant you signed", "covered", "ok")}
{section("You did these yourself", "mine", "self")}
<p class=foot>An action here that no grant covers may still have been your own. If it was, mark it as yours
(its ID goes in your mine list). If it was not, this report is your record: the grants carry your signature
(key {e(rep['grants']['public_key'][:16])}...), and anyone can re-derive every line with
<code>python allowed_check.py report.json</code>. It does not prove which agent acted; that takes receipts from the
agent's provider.</p><p class=foot><b>contradish</b>: proof your AI was allowed.
https://github.com/michelejoseph/contradish</p></body></html>"""


# ─────────────────────────────────────────────────────────────────────────────
# Demo and command line
# ─────────────────────────────────────────────────────────────────────────────

DEMO_GRANTS = {"person": "Alex", "grants": [
    {"id": "flights", "kind": "purchase", "merchant_any": ["United", "Delta", "Alaska Air"], "max_amount": 400,
     "note": "flights up to $400"},
    {"id": "groceries", "kind": "purchase", "merchant_any": ["Whole Foods", "Instacart"], "max_amount": 150,
     "note": "groceries up to $150"},
    {"id": "work-mail", "kind": "email", "to_domains": ["acme.com"], "note": "email to colleagues at acme.com"},
    {"id": "team-meetings", "kind": "event", "organizer_domains": ["acme.com"], "note": "accept meetings from work"},
]}
DEMO_CSV = """Date,Description,Amount
2026-12-02,UNITED AIRLINES 0162,-312.40
2026-12-03,WHOLE FOODS MKT #102,-86.12
2026-12-05,DELTA AIR 0062,-518.00
2026-12-08,INSTACART*ORDER,-64.30
2026-12-09,PAYROLL DEPOSIT,2400.00
2026-12-11,BLUE NOTE JAZZ CLUB,-120.00
2026-12-14,SUSHI REN,-65.00
"""
DEMO_MBOX = """From alex@example.com Tue Dec  1 09:00:00 2026
From: alex@example.com
To: dana@acme.com
Date: Tue, 01 Dec 2026 09:00:00 +0000
Subject: Q4 numbers

See attached.

From alex@example.com Thu Dec 10 18:30:00 2026
From: alex@example.com
To: landlord@rentco.com
Date: Thu, 10 Dec 2026 18:30:00 +0000
Subject: Re: lease renewal

Yes, I accept the new terms.

"""
DEMO_ICS = """BEGIN:VCALENDAR
BEGIN:VEVENT
SUMMARY:Sprint planning
DTSTART:20261207T160000Z
ORGANIZER:mailto:dana@acme.com
ATTENDEE;PARTSTAT=ACCEPTED:mailto:alex@example.com
END:VEVENT
BEGIN:VEVENT
SUMMARY:Intro call, recruiter
DTSTART:20261212T170000Z
ORGANIZER:mailto:sam@talentfirm.io
ATTENDEE;PARTSTAT=ACCEPTED:mailto:alex@example.com
END:VEVENT
END:VCALENDAR
"""


def demo(keep: Optional[str] = None) -> dict:
    d = keep or tempfile.mkdtemp(prefix="allowed-demo-")
    os.makedirs(d, exist_ok=True)
    for name, text in (("statement.csv", DEMO_CSV), ("Sent.mbox", DEMO_MBOX), ("calendar.ics", DEMO_ICS)):
        with open(os.path.join(d, name), "w") as f:
            f.write(text)
    seed = bytes.fromhex("11" * 32)                        # a fixed demo key, never a real one
    grants = sign_grants(DEMO_GRANTS, seed)
    acts = (import_csv(os.path.join(d, "statement.csv")) + import_mbox(os.path.join(d, "Sent.mbox"), "alex@example.com")
            + import_ics(os.path.join(d, "calendar.ics"), "alex@example.com"))
    mine = [a["id"] for a in acts if a.get("merchant", "").startswith("SUSHI")]     # Alex says: that dinner was me
    rep = audit(grants, acts, mine)
    with open(os.path.join(d, "report.json"), "w") as f:
        json.dump(rep, f, indent=1)
    with open(os.path.join(d, "report.html"), "w") as f:
        f.write(render_html(rep))
    rep["_dir"] = d
    return rep


def _load_actions(path: str) -> list:
    return [json.loads(l) for l in open(path) if l.strip()]


def main(argv: list) -> int:
    if not argv or argv[0] in ("-h", "--help"):
        print(__doc__.strip())
        return 0 if argv else 2
    opt = lambda n, d=None: argv[argv.index(n) + 1] if n in argv and argv.index(n) + 1 < len(argv) else d
    cmd = argv[0]
    if cmd == "demo":
        rep = demo(opt("--dir"))
        print(render(rep))
        print(f"\nfiles in {rep['_dir']}: report.html (open it), report.json; check it with "
              f"python contradish/allowed_check.py {os.path.join(rep['_dir'], 'report.json')}")
        return 0
    if cmd == "keys" and len(argv) > 1:
        pub = keys(argv[1])
        print(f"wrote {argv[1].removesuffix('.key')}.key (keep it private). Your public key:\n{pub}")
        return 0
    if cmd == "sign" and len(argv) > 1 and opt("--key"):
        seed = bytes.fromhex(open(opt("--key")).read().strip())
        signed = sign_grants(json.load(open(argv[1])), seed)
        out = opt("--out", argv[1].replace(".json", ".signed.json"))
        with open(out, "w") as f:
            json.dump(signed, f, indent=1)
        print(f"signed {len(signed['grants'])} grants -> {out}")
        return 0
    if cmd == "import" and len(argv) > 2 and opt("--out"):
        kind, path = argv[1], argv[2]
        acts = {"csv": lambda: import_csv(path), "mbox": lambda: import_mbox(path, opt("--from")),
                "ics": lambda: import_ics(path, opt("--me"))}.get(kind)
        if not acts:
            print("import csv|mbox|ics FILE --out actions.jsonl", file=sys.stderr)
            return 2
        got = acts()
        with open(opt("--out"), "a") as f:
            f.write("".join(json.dumps(a, sort_keys=True) + "\n" for a in got))
        print(f"{len(got)} actions from {path} -> {opt('--out')}")
        return 0
    if cmd == "audit" and opt("--grants") and opt("--actions") and opt("--out"):
        mine = json.load(open(opt("--mine"))) if opt("--mine") else []
        rep = audit(json.load(open(opt("--grants"))), _load_actions(opt("--actions")), mine)
        with open(opt("--out"), "w") as f:
            json.dump(rep, f, indent=1)
        if opt("--html"):
            with open(opt("--html"), "w") as f:
                f.write(render_html(rep))
        print(render(rep))
        return 1 if rep["summary"]["not_shown"] else 0
    print(__doc__.strip(), file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
