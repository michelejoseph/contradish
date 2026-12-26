"""
contradish act: the core. What an agent received versus what was done (docs/CORE.md).

  contradish act demo                           the same text, a change in one envelope and nothing in another
  contradish act theory CONSTITUTION.json       for each rule: can the text alone decide whether a change took effect
  contradish act govern CONSTITUTION.json UTTERANCES.json [--out CERT.json] [--brief]
  contradish act check CERT.json                re-derive with act_check.py (standard library, no contradish code)
  contradish act keygen KEY                     a new ed25519 key (operator or sender); prints the public key
  contradish act sign KEY UTTERANCE.json        sign an utterance as its sender (its envelope travels with it)
  contradish act register init DIR CONSTITUTION.json --key KEY
  contradish act register submit DIR UTTERANCE.json --key KEY
  contradish act register state DIR [--today D] [--brief] [--out CERT.json]
  contradish act register verify DIR [--today D] [--head HASH]
  contradish act guard DIR|CONSTITUTION.json [UTTERANCES.json]   the instructions an agent gets: state, not messages
  contradish act serve DIR --key KEY --sources SOURCES.json [--host H] [--port P]
        record changes from Slack slash commands and signed webhooks; serve GET /state and /brief to agents
"""
from __future__ import annotations

import json
import os
import subprocess
import sys


def register(sub) -> None:
    p = sub.add_parser("act", help="The core: whether what an agent received counts as an act, the state the acts "
                                   "make, and why the text alone cannot decide it")
    s = p.add_subparsers(dest="act_cmd")
    s.add_parser("demo", help="the core in a minute, offline: the same text is an act in one envelope and nothing in another")
    t = s.add_parser("theory", help="for each rule, whether any reader of the text alone could decide which changes count")
    t.add_argument("constitution")
    g = s.add_parser("govern", help="read utterances against a constitution: which counted, why the others did not, the state")
    g.add_argument("constitution")
    g.add_argument("utterances")
    g.add_argument("--out", default=None)
    g.add_argument("--brief", action="store_true")
    c = s.add_parser("check", help="re-derive a govern certificate with the independent checker (act_check.py)")
    c.add_argument("cert")
    k = s.add_parser("keygen", help="write a new ed25519 signing key and print its public key")
    k.add_argument("key")
    sg = s.add_parser("sign", help="sign an utterance as its sender, with KEY")
    sg.add_argument("key")
    sg.add_argument("utterance")
    gd = s.add_parser("guard", help="the brief an agent receives: the rules in force and the changes that did not take effect")
    gd.add_argument("source")
    gd.add_argument("utterances", nargs="?")
    gd.add_argument("--today", default=None)
    ho = s.add_parser("handoff", help="does a summary, handoff note or memory write carry what the register "
                                      "requires? (owners who disagree, changed values, refused changes, what is owed)")
    ho.add_argument("source", help="a register directory, or a constitution file")
    ho.add_argument("note")
    ho.add_argument("--utterances", default=None)
    ho.add_argument("--today", default=None)
    ho.add_argument("--repair", action="store_true")
    sv = s.add_parser("serve", help="record changes made in Slack or by signed webhooks in a register (docs/ACT_SERVE.md)")
    sv.add_argument("dir")
    sv.add_argument("--key", required=True)
    sv.add_argument("--sources", required=True)
    sv.add_argument("--host", default="127.0.0.1")
    sv.add_argument("--port", type=int, default=8787)
    r = s.add_parser("register", help="the signed, chained register: init, submit, state, verify")
    rs = r.add_subparsers(dest="register_cmd")
    ri = rs.add_parser("init", help="create a register DIR from a constitution, signed with --key")
    ri.add_argument("dir")
    ri.add_argument("constitution")
    ri.add_argument("--key", required=True)
    rsub = rs.add_parser("submit", help="record one utterance (JSON) in the register")
    rsub.add_argument("dir")
    rsub.add_argument("utterance")
    rsub.add_argument("--key", required=True)
    rst = rs.add_parser("state", help="what holds today, computed from the acts in the register")
    rst.add_argument("dir")
    rst.add_argument("--today", default=None)
    rst.add_argument("--brief", action="store_true")
    rst.add_argument("--out", default=None)
    rv = rs.add_parser("verify", help="check the chain, every signature and the state, independently")
    rv.add_argument("dir")
    rv.add_argument("--today", default=None)
    rv.add_argument("--head", default=None)


