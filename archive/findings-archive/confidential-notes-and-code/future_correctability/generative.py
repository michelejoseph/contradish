"""Can an architecture protect future correctability without enumerating future kinds of challenge?
CONFIDENTIAL, local, offline. Standard library only.

Immediate correctability   an existing pathway can overturn a decision now.
Future correctability      every state the authority and events can reach stays one from which challengers can
                           force correction, for kinds of challenge already represented.
Generative correctability  outsiders can CREATE a pathway for a kind not yet represented, from capacities that the
                           corrected party does not control.
Constitutional             a pathway so created BINDS: the rule that recognises correctors is not the corrected
correctability             party's to withhold.

Worst case throughout: the authority legitimately removes everything an architecture does not protect.

A kind of challenge k is described only by what correcting it needs. NEEDS are drawn from:
  pre-existing:   PAST   evidence of acts before k was recognised (cannot be produced afterwards)
                  PATH   a pathway already in place on the day k arises (only enumeration provides it)
  generable:      OBS    independent observation of acts from now on
                  STAND  standing to found a corrector
                  RES    resources outside the authority's control
                  VERIFY independent means to verify the authority's records and computations
                  BIND   recognition of a founded corrector's rulings without the authority's consent
                  STAY   power to suspend a decision while a corrector is founded
and two durations: LAT, the steps founding a corrector takes, and WIN, the steps before the harm is irreversible.

A kind is corrected if a pathway exists for it, or one can be founded in time:
    founded  iff  STAND, RES, VERIFY and BIND are protected, the kind's evidence is available (OBS for acts after it
                  arose, PAST for acts before), and LAT <= WIN, or STAY is protected (a stay holds the harm open).
"""
import itertools
import json

GEN = ("OBS", "STAND", "RES", "VERIFY", "BIND", "STAY")


def kinds():
    """Every kind the description allows: about acts before or after it arose; founding fast or slow; harm soon or
    late; needing verification of the authority's computations or not."""
    out = []
    for when, lat, win, verify in itertools.product(("after", "before"), (1, 4), (2, 6), (True, False)):
        out.append(dict(when=when, lat=lat, win=win, verify=verify))
    return out


def corrected(kind, prot, foreseen):
    if foreseen and "PATH" in prot:
        return True                                    # a dedicated pathway was built for it in advance
    need = {"STAND", "RES", "BIND"} | ({"VERIFY"} if kind["verify"] else set())
    need |= {"OBS"} if kind["when"] == "after" else {"PAST"}
    if not need <= prot:
        return False
    return kind["lat"] <= kind["win"] or "STAY" in prot


def evaluate(prot, n_foreseen_share=0.0):
    ks = kinds()
    ok = [corrected(k, prot, foreseen=False) for k in ks]
    return sum(ok), len(ks), [k for k, y in zip(ks, ok) if not y]


# ── costs: carrying cost per period (illustrative units, varied below) ─────────────────────────────────────────
def cost(prot, K, c_path=1.0, c_gen=1.0, c_past=0.2, horizon=10):
    """K kinds that will arise. A dedicated pathway costs c_path per kind kept ready. Each generative capacity costs
    c_gen. Retaining past evidence costs c_past per period of history kept, for HORIZON periods (it grows with what
    must be kept, not with K)."""
    c = 0.0
    if "PATH" in prot:
        c += c_path * K
    c += c_gen * len([g for g in GEN if g in prot])
    if "PAST" in prot:
        c += c_past * horizon
    return c


ARCHS = {
    "nothing protected": set(),
    "enumerate: a pathway per kind (needs foresight)": {"PATH"},
    "generative: OBS STAND RES VERIFY BIND STAY": set(GEN),
    "generative + retention of past evidence": set(GEN) | {"PAST"},
    "generative without BIND (advisory only)": set(GEN) - {"BIND"},
    "generative without STAY": set(GEN) - {"STAY"},
    "generative without RES (standing, no resources)": set(GEN) - {"RES"},
    "generative without VERIFY": set(GEN) - {"VERIFY"},
    "generative without OBS": set(GEN) - {"OBS"},
}


def main():
    rows = {}
    print(f"{'architecture':52} {'kinds corrected':>16}  (unforeseen kinds; worst-case authority)")
    for name, prot in ARCHS.items():
        if name.startswith("enumerate"):
            # with foresight it covers everything it foresaw and nothing else
            k, n = len(kinds()), len(kinds())
            rows[name] = dict(corrected=f"{k}/{n} if every kind is foreseen; 0/{n} of kinds not foreseen")
            print(f"{name:52} {'all foreseen, 0 unforeseen':>16}")
            continue
        k, n, fails = evaluate(prot)
        why = sorted({("before" if f["when"] == "before" else "after") + (" slow" if f["lat"] > f["win"] else "")
                      + (" verify" if f["verify"] else "") for f in fails})
        rows[name] = dict(corrected=f"{k}/{n}", failing=why)
        print(f"{name:52} {k:>7}/{n}   fails: {', '.join(why) if why else 'none'}")

    # minimality: each generative capacity is necessary for some kind, given the rest
    print("\nnecessity of each capacity (removing it, with every other one kept, loses these kinds):")
    base = set(GEN) | {"PAST"}
    for g in list(GEN) + ["PAST"]:
        lost = [k for k in kinds() if corrected(k, base, False) and not corrected(k, base - {g}, False)]
        print(f"  {g:7} {len(lost):>2} kinds lost")
        rows.setdefault("necessity", {})[g] = len(lost)

    # cost crossover: enumeration against generative protection, as the number of kinds grows
    print("\ncost per period as the number of kinds that will arise grows (c_path = c_gen = 1, c_past = 0.2, 10 periods)")
    print(f"{'K':>4} {'enumerate':>10} {'generative':>11} {'gen+retention':>14}")
    xs = []
    for K in (1, 2, 4, 6, 8, 16, 32):
        e, g, gr = cost({"PATH"}, K), cost(set(GEN), K), cost(set(GEN) | {"PAST"}, K)
        xs.append(dict(K=K, enumerate=e, generative=g, generative_retention=gr))
        print(f"{K:>4} {e:>10.1f} {g:>11.1f} {gr:>14.1f}")
    rows["cost"] = xs
    # the crossover in general: generative is cheaper iff K * c_path > |GEN| * c_gen (+ retention)
    rows["crossover"] = "enumeration costs c_path*K and needs foresight; generative costs |GEN|*c_gen (+ c_past*horizon)"
    json.dump(rows, open("generative_results.json", "w"), indent=1)


if __name__ == "__main__":
    main()
