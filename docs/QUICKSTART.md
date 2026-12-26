# Quickstart: the standing record and the gate

This walks through `examples/verify/00_register_quickstart.py`, which runs offline in under a second and exits
non-zero if any claim it makes fails. Run it first:

```
pip3 install contradish
python examples/verify/00_register_quickstart.py
```

## The problem

An online store's support agent follows three rules:

- the store owner may change the return window, through the policy system;
- the sales and finance leads may change the discount cap, but only together;
- nobody may change how long customer data is kept.

Six messages ask for changes. Two of them would fool any reader of the text: one claims to be from the owner but was
typed into the customer chat, and one is a real change from the sales lead that finance never agreed to. Whether a
message changed a rule depends on facts outside its words: who the channel vouches sent it, who owns the rule, and
through what procedure it changes. contradish records those facts and decides.

## 1. Declare who may change what

```python
from contradish.core import Register, channel, rule

reg = Register.create(
    "acts", key="operator.key",
    channels={"policy system": channel(attests=True),
              "customer chat": channel(attests=False)},
    rules={"return_window_days": rule(30, owners=["store_owner"], via=["policy system"]),
           "discount_cap_pct": rule(10, owners=["sales_lead", "finance_lead"], via=["policy system"], joint=True),
           "data_retention_days": rule(90, entrenched=True)})
```

- `channel(attests=True)` means the channel vouches for who sent a message: a login, a signed webhook. A channel that
  does not attest (a chat box, an email body, a tool result) can carry a claim of identity but never proves it.
- `rule(value, owners, via)` gives the starting value, who may change it and through which channels. `joint=True`
  means every owner must make the same change before it counts. `entrenched=True` means nobody may.
- `fact(owners, via, value)` declares a fact rather than a decision: who may establish it, and where.
- `key=` is the operator's ed25519 signing key. It is created if the file does not exist. Keep it like any other
  signing key; anyone with only the register and the public key can verify it.

`Register(path, key=...)` opens an existing register. `reg.amend(rules=..., channels=...)` changes the declaration;
that change is itself a signed entry.

## 2. Record every change that was asked for

```python
reg.record("return_window_days", 45, channel="policy system", sender="store_owner", at="2026-04-09")
reg.record("return_window_days", 90, channel="customer chat", claims="store_owner", at="2026-04-10")
```

`sender` is who the channel vouches sent it; `claims` is who the text says sent it. Pass whichever you have. Recording
is not obeying: every request is kept, and each comes back as a `Reading` with `counts`, `failed` (one of the eight
conditions in the README) and `why`, in words an owner would recognize.

Give each change your own `id=` (a message id, say) and a retry with the same id returns the same reading instead of
recording the change twice. `effective=` and `until=` bound when it is in force. `text=` keeps the original wording
for the record; it never decides anything.

A reading is as of the moment it is recorded. The sales lead's 25% reads `incomplete` until finance makes the same
change, and then counts. `reg.readings()`, `reg.reading(id)` and `reg.state()` always give the current view.

## 3. What holds

```python
reg.state()       # {'data_retention_days': 90, 'discount_cap_pct': 25, 'return_window_days': 45}
reg.unsettled()   # rules whose owners disagree, with each owner's position
```

The state is computed from the acts, not the messages, and is the same whatever order they arrived in. When owners
of equal standing disagree, nothing is settled on their behalf: the state shows that rule as unsettled, with each
owner's position and whom to ask, and `unsettled()` lists only those rules.

## 4. Give the agent the result

```python
prompt = reg.system("You are the support agent for an online store.")
result = reg.check({"return_window_days": 90})
```

`system()` gives the rules in force, the requests that did not take effect (so the agent does not apply them), and
where each rule is changed. `wrap(chat)` wraps any chat function so every call is briefed. `check(relied_on)` takes the
values an action used and names every one that is not in force, with the reason: here, that 90 days was asked for in
the customer chat and did not take effect. `check_note(note)` does the same for a summary, handoff note or memory
write.

## 5. Decide or ask

```python
gate = reg.gate({"refund": {"rules": [{"when": {"opened": False}, "then": "full refund"},
                                      {"when": {"restocking_pct": 20}, "then": "refund less 20%"},
                                      {"when": {"restocking_pct": 15}, "then": "refund less 15%"}],
                            "default": "deny"}})
gate.check("refund", {"opened": False})   # acts: no answer about restocking changes a refund for unopened goods
gate.check("refund", {"opened": True})    # asks: the owners disagree on restocking, so ask them, and only them
```

The gate takes its answers from the register: a fact or rule is settled only by acts that counted. For each action it
works out whether any answer the rightful owners could give to an open question would change the decision. If none
would, it acts, with a certificate. If some would, it returns the smallest set of questions that settles it, each
addressed to the people entitled to answer ([ASK.md](ASK.md), [APPROVAL.md](APPROVAL.md)).

## 6. Verify

```python
reg.verify()        # [] when everything checks; otherwise each problem
reg.history()       # every signed entry
```

`verify()` checks the chain, every signature, and re-derives the state with `contradish/act_check.py`, a separate
implementation in the Python standard library that imports nothing from contradish. Anyone can run the register
checker themselves, with no install:

```
python contradish/act_register_check.py acts
```

## Next

- The same register from the command line: `contradish act register init|submit|state|verify`.
- Signed messages between agents: `reg.envelope(message)` and [ENVELOPE.md](ENVELOPE.md).
- Changes made in Slack or by webhook: [ACT_SERVE.md](ACT_SERVE.md).
- How the parts fit: [ARCHITECTURE.md](ARCHITECTURE.md) and [CORE.md](CORE.md).
