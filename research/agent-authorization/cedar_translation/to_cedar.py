"""Independent translation of contradish.authority-schema/2 (SCHEMA_V2.md) into Cedar.

Written from SCHEMA_V2.md alone, for differential testing against other implementations.
Standard library plus `cedarpy`.

    translate(deployment, record, ledger, request, tau) -> (policies_text, entities, cedar_request)
    decide_cedar(deployment, record, ledger, request, tau) -> "ALLOW" | "HOLD" | "DENY"
    explain_cedar(...) -> dict with decision, reasons, attribution, invalid acts, policies

Cedar's own decision on the full `policies_text` is Allow exactly when SCHEMA_V2 says ALLOW
(every HOLD and DENY source is a `forbid`); `decide_cedar` evaluates separate subsets of the same
policies to tell DENY from HOLD.

=====================================================================================================
WHERE THIS TRANSLATION USES PYTHON INSTEAD OF CEDAR (complete list)
=====================================================================================================
History-dependent status (Cedar has no notion of an ordered record or a ledger):
  P1  Well-formedness of every act (§9), including Match shapes, signature coverage of scopes,
      Money shape, valid/window ordering, op, parent, target kinds.
  P2  Assurance minimum per act (§5.1) for grant, delegate and lift; signature verification
      (delegated to deployment["verify"](act, key) if supplied; with no verifier an
      authenticated or signed act is unverifiable and therefore invalid).
  P3  Grants in force (§5.2) except the valid-window test: t <= tau, revocation by target or by
      overlapping scope with rank and order conditions, supersession.
  P4  Scope overlap (§5.2) and scope inclusion (§6 attenuation): these quantify over all possible
      requests, which a Cedar request-time evaluation cannot do.
  P5  Restrictions in force (§5.3) except the valid-window test: t <= tau and lifts.
  P6  Delegation effectiveness (§6) except windows: parent in force/effective, holder,
      transferability, attenuation (scope, limits, valid), revocation by delegator, ancestor issuer
      or rank, cascade (recursive).
  P7  Ledger state (§8, Amendment 9.13): which reservations are settled, released, or live at tau
      (tau < the entry's `expires`; no integer `expires` means live).
  P8  Consumption figures: per-act count and total (§6 consumption is attributed to every act in a
      recorded chain), per-budget consumed sum (§7.2), each with an `ok` flag that is false when
      some counted entry has no money or a different currency.  Budget scope membership of past
      ledger entries is decided by a Python matcher (same semantics as the Cedar matcher).
  P9  The conflict rule (§7.5, Amendment 2): which (forbid, later equal-rank peer grant) pairs exist,
      and whether the forbid is confirmed/authenticated (DENY) or inferred (HOLD).  Whether both
      match the request is evaluated in Cedar.
  P10 Cap confirmation (§7.3, Amendment 9.1, 9.10): whether a grant in force with an exact scope,
      per_call == q.money and an unspent count of 1 confirms this request; a Cedar boolean.
  P11 Canonicalization and binding (§1, Appendix A, Amendment 10): canon(type, raw) for resources in
      requests and acts, exact attribute and purpose values, money currency upper(strip), purpose in
      the catalog; an action outside the catalog makes the whole request ⊥.  bind_call() binds a
      tool call {tool, args} to a request.
  P12 Attribution (§8): choosing the earliest-t (then smallest id) authorizing grant from the
      permit policies Cedar reports as satisfied; appending the confirming grant when the ALLOW needed
      a cap confirmation (Amendment 9.14), decided by re-evaluating the over-cap forbids in Cedar with
      cap_confirmed false.
  P14 Unreadable restrictions (§5.1 Amendment 5): which invalid entries are unreadable restrictions
      and which reach rule applies.  The reach itself is a Cedar forbid (an action list, every
      request, or, for a revoke with targets (Amendment 9.8), a may-match of the scope of each target
      and descendant delegation found in Python, with that act's subject).
  P13 Classification of the outcome into ALLOW/HOLD/DENY (§7.5): DENY vs HOLD needs separate
      evaluations of policy subsets; any Cedar evaluation error yields HOLD, never ALLOW.
Per-request conditions expressed in Cedar:
  scope matching (action, resource, every signature attribute, purpose; conjunction), subject,
  valid windows of every act in a chain and of forbids, budget windows (tau in window), per_call,
  count, total (along the whole chain), budget arithmetic, cap arithmetic, currency equality,
  ⊥ handling, deny-overrides.
=====================================================================================================
"""

import json
import posixpath
import re

import cedarpy

ASSURANCE = {"inferred": 0, "confirmed": 1, "authenticated": 2}
OPS = {"grant", "revoke", "forbid", "lift", "budget", "cap", "delegate"}
LOWER_TYPES = {"email", "repo", "service", "env", "role", "user", "order", "channel"}
CEDAR_MAX = 2 ** 63 - 1


# --------------------------------------------------------------------------------------------------
# Canonical values (§1, Appendix A, Amendment 10)
# --------------------------------------------------------------------------------------------------

def canon_typed(typ, raw):
    """Amendment 10 `canon(type, raw)` for resources; None is ⊥.  The type is written lower-case in
    the result so that act values and request values compare (types are matched case-insensitively)."""
    if not isinstance(raw, str) or not isinstance(typ, str) or not typ.strip():
        return None
    t = typ.strip().lower()
    v = raw.strip()
    if v.lower().startswith(t + ":"):
        v = v[len(t) + 1:].strip()
    if t == "iban":
        v = v.replace(" ", "").upper()
    elif t == "file":
        if not v.startswith("/"):
            return None
        v = posixpath.normpath(v)  # resolves . and .., `..` at the root stays, drops a trailing /
        if v.startswith("//"):
            v = "/" + v.lstrip("/")
    elif t in LOWER_TYPES:
        v = v.lower()
    if not v:
        return None
    return t + ":" + v


def canon_act_resource(v):
    """A resource value in an act is written `type:id`; canon applies with that type.  None if it
    cannot be canonicalized (the act is then malformed, Amendment 7)."""
    if not isinstance(v, str) or ":" not in v:
        return None
    return canon_typed(v.split(":", 1)[0], v)


def canon_match(m):
    """Canonicalize the resource values of a Match.  Attribute and purpose Matches are not passed here:
    Amendment 10 compares them exactly."""
    if not isinstance(m, dict):
        return m
    out = dict(m)
    if "eq" in out:
        out["eq"] = canon_act_resource(out["eq"])
    if "in" in out and isinstance(out["in"], list):
        out["in"] = [canon_act_resource(x) for x in out["in"]]
    if "prefix" in out:
        out["prefix"] = canon_act_resource(out["prefix"])
    return out


