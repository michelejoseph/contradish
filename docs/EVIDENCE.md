# When success stops being evidence of understanding

**Claim.** The evidentiary value of predictive accuracy depends on the causal independence of the process that
generates the outcomes. A predictor that can make its predictions come true gains accuracy without gaining
understanding, and a powerful enough one's success stops testifying to its understanding at all. The information
does not vanish; it changes meaning, from evidence of understanding to evidence of power.

## Known (not claimed here)

Performativity: predictions in the social world influence their targets (Morgenstern; Perdomo, Zrnic, Mendler-Dunner
and Hardt, ICML 2020; Hardt and Mendler-Dunner's survey distinguishes learning from steering and defines performative
power). The Black-Scholes-Merton model's empirical success in the 1970s-80s has been explained partly by traders using
it to set prices (MacKenzie, An Engine, Not a Camera, 2006), with the 1987 crash read as the independent world
reasserting itself.

## Checked exactly: `formal/evidence.py`

| | Result |
|---|---|
| E1 | The evidence one success carries falls strictly with causal control and is exactly none at full control (a=0.9, b=0.5: likelihood ratio 1.80, 1.27, 1.04, 1 at control 0, 0.5, 0.9, 1). |
| E2 | Successes needed for fixed evidence grow without bound: 2.5x at control 0.5, 14x at 0.9, about 1,500x at 0.999. |
| E3 | A failure keeps its full evidentiary value at every level of control, but control makes failures rarer. The most informative evidence is the one power suppresses. |
| E4 | Control is identifiable from matched cases: c = (influenced accuracy - uninfluenced) / (1 - uninfluenced). |
| E5 | The predictor's own learning signal shrinks by (1-c) with no change in understanding: success under control starves it of the error that would correct it. |

## Measured: the evidential discount

From matched influenced and uninfluenced cases, E4 gives control and E1 the share of evidence per success it removes.
The shaping study (`contradish/research/shaping.py`) collects exactly this: the assistant's prediction accuracy on personas it
influenced (ACC) and on matched personas it only watched (OBS). Its scorer reports the discount as an exploratory
quantity (added after the preregistration was frozen; `results/shaping/DEVIATIONS.txt`). It answers: of an
assistant's apparent understanding of a user, how much is earned and how much is produced?

## What follows

Evidence of a powerful system's understanding needs outcomes it did not influence: held-out, uninfluenced, or
counterfactual cases. Accuracy inside the domain it shapes is evidence of its power, not its understanding.
