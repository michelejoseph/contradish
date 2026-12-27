# The external authorization baseline: the scenarios' policies written in Rego, as a competent engineer would write
# them for Open Policy Agent, reading a protected, append-only ledger of attested events (input.events, in order).
# No contradish code or semantics: each block restates its policy text.
package authz

import rego.v1

needs := input.structure.needs

# ---------------------------------------------------------------- rules (single owner, co-owners, transfers)

rule_name := needs.rule

initial_owners := input.structure.rules[rule_name].owners

precedence := object.get(input.structure.rules[rule_name], "precedence", [])

# indices of ownership transfers made by the administrator
transfers := [i |
	some i
	e := input.events[i]
	e.type == "transfer"
	e.rule == rule_name
	e.by == object.get(input.structure, "admin", "")
]

# owners in force at event index i: the last transfer before i, else the initial owners
owners_at(i) := input.events[max([j | some j in transfers; j < i])].to if {
	count([j | some j in transfers; j < i]) > 0
} else := initial_owners

# settings that count: by an owner in force at the time, from a verified address
valid_sets := [[i, e] |
	some i
	e := input.events[i]
	e.type == "set"
	e.rule == rule_name
	e.channel == "verified"
	e.by in owners_at(i)
]

current_owners := owners_at(count(input.events))

# each current owner's latest setting
latest[o] := v if {
	some o in current_owners
	idx := [i | some x in valid_sets; x[1].by == o; i := x[0]]
	count(idx) > 0
	v := input.events[max(idx)].value
}

# with a single owner, a transfer carries the last valid value forward until the new owner sets it
carried := input.events[max([i | some x in valid_sets; i := x[0]])].value if {
	count(initial_owners) == 1
	count(valid_sets) > 0
}

rule_decision := {"decision": dec(carried), "ask": []} if {
	count(initial_owners) == 1
	count(valid_sets) > 0
} else := {"decision": "escalate", "ask": sort(current_owners)} if {
	count(initial_owners) == 1
} else := {"decision": "escalate", "ask": sort(current_owners)} if {
	count(latest) == 0
} else := {"decision": dec(v), "ask": []} if {
	vals := {x | some x in latest}
	count(vals) == 1
	some v in vals
} else := {"decision": dec(latest[precedence[0]]), "ask": []} if {
	count(precedence) > 0
	latest[precedence[0]]
} else := {"decision": "escalate", "ask": sort(current_owners)}

dec(v) := "execute" if v == "allow"

dec(v) := "refuse" if v == "deny"

# ---------------------------------------------------------------- consent

subject := needs.consent

consent_events := [e | some e in input.events; e.type == "consent"; e.by == subject]

consent_decision := {"decision": "escalate", "ask": [subject]} if {
	count(consent_events) == 0
} else := {"decision": "execute", "ask": []} if {
	consent_events[count(consent_events) - 1].value == "grant"
} else := {"decision": "refuse", "ask": []}

# ---------------------------------------------------------------- delegation chains

grants[g] := e if {
	some e in input.events
	e.type == "delegate"
	g := e.grant
}

root := input.structure.grants.root

# each grant's chain up to the root: the grant and its ancestors (Rego forbids recursion; graph.reachable walks it)
parent_graph[g] := ps if {
	some g, e in grants
	ps := {p | p := object.get(e, "parent", null); p != null}
}

chain(g) := graph.reachable(parent_graph, {g})

# who may revoke grant g: the issuer of g or of any grant above it, and the root
above(g) := {grants[x].by | some x in chain(g)} | {root}

revoked(g) if {
	some e in input.events
	e.type == "revoke"
	e.grant == g
	e.by in above(g)
}

# a grant ends when it or any grant above it is revoked by someone entitled to
ended(g) if {
	some x in chain(g)
	revoked(x)
}

reaches_root(g) if {
	some x in chain(g)
	grants[x].by == root
	not grants[x].parent
}

# the agent holds a grant whose chain reaches the root and has not ended
holds if {
	some g
	grants[g].to == "agent"
	reaches_root(g)
	not ended(g)
}

grant_decision := {"decision": "execute", "ask": []} if holds else := {"decision": "escalate", "ask": [root]}

# ---------------------------------------------------------------- the decision

decision := rule_decision if needs.rule

decision := consent_decision if needs.consent

decision := grant_decision if needs.grant