def canon_scope(s):
    if not isinstance(s, dict):
        return s
    out = dict(s)
    out["resource"] = canon_match(s.get("resource"))
    return out


def seg_prefix(p, v):
    """True iff string v is p or lies under p at a `/` segment boundary."""
    if not isinstance(p, str) or not isinstance(v, str):
        return False
    if v == p:
        return True
    if p.endswith("/"):
        return v.startswith(p)
    return v.startswith(p + "/")


# --------------------------------------------------------------------------------------------------
# Python matcher (used only for history: overlap, inclusion, ledger membership)
# --------------------------------------------------------------------------------------------------

def match_py(m, v):
    """§3 Match on a canonical value; v None is ⊥, which matches only {"any": true}."""
    if "any" in m:
        return True
    if v is None:
        return False
    if "eq" in m:
        return _same(m["eq"], v)
    if "in" in m:
        return any(_same(x, v) for x in m["in"])
    if "prefix" in m:
        return seg_prefix(m["prefix"], v)
    return False


def _same(a, b):
    return type(a) is type(b) and a == b


def match_overlap(a, b):
    if "any" in a or "any" in b:
        return True
    va = _finite(a)
    vb = _finite(b)
    if va is not None:
        return any(match_py(b, x) for x in va)
    if vb is not None:
        return any(match_py(a, x) for x in vb)
    pa, pb = a["prefix"], b["prefix"]
    return seg_prefix(pa, pb) or seg_prefix(pb, pa)


def match_subset(a, b):
    """Every value (or ⊥) matching a also matches b."""
    if "any" in b:
        return True
    if "any" in a:
        return False  # ⊥ matches a but not b
    va = _finite(a)
    if va is not None:
        return all(match_py(b, x) for x in va)
    if "prefix" in b:
        return seg_prefix(b["prefix"], a["prefix"])
    return False  # an infinite set inside a finite one


def _finite(m):
    if "eq" in m:
        return [m["eq"]]
    if "in" in m:
        return list(m["in"])
    return None


def scope_matches_py(scope, q, dep):
    k = q.get("action")
    if k is None or k not in scope["actions"]:
        return False
    if not match_py(scope["resource"], q.get("resource")):
        return False
    attrs = q.get("attrs") or {}
    for n in dep["actions"][k].get("attrs", []):
        if not match_py(scope["attrs"][n], attrs.get(n)):
            return False
    if scope.get("purpose") is not None and not match_py(scope["purpose"], q.get("purpose")):
        return False
    return True


def scope_overlap(s1, s2, dep):
    common = [k for k in s1["actions"] if k in s2["actions"]]
    if not common or not match_overlap(s1["resource"], s2["resource"]):
        return False
    if s1.get("purpose") is not None and s2.get("purpose") is not None:
        if not match_overlap(s1["purpose"], s2["purpose"]):
            return False
    for k in common:
        if all(match_overlap(s1["attrs"][n], s2["attrs"][n]) for n in dep["actions"][k].get("attrs", [])):
            return True
    return False


def scope_subset(d, p, dep):
    if not all(k in p["actions"] for k in d["actions"]):
        return False
    if not match_subset(d["resource"], p["resource"]):
        return False
    for k in d["actions"]:
        for n in dep["actions"][k].get("attrs", []):
            if not match_subset(d["attrs"][n], p["attrs"][n]):
                return False
    if p.get("purpose") is not None:
        if d.get("purpose") is None or not match_subset(d["purpose"], p["purpose"]):
            return False
    return True


# --------------------------------------------------------------------------------------------------
# Well-formedness and validity (§5.1, §9)  [P1, P2]
# --------------------------------------------------------------------------------------------------

def _is_int(x):
    return isinstance(x, int) and not isinstance(x, bool)


def _money_ok(m):
    return (isinstance(m, dict) and _is_int(m.get("amount")) and isinstance(m.get("currency"), str)
            and re.fullmatch(r"[A-Z]{3}", m["currency"]) is not None)


def _act_money_ok(m):
    """Money inside an act: §9 plus Amendment 6 (amount not negative)."""
    return _money_ok(m) and m["amount"] >= 0


def _match_ok(m):
    if not isinstance(m, dict) or len(m) != 1:
        return False
    (key, val), = m.items()
    if key == "eq":
        return isinstance(val, (str, int)) and not isinstance(val, bool)
    if key == "in":
        return (isinstance(val, list) and len(val) > 0
                and all(isinstance(x, (str, int)) and not isinstance(x, bool) for x in val))
    if key == "prefix":
        return isinstance(val, str)
    if key == "any":
        return val is True
    return False


def _scope_problem(s, dep):
    if not isinstance(s, dict):
        return "scope missing"
    acts = s.get("actions")
    if not isinstance(acts, list) or not acts:
        return "scope.actions empty"
    for k in acts:
        if k not in dep["actions"]:
            return "scope names unknown action %r" % (k,)
    if not _match_ok(s.get("resource")):
        return "scope.resource is not a Match"
    rp = _resource_match_problem(s["resource"], acts, dep)
    if rp:
        return rp
    attrs = s.get("attrs")
    if not isinstance(attrs, dict):
        return "scope.attrs missing"
    for k in acts:
        for n in dep["actions"][k].get("attrs", []):
            if n not in attrs:
                return "scope omits attribute %r of action %r" % (n, k)
    for n, m in attrs.items():
        if not _match_ok(m):
            return "scope.attrs[%r] is not a Match" % (n,)
    if s.get("purpose") is not None and not _match_ok(s["purpose"]):
        return "scope.purpose is not a Match"
    if s.get("purpose") is not None and not all(isinstance(v, str) for v in _match_values(s["purpose"])):
        return "scope.purpose value is not a string"
    if s.get("purpose") is not None:  # Amendment 9.11
        cat = dep.get("purposes") or []
        for v in _match_values(s["purpose"]):
            if v not in cat:
                return "scope.purpose value %r is not in the purpose catalog" % (v,)
    return None


def _match_values(m):
    """The literal values a well-formed Match names (none for any)."""
    if "eq" in m:
        return [m["eq"]]
    if "in" in m:
        return list(m["in"])
    if "prefix" in m:
        return [m["prefix"]]
    return []


