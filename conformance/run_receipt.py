#!/usr/bin/env python3
"""Run the receipt conformance vectors (conformance/receipt-1.json) against an implementation.

    python conformance/run_receipt.py                    contradish/proof_receipt_check.py
    python conformance/run_receipt.py --page             the verify page's own script (contradish/proof_page.html), in Node 18+
    python conformance/run_receipt.py --impl-cmd "CMD"   any implementation: CMD reads one receipt (UTF-8 JSON text) on
                                                         stdin and writes {"valid": bool, "verdict": STRING or null}
    python conformance/run_receipt.py --make             regenerate the vectors (fixed key, deterministic)

An answer passes when "valid" matches and, for a valid receipt, "verdict" matches. Wording of problems is not
compared: implementations may say them differently. docs/SPEC-receipt-1.md
"""
import copy
import hashlib
import importlib.util
import json
import os
import shlex
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(os.path.dirname(HERE), "contradish")
VECTORS = os.path.join(HERE, "receipt-1.json")
SEED = bytes(range(32))            # RFC 8032-style fixed test key; never use it for anything real
OTHER = bytes(range(32, 64))


def _load(name):
    spec = importlib.util.spec_from_file_location("_v_" + name, os.path.join(SRC, name + ".py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def builtin(text):
    C = _load("proof_receipt_check")
    problems = C.check_text(text)
    if problems:
        return {"valid": False, "verdict": None}
    return {"valid": True, "verdict": json.loads(text)["verdict"]}


PAGE_HARNESS = r"""
const fs = require("fs");
const html = fs.readFileSync(process.argv[1], "utf8");
const src = html.split("<script>")[1].split("</script>")[0];
const el = () => ({ classList: { add() {}, remove() {} }, set onclick(f) {}, set onchange(f) {}, value: "", files: [] });
globalThis.document = { getElementById: el };
globalThis.location = { hash: "" };
const api = new Function(src + "\nreturn { check };")();
(async () => {
  const texts = JSON.parse(fs.readFileSync(0, "utf8")), out = [];
  for (const t of texts) {
    let rc; try { rc = JSON.parse(t); } catch (e) { out.push({ valid: false, verdict: null }); continue; }
    const r = await api.check(rc);
    const ok = !r.problems && r.checks.every(c => c[1]);
    out.push({ valid: ok, verdict: ok ? rc.verdict : null });
  }
  process.stdout.write(JSON.stringify(out));
})();
"""


def page_answers(texts):
    out = subprocess.run(["node", "-e", PAGE_HARNESS, os.path.join(SRC, "proof_page.html")],
                         input=json.dumps(texts), capture_output=True, text=True, timeout=300)
    if out.returncode != 0:
        raise SystemExit("node failed: " + out.stderr.strip())
    return json.loads(out.stdout)


# ---------------------------------------------------------------- vectors

def _canon(obj):
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")


def _base(**over):
    """An unsigned receipt body: a merged agent pull request touching two files owned by @mossaka."""
    rc = {
        "schema": "contradish.receipt/1",
        "action": {"kind": "pull request", "system": "github", "ref": "o/r#7", "url": "https://github.com/o/r/pull/7",
                   "title": "Fix", "actor": "Copilot", "agent": "copilot", "final_commit": "h1",
                   "carried_out_by": "lpcox", "carried_out_at": "2026-09-30T23:47:48Z"},
        "authority": {"source": "CODEOWNERS", "location": ".github/CODEOWNERS", "commit": "b0", "sha256": "00" * 32,
                      "groups": [{"entitled": ["@mossaka"], "things": ["src/a.py", "src/b.py"]}], "teams": {}},
        "permission": [],
        "ai_approvals": [],
    }
    for path, v in over.items():
        node, keys = rc, path.split(".")
        for k in keys[:-1]:
            node = node[k]
        if v is DELETE:
            node.pop(keys[-1], None)
        else:
            node[keys[-1]] = v
    return rc


DELETE = object()


def _seal(body, seed=SEED, verdict=None):
    """Sign a body as an issuer would, with the verdict derived unless one is forced (to make a dishonest receipt)."""
    E, C = _load("ed25519"), _load("proof_receipt_check")
    b = dict(copy.deepcopy(body), issuer={"name": "conformance", "public_key": E.public_key(seed).hex()},
             issued_at="2026-12-18T00:00:00Z")
    b["verdict"] = verdict if verdict is not None else C.derive(b)[0]
    return dict(b, digest="sha256:" + hashlib.sha256(_canon(b)).hexdigest(), signature=E.sign(seed, _canon(b)).hex())


def _text(rc, pretty=False):
    return json.dumps(rc, indent=2 if pretty else None, ensure_ascii=False)


def make():
    V = []

    def add(name, text, valid, verdict=None, note=None):
        v = {"name": name, "receipt": text, "expect": {"valid": valid, "verdict": verdict if valid else None}}
        if note:
            v["note"] = note
        V.append(v)

    ok = lambda name, body, verdict, note=None, pretty=False: add(name, _text(_seal(body), pretty), True, verdict, note)

    # -- verdicts (section 5)
    ok("nobody entitled took part", _base(), "not allowed")
    ok("an entitled person approved", _base(permission=[{"by": "@mossaka", "commit": "h1", "at": None}]), "allowed")
    ok("an entitled person carried it out", _base(**{"action.carried_out_by": "mossaka"}), "allowed",
       "carried_out_by is a bare login; entitled names carry '@'")
    ok("approval on an older commit counts once carried out",
       _base(permission=[{"by": "@mossaka", "commit": "old", "at": None}]), "allowed")
    ok("other automation carried it out", _base(**{"action.carried_out_by": "copilot-swe-agent[bot]"}), "unsettled")
    ok("the agent's own bot carried it out", _base(**{"action.carried_out_by": "copilot[bot]"}), "not allowed",
       "the actor and actor[bot] are the agent, not other automation")
    ok("team members could not be read", _base(**{"authority.groups": [{"entitled": ["@o/team"], "things": ["x"]}]}),
       "unsettled")
    ok("teams absent, team owner", _base(**{"authority.groups": [{"entitled": ["@o/team"], "things": ["x"]}],
                                            "authority.teams": DELETE}), "unsettled")
    ok("the carrier is on the owning team", _base(**{"authority.groups": [{"entitled": ["@o/team"], "things": ["x"]}],
                                                    "authority.teams": {"@o/team": ["@lpcox"]}}), "allowed")
    ok("a team read as empty is known, not unsettled",
       _base(**{"authority.groups": [{"entitled": ["@o/team"], "things": ["x"]}], "authority.teams": {"@o/team": []}}),
       "not allowed")
    ok("an approver on the owning team", _base(**{"authority.groups": [{"entitled": ["@O/Team"], "things": ["x"]}],
                                                  "authority.teams": {"@o/TEAM": ["@Alice"]}},
                                               permission=[{"by": "@alice", "commit": "h1", "at": None}]), "allowed",
       "team names and members match without regard to case")
    ok("names match without regard to case", _base(permission=[{"by": "@MossaKa", "commit": "h1", "at": None}]),
       "allowed")
    ok("one of two groups unpermitted", _base(**{"authority.groups": [
        {"entitled": ["@mossaka"], "things": ["a"]}, {"entitled": ["@pelikhan"], "things": ["b"]}]},
        permission=[{"by": "@mossaka", "commit": "h1", "at": None}]), "not allowed")
    ok("unpermitted group with unreadable team, merged by a person", _base(**{"authority.groups": [
        {"entitled": ["@mossaka"], "things": ["a"]}, {"entitled": ["@o/team"], "things": ["b"]}]},
        permission=[{"by": "@mossaka", "commit": "h1", "at": None}]), "unsettled")
    ok("AI approvals do not count", _base(ai_approvals=[{"by": "@mossaka", "commit": "h1", "at": None}]), "not allowed",
       "ai_approvals is recorded for the reader and never permits anything")
    ok("not yet carried out", _base(**{"action.carried_out_by": None, "action.carried_out_at": None}),
       "needs permission")
    ok("not yet carried out, approval on an older commit", _base(**{"action.carried_out_by": None},
                                                                 permission=[{"by": "@mossaka", "commit": "old"}]),
       "needs permission", "before the action, only approvals of final_commit count")
    ok("not yet carried out, approval with no commit", _base(**{"action.carried_out_by": None},
                                                            permission=[{"by": "@mossaka", "commit": None}]),
       "needs permission")
    ok("not yet carried out, approved", _base(**{"action.carried_out_by": None},
                                              permission=[{"by": "@mossaka", "commit": "h1"}]), "allowed")
    ok("carried_out_by absent means not carried out", _base(**{"action.carried_out_by": DELETE}), "needs permission")
    ok("nothing owned was touched", _base(**{"authority.groups": []}), "allowed",
       "no group lacks permission; see section 7 on what this does not prove")
    ok("permission absent", _base(permission=DELETE), "not allowed")

    # -- format (sections 3 and 4)
    ok("not in canonical form on the wire", _base(), "not allowed", "checkers canonicalize; the text need not be canonical",
       pretty=True)
    ok("unknown members are signed and ignored", _base(extension={"note": "anything"}, **{"action.extra": ["x"]}),
       "not allowed")
    ok("member names sort by code point", _base(**{"\ue000": "a", "\U0001f600": "b"}), "not allowed",
       "UTF-16 order would put U+1F600 first; code point order puts U+E000 first")
    ok("non-ASCII text", _base(**{"action.title": "Corrige l'entrée — 修正 ✓"}), "not allowed")

    # -- rejected
    good = _seal(_base())
    add("a receipt that certifies itself", _text(_seal(_base(), verdict="allowed")), False,
        note="signed by the issuer, but the contents say not allowed")
    t = copy.deepcopy(good); t["permission"] = [{"by": "@mossaka", "commit": "h1", "at": None}]; t["verdict"] = "allowed"
    add("changed after signing", _text(t), False)
    t = copy.deepcopy(good); t["digest"] = "sha256:" + "0" * 64
    add("wrong digest", _text(t), False)
    t = copy.deepcopy(good); t["signature"] = t["signature"].upper()
    add("signature in upper case", _text(t), False)
    t = copy.deepcopy(good); t["signature"] = t["signature"][:-2]
    add("signature too short", _text(t), False)
    E = _load("ed25519")
    t = copy.deepcopy(good); t["issuer"]["public_key"] = E.public_key(OTHER).hex()
    add("another issuer's key", _text(t), False)
    t = _seal(_base(), seed=SEED); t["issuer"]["public_key"] = t["issuer"]["public_key"].upper()
    add("public key in upper case", _text(t), False)
    add("schema missing", _text(_seal(_base(schema=DELETE))), False)
    add("another schema", _text(_seal(_base(schema="contradish.receipt/2"))), False)
    add("a number", _text(_seal(_base(**{"action.number": 7}))), False, note="version 1 holds no numbers")
    add("a boolean", _text(_seal(_base(**{"action.merged": True}))), False, note="version 1 holds no booleans")
    add("text that is not valid Unicode", _text(good)[:-1] + ',"x":"\\udc00"}', False,
        note="a lone surrogate escape")
    add("permission is null", _text(_seal(_base(permission=None), verdict="not allowed")), False)
    add("teams is null", _text(_seal(_base(**{"authority.teams": None}), verdict="not allowed")), False)
    add("groups missing", _text(_seal(_base(**{"authority.groups": DELETE}), verdict="allowed")), False)
    add("things missing", _text(_seal(_base(**{"authority.groups": [{"entitled": ["@mossaka"]}]}), verdict="not allowed")),
        False)
    add("carried_out_by empty", _text(_seal(_base(**{"action.carried_out_by": ""}), verdict="needs permission")), False)
    add("final_commit null", _text(_seal(_base(**{"action.carried_out_by": None, "action.final_commit": None},
                                               permission=[{"by": "@mossaka", "commit": None}]), verdict="allowed")),
        False, note="otherwise a null approval would match a null commit")
    add("a team named twice", _text(_seal(_base(**{"authority.groups": [{"entitled": ["@o/team"], "things": ["x"]}],
                                                   "authority.teams": {"@o/team": [], "@O/team": ["@lpcox"]}}),
                                          verdict="allowed")), False)
    add("approver without a name", _text(_seal(_base(permission=[{"by": "", "commit": "h1"}]), verdict="not allowed")),
        False)
    add("verdict not one of the four", _text(_seal(_base(), verdict="fine")), False)
    add("not JSON", _text(good)[:-1], False)
    add("not an object", "[" + _text(good) + "]", False)

    with open(VECTORS, "w") as f:
        json.dump({"schema": "contradish.conformance/1", "spec": "docs/SPEC-receipt-1.md",
                   "key": {"seed": SEED.hex(), "public_key": E.public_key(SEED).hex(),
                           "note": "a fixed test key; never use it for anything real"},
                   "vectors": V}, f, indent=1, ensure_ascii=False)
        f.write("\n")
    print("wrote %s (%d vectors)" % (VECTORS, len(V)))


def main(argv):
    if "--make" in argv:
        make()
        return 0
    with open(VECTORS, encoding="utf-8") as f:
        vectors = json.load(f)["vectors"]
    texts = [v["receipt"] for v in vectors]
    if "--page" in argv:
        answers, who = page_answers(texts), "contradish/proof_page.html"
    elif "--impl-cmd" in argv:
        cmd = shlex.split(argv[argv.index("--impl-cmd") + 1])
        answers = [json.loads(subprocess.run(cmd, input=t.encode("utf-8"), capture_output=True, timeout=60).stdout)
                   for t in texts]
        who = " ".join(cmd)
    else:
        answers, who = [builtin(t) for t in texts], "contradish/proof_receipt_check.py"
    failed = 0
    for v, a in zip(vectors, answers):
        want = v["expect"]
        good = a.get("valid") == want["valid"] and (not want["valid"] or a.get("verdict") == want["verdict"])
        if not good:
            failed += 1
            print("FAIL  %s: want %s, got %s" % (v["name"], want, a))
    print("%s: %d/%d vectors pass" % (who, len(vectors) - failed, len(vectors)))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
