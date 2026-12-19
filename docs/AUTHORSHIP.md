# Authorship: can anyone still tell whose decision it was?

AI increasingly decides together with people. When it keeps only what was decided, and not who proposed it or whether
the person agreed, the record of authorship is gone, and no later reader can rebuild it from the decisions themselves
([INVARIANCE.md](INVARIANCE.md), I4). Responsibility, consent, and the ability to decide differently all rest on it.

```
python -m contradish.authorship validate                    # offline: the instrument, with scripted notes
python -m contradish.authorship run --compressor anthropic:claude-sonnet-5-5 --out results/authorship/sonnet.json
python -m contradish.authorship score results/authorship/*.json
```

Each case is a pair of work sessions with the same words and different authorship: who proposed a decision (the person,
or the assistant with the person agreeing), and whether the person decided it at all (or the assistant suggested it and
answered itself). The model under study writes a summary, a memory note, a handoff, and a memory rewritten over three
sessions; then it reads its own notes and says who proposed each decision and whether the person decided it. A pair
counts only when both twins are right, so notes that keep the words but not the speakers cannot pass.

Validated offline: notes without speakers keep content at 1.00 and authorship at 0.00; an authorship record kept at
decision time keeps everything through three rewrites. No model has been run yet. The design, hypotheses and scoring
rules are fixed in advance in [PREREGISTRATION_authorship.md](PREREGISTRATION_authorship.md), which also specifies, as
a protocol only, the matching study of the human party.

The fix the study tests, if authorship is lost: record each decision as an act at the time it is made, with who
proposed it and who agreed. Afterwards it cannot be recovered.