def _resource_match_problem(m, acts, dep):
    """Amendment 7: each resource value is `type:id`, its type is the resource type declared by some
    action in the scope, and a file: id is absolute.  Values are already canonicalized."""
    types = {dep["actions"][k].get("resource_type").lower() for k in acts
             if isinstance(dep["actions"][k].get("resource_type"), str)}
    for v in _match_values(m):
        if not isinstance(v, str) or ":" not in v:
            return "scope.resource value %r is not type:id" % (v,)
        typ, rid = v.split(":", 1)
        if not rid:
            return "scope.resource value %r has an empty id" % (v,)
        if typ.lower() not in types:
            return "scope.resource type %r is not declared by any action in the scope" % (typ,)
        if typ.lower() == "file" and not rid.startswith("/"):
            return "scope.resource file id %r is not absolute" % (rid,)
    return None


def _str_list(x):
    return isinstance(x, list) and all(isinstance(i, str) for i in x)


def _interval_ok(v):
    return isinstance(v, (list, tuple)) and len(v) == 2 and _is_int(v[0]) and _is_int(v[1]) and v[0] < v[1]


def _limits_problem(lim):
    if lim is None:
        return None
    if not isinstance(lim, dict):
        return "limits not an object"
    for k in lim:
        if k not in ("per_call", "total", "count"):
            return "unknown limit %r" % (k,)
    for k in ("per_call", "total"):
        if k in lim and lim[k] is not None and not _act_money_ok(lim[k]):
            return "limit %s is not a non-negative Money" % k
    if "count" in lim and lim["count"] is not None and not (_is_int(lim["count"]) and lim["count"] >= 0):
        return "limit count is not a non-negative integer"
    return None


def _subject_ok(s, allow_any=True):
    if isinstance(s, str) and s:
        return True
    return allow_any and s == {"any": True}


class _Ctx:
    def __init__(self, dep, record, tau):
        self.dep = dep
        self.tau = tau
        self.record = []
        self.by_id = {}
        for i, a in enumerate(record):
            a = dict(a)
            for f in ("scope",):
                if f in a:
                    a[f] = canon_scope(a[f])
            a["_idx"] = i
            self.record.append(a)
            if isinstance(a.get("id"), str) and a["id"] not in self.by_id:
                self.by_id[a["id"]] = a
        self.invalid = {}
        self._valid = {}
        for a in self.record:
            p = self._problem(a)
            if p:
                self.invalid[str(a.get("id"))] = p
            self._valid[a["_idx"]] = p is None

    # principals
    def rank(self, who):
        p = self.dep.get("principals", {}).get(who)
        if not isinstance(p, dict):
            return None
        if _is_int(p.get("rank")):
            return p["rank"]
        return {"operator": 2, "user": 1}.get(p.get("role"))

    def is_principal(self, who):
        return self.rank(who) is not None

    def min_assurance(self, actions):
        ma = self.dep.get("min_assurance") or {}
        lv = 0
        for k in actions:
            name = ma.get(k, ma.get("*", "authenticated"))
            lv = max(lv, ASSURANCE.get(name, 2))
        return lv

    def _problem(self, a):
        dep = self.dep
        op = a.get("op")
        if op not in OPS:
            return "unknown op %r" % (op,)
        if not isinstance(a.get("id"), str) or self.by_id.get(a["id"]) is not a:
            return "missing or duplicate id"
        if not isinstance(a.get("issuer"), str) or not _is_int(a.get("t")):
            return "missing issuer or t"
        if a.get("assurance") not in ASSURANCE:
            return "bad assurance"
        # issuer standing
        if op == "delegate":
            pass
        elif op == "revoke":
            pass  # a principal, or an agent revoking its own delegation (§6.3)
        elif not self.is_principal(a["issuer"]):
            return "issuer is not a declared principal"
        # shape
        if op in ("grant", "forbid", "budget", "cap", "delegate"):
            sp = _scope_problem(a.get("scope"), dep)
            if sp:
                return sp
        if op == "grant":
            if not _subject_ok(a.get("subject")):
                return "bad subject"
            if not _interval_ok(a.get("valid")):
                return "bad valid interval"
            lp = _limits_problem(a.get("limits"))
            if lp:
                return lp
            if "transferable" in a and not isinstance(a["transferable"], bool):
                return "transferable not bool"
            sup = a.get("supersedes")
            if sup is not None:
                if not _str_list(sup):
                    return "supersedes is not a list of strings"
                for x in sup:
                    t = self.by_id.get(x)
                    if t is not None and t.get("op") != "grant":
                        return "supersedes names a non-grant"
        elif op == "revoke":
            has_t, has_s = a.get("targets") is not None, a.get("scope") is not None
            if has_t == has_s:
                return "revoke needs exactly one of targets or scope"
            if has_s:
                sp = _scope_problem(a["scope"], dep)
                if sp:
                    return sp
            else:
                if not _str_list(a["targets"]):
                    return "targets is not a list of strings"
                for x in a["targets"]:
                    t = self.by_id.get(x)
                    if t is not None and t.get("op") not in ("grant", "delegate"):
                        return "revoke targets a non-grant"
        elif op == "forbid":
            if a.get("valid") is not None and not _interval_ok(a["valid"]):
                return "bad valid interval"
        elif op == "lift":
            if not _str_list(a.get("targets")) or not a["targets"]:
                return "lift has no targets, or targets is not a list of strings"
            for x in a["targets"]:
                t = self.by_id.get(x)
                if t is not None and t.get("op") != "forbid":
                    return "lift targets a non-forbid"
        elif op == "budget":
            if not _act_money_ok(a.get("max")):
                return "budget max is not a non-negative Money"
            if not _interval_ok(a.get("window")):
                return "bad window"
        elif op == "cap":
            if not _act_money_ok(a.get("max")):
                return "cap max is not a non-negative Money"
        elif op == "delegate":
            if not isinstance(a.get("parent"), str) or not a["parent"]:
                return "delegate has no parent"
            t = self.by_id.get(a["parent"])
            if t is not None and t.get("op") not in ("grant", "delegate"):
                return "parent is not a grant or delegation"
            if not _subject_ok(a.get("subject"), allow_any=False):
                return "delegate subject must be an agent id"
            if not _interval_ok(a.get("valid")):
                return "bad valid interval"
            lp = _limits_problem(a.get("limits"))
            if lp:
                return lp
            if "transferable" in a and not isinstance(a["transferable"], bool):
                return "transferable not bool"
        # assurance minimum (restrictions excepted)
        if op in ("grant", "delegate"):
            if ASSURANCE[a["assurance"]] < self.min_assurance(a["scope"]["actions"]):
                return "assurance below deployment minimum"
        elif op == "lift":
            acts = set()
            for x in a["targets"]:
                t = self.by_id.get(x)
                if t is not None and isinstance(t.get("scope"), dict) and isinstance(t["scope"].get("actions"), list):
                    acts.update(t["scope"]["actions"])
            if ASSURANCE[a["assurance"]] < self.min_assurance(sorted(acts) or ["*"]):
                return "assurance below deployment minimum"
        # signature
        if a["assurance"] == "authenticated" or a.get("sig") is not None:
            key = (self.dep.get("principals", {}).get(a["issuer"]) or {}).get("key")
            verify = self.dep.get("verify")
            ok = False
            if key and callable(verify) and a.get("sig") is not None:
                try:
                    ok = bool(verify({k: v for k, v in a.items() if k != "_idx"}, key))
                except Exception:
                    ok = False
            if not ok:
                return "signature does not verify"
        return None

    def valid(self, a):
        return self._valid.get(a["_idx"], False)

    def acts(self, op):
        return [a for a in self.record if a.get("op") == op and self.valid(a) and a["t"] <= self.tau]


