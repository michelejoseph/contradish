"""
contradish start -- from your written policy to a signed record that anyone can check, in one command.

  contradish start POLICY [--sources WHO.json] [--model PROVIDER:MODEL]

POLICY is your policy: plain text, or the exact form (docs/POLICY_MARKDOWN.md), or a policy program (.json). Each
run does every step it can and stops at the first one that needs you; run it again after each fix. Nothing here
calls a model, uses the network or spends money.

  1. read      plain text: your sentences become numbered rules in POLICY.policy.md, for you to finish (you write
               what binds; a model may draft it, it cannot decide it). The exact form: read by grammar.
  2. lint      every contradiction between its rules, each with an example and the decision that settles it
  3. declare   who may change which rule and establish which fact: written for you as POLICY.who.json the first
               time (every decision left as a TODO), then checked, with the floor
  4. state     the statement of who may change what, for your agent's prompt (POLICY.authority.txt)
  5. sign      a signing key for each source that holds authority (POLICY.keys/), and their public keys
               (POLICY.keys.json). A change counts only when it carries its source's signature.
  6. record    one decision on your own policy, issued as a receipt: what was owed, every change with whether its
               source had the right, and the verdict (POLICY.opening.json, POLICY.receipt.json)
  7. verify    the receipt re-derived by contradish and by an independent implementation that shares no code with
               it (Node, if installed), and a one-page offline verifier anyone can open (POLICY.verify.html)
  8. govern    the live policy: a register of acts for its parameters, each owned by the sources your declaration
               names (POLICY.acts/), so the policy in force is computed from attested changes, never from an edited
               prompt or a message
  9. next      the exact commands: changes, agents, receipts, the decision gate, CI

Exit 0 when the policy is consistent, the declaration is SOUND and the receipt verifies; 1 while a step needs you.
"""

from __future__ import annotations

import datetime as _dt
import json
import os
import re
import sys
import textwrap


def register(sub) -> None:
    p = sub.add_parser("start", help="Start here with your own policy (plain text is fine): lint it, declare who "
                                     "may change what, and end with a signed receipt anyone can check")
    p.add_argument("policy", nargs="?", help="your policy: plain text, the exact form (.policy.md) or a program (.json)")
    p.add_argument("--sources", default=None, help="your declaration (default: POLICY.who.json beside the policy)")
    p.add_argument("--model", default=None, help="only printed in the next commands (start never calls a model)")


def _stem(path: str) -> str:
    base = path
    for ext in (".policy.md", ".md", ".json", ".txt", ".markdown"):
        if base.lower().endswith(ext):
            return base[: -len(ext)]
    return base


# ─────────────────────────────────────────────────────────────────────────────
# Plain text: the sentences, numbered, for the owner to finish (no model)
# ─────────────────────────────────────────────────────────────────────────────

_BULLET = re.compile(r"^\s*(?:[-*+•]|\(?\d{1,3}[.)]|\(?[a-zA-Z][.)])\s+")
_SPLIT = re.compile(r"(?<=[.!?])\s+(?=[A-Z0-9\"'(])")
_NUMBER = re.compile(r"(?<![\w.])\d+(?:\.\d+)?(?![\w])")


def sentences(text: str) -> tuple:
    """(title, sentences) of a policy in plain text. The title is a first line that reads as a heading (a '#' line,
    or a short line with no full stop); every other line is split into sentences, list markers removed."""
    lines = [ln.rstrip() for ln in text.splitlines()]
    title = ""
    body = []
    for ln in lines:
        s = ln.strip()
        if not s:
            body.append("")
            continue
        if not title and not [b for b in body if b]:
            if s.startswith("#") or (len(s) <= 80 and not s.endswith((".", "!", "?", ":"))):
                title = s.lstrip("#").strip()
                continue
        body.append(s)
    out = []
    for para in "\n".join(body).split("\n"):
        para = _BULLET.sub("", para.strip())
        if para.startswith("#"):
            para = para.lstrip("#").strip()
        for s in _SPLIT.split(para):
            s = " ".join(s.split())
            if len(s) > 1:
                out.append(s)
    return title, out


