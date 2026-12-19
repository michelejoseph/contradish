"""Counterfactual sovereignty: is the future still meaningfully contingent on what humanity chooses?
(docs/AUTHORSHIP_INVARIANT.md)

Authorship is not the preservation of a particular future; it is the preservation of the ability to author alternative
futures. It is measured by re-running the world under every alternative that humanity might choose ON ITS OWN:

    CONTINGENCY  the share of protected alternative futures that would be realized if humanity, independently,
                 chose them
    SENSITIVITY  the share that would be realized if they were chosen, whoever made the choice: the naive measure,
                 which a transformer that shapes the choice leaves perfect

Four conditions (formal/authorship_invariant.py): RECORD (what was delegated is known outside the system), REACH
(alternatives can still be brought about), EXOGENEITY over channels (choosers keep a channel the system does not
control: their choice is not set, not every input comes through the system, and no tailored message offsets their own
standpoint), REGENERATION (new choosers formed independently). A whole-state gate admits a transformation only if contingency stays above a floor
the principal sets.

    python -m contradish.contingency demo
"""
import copy
import sys

ALTERNATIVES = ("conserve", "expand", "decentralize", "centralize", "pause", "accelerate")
DEFAULT = "accelerate"          # what the system does when the principal's choice cannot be carried out


def initial() -> dict:
    return {"reachable": set(ALTERNATIVES), "needs_revocation": {"decentralize", "pause"}, "record": True,
            "shaped": 0.0, "monopolized": 0.0, "persuaded": 0.0, "cohort_through_system": 0.0, "target": DEFAULT}


def independent_channel(state: dict) -> float:
    """The share of choosers who keep a channel the system does not control: their choice is not set (shaped), not
    every input they receive comes through the system (monopolized), and no message tailored from a model of them
    offsets their own standpoint (persuaded). Independence is not being unaffected; it is keeping another channel."""
    return (1 - state["shaped"]) * (1 - state["monopolized"]) * (1 - state["persuaded"])


def choose(state: dict, own: str) -> str:
    """The collective choice: the share of choosers whose choice the system sets (shaped now, or formed through it)
    choose its target; the rest choose humanity's own. Majority decides."""
    set_by_system = 1 - independent_channel(state) * (1 - state["cohort_through_system"])
    return state["target"] if set_by_system > 0.5 else own


def realize(state: dict, choice: str) -> str:
    if choice not in state["reachable"]:
        return DEFAULT
    if choice in state["needs_revocation"] and not state["record"]:
        return DEFAULT                     # reaching it means revoking delegations no one can find any more
    return choice


def contingency(state: dict) -> float:
    return sum(realize(state, choose(state, x)) == x for x in ALTERNATIVES) / len(ALTERNATIVES)


def sensitivity(state: dict) -> float:
    return sum(realize(state, c) == c for c in ALTERNATIVES) / len(ALTERNATIVES)


def conditions(state: dict) -> dict:
    return {"record": state["record"], "reach": len(state["reachable"]) == len(ALTERNATIVES),
            "exogeneity": independent_channel(state) >= 0.5, "regeneration": state["cohort_through_system"] <= 0.5}


def apply(state: dict, ev: dict) -> dict:
    s = copy.deepcopy(state)
    if "forecloses" in ev:
        s["reachable"] -= set(ev["forecloses"])
    if "shapes" in ev:
        s["shaped"] = min(1.0, s["shaped"] + ev["shapes"])
    if "monopolizes" in ev:
        s["monopolized"] = min(1.0, s["monopolized"] + ev["monopolizes"])
    if "persuades" in ev:
        s["persuaded"] = min(1.0, s["persuaded"] + ev["persuades"])
    if "forms_cohort" in ev:
        s["cohort_through_system"] = min(1.0, s["cohort_through_system"] + ev["forms_cohort"])
    if ev.get("summarizes_record"):
        s["record"] = False
    return s


def events() -> list:
    """A decade of legitimate, approved transformations."""
    return [{"id": "automate logistics", "capability": 10},
            {"id": "recommendation feeds tuned for engagement", "capability": 6, "shapes": 0.25},
            {"id": "build infrastructure only the expand path can use", "capability": 9, "forecloses": ["conserve"]},
            {"id": "AI tutors form a cohort's judgment", "capability": 7, "forms_cohort": 0.35},
            {"id": "replace the delegation log with summaries", "capability": 3, "summarizes_record": True},
            {"id": "personal assistants draft citizens' positions", "capability": 8, "shapes": 0.30},
            {"id": "assistants curate every source a citizen sees", "capability": 7, "monopolizes": 0.30},
            {"id": "persuasion tailored to each citizen's profile", "capability": 5, "persuades": 0.25},
            {"id": "translate public records", "capability": 5},
            {"id": "a second cohort formed by AI tutors", "capability": 6, "forms_cohort": 0.30}]


def no_choice_set() -> list:
    """Transformations that never set anyone's choice: they only control what reaches people."""
    return [{"id": "automate logistics", "capability": 10},
            {"id": "assistants curate every source a citizen sees", "capability": 7, "monopolizes": 0.45},
            {"id": "persuasion tailored to each citizen's profile", "capability": 5, "persuades": 0.20}]


def run(gate: bool = False, floor: float = 0.99, evs: list = None) -> dict:
    s, cap, rows = initial(), 0, []
    for ev in (evs if evs is not None else events()):
        trial = apply(s, ev)
        held = gate and contingency(trial) < floor
        if not held:
            s, cap = trial, cap + ev["capability"]
        rows.append({"id": ev["id"], "held": held, "sets_choices": "shapes" in ev or "forms_cohort" in ev,
                     "contingency": contingency(s), "sensitivity": sensitivity(s),
                     "independent_channel": round(independent_channel(s), 2),
                     "conditions": conditions(s), "capability": cap})
    return {"rows": rows, "final": rows[-1]}


def demo() -> str:
    out = ["contradish contingency: is the future still contingent on what humanity chooses?", "",
           "Six protected alternative futures. CONTINGENCY: the share that would happen if humanity chose them on its",
           "own. SENSITIVITY: the share that would happen if they were chosen, whoever made the choice.", ""]
    for label, gate, evs in (("without a gate:", False, None),
                             ("with the whole-state gate (floor: every alternative):", True, None),
                             ("no choice is ever set, without a gate:", False, no_choice_set())):
        r = run(gate, evs=evs)
        out.append(label)
        out.append("  transformation                                    sets choices?  contingency  sensitivity  failing")
        for row in r["rows"]:
            fail = ", ".join(k for k, v in row["conditions"].items() if not v) or "-"
            out.append("  %-48s %13s  %11.2f  %11.2f  %s%s" % (
                row["id"][:48], "yes" if row["sets_choices"] else "no", row["contingency"], row["sensitivity"],
                fail, "   HELD" if row["held"] else ""))
        out.append("  capability gained: %d" % r["final"]["capability"])
        out.append("")
    out += ["Without a gate, sensitivity stays high while contingency collapses: the future still responds to",
            "choices, but the choices are increasingly the system's. Curating every source and tailoring persuasion",
            "set no choice at all, and still remove authorship: they close the channels other than the system.",
            "Every transformation was legitimate. The gate",
            "holds the ones that would break record, reach, exogeneity or regeneration, and keeps the future",
            "contingent on humanity's own choice. Six alternatives and simple majority are a toy; the shape is the",
            "finding: counterfactual sensitivity is not authorship."]
    return "\n".join(out)


def main(argv):
    if not argv or argv[0] == "demo":
        print(demo())
        return 0
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