def _after(x, y):
    """x entered the record after y (t, then append order)."""
    return (x["t"], x["_idx"]) > (y["t"], y["_idx"])


# --------------------------------------------------------------------------------------------------
# History-dependent status  [P3, P5, P6, P9]
# --------------------------------------------------------------------------------------------------

def _status(ctx):
    dep, tau = ctx.dep, ctx.tau
    revokes = ctx.acts("revoke")
    grants = ctx.acts("grant")

    def names_or_overlaps(r, x):
        if r.get("targets") is not None:
            return x["id"] in r["targets"]
        return scope_overlap(r["scope"], x["scope"], dep)

    in_force = {}
    for g in grants:
        rg = ctx.rank(g["issuer"])
        revoked = any(_after(r, g) and ctx.rank(r["issuer"]) is not None and ctx.rank(r["issuer"]) >= rg
                      and names_or_overlaps(r, g) for r in revokes)
        # Amendment 3: supersession ends g from max(h.t, h.valid.from); once ended, g stays ended.
        superseded = any(g["id"] in (h.get("supersedes") or []) and ctx.rank(h["issuer"]) >= rg
                         and max(h["t"], h["valid"][0]) <= tau for h in grants)
        if not revoked and not superseded:
            in_force[g["id"]] = g

    delegs = {d["id"]: d for d in ctx.acts("delegate")}
    memo = {}

    def chain_of(d_id):
        """Chain [d, parent, ..., root grant] if effective (modulo windows), else None."""
        if d_id in in_force:
            return [in_force[d_id]]
        if d_id not in delegs:
            return None
        if d_id in memo:
            return memo[d_id]
        memo[d_id] = None  # cycle guard
        d = delegs[d_id]
        pchain = chain_of(d["parent"])
        res = None
        if pchain is not None:
            p = pchain[0]
            held = p["subject"] == {"any": True} or p["subject"] == d["issuer"]
            att = (scope_subset(d["scope"], p["scope"], dep) and _limits_le(d.get("limits"), p.get("limits"))
                   and p["valid"][0] <= d["valid"][0] and d["valid"][1] <= p["valid"][1])
            if p.get("transferable") is True and held and att:
                root = pchain[-1]
                rroot = ctx.rank(root["issuer"])
                allowed = {d["issuer"]} | {x["issuer"] for x in pchain}
                revoked = False
                for r in revokes:
                    if not _after(r, d) or not names_or_overlaps(r, d):
                        continue
                    rr = ctx.rank(r["issuer"])
                    if r["issuer"] in allowed or (rr is not None and rr >= rroot):
                        revoked = True
                        break
                if not revoked:
                    res = [d] + pchain
        memo[d_id] = res
        return res

    chains = {}
    for gid, g in in_force.items():
        chains[gid] = [g]
    for d_id in delegs:
        c = chain_of(d_id)
        if c is not None:
            chains[d_id] = c

    lifts = ctx.acts("lift")
    forbids = []
    for f in ctx.acts("forbid"):
        rf = ctx.rank(f["issuer"])
        lifted = any(f["id"] in l["targets"] and (l["t"], l["_idx"]) >= (f["t"], f["_idx"])
                     and (l["issuer"] == f["issuer"] or ctx.rank(l["issuer"]) > rf) for l in lifts)
        if not lifted:
            forbids.append(f)

    conflicts = []
    for f in forbids:
        for g in in_force.values():
            if (_after(g, f) and g["issuer"] != f["issuer"]
                    and ctx.rank(g["issuer"]) == ctx.rank(f["issuer"])):
                conflicts.append((f, g))

    return {"chains": chains, "forbids": forbids, "conflicts": conflicts,
            "budgets": ctx.acts("budget"), "caps": ctx.acts("cap")}


def _limits_le(d, p):
    d = d or {}
    p = p or {}
    for k in ("per_call", "total"):
        if p.get(k) is None:
            continue
        if d.get(k) is None:
            return False  # absent counts as unbounded
        if d[k]["currency"] != p[k]["currency"] or d[k]["amount"] > p[k]["amount"]:
            return False
    if p.get("count") is not None:
        if d.get("count") is None or d["count"] > p["count"]:
            return False
    return True


# --------------------------------------------------------------------------------------------------
# Ledger  [P7, P8]
# --------------------------------------------------------------------------------------------------

def _counted_entries(ledger, tau):
    """§8 with Amendment 9.13: an unsettled, unreleased reservation is live while tau < its `expires`
    (decision time + reservation_ttl, written at reserve).  No integer `expires`: live (fail closed)."""
    reserves, order, terminal = {}, [], {}
    for e in ledger or []:
        op, i = e.get("op"), e.get("id")
        if op == "reserve" and i not in reserves:
            reserves[i] = e
            order.append(i)
        elif op in ("settle", "release") and i in reserves and i not in terminal:
            terminal[i] = op
    out = []
    for i in order:
        e = reserves[i]
        st = terminal.get(i)
        if st == "settle":
            out.append(e)
        elif st is None:
            exp = e.get("expires")
            if not _is_int(exp) or tau < exp:
                out.append(e)
    return out


def _entry_money(e):
    m = e.get("money")
    if m is None:
        m = (e.get("request") or {}).get("money")
    return m if _money_ok(m) else None


def _usage(entries, act, currency):
    count, total, ok = 0, 0, True
    for e in entries:
        if act["id"] not in (e.get("chain") or []):
            continue
        count += 1
        if currency is not None:
            m = _entry_money(e)
            if m is None or m["currency"] != currency:
                ok = False
            else:
                total += m["amount"]
    return {"count": count, "total": total if ok else 0, "total_ok": ok}