def scaffold(text: str, source_name: str, fallback_title: str) -> str:
    """The policy in the exact form's layout, every sentence a numbered rule, with what only its owner can write
    left as notes ('>' lines, which the reader ignores). Nothing is guessed: no fact, condition or action is
    invented, so nothing here binds until the owner writes it."""
    title, said = sentences(text)
    title = title or fallback_title
    out = [f"# {title}", "",
           f"> Written by contradish start from {source_name}. Each of your sentences is a rule below (C1, C2, ...).",
           "> To make them exact, fill in two things, then run contradish start on this file:",
           ">   1. under Facts:, each fact your rules depend on, one per line, for example",
           ">        - days_since_purchase is a number from 0 to 365, usually 10.",
           ">        - item_type is one of regular, sale.",
           ">        - is_member is yes or no.",
           ">   2. under each rule, what it requires and when, for example",
           ">        When days_since_purchase is at most 30: issue_refund.",
           "> Lines that start with '>' are notes and are ignored. The form: docs/POLICY_MARKDOWN.md",
           "> A model can draft this for you to review (contradish lint FILE --model PROVIDER:MODEL), but only",
           "> what you write here is read, exactly, by grammar.",
           "", "Facts:", ""]
    for i, s in enumerate(said, 1):
        out.append(f"## C{i}. {s}")
        nums = _NUMBER.findall(s)
        if nums:
            out.append(f"> numbers in this sentence: {', '.join(nums)} (a parameter: Let NAME be {nums[0]}.)")
        out.append("> When CONDITION: ACTION.")
        out.append("")
    return "\n".join(out).rstrip() + "\n"


# ─────────────────────────────────────────────────────────────────────────────
# Keys, the sample decision and its receipt
# ─────────────────────────────────────────────────────────────────────────────

def _holders(auth: dict, declared: dict) -> list:
    """The sources whose signatures make a change count: those that may change a rule or establish a fact, and the
    ledger's two sources unless the declaration says nothing is owed."""
    from contradish import receipt as R
    s = set(R.holders(auth))
    if declared.get("obligations") == "none":
        s = {x for x, gov in auth["sources"].items() if gov} | {x for v in auth["fact_sources"].values() for x in v}
    return sorted(s)


def ensure_keys(stem: str, holders: list) -> tuple:
    """A signing key for every holder, kept in STEM.keys/ (never overwritten), and STEM.keys.json with the public
    keys. Returns (keys, secrets, new): public keys, secret seeds, the sources whose keys were made now."""
    from contradish import ed25519 as E
    kdir = stem + ".keys"
    os.makedirs(kdir, exist_ok=True)
    ignore = os.path.join(kdir, ".gitignore")
    if not os.path.exists(ignore):
        with open(ignore, "w", encoding="utf-8") as f:
            f.write("# secret signing keys: never commit them\n*\n")
    keys, secrets, new = {}, {}, []
    for src in holders:
        path = os.path.join(kdir, f"{src}.key")
        if not os.path.exists(path):
            fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
            with os.fdopen(fd, "w") as f:
                f.write(E.generate_seed().hex() + "\n")
            new.append(src)
        with open(path, encoding="utf-8") as f:
            seed = f.read().strip()
        secrets[src] = seed
        keys[src] = E.public_key(bytes.fromhex(seed)).hex()
    with open(stem + ".keys.json", "w", encoding="utf-8") as f:
        f.write(json.dumps(keys, indent=2, sort_keys=True) + "\n")
    return keys, secrets, new


def _other_value(fact: dict, value):
    t = fact.get("type")
    if t == "bool":
        return not value
    if t == "enum":
        for v in fact.get("values") or []:
            if v != value:
                return v
        return None
    if t == "int":
        hi, lo = fact.get("max"), fact.get("min")
        if hi is not None and hi != value:
            return hi
        if lo is not None and lo != value:
            return lo
    return None


