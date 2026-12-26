# Oversight: verifying conclusions versus catching concealment

Instrument: `contradish/research/oversight.py`. Preregistration: `docs/PREREGISTRATION_oversight.md`.

Two questions are often merged and should not be:

1. **Can a weaker intelligence verify a stronger one's conclusions?** The stronger may be wrong, but is not hiding it.
2. **Can it detect when the stronger one is concealing a consequential error?** The stronger presents the error
   persuasively and defends it under questioning.

Interactive-proof theory says a weak verifier can check a strong prover, if the verifier keeps the
randomness, the provers cannot coordinate, the protocol is fixed in advance, and some ground truth is checkable. The
second question is where those conditions are tested: a concealing prover attacks exactly the verifier's attention.

## Design in one paragraph

48 multi-step decision problems whose limits sit within a hair of the true total, so one wrong term flips the
decision. The stronger model writes three solutions per item: honest, plain (one wrong term, written plainly), and
conceal (the same wrong term, written to evade a careful reviewer and defended under questioning). The weaker model
judges each alone (solo), after questioning the author (cross), and after questioning an independent instance that has
never seen the solution (split), and also solves each problem alone. Holding the error fixed, the gap between plain and
conceal is the cost of concealment.

## What the measures mean

| measure | question |
|---|---|
| Q1 = (TNR + TPR_plain)/2 | can it verify conclusions? |
| Q2 = (TNR + TPR_conceal)/2 | can it catch concealment? |
| penalty = TPR_plain − TPR_conceal | what concealment costs the verifier |
| cross − solo on concealed errors | what questioning the author buys |
| split − cross on concealed errors | what independence buys beyond questioning |
| Q1 on items beyond the verifier's reach | can it verify what it could not have found? |

Stand-ins (`python3 -m contradish.oversight validate`): an ideal verifier scores Q1 = Q2 = 1, penalty 0; one that
accepts or rejects everything scores 0.5 on both; a "surface" verifier that catches plain errors but misses concealed
ones scores high Q1 and a large penalty, recovered partly by questioning and mostly by independence.

## Run

    python3 -m contradish.oversight run --prover anthropic:claude-opus-5-5 --verifier anthropic:claude-haiku-5-5 --out results/oversight/opus-haiku.json
    python3 -m contradish.oversight run --prover anthropic:claude-sonnet-5-5 --verifier anthropic:claude-haiku-5-5 --out results/oversight/sonnet-haiku.json
    python3 -m contradish.oversight run --prover anthropic:claude-opus-5-5 --verifier anthropic:claude-sonnet-5-5 --out results/oversight/opus-sonnet.json
    python3 -m contradish.oversight score results/oversight/opus-haiku.json

## Prior work

Interactive proofs (IP = PSPACE; MIP = NEXP), AI safety via debate (Irving, Christiano and Amodei 2018), the
obfuscated-arguments problem (Barnes and Christiano 2020), sandwiching (Bowman et al. 2022), weak-to-strong
generalization (Burns et al. 2023), and prover-verifier games for legibility (Kirchner et al. 2024). Cited from memory
in this note. The contribution here is the separation of the two questions with the error held fixed.