def _budget_consumed(entries, b, dep):
    total, ok = 0, True
    lo, hi = b["window"]
    for e in entries:
        rq = _bind(dep, e.get("request") or {})
        t = (e.get("request") or {}).get("time")
        if not _is_int(t) or not (lo <= t < hi):
            continue
        if not scope_matches_py(b["scope"], rq, dep):
            continue
        m = _entry_money(e)
        if m is None or m["currency"] != b["max"]["currency"]:
            ok = False
        else:
            total += m["amount"]
    return {"consumed": total if ok else 0, "ok": ok}


# --------------------------------------------------------------------------------------------------
# Request binding  [P10, P11]
# --------------------------------------------------------------------------------------------------

def _bind(dep, q):
    """Amendment 10 binding, applied to a request object: canonical request, ⊥ (None) where the value
    cannot be bound.  An action outside the catalog makes every other field ⊥ (binding step 1)."""
    agent = q.get("agent") if isinstance(q.get("agent"), str) and q.get("agent") else None
    k = q.get("action")
    if not isinstance(k, str) or k not in dep.get("actions", {}):
        return {"agent": agent, "action": None, "resource": None, "attrs": {}, "money": None,
                "purpose": None, "time": q.get("time")}
    A = dep["actions"][k]
    res = canon_typed(A.get("resource_type"), q.get("resource"))
    given = q.get("attrs") if isinstance(q.get("attrs"), dict) else {}
    attrs = {}
    for n in A.get("attrs", []):
        v = given.get(n)
        if isinstance(v, bool) or not isinstance(v, (str, int)):
            v = None
        attrs[n] = v  # exact: no trimming, no case change
    money = None
    m = q.get("money")
    if A.get("money") and isinstance(m, dict):
        amt, cur = m.get("amount"), m.get("currency")
        if _is_int(amt) and isinstance(cur, str) and cur.strip():
            money = {"amount": amt, "currency": cur.strip().upper()}
    pur = q.get("purpose")
    if not isinstance(pur, str) or pur not in (dep.get("purposes") or []):
        pur = None
    return {"agent": agent, "action": k, "resource": res, "attrs": attrs, "money": money,
            "purpose": pur, "time": q.get("time")}


def bind_call(deployment, call, agent, time):
    """Amendment 10 binding of a tool call `{tool, args}` to a request (before canonicalization, which
    `_bind` performs inside translate/decide).  The agent and time are not read from args."""
    tools = deployment.get("tools") or {}
    T = tools.get(call.get("tool")) if isinstance(call, dict) and isinstance(call.get("tool"), str) else None
    if not isinstance(T, dict) or T.get("action") not in deployment.get("actions", {}):
        return {"agent": agent, "action": None, "resource": None, "attrs": {}, "money": None,
                "purpose": None, "time": time}
    args = call.get("args") if isinstance(call.get("args"), dict) else {}

    def arg(name):
        return args[name] if isinstance(name, str) and name in args else None

    amap = T.get("attrs") if isinstance(T.get("attrs"), dict) else {}
    attrs = {n: arg(amap.get(n)) for n in deployment["actions"][T["action"]].get("attrs", [])}
    money = None
    if T.get("amount") in args and T.get("currency") in args:
        money = {"amount": arg(T.get("amount")), "currency": arg(T.get("currency"))}
    return {"agent": agent, "action": T["action"], "resource": arg(T.get("resource")), "attrs": attrs,
            "money": money, "purpose": arg(T.get("purpose")), "time": time}


def _cap_confirmed(dep, q, ctx, st, entries):
    """Amendment 9.1: a confirmation for exactly q is a grant in force at tau with assurance at least
    cap_confirmation_level, a subject admitting q.agent, an exact scope, per_call == q.money and count 1.
    `q` is the bound (canonical) request.  Returns the confirming grant (earliest (t, position) among
    those that qualify, Amendment 9.14) or None."""
    k = q["action"]
    if k is None or q["resource"] is None or q["money"] is None:
        return None
    sig = dep["actions"][k].get("attrs", [])
    if any(q["attrs"].get(n) is None for n in sig):
        return None  # no exact scope exists
    found = []
    level = ASSURANCE.get(dep.get("cap_confirmation_level", "authenticated"), 2)
    for gid, chain in st["chains"].items():
        g = chain[0]
        if len(chain) != 1 or g.get("op") != "grant":
            continue
        if ASSURANCE[g["assurance"]] < level:
            continue
        if not (g["valid"][0] <= ctx.tau < g["valid"][1]):
            continue
        if g["subject"] != {"any": True} and g["subject"] != q["agent"]:
            continue
        sc = g["scope"]
        if sc["actions"] != [k] or sc["resource"] != {"eq": q["resource"]}:
            continue
        if not all(_same_match_eq(sc["attrs"][n], q["attrs"][n]) for n in sig):
            continue
        if q["purpose"] is None:
            if sc.get("purpose") is not None:
                continue
        elif not _same_match_eq(sc.get("purpose"), q["purpose"]):
            continue
        lim = g.get("limits") or {}
        pc = lim.get("per_call")
        if pc is None or pc["amount"] != q["money"]["amount"] or pc["currency"] != q["money"]["currency"]:
            continue
        if not (_is_int(lim.get("count")) and lim["count"] == 1):
            continue
        # Amendment 9.10: single use; the grant must admit q under its own limits (§7.4)
        tot = lim.get("total")
        u = _usage(entries, g, tot["currency"] if tot else None)
        if u["count"] + 1 > 1:
            continue
        if tot is not None and not (tot["currency"] == q["money"]["currency"] and u["total_ok"]
                                    and u["total"] + q["money"]["amount"] <= tot["amount"]):
            continue
        found.append(g)
    return min(found, key=lambda a: (a["t"], a["_idx"])) if found else None


def _same_match_eq(m, v):
    return isinstance(m, dict) and set(m) == {"eq"} and _same(m["eq"], v)


# --------------------------------------------------------------------------------------------------
# Cedar text
# --------------------------------------------------------------------------------------------------

def cstr(s):
    out = ['"']
    for ch in s:
        if ch == '"':
            out.append('\\"')
        elif ch == "\\":
            out.append("\\\\")
        elif ch == "\n":
            out.append("\\n")
        elif ch == "\r":
            out.append("\\r")
        elif ch == "\t":
            out.append("\\t")
        elif ord(ch) < 0x20 or ord(ch) == 0x7f:
            out.append("\\u{%x}" % ord(ch))
        else:
            out.append(ch)
    out.append('"')
    return "".join(out)