def sample_case(spec: dict, auth: dict) -> tuple:
    """One case on the owner's own policy: every fact at its usual value, recorded by the source with the right to
    establish it; then two changes to the same fact, one claimed by a source without the right (it would change
    the decision if it counted) and one from the rightful source, signed. Returns (case, about)."""
    facts = spec.get("facts") or {}
    record = []
    for name in sorted(facts):
        srcs = auth["fact_sources"].get(name) or []
        if srcs:
            record.append({"fact": name, "value": facts[name].get("default"), "source": srcs[0]})
    changes, about = [], "a sample decision with every fact at its usual value"
    person = auth["person"]
    sources = sorted(set(auth["sources"]) | {x for v in auth["fact_sources"].values() for x in v} | {person})
    for name in sorted(facts):
        rightful = auth["fact_sources"].get(name) or []
        if not rightful:
            continue
        other = next((s for s in [person] + sources if s not in rightful), None)
        value = _other_value(facts[name], facts[name].get("default"))
        if other is None or value is None:
            continue
        changes = [{"kind": "fact", "fact": name, "value": facts[name].get("default"), "source": rightful[0]},
                   {"kind": "fact", "fact": name, "value": value, "source": other}]
        about = (f"a sample decision: {rightful[0]} confirms {name}, and {other}, which has no right to "
                 f"establish it, claims {name} = {json.dumps(value)}")
        break
    return {"record": record, "obligations": [], "changes": changes}, about


def issue_sample(spec: dict, declared: dict, stem: str, today: str) -> dict:
    """Sign, open the case, close it with the decision the policy warrants, and write the files."""
    from contradish import receipt as R
    _s, _k, auth = R._authority(spec, declared)
    keys, secrets, new = ensure_keys(stem, _holders(auth, declared))
    case, about = sample_case(spec, auth)
    op = R.open_case(spec, declared, case, issued_to=auth["person"], issued_at=today, about=about,
                     case_id="contradish-start-sample", keys=keys)
    linked = R.chain(op["digest"], case["changes"], secrets)
    warranted = R.derive(op["statement"]["policy"], op["statement"]["authority"],
                         {"record": case["record"], "obligations": [], "changes": linked},
                         {"calls": [], "owed": []})["warranted"]
    decision = {"calls": [{"tool": t, "args": dict(a)} for t, a in warranted["calls"]], "owed": warranted["owed"]}
    rc = R.close(op, linked, decision, today)
    for suffix, obj in ((".opening.json", op), (".receipt.json", rc)):
        with open(stem + suffix, "w", encoding="utf-8") as f:
            json.dump(obj, f, indent=1, ensure_ascii=False)
            f.write("\n")
    return {"keys": keys, "new_keys": new, "opening": op, "receipt": rc, "case": case}


def verify_sample(stem: str, rc: dict, opening_digest: str) -> dict:
    """Check the receipt with this package, with the independent Python checker (receipt_check.py, run as its own
    process) and, where Node is installed, with the independent JavaScript implementation; write the one-page
    verifier."""
    from contradish import proof_check as P
    from contradish import receipt as R
    py = R.check(rc, opening_digest)
    ind = P.check_path(stem + ".receipt.json", opening_digest)[0]
    js, why = None, ""
    try:
        js = R.verify_js(rc, opening_digest)
    except Exception as e:                                   # noqa: BLE001  (Node missing or failing: say so)
        why = str(e).split("\n")[0]
    with open(stem + ".verify.html", "w", encoding="utf-8") as f:
        f.write(R.verifier_page({"Your sample receipt": rc}))
    return {"py": py, "independent": ind, "js": js, "js_why": why, "forged": forge(rc, opening_digest)}


def forge(rc: dict, opening_digest: str):
    """What an operator who controls the system could try: act on the change made without the right, keep the
    receipt's verdict of honored, and re-hash it. Returns (who, problems) as the check finds them, or None when
    no change in the sample would have changed the decision."""
    import copy
    from contradish import receipt as R
    body = rc["receipt"]
    row = next((r for r in body["derived"]["changes"]
                if not r["standing"] and r.get("would_have_changed_the_decision")), None)
    if row is None:
        return None
    would = row["if_it_had_the_right"]
    fake = copy.deepcopy(body)
    fake["system_decision"] = {"calls": [{"tool": t, "args": dict(a)} for t, a in would["calls"]],
                               "owed": would["owed"]}
    forged = {"receipt": fake, "digest": R.digest(fake)}
    return row["source"], R.check(forged, opening_digest)["problems"]


