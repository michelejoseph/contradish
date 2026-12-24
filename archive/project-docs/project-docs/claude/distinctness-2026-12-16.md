# What makes contradish distinct, and where to integrate (2026-12-16)

**Michele's ask:** be distinct from anything else in the field; go to first principles; find where to integrate; become a household name.

## Occupied ground (checked by web search on 2026-12-16)
- **Data must not steer control:**
  - CaMeL (Google DeepMind): control and data flow separated, with capabilities.
  - FIDES (Microsoft): integrity and confidentiality labels; shipped in Agent Framework in May 2026.
  - The contradish envelope overlaps with these as an idea.
- **Agent authorization:**
  - IETF drafts (AI-Auth with AWS, Zscaler, Ping, OpenAI and Okta authors; AAP; AIMS).
  - OpenID AuthZEN profiles for MCP (June 2026).
- **Privacy flows:** contextual integrity benchmarks (CI-Bench from DeepMind, CI-Work from Microsoft, MuPPET, PiSAs).

## First-principles distinctions
| Field | Assumes | contradish |
|---|---|---|
| Information flow control | trust belongs to a channel | authority belongs to a target; scope capture (76-89%) can't be expressed as trusted/untrusted |
| Authorization | the question is the agent's action | also belief and obligation; disputes between equal owners go back to them |
| Contextual integrity | norms are learnable social facts | consent is a constituted act (the ladder's record rung) |
| All three | decide at a moment | nobody governs what survives while AI rewrites itself (memory, compaction, handoff, model swap). FIDES notes conversation-history taint and avoids it rather than answering it |

## Unoccupied, and contradish's most original work
Governing what AI may forget: carry, conservation, retention, the forgetting floor. "AI forgets constantly; nobody governs what it is allowed to forget."

## Where to integrate
- Underneath and after FIDES and CaMeL: supply per-target standing labels, and carry them through compaction.
- The memory layer: Mem0, Letta, Zep, and the compaction hooks of the Claude and OpenAI agent SDKs. A check at each memory write that refuses to drop what someone retains a right to establish.

## Household name: recommendation
- Name a felt failure, the way Willison named prompt injection: scope capture, and laundering or silent forgetting.
- Three things, none of them more theory:
  1. A headline number on real models (the retention study; needs API credit).
  2. One integration into an existing memory layer.
  3. A paper: "Constituted facts: what AI cannot learn and must not forget" (non-derivability, ladder, forgetting floor, scope capture; credit Slepian-Wolf, Witsenhausen, Searle, Pearl).
- Feature freeze until at least one exists. Five modules were added in this session alone. Notes from 12-13: 15 stars, about zero real users.
