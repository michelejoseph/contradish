"""
contradish envelope: the standing envelope (docs/SPEC-envelope-1.md). One signed bit per message per target: did
this message actually change it?

  contradish envelope demo
  contradish envelope check MESSAGE.json --trust REGISTER_HEX[=target,...] ...    exit 0 iff the envelope is valid
  contradish envelope issue MESSAGE.json --acts DIR --key KEY [--utterance ID ...] [--out FILE]
  contradish envelope proxy --acts DIR --key KEY -- SERVER COMMAND ...   any MCP server, every result enveloped
  contradish envelope conformance [--impl-cmd CMD]                         the vectors, against any implementation
"""
from __future__ import annotations

import json
import os
import subprocess
import sys


def register(sub) -> None:
    p = sub.add_parser("envelope", help="The standing envelope: one signed bit per message per target, saying "
                                        "whether the message actually changed it (an MCP extension)")
    s = p.add_subparsers(dest="envelope_cmd")
    s.add_parser("demo")
    c = s.add_parser("check")
    c.add_argument("message")
    c.add_argument("--trust", action="append", default=[])
    i = s.add_parser("issue")
    i.add_argument("message")
    i.add_argument("--acts", required=True)
    i.add_argument("--key", required=True)
    i.add_argument("--utterance", action="append", default=[])
    i.add_argument("--out", default=None)
    x = s.add_parser("proxy")
    x.add_argument("--acts", required=True)
    x.add_argument("--key", required=True)
    x.add_argument("server", nargs="+")
    k = s.add_parser("conformance")
    k.add_argument("--impl-cmd", default=None)


def dispatch(args) -> bool:
    if getattr(args, "command", None) != "envelope":
        return False
    from contradish import envelope as E
    cmd = args.envelope_cmd
    here = os.path.dirname(E.__file__)
    if cmd == "demo":
        print(E.demo())
    elif cmd == "check":
        argv = [sys.executable, os.path.join(here, "envelope_check.py"), args.message]
        for t in args.trust:
            argv += ["--trust", t]
        sys.exit(subprocess.run(argv).returncode)
    elif cmd == "issue":
        with open(args.message, encoding="utf-8") as f:
            msg = json.load(f)
        out = E.attach(msg, E.issue(args.acts, args.key, msg, args.utterance))
        text = json.dumps(out, indent=1, ensure_ascii=False)
        if args.out:
            with open(args.out, "w", encoding="utf-8") as f:
                f.write(text + "\n")
        else:
            print(text)
    elif cmd == "proxy":
        server = args.server[1:] if args.server and args.server[0] == "--" else args.server
        sys.exit(E.proxy(server, args.acts, args.key))
    elif cmd == "conformance":
        runner = os.path.join(os.path.dirname(here), "conformance", "run_envelope.py")
        if not os.path.exists(runner):
            print("the conformance vectors ship with the repository: github.com/michelejoseph/contradish",
                  file=sys.stderr)
            sys.exit(2)
        sys.exit(subprocess.run([sys.executable, runner] + (["--impl-cmd", args.impl_cmd] if args.impl_cmd
                                                            else [])).returncode)
    else:
        print(__doc__)
    return True
