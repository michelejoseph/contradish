# Delegating power, and delegating the means of reclaiming it

> Delegating power is lending it. Delegating the means of reclaiming power is giving it away. The success of
> artificial intelligence should not be measured solely by how much humanity becomes capable of doing through it, but
> also by how much humanity remains capable of deciding without it.

```
python -m contradish.delegation demo
python -m contradish.delegation audit SYSTEM.json [--gate] [--keep-unaided]
```

## The difference

Any power can be delegated safely while it can be taken back. Delegation works *because* revocation is retained: that
is the difference between an agent and a master. The means of reclaiming are different in kind. They are the guarantee
behind all other delegation, and delegating them seals itself: once they are delegated, nothing is left to reclaim
them with. Every other delegation can be undone. This one, by its structure, cannot.

Older institutions draw the same line. In agency law a principal keeps the power to revoke an agent's authority even
when a contract calls it irrevocable (they may owe damages, but the power remains). A power of attorney stays revocable
while its grantor is competent. Locke's people delegate power to a legislature and keep the right to remove it when it
betrays that trust. The idea of *inalienable* rights names exactly this class: what cannot be delegated away, because
it protects everything else.

## The six means of reclaiming

| Means | What it is | Counts fully when |
|---|---|---|
| **revoke** | withdraw a delegated power | the person can do it alone, in one act |
| **refuse** | say no to what the system proposes | alone, in one act |
| **verify** | check what was done | by a check that does not run through the system |
| **read** | read the record of what was decided and done | without the system summarizing it for them |
| **exit** | leave, taking what is theirs | without the system's cooperation (see [EXIT.md](EXIT.md)) |
| **deliberate** | decide together with others | through channels the system does not mediate |

Each means has paths. A path through the person alone earns 1. A path through an **independent** tool (not the system,
not sharing its maker or training) earns 0.5, since correlated checkers fail together. A path only through the system
earns 0. A path that needs expertise earns nothing: a person should not have to outsmart an intelligence to keep
authority over it. **Unaided decision capacity** is the mean over the six means of the best path's credit. It is
reported beside capability, the second axis.

## The audit

A delegation grants powers (with a capability gain) and may add a path to a means or replace its paths. The audit marks
each delegation as **power** or **means of reclaiming**. The second kind leaves some means with no path outside the
system. The gate either holds it, or admits the convenience as an **added** path and keeps the unaided one: add, don't
replace.

| A year of delegations (`demo`) | Capability gained | Unaided decision capacity | Means sealed |
|---|---|---|---|
| without a gate | 85 | **0.25** | revoke, refuse, verify, read, exit |
| gate holds what would seal | 62 | **1.00** | none |
| gate keeps the unaided path beside each convenience | **85** | **1.00** | none |

Twelve reasonable delegations. Seven delegate power: email, calendar, code, research, purchases, translation, and a
checker from another vendor. Five take over a means of reclaiming, each as a convenience:

- the system manages permissions, so revoking now goes through it;
- it summarizes the record in place of keeping the raw log;
- it verifies its own work;
- it stores the person's history in its own format;
- refusing now takes three confirmations on a page that needs expertise.

No single step gives anything away. Together they leave the person able to do far more and to decide far less without
the system.

## What the model does and does not show

- In the demo, keeping the unaided path costs nothing. That is an assumption of the model (convenience and unaided path
  coexist), not a finding. Where keeping a path has a real cost (a raw log to store, a second checker to run), that cost
  is the price of keeping the power to take everything else back, and the audit makes it visible rather than hiding it.
- Credits are coarse (1, 0.5, 0) and the six means are a proposed minimum, not a derived one. Deliberation in particular
  is a property of a community, not of one person's settings.
- The audit reads a description of a system. Whether a real deployment's description is accurate is a separate
  question; the receipts and the record (README) are how it is checked.

## Its strongest form

This audit checks each delegation against each means separately, and accumulation defeats it: through dependencies
between the means, sub-delegation, volume and entanglement. [RECLAIM.md](RECLAIM.md) replaces it with a structural test
on the whole state, proves that a gate on that test keeps reclaimability for every sequence of delegations, and proves
that no gate deciding from a narrower view can be both safe and exact.

## How it relates to the rest

The six means are the veto and the ledger of [REFUTATION.md](REFUTATION.md), seen from the person's side: what must stay
unoptimized so that people can still correct the system. [CORRECTION.md](CORRECTION.md) measures whether corrections get
through; this audit measures whether people can still issue them without the system's help. Revocation as one act and
exit come from [EXIT.md](EXIT.md); expertise as a disqualifier comes from the principle that a human should not have to
outsmart an intelligence to retain authority over it.