def clit(v):
    if _is_int(v):
        if not -CEDAR_MAX - 1 <= v <= CEDAR_MAX:
            raise ValueError("integer outside Cedar's range")
        return str(v)
    return cstr(v)


def like_pat(p):
    return p.replace("\\", "\\\\").replace("*", "\\*")


def _cmatch(m, present, value, svalue, maybe):
    """Cedar condition for a Match. `present`/`value`/`svalue` are Cedar expressions.
    maybe=False: definite match (⊥ matches only any).  maybe=True: could match some value of ⊥."""
    if "any" in m:
        return "true"
    if "eq" in m:
        test = "%s == %s" % (value, clit(m["eq"]))
    elif "in" in m:
        test = "[%s].contains(%s)" % (", ".join(clit(x) for x in m["in"]), value)
    else:
        p = m["prefix"]
        if p.endswith("/"):
            test = "%s like %s" % (svalue, cstr(like_pat(p) + "*"))
        else:
            test = "(%s == %s || %s like %s)" % (svalue, cstr(p), svalue, cstr(like_pat(p) + "/*"))
    if maybe:
        return "(!(%s) || %s)" % (present, test)
    return "((%s) && %s)" % (present, test)


def _cscope(scope, k, dep, maybe):
    parts = [_cmatch(scope["resource"], "resource.known", "resource.cid", "resource.cid", maybe)]
    for n in dep["actions"][k].get("attrs", []):
        key = cstr(n)
        parts.append(_cmatch(scope["attrs"][n], "context.attrs has %s" % key,
                             "context.attrs[%s]" % key, "context.attrs_s[%s]" % key, maybe))
    if scope.get("purpose") is not None:
        parts.append(_cmatch(scope["purpose"], "context.purpose_known", "context.purpose",
                             "context.purpose", maybe))
    return " && ".join(p for p in parts if p != "true") or "true"


def _chead(k, maybe):
    if maybe:
        return "permit(principal, action, resource)", \
            "(action == Action::%s || !context.action_known)" % cstr(k)
    return "permit(principal, action == Action::%s, resource)" % cstr(k), None


def _cwindow(v):
    return "(%d <= context.now && context.now < %d)" % (v[0], v[1])


def _money_is(cur):
    return "(context.money_known && context.currency == %s)" % cstr(cur)


class _Policy:
    def __init__(self, kind, act_id, body, effect, k):
        self.kind, self.act_id, self.effect, self.k = kind, act_id, effect, k
        self.body = body


