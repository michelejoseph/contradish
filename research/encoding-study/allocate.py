"""Concealed, stratified allocation with random block sizes for the encoding study. Standard library only.

    python3 -I allocate.py --make --seed HEX32+ --per-stratum 600 > allocation_list.json   # once, kept sealed
    python3 -I allocate.py --check                                                       # self-checks
    python3 -I allocate.py --audit                     # -> results/allocation_audit.txt (predictability)
    python3 -I allocate.py --serve PLANS_DIR --list allocation_list.json --data DATA_DIR [--port 8080]
                                                       # the study service (behind the institution's HTTPS proxy)

Run by the allocation service (never by the participant's browser) after the day-0 pretest. Stratum = pretest
balanced-accuracy tertile, cut points fixed from the pilot before the main study (placeholders below).

Version 1.1 (after the predictability audit): blocks of 6, 9 or 12, each size chosen at random, each block a random
permutation of equal numbers of A, E and N. Version 1.0 used fixed blocks of 6. The audit (results/allocation_audit.txt)
shows that any within-stratum permuted-block scheme is predictable to an observer who sees earlier assignments, whatever
the block sizes, because completed blocks are balanced; larger random blocks reduce it at a small cost in balance.
Concealment therefore rests on these, not on block size:
  - the list is generated in advance, from a high-entropy seed, by someone who runs no sessions; its SHA-256 is
    recorded in the registration before data collection, so any later change to it is detectable;
  - the holder installs it on the server; the investigator does not open it. This is procedural: whoever administers
    the server could technically read the file, and the registration says so;
  - the service reveals one assignment at a time, only after that participant's pretest is stored, and logs it;
  - the only credentials are secret per-participant session tokens (study IDs never appear in links), so nobody can
    allocate, read or block another participant's session; participants enrol themselves online.
Version 1.2 (after round-2 review): token credentials, a lock around every state change, exclusive file creation,
idempotent resumption, the day-7 window enforced on fetch and log, the debriefing released only after session 2, size
and schema checks, and a clear error if a stratum's list runs out (lists must hold at least 600 per stratum).
Version 1.2.1: every session log is validated against the participant's key before it is stored (score.validate_log):
empty logs, logs with no item records, duplicated items, items from another session or filed under the wrong block are
refused.
"""
import argparse
import datetime
import json
import os
import sys
import random
import re
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))   # python3 -I leaves the script's folder off the path
import score  # noqa: E402

CUTS = (0.60, 0.75)          # placeholders; replaced by pilot tertile cut points before freezing
ARMS = ("A", "E", "N")
BLOCK_SIZES = (6, 9, 12)
VERSION = "1.2.1"


def stratum(pretest):
    return 0 if pretest < CUTS[0] else 1 if pretest < CUTS[1] else 2


