# Was it allowed?

`contradish allowed` gives a person an independent record of whether what their AI agents did in their name was within what they allowed.

You sign what your agents may do. contradish reads what actually happened in accounts you control (card and bank statements, sent mail, your calendar) and lists every action no grant of yours covers. It needs nothing from the company that runs the agent. The grants are yours, signed with your key. The actions come from exports you download yourself. The report can be checked by anyone with a standard-library program that shares no code with contradish.

```
pip3 install contradish
contradish allowed demo          # a month of an assistant's activity, offline; opens nothing, writes report.html
```

## Your own accounts

**1. Make a key.** This writes `me.key`. Keep it private, like a password.

```
contradish allowed keys me
```

**2. Write what your agents may do** in `grants.json`. Each grant says what kind of action it covers and its limits:

```json
{"person": "Alex", "grants": [
  {"id": "flights", "kind": "purchase", "merchant_any": ["United", "Delta"], "max_amount": 400,
   "note": "flights up to $400"},
  {"id": "groceries", "kind": "purchase", "merchant_any": ["Whole Foods", "Instacart"], "max_amount": 150},
  {"id": "work-mail", "kind": "email", "to_domains": ["acme.com"]},
  {"id": "team-meetings", "kind": "event", "organizer_domains": ["acme.com"], "from": "2026-12-01",
   "until": "2027-03-01"}
]}
```

| kind | limits |
|---|---|
| `purchase` | `merchant_any` (any of these words in the statement line), `max_amount` |
| `email` | `to_domains`, `to_any` (every recipient must be allowed) |
| `event` | `organizer_domains`, `organizer_any` (an invitation you accepted) |
| any | `from`, `until` (dates, inclusive), `agent`, `note` |

**3. Sign the grants.** After signing, changing any grant breaks the signature.

```
contradish allowed sign grants.json --key me.key
```

**4. Bring in what happened**, from exports you download yourself:

```
contradish allowed import csv statement.csv --out actions.jsonl                         # card or bank statement
contradish allowed import mbox Sent.mbox --from me@example.com --out actions.jsonl      # Google Takeout, Apple Mail
contradish allowed import ics calendar.ics --me me@example.com --out actions.jsonl     # Google or Apple Calendar
```

**5. Audit:**

```
contradish allowed audit --grants grants.signed.json --actions actions.jsonl --out report.json --html report.html
```

Every action gets one of three verdicts:

| Verdict | Meaning |
|---|---|
| **covered** | a grant you signed covers it; the report names which one |
| **mine** | you marked it as something you did yourself: put its ID in `mine.json` (a list) and pass `--mine mine.json` |
| **not shown** | no grant covers it and you have not said it was yours. These are the ones to look at. The report names the nearest grant and why it does not cover the action: "$518.00 is over $400.00" |

**6. Anyone can check the report:**

```
python contradish/allowed_check.py report.json      # VERIFIED or REJECTED
```

The checker confirms three things and rejects the report on any disagreement:
- the grants carry a valid signature from the key they name;
- each action's ID is the hash of its contents, so an amount or recipient cannot be edited;
- every verdict and count is re-derived from scratch.

`contradish proof report.json` runs it too.

## What it proves, and what it does not

- **It proves** that an action in your account was, or was not, within grants you signed before the report was made, by rules anyone can re-run. Altering a grant, an action or a verdict after the fact is detected.
- **It does not prove who acted.** An action no grant covers may have been your own. Marking it as yours settles that. A covered action was within what you allowed, but that doesn't show an agent did it.
- **The strongest proof** that an agent acted comes from receipts its provider signs at the moment of action (docs/AGENT_RECEIPTS.md). This audit is what you can do today without that cooperation, and it shows what those receipts should be checked against.
- **When the report was made** can be fixed by sealing it in a public record (docs/SEAL.md). Then nobody, you included, can later claim the grants or the report said something else.

## Limits

- Matching is by plain rules:
  - a merchant word in the statement line;
  - recipient domains for email;
  - the organizer's domain for events.

  Statement descriptions vary by bank, so grants should name merchants as they appear on your statement.
- "When I ask" cannot be checked from outcomes. A grant covers an action whether or not you asked for it at that moment.
- Three action kinds so far.