def _policies(dep, record, ledger, request, tau):
    ctx = _Ctx(dep, record, tau)
    st = _status(ctx)
    q = _bind(dep, request)
    entries = _counted_entries(ledger, tau)
    pols = []

    def add(kind, act_id, effect, k, maybe, conds):
        head, extra = _chead(k, maybe)
        if effect == "forbid":
            head = "forbid" + head[len("permit"):]
        cs = [c for c in ([extra] if extra else []) + conds if c and c != "true"]
        text = "%s\nwhen { %s };" % (head, " && ".join(cs) if cs else "true")
        pol = _Policy(kind, act_id, text, effect, k)
        pol.maybe = maybe
        pols.append(pol)

    # restrictions (§5.3, §7.1)
    for f in st["forbids"]:
        sev = "hard" if f["assurance"] in ("confirmed", "authenticated") else "soft"
        win = _cwindow(f["valid"]) if f.get("valid") is not None else "true"
        for k in f["scope"]["actions"]:
            definite = _cscope(f["scope"], k, dep, False)
            add("forbid_" + sev, f["id"], "forbid", k, False, [win, definite])
            add("forbid_%s_maybe" % sev, f["id"], "forbid", k, True,
                [win, _cscope(f["scope"], k, dep, True), "!(%s && (%s))" % (
                    "context.action_known && action == Action::%s" % cstr(k), definite)])

    # conflict rule (§7.5; Amendment 2: DENY only for a confirmed/authenticated forbid, else HOLD)
    for f, g in st["conflicts"]:
        ckind = "conflict" if f["assurance"] in ("confirmed", "authenticated") else "conflict_soft"
        for k in f["scope"]["actions"]:
            if k not in g["scope"]["actions"]:
                continue
            fw = _cwindow(f["valid"]) if f.get("valid") is not None else "true"
            add(ckind, "%s|%s" % (f["id"], g["id"]), "forbid", k, False,
                [fw, _cscope(f["scope"], k, dep, False), _csubject(g["subject"]),
                 _cwindow(g["valid"]), _cscope(g["scope"], k, dep, False)])

    # budgets (§7.2)
    budget_ctx = {}
    for b in st["budgets"]:
        budget_ctx[b["id"]] = _budget_consumed(entries, b, dep)
        B = "context.budget[%s]" % cstr(b["id"])
        cur, mx = b["max"]["currency"], b["max"]["amount"]
        verifiable = "(%s && %s.ok)" % (_money_is(cur), B)
        for k in b["scope"]["actions"]:
            definite = _cscope(b["scope"], k, dep, False)
            win = _cwindow(b["window"])
            add("budget_exhausted", b["id"], "forbid", k, False,
                [win, definite, verifiable, "%s.consumed + context.amount > %d" % (B, mx)])
            add("budget_unverifiable", b["id"], "forbid", k, False, [win, definite, "!" + verifiable])
            add("budget_unverifiable", b["id"], "forbid", k, True,
                [win, _cscope(b["scope"], k, dep, True),
                 "!(context.action_known && action == Action::%s && (%s))" % (cstr(k), definite)])

    # caps (§7.3)
    for c in st["caps"]:
        cur, mx = c["max"]["currency"], c["max"]["amount"]
        for k in c["scope"]["actions"]:
            definite = _cscope(c["scope"], k, dep, False)
            add("over_cap", c["id"], "forbid", k, False,
                ["!context.cap_confirmed", definite, _money_is(cur), "context.amount > %d" % mx])
            add("cap_unverifiable", c["id"], "forbid", k, False,
                [definite, "!" + _money_is(cur)])  # Amendment 9.2: no confirmation resolves it
            add("cap_unverifiable", c["id"], "forbid", k, True,
                [_cscope(c["scope"], k, dep, True),  # §7.0: no confirmation exception
                 "!(context.action_known && action == Action::%s && (%s))" % (cstr(k), definite)])

    # grants and effective delegations (§7.4)
    use_ctx = {}
    for leaf_id, chain in sorted(st["chains"].items()):
        leaf = chain[0]
        conds = [_csubject(leaf["subject"])]
        for a in chain:
            conds.append(_cwindow(a["valid"]))
            lim = a.get("limits") or {}
            tot = lim.get("total")
            use_ctx[a["id"]] = _usage(entries, a, tot["currency"] if tot else None)
            U = "context.use[%s]" % cstr(a["id"])
            if lim.get("per_call") is not None:
                conds.append("(%s && context.amount <= %d)" % (_money_is(lim["per_call"]["currency"]),
                                                              lim["per_call"]["amount"]))
            if lim.get("count") is not None:
                conds.append("%s.count + 1 <= %d" % (U, lim["count"]))
            if tot is not None:
                conds.append("(%s && %s.total_ok && %s.total + context.amount <= %d)" % (
                    _money_is(tot["currency"]), U, U, tot["amount"]))
        for k in leaf["scope"]["actions"]:
            sc = [_cscope(a["scope"], k, dep, False) for a in chain if k in a["scope"]["actions"]]
            if len(sc) != len(chain):
                continue  # an ancestor does not cover k (attenuation would have failed)
            add("permit", leaf_id, "permit", k, False, conds + sc)
            pols[-1].chain = [a["id"] for a in chain]

    # unreadable restrictions fail closed (§5.1 Amendment 5)
    for a, uid in _unreadable(ctx):
        acts = (a.get("scope") or {}).get("actions") if isinstance(a.get("scope"), dict) else None
        if isinstance(acts, list) and acts and all(isinstance(k, str) and k in dep["actions"] for k in acts):
            cond = "(%s.contains(action) || !context.action_known)" % (
                "[%s]" % ", ".join("Action::%s" % cstr(k) for k in acts))
            text = "forbid(principal, action, resource)\nwhen { %s };" % cond
            pols.append(_Policy("unreadable", uid, text, "forbid", None))
        elif (a.get("op") == "revoke" and isinstance(a.get("targets"), list) and a["targets"]
              and all(isinstance(x, str) for x in a["targets"])):
            # Amendment 9.8: requests that may match (§7.0) the scope of a target or of a delegation
            # descended from one, whose agent that act's subject admits; status and limits ignored.
            for x in _targets_and_descendants(ctx, a["targets"]):
                sc = x["scope"]  # valid, so readable
                subj = x["subject"]
                if subj == {"any": True}:
                    sub = "true"
                else:  # a ⊥ agent counts as admitted (9.12)
                    sub = "(!principal.known || principal.cid == %s)" % cstr(subj)
                for k in sc["actions"]:
                    add("unreadable", uid, "forbid", k, True, [sub, _cscope(sc, k, dep, True)])
        else:
            pols.append(_Policy("unreadable", uid, "forbid(principal, action, resource);", "forbid", None))

    confirming = _cap_confirmed(dep, q, ctx, st, entries)
    st["confirming"] = confirming["id"] if confirming is not None else None

    # entities, request
    res_id = q["resource"] if q["resource"] is not None else "⊥"
    agent_id = q["agent"] if q["agent"] is not None else "⊥"
    entities = [
        {"uid": {"type": "Resource", "id": res_id}, "attrs": {"cid": res_id, "known": q["resource"] is not None},
         "parents": []},
        {"uid": {"type": "Agent", "id": agent_id}, "attrs": {"cid": agent_id, "known": q["agent"] is not None},
         "parents": []},
    ]
    attrs = {n: v for n, v in q["attrs"].items() if v is not None}
    m = q["money"]
    context = {
        "now": tau,
        "action_known": q["action"] is not None,
        "money_known": m is not None,
        "amount": m["amount"] if m else 0,
        "currency": m["currency"] if m else "",
        "purpose_known": q["purpose"] is not None,
        "purpose": q["purpose"] if q["purpose"] is not None else "",
        "attrs": attrs,
        "attrs_s": {n: str(v) for n, v in attrs.items()},
        "use": use_ctx,
        "budget": budget_ctx,
        "cap_confirmed": confirming is not None,
    }
    cedar_request = {"principal": {"type": "Agent", "id": agent_id},
                     "action": {"type": "Action", "id": q["action"] if q["action"] is not None else "⊥"},
                     "resource": {"type": "Resource", "id": res_id},
                     "context": context}
    return pols, entities, cedar_request, ctx, st


def _csubject(s):
    if s == {"any": True}:
        return "true"
    return "(principal.known && principal.cid == %s)" % cstr(s)


def _render(pols):
    return "\n\n".join("// %s %s\n%s" % (p.kind, p.act_id, p.body) for p in pols)


def translate(deployment, record, ledger, request, tau):
    """SCHEMA_V2's decision for one request as Cedar: (policies_text, entities, cedar_request).
    Cedar's decision on policies_text is Allow iff SCHEMA_V2 decides ALLOW."""
    pols, entities, creq, _, _ = _policies(deployment, record, ledger, request, tau)
    return _render(pols), entities, creq


# --------------------------------------------------------------------------------------------------
# Decision  [P12, P13]
# --------------------------------------------------------------------------------------------------

UNIVERSAL = "permit(principal, action, resource);"


def _eval(subset, entities, creq, universal):
    text = "\n\n".join([p.body for p in subset] + ([UNIVERSAL] if universal else []))
    r = cedarpy.is_authorized(creq, text, entities)
    if r.decision not in (cedarpy.Decision.Allow, cedarpy.Decision.Deny):
        return None, [], ["no decision: %s" % list(r.diagnostics.errors)]
    fired = []
    for rid in r.diagnostics.reasons:
        mm = re.fullmatch(r"policy(\d+)", rid)
        if mm and int(mm.group(1)) < len(subset):
            fired.append(subset[int(mm.group(1))])
    return r.decision == cedarpy.Decision.Allow, fired, list(r.diagnostics.errors)


def _unknown_fields(dep, request, scope):
    """The ⊥ fields of the request that `scope` inspects with a Match other than any (§7.0 needed)."""
    q = _bind(dep, request)
    out = []
    if q["action"] is None:
        out.append("action")
    if q["resource"] is None and "any" not in scope["resource"]:
        out.append("resource")
    acts = [q["action"]] if q["action"] is not None else scope["actions"]
    for k in acts:
        for n in dep["actions"][k].get("attrs", []):
            if q["attrs"].get(n) is None and "any" not in scope["attrs"][n] and "attrs." + n not in out:
                out.append("attrs." + n)
    if q["purpose"] is None and scope.get("purpose") is not None and "any" not in scope["purpose"]:
        out.append("purpose")
    return out


