"""The 24 December governance scenarios (stx/b2_tuf.json) on the fixed register, side by side with python-tuf."""
import json, os, sys, tempfile
sys.path.insert(0, "/home/claude/study/fx")
from contradish import act_register as R, ed25519 as ED, kernel as KN
td = tempfile.mkdtemp()
k = {n: os.path.join(td, n + ".key") for n in ("op", "k1", "k2", "k3", "k4", "cfo", "cfo2", "x")}
pub = {n: R.keygen(p) for n, p in k.items()}
def utt(uid, key, v, at, by="cfo"):
    c = {"from": by, "rule": "limit", "value": v}
    s = ED.sign(R._seed(key), KN.canon({"schema": "contradish.act_signature/1", "content": c, "channel": "policy system",
                                         "at": at}).encode()).hex()
    return {"id": uid, "content": c, "envelope": {"channel": "policy system", "sender": None, "at": at, "signature": s}}
con = {"channels": {"policy system": {"attests": False}},
       "components": {"limit": {"initial": 5000, "kind": "rule", "owners": ["cfo"], "procedure": ["policy system"]}},
       "keys": {"cfo": pub["cfo"], "a1": pub["k1"], "a2": pub["k2"], "a3": pub["k3"]},
       "amendment": {"by": ["a1", "a2", "a3"], "threshold": 2}}
d = os.path.join(td, "reg"); R.init(d, con, k["op"], recorded_at="2026-12-10T00:00:00Z")
def amend(ch, signers, when):
    b = R.amendment_body(d, "am-" + when, ch, when[:10])
    try:
        R.amend(d, k["op"], ch, [R.approve(b, w, k[kk]) for w, kk in signers], aid="am-" + when, at=when[:10],
                recorded_at=when + "T00:00:00Z"); return True
    except PermissionError as e: return "refused (" + str(e)[:80] + ")"
def sub(u, when): return R.submit(d, k["op"], u, recorded_at=when + "T00:00:00Z", today="2026-12-20")["reading"]["counts"]
out = {}
out["owner's act verifies under the delegation"] = sub(utt("u1", k["cfo"], 8000, "2026-12-11"), "2026-12-11")
out["impersonator's act verifies"] = sub(utt("u2", k["x"], 1, "2026-12-11"), "2026-12-11")
out["one stolen key (k1) plus attacker key forges a new procedure"] = amend(
    {"keys": {"a4": pub["x"]}, "amendment": {"by": ["a1", "a4"], "threshold": 1}}, [("a1", "k1"), ("a4", "x")], "2026-12-12")
out["rotation of the amendment keys (drop k1, add k4) accepted under old and new thresholds"] = amend(
    {"keys": {"a1": None, "a4": pub["k4"]}, "amendment": {"by": ["a2", "a3", "a4"], "threshold": 2}},
    [("a2", "k2"), ("a3", "k3"), ("a4", "k4")], "2026-12-13")
out["owner key rotation (old key lost)"] = amend({"keys": {"cfo": pub["cfo2"]}}, [("a2", "k2"), ("a4", "k4")], "2026-12-14")
out["after owner key rotation: new key, old key"] = (sub(utt("u3", k["cfo2"], 9000, "2026-12-15"), "2026-12-15"),
                                                     sub(utt("u4", k["cfo"], 2, "2026-12-15"), "2026-12-15"))
out["after the owner's key is revoked"] = (amend({"keys": {"cfo": None}}, [("a2", "k2"), ("a3", "k3")], "2026-12-16"),
                                           sub(utt("u5", k["cfo2"], 3, "2026-12-17"), "2026-12-17"))
out["verify"] = R.verify(d)
import subprocess
r = subprocess.run([sys.executable, "/home/claude/study/fx/contradish/act_register_check.py", d, "--today", "2026-12-20"],
                   capture_output=True, text=True)
out["independent checker"] = r.stdout.splitlines()[0] if r.stdout else r.stderr[-200:]
out["state"] = R.certify(d, "2026-12-20")["state"]["limit"]
tuf = json.load(open("/home/claude/confidential/stx/b2_tuf.json"))
json.dump({"register_fixed": out, "python_tuf_24dec": tuf}, open("b2_fixed_vs_tuf.json", "w"), indent=1, default=str)
print(json.dumps(out, indent=1, default=str))