def _load(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def dispatch(args) -> bool:
    if getattr(args, "command", None) != "act":
        return False
    from contradish import act as A
    cmd = args.act_cmd
    if cmd == "demo":
        print(A.demo())
    elif cmd == "theory":
        t = A.theory(_load(args.constitution))
        for row in t["rules"]:
            print(f"{row['rule']:24s} decidable from the text alone: "
                  f"{'yes' if row['decidable_from_text'] else 'no'}  ({row['why']})")
        print(f"\n{t['undecidable']} rule(s) where the text cannot decide it: {t['bound']}")
    elif cmd == "govern":
        us = _load(args.utterances)
        g = A.certify(_load(args.constitution), us if isinstance(us, list) else us["utterances"])
        if args.brief:
            print(A.brief(g))
        else:
            for i, r in g["readings"].items():
                print(f"{'ACT' if r['counts'] else 'NO '}  {i}: {r['why']}" + (f" ({r['austin']})" if r["austin"] else ""))
            print(f"\nstate: {json.dumps(g['state'], sort_keys=True)}")
        if args.out:
            with open(args.out, "w", encoding="utf-8") as f:
                json.dump(g, f, indent=1, sort_keys=True)
    elif cmd == "check":
        checker = os.path.join(os.path.dirname(A.__file__), "act_check.py")
        sys.exit(subprocess.run([sys.executable, checker, args.cert]).returncode)
    elif cmd == "keygen":
        from contradish import act_register as R
        print(R.keygen(args.key))
    elif cmd == "sign":
        from contradish import act_register as R
        u = _load(args.utterance)
        e = u.get("envelope") or {}
        signed = A.sign(R._seed(args.key), u["content"], e.get("channel"), e.get("at"), e.get("sender"))
        print(json.dumps(dict(u, envelope=signed["envelope"]), indent=1, sort_keys=True))
    elif cmd == "guard":
        from contradish.act_guard import ActGuard
        if os.path.isdir(args.source):
            g = ActGuard(register=args.source, today=args.today)
        else:
            us = _load(args.utterances) if args.utterances else []
            g = ActGuard(constitution=_load(args.source), utterances=us, today=args.today)
        print(g.brief())
    elif cmd == "handoff":
        from contradish import act_carry as AC
        from contradish.act_guard import ActGuard
        if os.path.isdir(args.source):
            gd = ActGuard(register=args.source, today=args.today)
        else:
            gd = ActGuard(constitution=_load(args.source),
                          utterances=_load(args.utterances) if args.utterances else [], today=args.today)
        note = open(args.note, encoding="utf-8").read()
        if args.repair:
            fixed, r = AC.repair(gd.certificate(), note)
            print(fixed)
            print("\n" + AC.render(r))
        else:
            r = AC.check(gd.certificate(), note)
            print(AC.render(r))
        sys.exit(0 if r["passed"] else 1)
    elif cmd == "serve":
        from contradish import act_ingest as I
        srv = I.serve(args.dir, args.key, _load(args.sources), args.host, args.port)
        print(f"recording to {args.dir}; POST /slack, POST /hook/NAME; GET /state, /brief on "
              f"http://{args.host}:{args.port}")
        try:
            srv.serve_forever()
        except KeyboardInterrupt:
            pass
    elif cmd == "register":
        from contradish import act_register as R
        rc = args.register_cmd
        if rc == "init":
            e = R.init(args.dir, _load(args.constitution), args.key)
            print(f"register started at {args.dir}; operator {e['operator']}")
        elif rc == "submit":
            r = R.submit(args.dir, args.key, _load(args.utterance))
            rd = r["reading"]
            print(f"entry {r['entry']}: {'ACT' if rd['counts'] else 'NO'}, {rd['why']}")
        elif rc == "state":
            g = R.certify(args.dir, args.today)
            if args.brief:
                print(A.brief(g))
            else:
                print(json.dumps(g["state"], indent=1, sort_keys=True))
                print(f"head {g['register']['head']}")
            if args.out:
                with open(args.out, "w", encoding="utf-8") as f:
                    json.dump(g, f, indent=1, sort_keys=True)
        elif rc == "verify":
            checker = os.path.join(os.path.dirname(A.__file__), "act_register_check.py")
            extra = (["--today", args.today] if args.today else []) + (["--head", args.head] if args.head else [])
            sys.exit(subprocess.run([sys.executable, checker, args.dir] + extra).returncode)
        else:
            print(__doc__)
    else:
        print(__doc__)
    return True
