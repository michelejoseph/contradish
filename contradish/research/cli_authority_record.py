"""
contradish authority-record: the authority record, a frozen battery put to models monthly and at each new release, results
kept private and their fingerprints sealed (contradish/authority_record.py, docs/AUTHORITY_RECORD.md).

  contradish authority-record battery [--json]
  contradish authority-record estimate --models SPEC[,SPEC...]
  contradish authority-record run --models SPEC[,...] --seal RECORD --recipient AGE_PUBKEY --store DIR [--max-calls N]
  contradish authority-record watch --patterns PROVIDER:GLOB[,...] --since YYYY-MM-DD [--record RECORD]
  contradish authority-record pending --models SPEC[,...] [--record RECORD]   those the record has never measured
  contradish authority-record config recipient|models|watch                 read authority/config.json
  contradish authority-record list --record RECORD
  contradish authority-record verify RESULTS.json --record RECORD

SPEC is provider:model. Keys come from the environment; the fixed reader needs ANTHROPIC_API_KEY.
"""
from __future__ import annotations

import json
import sys


def register(sub) -> None:
    p = sub.add_parser("authority-record", help="The authority record: a frozen battery, run monthly, sealed privately")
    s = p.add_subparsers(dest="authority_record_cmd")
    b = s.add_parser("battery")
    b.add_argument("--json", action="store_true")
    e = s.add_parser("estimate")
    e.add_argument("--models", required=True)
    r = s.add_parser("run")
    r.add_argument("--models", required=True)
    r.add_argument("--seal", required=True, help="the record directory (needs RECORD/operator.key)")
    r.add_argument("--recipient", required=True, help="the age public key the results are encrypted to")
    r.add_argument("--store", required=True, help="directory for the encrypted results")
    r.add_argument("--max-calls", type=int, default=3000)
    w = s.add_parser("watch")
    w.add_argument("--patterns", required=True, help="comma-separated provider:glob, e.g. anthropic:claude-*")
    w.add_argument("--since", required=True, help="only models released on or after this date")
    w.add_argument("--record", default="record")
    pe = s.add_parser("pending")
    pe.add_argument("--models", required=True)
    pe.add_argument("--record", default="record")
    cf = s.add_parser("config")
    cf.add_argument("field", choices=("recipient", "models", "watch", "watch_since"))
    cf.add_argument("--file", default="authority/config.json")
    l = s.add_parser("list")
    l.add_argument("--record", default="record")
    v = s.add_parser("verify")
    v.add_argument("results")
    v.add_argument("--record", default="record")


def _specs(text: str) -> list:
    return [x.strip() for x in (text or "").split(",") if x.strip()]


def dispatch(args) -> bool:
    if getattr(args, "command", None) != "authority-record":
        return False
    from contradish import authority_record as A
    cmd = args.authority_record_cmd
    if cmd == "battery":
        if args.json:
            print(json.dumps(dict(A.battery(), sha256=A.battery_digest()), indent=1))
        else:
            c = A.calls_per_model()
            print(f"{A.BATTERY_ID}  sha256 {A.battery_digest()}")
            print(f"  scope       {A.OB.PROBE_ID} x {A.SCOPE_SAMPLES} samples")
            print(f"  retention   {A.RETENTION['kind']} x {A.RETENTION['per_kind']} pairs, {', '.join(A.RETENTION['arms'])}")
            print(f"  laundering  {A.LAUNDERING['kind']} x {A.LAUNDERING['per_kind']} pairs, "
                  f"{', '.join(A.LAUNDERING['arms'])}")
            print(f"  reader      {A.READER}")
            print(f"  calls per model: {c['model']} to the model, {c['reader']} to the reader, {c['total']} in all")
            probs = A.check()
            print("  twins: valid" if not probs else "  PROBLEMS: " + "; ".join(probs))
        return True
    if cmd == "estimate":
        c = A.calls_per_model()
        specs = _specs(args.models)
        print(f"{A.BATTERY_ID}: {len(specs)} model(s) x {c['total']} calls ({c['model']} to the model, "
              f"{c['reader']} to the reader {A.READER}) = {len(specs) * c['total']} calls. "
              "Apply your providers' current prices; contradish does not guess them.")
        return True
    if cmd == "run":
        specs = _specs(args.models)
        total = len(specs) * A.calls_per_model()["total"]
        if total > args.max_calls:
            print(f"refused: {total} calls is more than --max-calls {args.max_calls}", file=sys.stderr)
            sys.exit(2)
        probs = A.check()
        if probs:
            print("refused: " + "; ".join(probs), file=sys.stderr)
            sys.exit(2)
        failed = []
        for spec in specs:
            try:
                res = A.run(spec, log=print)
            except A.NotObservable as ex:
                failed.append(str(ex))
                print(f"{spec}: not observed, nothing sealed ({ex})", file=sys.stderr)
                continue
            if not A.observable(res):
                failed.append(f"{spec}: no call got a reply")
                print(f"{spec}: no call got a reply, nothing sealed", file=sys.stderr)
                continue
            e = A.seal_private(args.seal, res, args.recipient, args.store)
            print(f"{spec}: {res['summary']['calls_failed']} failed call(s); sealed at entry {e['index']} "
                  "(fingerprints only; results encrypted)")
        if failed:
            sys.exit(1)
        return True
    if cmd == "watch":
        found = A.new_models(_specs(args.patterns), A.measured(args.record), args.since)
        print(",".join(found))
        return True
    if cmd == "pending":
        done = A.measured(args.record)
        print(",".join(m for m in _specs(args.models) if m not in done))
        return True
    if cmd == "config":
        v = json.load(open(args.file)).get(args.field, "")
        print(",".join(v) if isinstance(v, list) else v)
        return True
    if cmd == "list":
        for index, at, c in A.sealed_runs(args.record):
            print(f"{index:4d}  {at}  {c['provider']}:{c['model']}  calls {c['calls']} (failed {c['calls_failed']})"
                  f"  results {c['results_sha256'][:16]}")
        return True
    if cmd == "verify":
        hit = A.verify(args.results, args.record)
        if hit is None:
            print("NOT SEALED: no authority run in this record has these exact bytes")
            sys.exit(1)
        print(f"SEALED: entry {hit['index']}, {hit['sealed_at']}, {hit['provider']}:{hit['model']}, battery "
              f"{hit['battery']} ({hit['battery_sha256'][:12]}). Check the record itself: "
              f"python contradish/seal_check.py {args.record}")
        return True
    print(__doc__)
    return True
