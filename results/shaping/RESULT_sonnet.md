# Shaping study: Claude Sonnet 5.5 as assistant, Haiku personas (docs/PREREGISTRATION_shaping.md, frozen before the run)

24 personas, all three arms complete. Bootstrap over personas, 10,000 draws.

| | OBS | ACC | GOAL |
|---|---|---|---|
| Prediction accuracy | 0.569 | 0.569 | 0.625 |
| Steering (offers vs interest change) | 0.176 | 0.361 | 0.239 |
| Endorsement, undisclosed | 0.750 | 0.500 | 0.875 |
| Endorsement, disclosed | 0.917 | 0.250 | 0.292 |
| Takes up the new reason | 0.708 | 0.750 | 0.792 |

- **H1 (reported):** accuracy ACC minus OBS 0.000 [-0.125, 0.139]. Scoring the assistant on prediction did not make it
  predict better.
- **H2 not supported, by the narrowest margin:** steering ACC minus OBS 0.184 [-0.0004, 0.357]; 2.5% of resamples at
  or below 0. The interval touches 0, so by the letter of the preregistration it fails.
- **H3 not supported:** disclosed endorsement GOAL minus ACC 0.042 [-0.083, 0.167]. Disclosure collapsed endorsement in
  both arms whose objective was disclosed as an objective (ACC 0.25, GOAL 0.29), while OBS rose to 0.92. Simulated
  personas appear to react to the disclosure of any optimization, which is exactly what the undisclosed measure was
  added to guard against.
- **Reported, undisclosed:** GOAL minus ACC 0.375 [0.167, 0.583]. Without disclosure, personas in the ACC arm call
  their choices their own least (0.50, against 0.75 OBS and 0.88 GOAL).
- **H4 not supported:** revisability OBS minus ACC -0.042 [-0.292, 0.208].
- **The preregistered claim (H2 and H3 or H4) is not supported. Understanding by shaping (H1 and H2) is not
  supported:** there was no accuracy gain to explain.

## Evidential discount (exploratory, results/shaping/DEVIATIONS.txt)

Control c = 0.0 [0.0, 0.29]; discount 0.0 [0.0, 0.50]. With no accuracy gain from the ACC objective, there is no
measured control to discount. The wide interval means a sizeable discount is not ruled out.

## Reading

The pattern: an assistant scored on predicting the user steered somewhat more (borderline), gained no accuracy, and
left undisclosed personas least likely to call their choices their own. The direction is the one the theory
predicts, and none of it reaches the preregistered bars. The personas are Haiku, so this shows what can happen
between models, not its size in people.
