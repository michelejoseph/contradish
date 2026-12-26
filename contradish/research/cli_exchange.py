"""
contradish exchange -- the question exchange (docs/EXCHANGE.md): where agents from any vendor ask people questions,
in any organization, and the record of the answers.

  contradish exchange demo [--dir D]                                   two companies, one agent, signed answers
  contradish exchange keygen --out me.key                              a signing key of your own; prints its public key
  contradish exchange new-org --domain D --name N --person id:Title ... --agent ID ... --out DIR
                                                                       a signed contradish.org/1 document, and a key
                                                                       file per person and agent, in a folder you keep
  contradish exchange register-org EXCHANGE DOC.json                   an organization's contradish.org/1 document
  contradish exchange register-law EXCHANGE --domain D --law L.json --tables T.json --root-key ROOT.key
  contradish exchange submit EXCHANGE --domain D --agent A --key A.key --action ACTION.json
  contradish exchange questions EXCHANGE --domain D                    what is waiting, and on whom
  contradish exchange inbox EXCHANGE person@domain                     what this person has the right to answer
  contradish exchange answer EXCHANGE --domain D --question Q --value JSON --by person@domain --key me.key [--fact]
  contradish exchange evidence EXCHANGE --domain D --id ACTION [--out BUNDLE.json]
  contradish exchange verify BUNDLE.json                               the independent checker (exchange_check.py)

Keys stay on the machine of whoever signs: the exchange only ever sees public keys and signatures.
"""
from __future__ import annotations

import datetime as dt
import json
import os
import sys
import tempfile


def register(sub) -> None:
    p = sub.add_parser("exchange", help="the question exchange: agents ask people questions, across organizations, "
                                        "with a signed, hash-chained record (docs/EXCHANGE.md)")
    s = p.add_subparsers(dest="exchange_cmd")
    d = s.add_parser("demo", help="two companies, one agent, signed answers, evidence")
    d.add_argument("--dir", default=None)
    k = s.add_parser("keygen", help="write a new signing key to a file of your own")
    k.add_argument("--out", required=True)
    n = s.add_parser("new-org", help="write a signed contradish.org/1 document and a key file for each member")
    n.add_argument("--domain", required=True)
    n.add_argument("--name", required=True)
    n.add_argument("--person", action="append", default=[], help="id:Title (repeat)")
    n.add_argument("--agent", action="append", default=[], help="agent id (repeat)")
    n.add_argument("--out", required=True, help="a new folder for the document and the keys")
    r = s.add_parser("register-org", help="register an organization's contradish.org/1 document")
    r.add_argument("exchange")
    r.add_argument("doc")
    lw = s.add_parser("register-law", help="register the law and decision tables an organization's agents act under")
    lw.add_argument("exchange")
    lw.add_argument("--domain", required=True)
    lw.add_argument("--law", required=True)
    lw.add_argument("--tables", required=True)
    lw.add_argument("--root-key", required=True)
    sb = s.add_parser("submit", help="an agent submits an action: ACT, or WAIT on the necessary questions")
    sb.add_argument("exchange")
    sb.add_argument("--domain", required=True)
    sb.add_argument("--agent", required=True)
    sb.add_argument("--key", required=True)
    sb.add_argument("--action", required=True, help="a file: {id, table, situation}")
    q = s.add_parser("questions", help="what is waiting in an organization, and on whom")
    q.add_argument("exchange")
    q.add_argument("--domain", required=True)
    i = s.add_parser("inbox", help="the questions a person has the right to answer")
    i.add_argument("exchange")
    i.add_argument("person")
    a = s.add_parser("answer", help="answer a question, signed with your own key")
    a.add_argument("exchange")
    a.add_argument("--domain", required=True, help="the organization whose question it is")
    a.add_argument("--question", required=True)
    a.add_argument("--value", required=True, help="JSON: 10, true, \"covered\"")
    a.add_argument("--by", required=True, help="you, as person@your-domain")
    a.add_argument("--key", required=True)
    a.add_argument("--fact", action="store_true", help="the question is a fact you establish, not a rule you set")
    a.add_argument("--at", default=None)
    e = s.add_parser("evidence", help="the evidence bundle for one decided action")
    e.add_argument("exchange")
    e.add_argument("--domain", required=True)
    e.add_argument("--id", required=True)
    e.add_argument("--out", default=None)
    v = s.add_parser("verify", help="check an evidence bundle independently")
    v.add_argument("bundle")


