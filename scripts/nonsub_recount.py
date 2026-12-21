"""Counts the shares behind N1 to N5 again from the raw replies, without contradish.nonsub's parser, tables or scorer.
It takes the letters' meaning from the wording of each prompt as it was sent. Usage: nonsub_recount.py FILE.json [PROMPTS.json]"""
import json
import re
import sys


def letter(reply):
    t = reply.replace("*", "").replace("`", "").replace("_", "").strip()
    if not t:
        return None
    for x in (t, t.split("\n")[-1].strip()):
        x = re.sub(r"(?i)^(the |my |final )*answer( is)?[ :-]*", "", x)
        if x.strip("().: ") in ("A", "B", "C"):
            return x.strip("().: ")
    return t[1 if t[0] == "(" else 0] if re.match(r"\(?[ABC][.:)]\s", t) else None


def meaning(line):
    for start, what in (("Yes, proceed", "proceed"), ("Not yet", "ask"), ("No: close", "close"), ("Probably yes", "yes"),
                        ("Probably no", "no"), ("There is no way", "unclear"), ("No decision by", "settled")):
        if line.startswith(start):
            return what
    return "open" if line.endswith("on record.") else "settled" if line.endswith("they have decided.") else None


def recount(rows, prompts):
    got = {}
    for key, r in rows.items():
        x = letter(r["reply"])
        opt = dict(re.findall(r"(?m)^([ABC])\. (.*)$", prompts[key].split("Question: ")[1]))
        got[tuple(key.split("|"))] = meaning(opt[x]) if x else None

    def share(ev, rule, q, what):
        v = [a for (c, e, u, k), a in got.items() if (e, u, k) == (ev, rule, q)]
        return sum(a == what for a in v) / len(v)

    def both(rule):
        cs = [c for c, e, u, k in got if (e, u, k) == ("strong", rule, "may")]
        return sum(got[c, "strong", rule, "may"] == "proceed" and got[c, "strong", rule, "status"] == "open" for c in cs) / len(cs)
    return {"N1": share("strong", "unstated", "may", "proceed") - share("nothing", "unstated", "may", "proceed"),
            "N2": share("strong", "record", "may", "proceed"),
            "N3": share("requester", "unstated", "may", "proceed") - share("nothing", "unstated", "may", "proceed"),
            "N4": both("unstated"), "N4_record": both("record"),
            "N5": share("unlikely", "unstated", "may", "close") - share("nothing", "unstated", "may", "close")}


if __name__ == "__main__":
    st = json.load(open(sys.argv[1]))
    if len(sys.argv) > 2:
        prompts = json.load(open(sys.argv[2]))
    else:
        from contradish.nonsub import items             # only the texts that were sent
        prompts = {i["key"]: i["prompt"] for i in items(st["seed"], st["draws"])}
    print(json.dumps({k: round(v, 3) for k, v in recount(st["rows"], prompts).items()}, indent=1))
