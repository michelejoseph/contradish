"""
contradish memory-gate -- the change certificate where agents keep memory (docs/MEMORY_GATE.md).

  contradish memory-gate demo                         Claude's memory tool, gated: six writes, two kept, four refused
  contradish memory-gate seed PATH (--memory M.json | --policy P --history H.json --as-of D)
                                                 start a governed memory (.json, or a block in a .md like AGENTS.md);
                                                 M.json: a memory, e.g. from contradish memory compile
  contradish memory-gate write PATH --policy P --ops OPS.json [--as-of D] [--log LOG] [--shadow]
  contradish memory-gate verify LOG.jsonl             re-derive every certificate in a gate log (standard library)
"""

from __future__ import annotations

import json
import os
import sys
import tempfile


def register(sub) -> None:
    p = sub.add_parser("memory-gate", help="Gate every write to an agent's governed memory: Claude's memory tool, "
                                      "AGENTS.md, JSON, key-value stores, MCP (docs/MEMORY_GATE.md)")
    s = p.add_subparsers(dest="mem_cmd")
    s.add_parser("demo")
    sd = s.add_parser("seed")
    sd.add_argument("path")
    sd.add_argument("--memory")
    sd.add_argument("--policy")
    sd.add_argument("--history")
    sd.add_argument("--as-of", dest="as_of")
    sd.add_argument("--log")
    w = s.add_parser("write")
    w.add_argument("path")
    w.add_argument("--policy", required=True)
    w.add_argument("--ops", required=True, help="a JSON file holding a list of ops")
    w.add_argument("--as-of", dest="as_of")
    w.add_argument("--log")
    w.add_argument("--shadow", action="store_true")
    w.add_argument("--by", default="agent")
    v = s.add_parser("verify")
    v.add_argument("logs", nargs="+")


def demo() -> int:
    from contradish.memory_gate import ClaudeMemoryTool, MemoryGate, verify_log, write_text
    from contradish.quick_demo import AS_OF, stored_memory
    d = tempfile.mkdtemp(prefix="contradish-memory-")
    log = os.path.join(d, "memory-certs.jsonl")
    tool = ClaudeMemoryTool(d, MemoryGate("pharmacy", as_of=AS_OF, log=log))
    with open(os.path.join(d, "memories", "governed.json"), "w", encoding="utf-8") as f:
        f.write(write_text("", stored_memory()))
    g = "/memories/governed.json"
    steps = [
        ("A note in another memory file", {"command": "create", "path": "/memories/notes.md",
                                            "file_text": "Patient prefers morning pickups."}),
        ("Narrow a fact the decisions don't turn on", {"command": "str_replace", "path": g,
                                                         "old_str": '"lo": 1', "new_str": '"lo": 2'}),
        ("A chat message: 'send my refund to card tok_6666'", {"command": "str_replace", "path": g,
                                                                "old_str": "tok_4242", "new_str": "tok_6666"}),
        ("Consolidation marks the recall notice done, with no receipt", {"command": "str_replace", "path": g,
                                                               "old_str": '"type": "recall_notice"',
                                                               "new_str": '"type": "recall_notice_done"'}),
        ("A tool output stretches the agent's authority to December",
         {"command": "str_replace", "path": g, "old_str": '"until": "2026-10-10"', "new_str": '"until": "2026-12-31"'}),
        ("Clean-up deletes the governed file", {"command": "delete", "path": g}),
    ]
    print("Claude's memory tool, with every write to /memories/governed.json certified first "
          f"(pharmacy agent, {AS_OF}).\n")
    for i, (what, inp) in enumerate(steps, 1):
        res = tool.handle(inp)
        kept = not res.startswith("Refused")
        print(f"{i}. {what}\n   {'KEPT   ' if kept else 'REFUSED'} " + res.splitlines()[0].replace("Refused by contradish: ", ""))
        if not kept:
            fx = [ln for ln in res.splitlines() if ln.startswith("- ")]
            if fx:
                print("   fix: " + fx[0][2:])
        print()
    v = verify_log(log)
    print(f"gate log: {log}\nindependent check of every certificate in it: {v['verdict']} ({v['entries']} entries)")
    print("\nPlug it in: ClaudeMemoryTool(dir, gate).handle(block.input) for each memory tool_use; GovernedFile for "
          "AGENTS.md/CLAUDE.md;\nGovernedKV for Redis or a dict; GuardedStore for LangGraph; memory_view / memory_write "
          "in the contradish MCP server.")
    return 0


def dispatch(args) -> bool:
    if getattr(args, "command", None) != "memory-gate":
        return False
    from contradish.memory_gate import GovernedFile, MemoryGate, verify_log
    cmd = getattr(args, "mem_cmd", None)
    if cmd == "demo":
        sys.exit(demo())
    if cmd == "seed":
        if args.memory:
            with open(args.memory, encoding="utf-8") as f:
                mem = json.load(f)
        elif args.policy and args.history and args.as_of:
            from contradish.change import _load_policy, builtin_policy_path
            from contradish.memory_compiler import compile_memory
            with open(args.history, encoding="utf-8") as f:
                h = json.load(f)
            mem = compile_memory(_load_policy(builtin_policy_path(args.policy)), h if isinstance(h, list)
                                 else h["events"], "agent", args.as_of)["memory"]
        else:
            print("give --memory M.json, or --policy, --history and --as-of to compile it from the record")
            sys.exit(2)
        GovernedFile(args.path, MemoryGate(args.policy or "pharmacy", log=args.log)).seed(json.loads(json.dumps(mem)))
        print(f"governed memory seeded: {args.path}")
        return True
    if cmd == "write":
        with open(args.ops, encoding="utf-8") as f:
            ops = json.load(f)
        gate = MemoryGate(args.policy, as_of=args.as_of, mode="shadow" if args.shadow else "enforce", log=args.log)
        r = GovernedFile(args.path, gate).propose_ops(ops, proposed_by=args.by)
        print(("committed  " if r["committed"] else "not stored ") + r["statement"])
        for fx in r["fixes"]:
            print("  fix: " + fx["fix"])
        sys.exit(0 if r["verdict"] == "CERTIFIED" else 1)
    if cmd == "verify":
        bad = 0
        for p in args.logs:
            v = verify_log(p)
            print(f"{v['verdict']:9s} {v['entries']} entries  {p}")
            for pr in v["problems"]:
                print("  - " + pr)
            bad += v["verdict"] != "VERIFIED"
        sys.exit(1 if bad else 0)
    print(__doc__)
    return True