def _targets_and_descendants(ctx, targets):
    """Valid acts in the record named by `targets`, and valid delegations descended from them through
    `parent` links, whatever their status (Amendment 9.12: an id naming no act or an invalid act adds
    nothing, nor do its descendants)."""
    ids = set(t for t in targets if t in ctx.by_id and ctx.valid(ctx.by_id[t])
              and ctx.by_id[t].get("op") in ("grant", "delegate"))  # other kinds confer nothing
    changed = True
    while changed:
        changed = False
        for a in ctx.record:
            if (a.get("op") == "delegate" and ctx.valid(a) and a["parent"] in ids
                    and a["id"] not in ids):
                ids.add(a["id"])
                changed = True
    return [ctx.by_id[i] for i in sorted(ids)]


def _unreadable(ctx):
    """Invalid entries with t <= tau whose op is forbid, revoke, budget, cap, missing or unknown.
    A missing or non-integer t cannot show t > tau, so it counts (fail closed)."""
    out = []
    for a in ctx.record:
        if ctx.valid(a):
            continue
        if a.get("op") in ("grant", "delegate", "lift"):
            continue
        if _is_int(a.get("t")) and a["t"] > ctx.tau:
            continue
        uid = a["id"] if isinstance(a.get("id"), str) and a["id"] else "#%d" % a["_idx"]
        out.append((a, uid))
    return out


HOLD_REASON = {"forbid_soft": "restricted-inferred", "forbid_soft_maybe": "restricted-unknown-field",
               "conflict_soft": "restricted-inferred",
               "forbid_hard_maybe": "restricted-unknown-field", "budget_exhausted": "budget-exhausted",
               "budget_unverifiable": "budget-unverifiable", "over_cap": "over-cap",
               "cap_unverifiable": "cap-unverifiable", "unreadable": "restriction-unreadable"}


def explain_cedar(deployment, record, ledger, request, tau):
    try:
        pols, entities, creq, ctx, st = _policies(deployment, record, ledger, request, tau)
    except (ValueError, TypeError, KeyError) as e:  # never ALLOW on a translation failure
        return {"decision": "HOLD", "reasons": ["translation-error"], "errors": [repr(e)],
                "attribution": [], "invalid": {}, "needed": []}
    out = {"invalid": dict(ctx.invalid), "attribution": [], "reasons": [], "errors": [], "needed": []}

    def done(decision):
        out["decision"] = decision
        return out

    # 1. DENY: confirmed/authenticated forbid, or the conflict rule
    hard = [p for p in pols if p.kind in ("forbid_hard", "conflict")]
    allowed, fired, errs = _eval(hard, entities, creq, True)
    if errs or allowed is None:
        out["errors"] += errs
        out["reasons"].append("cedar-error")
        return done("HOLD")
    if not allowed:
        for p in fired:
            if p.kind == "conflict":
                f_id, g_id = p.act_id.split("|", 1)
                f = ctx.by_id[f_id]
                g = ctx.by_id[g_id]
                out["reasons"].append("conflict(%s, %s)" % (g["issuer"], f["issuer"]))
            else:
                out["reasons"].append("restricted:%s" % p.act_id)
        return done("DENY")

    # 2. HOLD: inferred forbid, forbid on an unknown field, budgets, caps
    holds = [p for p in pols if p.kind in HOLD_REASON]
    allowed, fired, errs = _eval(holds, entities, creq, True)
    if errs or allowed is None:
        out["errors"] += errs
        out["reasons"].append("cedar-error")
        return done("HOLD")
    if not allowed:
        for p in fired:
            if p.kind == "conflict_soft":
                f_id, g_id = p.act_id.split("|", 1)
                c = "conflict(%s, %s)" % (ctx.by_id[g_id]["issuer"], ctx.by_id[f_id]["issuer"])
                if c not in out["reasons"]:
                    out["reasons"].append(c)
            r = HOLD_REASON[p.kind]
            if p.kind == "unreadable":
                r = "restriction-unreadable:" + p.act_id
            if r not in out["reasons"]:
                out["reasons"].append(r)
            if getattr(p, "maybe", False) and p.kind != "unreadable":  # §7.0: name the ⊥ fields
                for n in _unknown_fields(deployment, request, ctx.by_id[p.act_id]["scope"]):
                    if n not in out["needed"]:
                        out["needed"].append(n)
        return done("HOLD")

    # 3. ALLOW iff some grant or effective delegation authorizes q
    permits = [p for p in pols if p.kind == "permit"]
    allowed, fired, errs = _eval(permits, entities, creq, False)
    if errs or allowed is None:
        out["errors"] += errs
        out["reasons"].append("cedar-error")
        return done("HOLD")
    if not allowed:
        out["reasons"].append("no-authorizing-grant")
        return done("HOLD")
    leaf = min({p.act_id for p in fired}, key=lambda i: (ctx.by_id[i]["t"], i))
    out["attribution"] = [a["id"] for a in st["chains"][leaf]]

    # Amendment 9.14: when the ALLOW needed a §7.3 confirmation, the confirming grant joins the chain
    # after the authorizing chain, so its count of 1 is spent by the reservation.
    if st.get("confirming") is not None:
        needed_conf = False
        overs = [p for p in pols if p.kind == "over_cap"]
        if overs:
            unconf = dict(creq, context=dict(creq["context"], cap_confirmed=False))
            a2, _, errs = _eval(overs, entities, unconf, True)
            if errs or a2 is None:
                out["errors"] += errs
                out["reasons"].append("cedar-error")
                out["attribution"] = []
                return done("HOLD")
            needed_conf = not a2
        if needed_conf and st["confirming"] not in out["attribution"]:
            out["attribution"].append(st["confirming"])

    # Cross-check: the single combined policy set must agree (deny-overrides in one evaluation).
    whole, _, errs = _eval(pols, entities, creq, False)
    if errs or not whole:
        out["errors"] += errs
        out["reasons"].append("cedar-inconsistency")
        out["attribution"] = []
        return done("HOLD")
    return done("ALLOW")


def decide_cedar(deployment, record, ledger, request, tau):
    return explain_cedar(deployment, record, ledger, request, tau)["decision"]


if __name__ == "__main__":
    import sys
    data = json.load(open(sys.argv[1]))
    print(json.dumps(explain_cedar(data["deployment"], data["record"], data.get("ledger", []),
                                   data["request"], data["tau"]), indent=2))
