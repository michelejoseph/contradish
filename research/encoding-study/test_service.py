"""End-to-end test of the study service over HTTP, in-process. Standard library only.

    python3 -I test_service.py        # -> results/service_test.txt; exits non-zero on any failure

Generates example plans in a temporary folder, starts the service with an injectable clock, and checks every path a
participant (or anyone else) can take.
"""
import datetime
import json
import os
import subprocess
import sys
import tempfile
import threading
import urllib.error
import urllib.request
from http.server import ThreadingHTTPServer

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import allocate  # noqa: E402

OUT, FAILS = [], []


def check(name, cond, detail=""):
    OUT.append("%s %s%s" % ("PASS" if cond else "FAIL", name, (" (%s)" % detail) if detail else ""))
    if not cond:
        FAILS.append(name)


def main():
    tmp = tempfile.mkdtemp(prefix="svc_")
    subprocess.run([sys.executable, "-I", os.path.join(HERE, "generate.py"), "--out", tmp + "/plans", "--n", "8",
                    "--example"], check=True, capture_output=True)
    lst = allocate.make_list("service-test-list-seed-0123456789abcdef", 600)
    clock = {"today": datetime.date(2027, 3, 1)}
    t0 = datetime.datetime(2027, 3, 1, 12, tzinfo=datetime.timezone.utc)
    clock["now"] = t0
    H = allocate.make_handler(tmp + "/plans", lst, tmp + "/data", today=lambda: clock["today"],
                              now=lambda: clock["now"])
    srv = ThreadingHTTPServer(("127.0.0.1", 0), H)
    port = srv.server_address[1]
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    U = "http://127.0.0.1:%d" % port

    def get(path):
        try:
            r = urllib.request.urlopen(U + path)
            ct = r.headers.get("Content-Type", "")
            return r.status, (json.loads(r.read()) if "json" in ct else r.read())
        except urllib.error.HTTPError as e:
            return e.code, json.loads(e.read() or b"{}")

    def post(path, obj=None, raw=None):
        data = raw if raw is not None else json.dumps(obj).encode()
        req = urllib.request.Request(U + path, data=data, headers={"Content-Type": "application/json"})
        try:
            r = urllib.request.urlopen(req)
            return r.status, json.loads(r.read())
        except urllib.error.HTTPError as e:
            return e.code, json.loads(e.read() or b"{}")
        except urllib.error.URLError:
            return 0, {"error": "connection closed by the service"}

    idx = json.load(open(tmp + "/plans/keys/TOKEN_INDEX.json"))
    key = json.load(open(tmp + "/plans/keys/P0001_A.json"))

    def session_log(tok, pid_key, arm_key, session):
        """A complete, valid log for one session (every item of the session answered correctly)."""
        k = json.load(open(tmp + "/plans/keys/%s_%s.json" % (pid_key, arm_key)))
        recs = []
        for b in k["blocks"]:
            if b["session"] != session:
                continue
            for it in (b["items"][:3] if b["type"] == "filler" else b["items"]):
                recs.append({"block": b["name"], "type": b["type"], "item": it["id"],
                             "response": it.get("label", 1), "input_event": "click", "session": session})
        return {"schema": "encoding-study/log-2", "token": tok, "session": session, "records": recs}

    def pre_log(tok, pid_key):
        k = json.load(open(tmp + "/plans/keys/%s_A.json" % pid_key))
        recs = [{"block": b["name"], "item": it["id"], "response": it["label"], "input_event": "click"}
                for b in k["blocks"] if b["session"] == "pre" for it in b["items"]]
        return {"schema": "encoding-study/log-2", "token": tok, "session": "pre", "records": recs}

    t1 = idx["P0001"]["pre"]
    check("runner page served", get("/")[0] == 200)
    st, info = get("/info")
    check("/info serves the information sheet only, not the debriefing",
          st == 200 and b"always correct" not in info and b"Debriefing" not in info)
    check("study IDs are not credentials (old /plan/pre/P0001 path is gone)", get("/plan/pre/P0001")[0] == 404)
    check("unknown token refused", get("/session/" + "0" * 32)[0] == 404)
    st, pre = get("/session/" + t1)
    check("pre-allocation session served by token", st == 200 and pre["session"] == "pre")
    check("no labels in pre-allocation test blocks",
          not any("label" in it for b in pre["blocks"] if b["type"] == "test" for it in b["items"]))
    check("allocation refused before the pretest is stored", post("/allocate", {"token": t1})[0] == 409)
    check("log without schema refused", post("/log", {"token": t1, "records": []})[0] == 400)
    check("empty log refused", post("/log", {"schema": "encoding-study/log-2", "token": t1, "records": []})[0] == 400)
    check("malformed JSON answered with 400", post("/log", raw=b"{not json")[0] == 400)
    check("log with an unknown token refused", post("/log", dict(pre_log(t1, "P0001"), token="f" * 32))[0] == 403)
    check("pretest log stored", post("/log", pre_log(t1, "P0001"))[0] == 200)
    check("pretest log cannot be stored twice", post("/log", pre_log(t1, "P0001"))[0] == 409)
    # concurrency: 16 simultaneous allocations of the same participant
    results = []
    ths = [threading.Thread(target=lambda: results.append(post("/allocate", {"token": t1}))) for _ in range(16)]
    [t.start() for t in ths]
    [t.join() for t in ths]
    lines = [json.loads(x) for x in open(tmp + "/data/allocation_log.jsonl")]
    sessions = {r[1].get("token") for r in results if r[0] == 200}
    check("16 concurrent allocations give exactly one allocation", len(lines) == 1, "%d log lines" % len(lines))
    check("every concurrent caller receives the same allocated session", len(sessions) == 1)
    arm = lines[0]["arm"]
    check("pretest scored on the server from the key", abs(lines[0]["pretest"] - 1.0) < 1e-9)
    check("resume: reopening the session-1 link returns the allocated session",
          get("/session/" + t1)[1].get("token") == idx["P0001"][arm]["d0"])
    other = [a for a in "AEN" if a != arm][0]
    d0log = session_log(idx["P0001"][other]["d0"], "P0001", other, "d0")
    check("a log for an arm not allocated is refused", post("/log", d0log)[0] == 403)
    d0log = session_log(idx["P0001"][arm]["d0"], "P0001", arm, "d0")
    check("an empty day-0 log is refused", post("/log", dict(d0log, records=[]))[0] == 400)
    check("day-0 log for the allocated arm stored", post("/log", d0log)[0] == 200)
    check("session 1 cannot be reopened once completed", get("/session/" + t1)[0] == 409)
    # another participant cannot be touched without their token
    t2 = idx["P0002"]["pre"]
    check("re-allocation with a completed participant's token changes nothing", post("/allocate", {"token": t1})[0] == 409)
    d7 = idx["P0001"][arm]["d7"]
    check("day-7 link refused on day 0", get("/session/" + d7)[0] == 403)
    check("debriefing withheld before session 2", get("/debrief/" + d7)[0] == 403)
    clock["today"] = datetime.date(2027, 3, 8)
    clock["now"] = t0 + datetime.timedelta(days=7)
    check("day-7 link served on day 7", get("/session/" + d7)[0] == 200)
    check("day-7 link for the wrong arm refused", get("/session/" + idx["P0001"][other]["d7"])[0] == 403)
    clock["now"] = t0 + datetime.timedelta(days=7, hours=7)
    late = session_log(d7, "P0001", arm, "d7")
    check("day-7 log refused more than 6 hours after opening", post("/log", late)[0] == 403)
    check("day-7 link can be reopened before its log is stored (recorded)", get("/session/" + d7)[0] == 200)
    check("day-7 log stored", post("/log", late)[0] == 200)
    check("day-7 restarts recorded", len(open(tmp + "/data/day7_fetches.jsonl").read().splitlines()) == 2)
    st, deb = get("/debrief/" + d7)
    check("debriefing released after session 2", st == 200 and b"always correct" in deb)
    clock["today"] = datetime.date(2027, 3, 11)
    # participant 2: day-7 window closes after day 9
    post("/log", pre_log(t2, "P0002"))
    clock["today"] = datetime.date(2027, 3, 1)
    a2 = json.loads(json.dumps(post("/allocate", {"token": t2})))
    l2 = [json.loads(x) for x in open(tmp + "/data/allocation_log.jsonl")][-1]
    clock["today"] = datetime.date(2027, 3, 11)
    check("day-7 link refused on day 10", get("/session/" + idx["P0002"][l2["arm"]]["d7"])[0] == 403)
    check("oversized request refused (400, or connection closed before the body is read)",
          post("/log", raw=b'{"x":"' + b"a" * (allocate.MAX_BODY + 10) + b'"}')[0] in (0, 400))
    srv.shutdown()
    # list exhaustion: a tiny list
    small = allocate.make_list("tiny-list-seed-for-the-exhaustion-test-0123", 1)
    H2 = allocate.make_handler(tmp + "/plans", small, tmp + "/data2")
    srv2 = ThreadingHTTPServer(("127.0.0.1", 0), H2)
    U = "http://127.0.0.1:%d" % srv2.server_address[1]
    threading.Thread(target=srv2.serve_forever, daemon=True).start()
    codes = []
    for pid in ("P0003", "P0004", "P0005"):
        tok = idx[pid]["pre"]
        post("/log", pre_log(tok, pid))
        codes.append(post("/allocate", {"token": tok})[0])
    check("an exhausted list answers 503 instead of failing silently", codes.count(503) >= 1, str(codes))
    srv2.shutdown()
    os.makedirs(os.path.join(HERE, "results"), exist_ok=True)
    open(os.path.join(HERE, "results", "service_test.txt"), "w").write("\n".join(OUT) + "\n")
    print("\n".join(OUT))
    print("%d checks, %d failed" % (len(OUT), len(FAILS)))
    sys.exit(1 if FAILS else 0)


if __name__ == "__main__":
    main()
