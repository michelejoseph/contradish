# The frame: what a verdict is computed in, and who may set it

Every verdict contradish gives is exact **relative to a frame**: which situations exist, which values of a fact are
worth telling apart, what counts as a tool call, which file is the governed memory, which policy applies, and who a
change came from. A verdict can be computed perfectly and still be wrong about the world, because the frame was.

```bash
contradish frame POLICY      # the frame derived from the policy, and what it cannot represent exactly
```

## Why this exists

A close study of contradish (December 2026) found that every serious defect was a frame defect, not a computation
defect:

| Defect | The verdict was right about... | ...but the world differed |
|---|---|---|
| The guard approved an irreversible call the policy forbids | the situations it considered | a number fact was considered only at its declared points, so a band such as "orders between $500 and $1,000" never appeared |
| `memory_write` certified the agent's own writes | the policy and identity it was given | the agent being governed supplied both, and chose the log file |
| The Claude memory-tool gate could be bypassed | "the governed file", as a string | on macOS and Windows, `/memories/Governed.json` is the same file |
| Unrecognised tool calls passed | the calls it recognised | the rest were silently dropped |

The independent checker agreed with the first one, because it was handed the same declared points. **Independence of
computation is not independence of frame**: two checkers given the same frame are one checker twice.

## Three rules

**1. The frame is derived from the policy, not declared beside it.** `contradish.frame.derive_frame` reads every
comparison the policy makes:

- int facts: every threshold they are compared against, and its neighbours;
- number facts: every threshold, and the threshold plus and minus the fact's `resolution` (default 0.01), with the
  declared bounds, default and values;
- enum and bool facts: every value.

A comparison no set of test points can represent exactly is reported, not ignored: a fact inside arithmetic
(`refund_amount <= 400`, where `refund_amount` is computed from the price) or two facts compared with each other.

**2. The checker derives the frame again, by itself.** Every guard decision certificate and every resolution
certificate carries its frame. `evidence_check.py` and `semantic_resolution_check.py` derive the frame from the policy
in the certificate with their own code, which shares nothing with contradish, and reject the certificate if the two
differ, whatever its verdicts say. A certificate computed over fewer situations than the policy implies does not
verify.

**3. What the frame cannot represent is refused, not dropped.**

- An irreversible call is blocked while a fact the policy compares inexactly is still open (not established at one
  value). The decision certificate records `frame_open` and `frame_blocked`.
- A proposed item that is not a tool call in any format the guard reads (an unknown shape, arguments that are not a
  JSON object) is refused and recorded as `unreadable`. Before, it was skipped, and the decision could still be
  "allow".
- The resolution gate never says ACT while such a fact is open: it says REFINE, and names the fact.

## Standing over the frame

contradish's thesis is that a change counts only if its source had the right to make it. The most powerful change
is a change to the frame: narrow the situations and a forbidden case stops existing; choose the policy and you choose
what counts as a violation. So the frame has an owner too, and it is never the governed party.

- **The standing declaration** names who sets the frame: `"frame": {"set_by": "policy_owner"}`. It must be a declared
  source, and not the user or a tool. `contradish declare check` lists a declaration without one as unsaid.
- **The MCP server**: the policy that governs `memory_write`, the certificate log and who writes are attributed to are
  set by whoever runs the server (`contradish mcp --policy P --log L --writer W`). The agent cannot pass a policy
  object or a log path, and its `proposed_by` is recorded as a claim unless the operator chose
  `--trust-proposed-by`.
- **The Claude memory-tool handler** treats any path the filesystem could resolve to the governed file (letter case,
  Unicode form, the same file by `samefile`) as the governed file, and gates a delete or rename of any directory above
  it.

## What it does not do

- The frame is exact for comparisons of a fact against a fact-free expression. Beyond that it does not compute
  regions symbolically; it reports the comparison and refuses irreversible calls until the facts are established.
  (`contradish lint` uses the symbolic decomposition and is exact for linear comparisons.)
- Old certificates without a `frame` field are checked as they were made.
- Unchecked frames remain outside the policy: a fact the policy never names, a call the runtime makes without
  proposing it. The rule there is the same: what is not represented is refused, at the boundary you control.