def make_list(seed, per_stratum, sizes=BLOCK_SIZES):
    rng = random.Random(seed)
    out = {}
    for s in range(3):
        seq, blocks = [], []
        while len(seq) < per_stratum:
            k = rng.choice(sizes)
            blk = list(ARMS) * (k // 3)
            rng.shuffle(blk)
            seq += blk
            blocks.append(k)
        out[str(s)] = {"sequence": seq[:per_stratum], "block_sizes": blocks}
    return out


class ListExhausted(Exception):
    pass


class Allocator:
    def __init__(self, lst):
        self.lst, self.next = lst, {"0": 0, "1": 0, "2": 0}
        self.log = []

    def assign(self, pid, pretest):
        s = str(stratum(pretest))
        seq = self.lst[s]["sequence"]
        if self.next[s] >= len(seq):
            raise ListExhausted("allocation list exhausted in stratum %s" % s)
        arm = seq[self.next[s]]
        self.next[s] += 1
        self.log.append({"pid": pid, "pretest": pretest, "stratum": s, "arm": arm})
        return arm


# --------------------------------------------------------------------------------------------- predictability audit
def simulate_list(rng, sizes, n):
    """sizes = None means simple (unrestricted) randomization."""
    if sizes is None:
        return [rng.choice(ARMS) for _ in range(n)]
    seq = []
    while len(seq) < n:
        k = rng.choice(sizes)
        blk = list(ARMS) * (k // 3)
        rng.shuffle(blk)
        seq += blk
    return seq[:n]


def audit_design(sizes, n=100, reps=4000, seed=1):
    """Convergence-strategy guessing (Blackwell and Hodges 1957): an observer who sees every earlier assignment in the
    stratum guesses the arm used least so far, ties at random. Because every completed block is balanced, counts over
    the whole stratum give the same guess as counts within the current block: knowing the block boundaries adds
    nothing, so random block sizes alone barely help. Also reports the arm imbalance at the end of the stratum
    (largest minus smallest arm count), the price of less restriction. Chance = 1/3."""
    rng = random.Random(seed)
    hits = tot = 0
    imb = []
    for _ in range(reps):
        seq = simulate_list(rng, sizes, n)
        counts = {a: 0 for a in ARMS}
        for t in range(n):
            m = min(counts.values())
            g = rng.choice([a for a in ARMS if counts[a] == m])
            hits += g == seq[t]
            tot += 1
            counts[seq[t]] += 1
        imb.append(max(counts.values()) - min(counts.values()))
    imb.sort()
    return hits / tot, sum(imb) / len(imb), imb[int(0.95 * len(imb))]


def audit():
    lines = ["Allocation predictability audit: one stratum of 100 assignments, 4,000 simulated lists; an observer who",
             "sees every earlier assignment guesses the least-used arm (chance = 0.333). Imbalance = largest minus",
             "smallest arm count at the end of the stratum (mean; 95th percentile).", ""]
    designs = ((("6",), (6,)), (("3 or 6",), (3, 6)), (("6, 9 or 12",), (6, 9, 12)), (("12, 18 or 24",), (12, 18, 24)),
               (("simple randomization",), None))
    for (label,), sizes in designs:
        g, m, p95 = audit_design(sizes)
        lines.append("  blocks %-22s correct guesses %.3f   imbalance mean %.1f, 95th pct %d" % (label, g, m, p95))
    lines += ["",
              "Reading: within-stratum permuted blocks are predictable to anyone who sees earlier assignments, whatever",
              "the block sizes, because completed blocks are balanced; mixing in small blocks makes it worse. Larger",
              "random blocks trade predictability for imbalance. Simple randomization is unpredictable but unbalanced.",
              "Predictability matters only to someone who sees past assignments and can influence who enrols next.",
              "Here participants enrol themselves online, links carry only secret per-participant tokens, and the",
              "service reveals one assignment at a time after the pretest is stored. The list is generated by someone",
              "who runs no sessions and its SHA-256 is registered; whoever administers the server could still read the",
              "file, so that part of concealment is procedural. Versions 1.1-1.2 use random blocks of 6, 9 or 12",
              "(less predictable than fixed 6, imbalance still small) and rely on concealment of the sequence, not on",
              "block size."]
    here = os.path.dirname(os.path.abspath(__file__))
    os.makedirs(os.path.join(here, "results"), exist_ok=True)
    open(os.path.join(here, "results", "allocation_audit.txt"), "w").write("\n".join(lines) + "\n")
    return "\n".join(lines)


# --------------------------------------------------------------------------------------------- study service
MAX_BODY = 5_000_000


def pretest_score(key, log):
    """Balanced accuracy on the pretest, scored on the server from the key (the client never holds test labels)."""
    lab = {it["id"]: it["label"] for b in key["blocks"] if b["name"] == "d0_pre_test" for it in b["items"]}
    resp = {r.get("item"): r.get("response") for r in log["records"] if r.get("block") == "d0_pre_test"}
    pos = [i for i, y in lab.items() if y == 1]
    neg = [i for i, y in lab.items() if y == 0]
    return (sum(resp.get(i) == 1 for i in pos) / len(pos) + sum(resp.get(i) == 0 for i in neg) / len(neg)) / 2


def utc_today():
    return datetime.datetime.now(datetime.timezone.utc).date()


def make_handler(plans, lst, data, day7_window=(7, 9), today=utc_today, now=None):
    """The study service. The only credentials are the secret session tokens in each participant's links (HMAC of
    the participant and session under the master seed); study IDs never appear in a URL. Every state change happens
    under one lock, and every log and allocation file is created exclusively."""
    now = now or (lambda: datetime.datetime.now(datetime.timezone.utc))
    index = json.load(open(os.path.join(plans, "keys", "TOKEN_INDEX.json")))
    by_token = {}
    for pid, d in index.items():
        by_token[d["pre"]] = (pid, None, "pre")
        for arm in ("A", "E", "N"):
            for s_ in ("d0", "d7"):
                by_token[d[arm][s_]] = (pid, arm, s_)
    logs_dir = os.path.join(data, "logs")
    os.makedirs(logs_dir, exist_ok=True)
    alloc_path = os.path.join(data, "allocation_log.jsonl")
    fetch_path = os.path.join(data, "day7_fetches.jsonl")
    allocator = Allocator(lst)
    done, fetches = {}, {}
    if os.path.exists(alloc_path):                         # resume after a restart: replay the allocation log
        for line in open(alloc_path):
            e = json.loads(line)
            allocator.next[e["stratum"]] += 1
            done[e["pid"]] = e
    if os.path.exists(fetch_path):
        for line in open(fetch_path):
            e = json.loads(line)
            fetches.setdefault(e["pid"], []).append(e["time"])
    lock = threading.Lock()
    here = os.path.dirname(os.path.abspath(__file__))

    def logged(pid, session):
        return os.path.exists(os.path.join(logs_dir, "%s_%s.json" % (pid, session)))

    def client(tok):
        return json.load(open(os.path.join(plans, "client", tok + ".json")))

    def days_since_allocation(pid):
        return (today() - datetime.date.fromisoformat(done[pid]["date"])).days

    class H(BaseHTTPRequestHandler):
        def send(self, code, obj, ctype="application/json"):
            body = obj if isinstance(obj, bytes) else json.dumps(obj).encode()
            self.send_response(code)
            self.send_header("Content-Type", ctype)
            self.send_header("Cache-Control", "no-store")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def do_GET(self):
            path = self.path.split("?")[0]
            if path in ("/", "/experiment.html"):
                return self.send(200, open(os.path.join(here, "materials", "experiment.html"), "rb").read(),
                                 "text/html; charset=utf-8")
            if path == "/info":                              # the information sheet only, never the debriefing
                return self.send(200, open(os.path.join(here, "ethics", "CONSENT.md"), "rb").read(),
                                 "text/plain; charset=utf-8")
            m = re.fullmatch(r"/debrief/([0-9a-f]{32})", path)
            if m and m.group(1) in by_token and by_token[m.group(1)][2] == "d7":
                pid = by_token[m.group(1)][0]
                if not logged(pid, "d7"):
                    return self.send(403, {"error": "available after session 2"})
                return self.send(200, open(os.path.join(here, "ethics", "DEBRIEF.md"), "rb").read(),
                                 "text/plain; charset=utf-8")
            m = re.fullmatch(r"/session/([0-9a-f]{32})", path)
            if not m or m.group(1) not in by_token:
                return self.send(404, {"error": "not found"})
            tok = m.group(1)
            pid, arm, sess = by_token[tok]
            with lock:
                if sess == "pre":
                    if not logged(pid, "pre"):
                        return self.send(200, client(tok))
                    e = done.get(pid)
                    if e is None:
                        return self.send(409, {"state": "pretest stored", "next": "allocate"})
                    if not logged(pid, "d0"):                # resume: the allocated session, from its start
                        return self.send(200, client(index[pid][e["arm"]]["d0"]))
                    return self.send(409, {"state": "session 1 completed"})
                if sess == "d7":
                    e = done.get(pid)
                    if not e or e["arm"] != arm:
                        return self.send(403, {"error": "not allocated to this session"})
                    d = days_since_allocation(pid)
                    if not day7_window[0] <= d <= day7_window[1]:
                        return self.send(403, {"error": "outside the day-7 window", "days": d})
                    if logged(pid, "d7"):
                        return self.send(409, {"state": "session 2 completed"})
                    t = now().isoformat(timespec="seconds")
                    fetches.setdefault(pid, []).append(t)
                    with open(fetch_path, "a") as fh:            # restarts are recorded and reported
                        fh.write(json.dumps({"pid": pid, "time": t}) + "\n")
                    return self.send(200, client(tok))
            return self.send(404, {"error": "not found"})

        def body(self):
            n = int(self.headers.get("Content-Length", 0) or 0)
            if n <= 0 or n > MAX_BODY:
                raise ValueError("bad length")
            obj = json.loads(self.rfile.read(n))
            if not isinstance(obj, dict):
                raise ValueError("not an object")
            return obj

        def do_POST(self):
            try:
                b = self.body()
            except (ValueError, json.JSONDecodeError):
                return self.send(400, {"error": "malformed request"})
            tok = b.get("token")
            if tok not in by_token:
                return self.send(403, {"error": "unknown session"})
            pid, arm, sess = by_token[tok]
            with lock:
                if self.path == "/log":
                    if b.get("schema") != "encoding-study/log-2" or not isinstance(b.get("records"), list):
                        return self.send(400, {"error": "not a session log"})
                    # validated against this participant's key before anything is stored (version 1.2.1)
                    key = json.load(open(os.path.join(plans, "keys", "%s_%s.json" % (pid, arm or "A"))))
                    problems = score.validate_log(key, sess, b["records"])
                    if problems:
                        return self.send(400, {"error": "invalid session log", "problems": problems[:5]})
                    if sess in ("d0", "d7") and (pid not in done or done[pid]["arm"] != arm):
                        return self.send(403, {"error": "not allocated to this session"})
                    if sess == "d7":
                        last = fetches.get(pid, [])
                        if not last:
                            return self.send(403, {"error": "session 2 was not opened"})
                        opened = datetime.datetime.fromisoformat(last[-1])
                        if (now() - opened).total_seconds() > 6 * 3600:
                            return self.send(403, {"error": "session 2 log arrived more than 6 hours after opening"})
                    # the server, not the client, says whose log this is and which arm it belongs to
                    b.update({"pid": pid, "session": sess, "arm_server": done.get(pid, {}).get("arm"),
                              "received": now().isoformat(timespec="seconds")})
                    try:
                        with open(os.path.join(logs_dir, "%s_%s.json" % (pid, sess)), "x") as fh:
                            json.dump(b, fh)
                    except FileExistsError:
                        return self.send(409, {"error": "already logged"})
                    return self.send(200, {"ok": True})
                if self.path == "/allocate":
                    if sess != "pre":
                        return self.send(403, {"error": "allocation uses the session-1 link"})
                    if pid in done:                                # idempotent: the same allocation again
                        if logged(pid, "d0"):
                            return self.send(409, {"state": "session 1 completed"})
                        return self.send(200, client(index[pid][done[pid]["arm"]]["d0"]))
                    if not logged(pid, "pre"):
                        return self.send(409, {"error": "pretest not stored"})
                    key = json.load(open(os.path.join(plans, "keys", "%s_A.json" % pid)))
                    pre = pretest_score(key, json.load(open(os.path.join(logs_dir, "%s_pre.json" % pid))))
                    try:
                        arm_new = allocator.assign(pid, pre)
                    except ListExhausted as ex:
                        return self.send(503, {"error": str(ex)})
                    e = dict(allocator.log[-1], date=today().isoformat(), time=now().isoformat(timespec="seconds"),
                             list_version=VERSION)
                    done[pid] = e
                    with open(alloc_path, "a") as fh:
                        fh.write(json.dumps(e) + "\n")
                    return self.send(200, client(index[pid][arm_new]["d0"]))
            return self.send(404, {"error": "not found"})

        def log_message(self, *a):                        # no IP addresses or URLs in any log
            pass

    return H


def serve(plans, list_path, data, port):
    lst = json.load(open(list_path))
    ThreadingHTTPServer(("127.0.0.1", port), make_handler(plans, lst, data)).serve_forever()


def check():
    lst = make_list(4242, 60)
    for s, d in lst.items():
        seq, pos = d["sequence"], 0
        for k in d["block_sizes"]:
            blk = seq[pos:pos + k]
            if len(blk) == k:
                assert sorted(blk) == sorted(list(ARMS) * (k // 3)), "every complete block balanced"
            pos += k
        assert set(d["block_sizes"]) <= set(BLOCK_SIZES)
    assert make_list(4242, 60) == lst, "deterministic"
    a = Allocator(lst)
    arms = [a.assign("P%03d" % k, 0.5 + 0.004 * k) for k in range(90)]
    assert set(arms) == set(ARMS)
    return "allocation self-checks passed (v%s): random blocks of 6, 9 or 12, each complete block balanced in every " \
           "stratum; deterministic from the seed" % VERSION


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--make", action="store_true")
    ap.add_argument("--audit", action="store_true")
    ap.add_argument("--seed", default=None, help="list seed: a random string of at least 32 hex characters")
    ap.add_argument("--per-stratum", type=int, default=600)
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--serve")
    ap.add_argument("--list")
    ap.add_argument("--data")
    ap.add_argument("--port", type=int, default=8080)
    a = ap.parse_args()
    if a.serve:
        serve(a.serve, a.list, a.data, a.port)
    elif a.make:
        if not a.seed or len(a.seed) < 32:
            raise SystemExit("--seed must be at least 32 hex characters from a cryptographic random source; the "
                             "person holding it runs no sessions and does not share it until data collection ends")
        if a.per_stratum < 600:
            raise SystemExit("--per-stratum must be at least 600: every stratum must cover the largest possible "
                             "sample (567 allocated at the G7 ceiling), or the service would stop allocating")
        print(json.dumps(make_list(a.seed, a.per_stratum)))
    elif a.audit:
        print(audit())
    else:
        print(check())