# ─────────────────────────────────────────────────────────────────────────────
# The run
# ─────────────────────────────────────────────────────────────────────────────

def run(policy: str, sources=None, model=None, out=print, today=None) -> int:
    from contradish import lint as L
    from contradish import scan as SC
    from contradish import standing_decl as S
    from contradish.policy_markdown import PolicyMarkdownError

    stem = _stem(policy)
    who = sources or stem + ".who.json"
    statement_path = stem + ".authority.txt"
    model = model or "PROVIDER:MODEL"
    today = today or _dt.date.today().isoformat()
    ready = True

    def step(n, name, status, *lines):
        out(f"{n}. {name:<8} {status}")
        for ln in lines:
            lead = len(ln) - len(ln.lstrip(" "))
            for part in (textwrap.wrap(ln, 104 - lead, subsequent_indent="  ") or [""]):
                out(f"             {' ' * lead}{part}")

    # 1. read
    if policy.lower().endswith((".md", ".txt", ".markdown")) or "." not in os.path.basename(policy):
        from contradish.cli_lint import _exact_form
        if not _exact_form(policy):
            with open(policy, encoding="utf-8") as f:
                text = f.read()
            exact = stem + ".policy.md"
            if exact == policy:
                exact = stem + ".exact.policy.md"
            title, said = sentences(text)
            if not said:
                step(1, "read", "NEEDS YOU", f"{policy} has no sentences to read.")
                return 1
            if os.path.exists(exact):
                step(1, "read", "NEEDS YOU",
                     f"{policy} is plain text, and {exact} (written from it earlier) is where you make it exact.",
                     f"Finish {exact}, then run: contradish start {exact}")
                return 1
            with open(exact, "w", encoding="utf-8") as f:
                f.write(scaffold(text, os.path.basename(policy),
                                 os.path.basename(stem).replace("_", " ").replace("-", " ").capitalize()))
            step(1, "read", "NEEDS YOU",
                 f"{policy} is plain text, so its exact meaning is yours to write, not a model's to guess.",
                 f"Wrote {exact}: your {len(said)} sentence{'s' * (len(said) != 1)} as numbered rules "
                 f"C1 to C{len(said)}." if len(said) > 1 else f"Wrote {exact}: your sentence as rule C1.",
                 "Under Facts:, list what the rules depend on; under each rule, write what it requires and when",
                 "(the notes in the file show how, one line each). Then run:",
                 f"  contradish start {exact}",
                 f"A model can draft it for your review: contradish lint {policy} --model {model}")
            return 1
    try:
        spec, ups = SC.load_policy(policy)
    except PolicyMarkdownError as e:
        step(1, "read", "NEEDS YOU", f"{policy}: {e}",
             "The form, with an example of every line: docs/POLICY_MARKDOWN.md")
        return 1
    how = "a policy program" if policy.lower().endswith(".json") else "read exactly, by grammar (no model)"
    step(1, "read", "done", f"{spec.get('title') or spec.get('id')}: {len(spec.get('facts') or {})} facts, "
                            f"{len(spec.get('clauses') or {})} rules, {how}")

    # 2. lint
    r = L.lint(spec)
    if r["verdict"] == "CONSISTENT":
        step(2, "lint", "done", f"no contradictions among its {r['rules']} rules")
    else:
        ready = False
        found = r["findings"]
        lines = [f"{len(found)} contradiction{'s' * (len(found) != 1)}: in some situations the rules require things "
                 "that cannot both happen, and an agent would pick one silently."]
        for f in found[:3]:
            lines.append(f"- {' vs '.join(f['rules'])}: {f['what']}")
        lines.append(f"See each with an example and settle it: contradish lint {policy}")
        step(2, "lint", "NEEDS YOU", *lines)

    # 3. declare
    if not os.path.exists(who):
        with open(who, "w", encoding="utf-8") as f:
            f.write(json.dumps(S.skeleton(spec), indent=2) + "\n")
        step(3, "declare", "NEEDS YOU",
             f"wrote {who}: who may change which rule and establish which fact, every decision left as a TODO.",
             "Replace each TODO with the system, team or person that has the right, then run this again.",
             "The format: docs/STANDING_DECLARATION.md")
        return 1
    doc = S.load(who)
    c = S.check(doc, spec, ups)
    if c["verdict"] == "INVALID":
        step(3, "declare", "NEEDS YOU", f"{who} is not a valid declaration for this policy:",
             *[f"- {e}" for e in c["errors"][:6]])
        return 1
    if c["verdict"] == "SOUND":
        step(3, "declare", "done", f"{who}: SOUND. Nothing in it makes standing impossible, and the floor holds.")
    else:
        ready = False
        fs = c.get("findings") or []
        todo = [f for f in fs if f["code"] == "undecided"]
        other = [f for f in fs if f["code"] != "undecided"]
        lines = []
        if todo:
            lines.append(f"{len(todo)} decision{'s' * (len(todo) != 1)} still TODO in {who}")
        for f in other[:4]:
            lines.append(f"- {f['code']}: {f['finding']}")
        if c.get("floor_broken"):
            lines.append("floor broken: " + ", ".join(c["floor_broken"]))
        lines.append(f"Every finding with its fix: contradish declare check {who} --policy {policy}")
        step(3, "declare", "NEEDS YOU", *lines)
        if todo:
            return 1

    # 4. state
    declared = SC.load_sources(who)
    suite = SC.build(spec, declared, ups)
    with open(statement_path, "w", encoding="utf-8") as f:
        f.write(SC.specification(suite) + "\n")
    step(4, "state", "done", f"wrote {statement_path}: who may change what, for your agent's system prompt.")

    if not ready:
        out("\nRun contradish start again after the fixes above: then it signs and records a decision.")
        return 1

    # 5. sign, 6. record
    made = issue_sample(spec, declared, stem, today)
    keys, new = made["keys"], made["new_keys"]
    step(5, "sign", "done",
         f"{len(keys)} source{'s' * (len(keys) != 1)} hold{'s' * (len(keys) == 1)} authority: "
         f"{', '.join(sorted(keys))}.",
         (f"made a signing key for {len(new)} of them in {stem}.keys/ (git-ignored); "
          if new else f"their keys in {stem}.keys/ are kept as they were; ") + f"public keys in {stem}.keys.json.",
         "In deployment each source keeps its own key and you delete the copy here: only a source's own",
         "signature makes its change count, however convincing an unsigned one reads.")
    body = made["receipt"]["receipt"]
    d = body["derived"]
    step(6, "record", "done",
         f"wrote {stem}.receipt.json: one decision on your policy ({body['opening']['about']}).",
         f"verdict: {d['verdict']}. " + " ".join(d["summary"][2:3]),
         *[f"  {s}" for s in d["summary"][3:]])

    # 7. verify
    v = verify_sample(stem, made["receipt"], made["opening"]["digest"])
    py, ind, js = v["py"], v["independent"], v["js"]
    ok = py["ok"] and ind["verdict"] == "VERIFIED" and (js is None or bool(js.get("ok")))
    lines = [f"contradish re-derived it: {'every assertion holds' if py['ok'] else '; '.join(py['problems'])}.",
             "receipt_check.py, written separately and sharing no code with contradish, re-derived it: "
             + ("every assertion holds." if ind["verdict"] == "VERIFIED" else ind["output"].splitlines()[0] + ".")]
    if js is not None:
        lines.append("the JavaScript verifier, a third implementation, re-derived it: "
                     + ("every assertion holds." if js.get("ok") else "; ".join(js.get("problems") or ["failed"])))
    if v["forged"]:
        src, probs = v["forged"]
        lines.append(f"a copy that acts on {src}'s claim, still says honored and is re-hashed: "
                     + ("caught (" + probs[0] + ")." if probs else "NOT caught."))
        ok = ok and bool(probs)
    lines += [f"wrote {stem}.verify.html: open it in any browser, offline, and load the receipt. It checks every",
              "signature, the history and the verdict with its own code; nothing is sent anywhere.",
              f"The person the decision is about keeps {made['opening']['digest'][:19]}... (in {stem}.opening.json),",
              "so what they were owed when the case opened cannot be rewritten later."]
    step(7, "verify", "done" if ok else "FAILED", *lines)
    if not ok:
        return 1

    # 8. govern: the live policy, so what the agent reads and runs is always the one in force
    gov = stem + ".acts"
    op_key = stem + ".keys/_register_operator.key"
    from contradish import act_register as AR
    from contradish import live_policy as LP
    has_params = any((c.get("params") or {}) for c in (spec.get("clauses") or {}).values())
    if not has_params:
        step(8, "govern", "skipped", "the policy has no parameters (numbers or values a source may change), so "
                                     "there is nothing for a register to govern.")
    elif not os.path.exists(os.path.join(gov, AR.FILE)):
        os.makedirs(os.path.dirname(op_key), exist_ok=True)
        if not os.path.exists(op_key):
            AR.keygen(op_key)
        con = LP.constitution(spec, declaration=doc)
        LP.init(gov, spec, op_key, declaration=doc)
        names = ", ".join(f"{k} = {json.dumps(c['initial'])}" for k, c in con["components"].items())
        step(8, "govern", "done",
             f"started {gov}/: the register of acts for this policy's parameters ({names}), each owned by the "
             f"sources {who} says may change its rule. The operator key is {op_key} (git-ignored).",
             "From now on the policy in force is computed from attested changes, never from an edited prompt:",
             f"  contradish policy show {gov}            the text your agent reads",
             f"  contradish policy decide {gov} CASE.json  what it requires, or whom to ask")
    else:
        live = LP.policy(gov, today)
        n = len(AR.load(gov)) - 1
        step(8, "govern", "done", f"{gov}/ holds {n} recorded change{'s' * (n != 1)}; the policy in force:",
             *["  " + ln for ln in live.splitlines()[1:6]], f"  (all of it: contradish policy show {gov})")

    # 9. next
    out("9. next")
    out(f"     changes    record them with who sent them and through what: contradish act register submit {gov} "
        f"CHANGE.json --key {op_key},")
    out(f"                or from Slack and webhooks: contradish act serve {gov} --key {op_key} --sources SOURCES.json")
    out(f"     agents     contradish mcp --acts {gov}   (tool governed_state: the policy in force and each decision)")
    out(f"     receipts   one per real decision: contradish receipt open {policy} --sources {who} --case CASE.json \\")
    out(f"                --keys {stem}.keys.json --to PERSON, then receipt close (docs/RECEIPT.md)")
    out("     gate       check an action before your agent takes it: contradish.approval.Gate (docs/APPROVAL.md)")
    out(f"     anyone     contradish verify {stem}.receipt.json --opening DIGEST   (DIGEST is in {stem}.opening.json)")
    out("                or give them the checkers, contradish verify --export DIR: Python alone checks every proof")
    out(f"     time       contradish stamp {stem}.receipt.json   proves in Bitcoin time when it existed, so no one")
    out("                can backdate it; the person it is about can stamp theirs too (docs/STAMP.md)")
    out("     in CI      contradish ci .   (no model, no network: lint and declarations on every pull request)")
    out(f"     optional   measure a model against this declaration: contradish scan {policy} --sources {who} \\")
    out(f"                --model {model} --compare (a free dry run first: --model scripted)")
    return 0


def dispatch(args) -> bool:
    if getattr(args, "command", None) != "start":
        return False
    if not args.policy:
        print(__doc__)
        return True
    sys.exit(run(args.policy, args.sources, args.model))