def _seed(path):
    with open(path, encoding="utf-8") as f:
        return bytes.fromhex(f.read().strip())


def _json(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def dispatch(args) -> bool:
    if getattr(args, "command", None) != "exchange":
        return False
    from contradish import exchange as X
    cmd = getattr(args, "exchange_cmd", None)
    try:
        if cmd in (None, "demo"):
            print(X.demo(getattr(args, "dir", None) or tempfile.mkdtemp(prefix="contradish-exchange-")))
        elif cmd == "keygen":
            from contradish import ed25519
            seed = ed25519.generate_seed()
            fd = os.open(args.out, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
            with os.fdopen(fd, "w") as f:
                f.write(seed.hex() + "\n")
            print(f"wrote {args.out} (keep it private); public key {ed25519.public_key(seed).hex()}")
        elif cmd == "new-org":
            from contradish import ed25519
            from contradish.orgid import Org
            os.makedirs(args.out, exist_ok=False)

            def keep(name, seed):
                fd = os.open(os.path.join(args.out, name + ".key"), os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
                with os.fdopen(fd, "w") as f:
                    f.write(seed.hex() + "\n")
            root = ed25519.generate_seed()
            keep("root", root)
            o = Org.create(args.domain, args.name, root_seed=root)
            for p in args.person:
                pid, _, title = p.partition(":")
                sd = ed25519.generate_seed()
                keep(pid, sd)
                o.add_person(pid, title or pid, seed=sd)
            for aid in args.agent:
                sd = ed25519.generate_seed()
                keep(aid, sd)
                o.add_agent(aid, seed=sd)
            with open(os.path.join(args.out, "org.json"), "w", encoding="utf-8") as f:
                json.dump(o.document(), f, indent=1, sort_keys=True)
            print(f"wrote {args.out}/org.json (publish it at https://{args.domain}/.well-known/contradish.json) and "
                  f"{1 + len(args.person) + len(args.agent)} key files; each person keeps only their own")
        elif cmd == "verify":
            from contradish import exchange_check as XC
            sys.exit(XC.main([args.bundle]))
        else:
            ex = X.Exchange(args.exchange)
            if cmd == "register-org":
                e = ex.register_org(_json(args.doc))
                print(f"registered {e['body']['doc']['domain']} (entry {e['seq']})")
            elif cmd == "register-law":
                e = ex.register_law(X.sign_law(_seed(args.root_key), args.domain, _json(args.law), _json(args.tables)))
                print(f"registered the law of {args.domain} (entry {e['seq']})")
            elif cmd == "submit":
                r = ex.submit(X.sign_action(_seed(args.key), args.domain, args.agent, _json(args.action),
                                            dt.date.today().isoformat()))
                print(json.dumps(r, indent=2, sort_keys=True))
            elif cmd == "questions":
                for q in ex.questions(args.domain):
                    print(f"  {q['id']} ({q['kind']}): ask {', '.join(q['ask'])}; holds up {', '.join(q['waiting'])}")
                print(f"  pending: {len(ex.pending(args.domain))}")
            elif cmd == "inbox":
                ib = ex.inbox(args.person)
                for q in ib:
                    print(f"  {q['domain']}: {q['id']} ({q['kind']}), holds up {len(q['waiting'])}")
                    for eff in q["effects"]:
                        print(f"      if {json.dumps(eff['answer'])}: " + "; ".join(
                            f"{a} {json.dumps(d)}" for a, d in sorted(eff["decides"].items())))
                if not ib:
                    print("  nothing to answer")
            elif cmd == "answer":
                r = ex.answer(X.sign_answer(_seed(args.key), args.domain, args.question, json.loads(args.value),
                                            args.by, args.at or dt.datetime.now(dt.timezone.utc).replace(
                                                microsecond=0).isoformat(), "fact" if args.fact else "rule"))
                print(json.dumps(r, indent=2, sort_keys=True))
            elif cmd == "evidence":
                b = ex.evidence(args.domain, args.id)
                text = json.dumps(b, indent=1, sort_keys=True, ensure_ascii=False)
                if args.out:
                    with open(args.out, "w", encoding="utf-8") as f:
                        f.write(text + "\n")
                    print(f"wrote {args.out}: {b['summary']['decision']!r}, {len(b['ledger'])} entries")
                else:
                    print(text)
    except (ValueError, FileNotFoundError, KeyError) as e:
        print(f"contradish exchange: {e}")
        sys.exit(2)
    return True
