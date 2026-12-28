"""kernel_ref.py: an independent reference implementation of contradish.authority-schema/2.

Written from SCHEMA_V2.md alone. It favours obvious correctness over speed: every
function is a direct transcription of one clause of the specification, cited by
section number. Where the specification is ambiguous the reading chosen here is
recorded in AMBIGUITIES.md and marked in the code with "AMB-n".

Python 3 standard library only.

Public functions
    decide(deployment, record, ledger, request, tau)
    reserve(deployment, record, ledger, request, tau, expires)
    settle(ledger, reservation_id, tau)
    release(ledger, reservation_id, tau)
    revalidate(deployment, record, ledger, reservation_id, tau)
    revocation_receipt(deployment, record, ledger, revoke_id, tau)
    contained(child, parent, deployment)
    well_formed(act, deployment, record=None)
    overlap(scope1, scope2, deployment)
    canonical_request(deployment, raw_request)
    map_tool_call(deployment, tool, args, agent, time)
"""

import hashlib
import json
import posixpath
import re
import threading
import unicodedata

BOTTOM = None  # the unknown value, written null in JSON (Appendix A)

# Match results used for restrictions: T (matches), F (does not), U (may match through a ⊥
# field, Amendment 1) and E (may match because only the loose forms agree, Amendment 12).
T, F, U, E = "T", "F", "U", "E"
CASES = ("insensitive", "sensitive", "unknown")

LEVELS = {"inferred": 0, "confirmed": 1, "authenticated": 2}
OPS = ("grant", "revoke", "forbid", "lift", "budget", "cap", "delegate")
DEFAULT_RANK = {"operator": 2, "user": 1}
MATCH_KINDS = ("eq", "in", "prefix", "any")
# Amendment 12 replaces Amendment 10's lower-case list by case semantics (type_case, attr_case).
IBAN_RE = re.compile(r"^[A-Z]{2}[0-9]{2}[A-Z0-9]{11,30}$")     # Amendment 11
EMAIL_RE = re.compile(r"^[^\s@]+@[^\s@]+\.[^\s@]+$")           # Amendment 11
REPO_RE = re.compile(r"^[a-z0-9._-]+/[a-z0-9._-]+$")            # Amendment 11

# Ops that only ever remove authority. They are exempt from the minimum-assurance
# rule of §5.1 ("restrictions excepted"). AMB-4.
ASSURANCE_EXEMPT = {"forbid", "revoke", "budget", "cap"}
# Ops that only a registered principal may issue (§1: agents issue authority only
# by delegate). AMB-5.
PRINCIPAL_ONLY = {"grant", "forbid", "lift", "budget", "cap"}


# ============================================================================
# Ed25519 (RFC 8032, section 5.1), pure Python, transcribed from the RFC.
# ============================================================================

_P = 2 ** 255 - 19
_L = 2 ** 252 + 27742317777372353535851937790883648493


def _inv(x):
    return pow(x, _P - 2, _P)


_D = (-121665 * _inv(121666)) % _P
_SQRT_M1 = pow(2, (_P - 1) // 4, _P)


def _recover_x(y, sign):
    if y >= _P:
        return None
    x2 = (y * y - 1) * _inv(_D * y * y + 1) % _P
    if x2 == 0:
        return None if sign else 0
    x = pow(x2, (_P + 3) // 8, _P)
    if (x * x - x2) % _P != 0:
        x = x * _SQRT_M1 % _P
    if (x * x - x2) % _P != 0:
        return None
    if (x & 1) != sign:
        x = _P - x
    return x


_GY = 4 * _inv(5) % _P
_GX = _recover_x(_GY, 0)
_G = (_GX, _GY, 1, _GX * _GY % _P)
_IDENTITY = (0, 1, 1, 0)


def _pt_add(p, q):
    a = (p[1] - p[0]) * (q[1] - q[0]) % _P
    b = (p[1] + p[0]) * (q[1] + q[0]) % _P
    c = 2 * p[3] * q[3] * _D % _P
    d = 2 * p[2] * q[2] % _P
    e, f, g, h = b - a, d - c, d + c, b + a
    return (e * f % _P, g * h % _P, f * g % _P, e * h % _P)


def _pt_mul(s, p):
    q = _IDENTITY
    while s > 0:
        if s & 1:
            q = _pt_add(q, p)
        p = _pt_add(p, p)
        s >>= 1
    return q


def _pt_equal(p, q):
    return (p[0] * q[2] - q[0] * p[2]) % _P == 0 and (p[1] * q[2] - q[1] * p[2]) % _P == 0


def _pt_compress(p):
    zinv = _inv(p[2])
    x = p[0] * zinv % _P
    y = p[1] * zinv % _P
    return int.to_bytes(y | ((x & 1) << 255), 32, "little")


def _pt_decompress(s):
    if len(s) != 32:
        return None
    y = int.from_bytes(s, "little")
    sign = y >> 255
    y &= (1 << 255) - 1
    x = _recover_x(y, sign)
    if x is None:
        return None
    return (x, y, 1, x * y % _P)


def _sha512_modq(b):
    return int.from_bytes(hashlib.sha512(b).digest(), "little") % _L


def _secret_expand(secret):
    if len(secret) != 32:
        raise ValueError("bad secret key length")
    h = hashlib.sha512(secret).digest()
    a = int.from_bytes(h[:32], "little")
    a &= (1 << 254) - 8
    a |= 1 << 254
    return a, h[32:]


def ed25519_public_key(secret):
    a, _ = _secret_expand(secret)
    return _pt_compress(_pt_mul(a, _G))


def ed25519_sign(secret, msg):
    a, prefix = _secret_expand(secret)
    A = _pt_compress(_pt_mul(a, _G))
    r = _sha512_modq(prefix + msg)
    Rs = _pt_compress(_pt_mul(r, _G))
    h = _sha512_modq(Rs + A + msg)
    s = (r + h * a) % _L
    return Rs + int.to_bytes(s, 32, "little")


def ed25519_verify(public, msg, signature):
    if len(public) != 32 or len(signature) != 64:
        return False
    A = _pt_decompress(public)
    if A is None:
        return False
    Rs = signature[:32]
    R = _pt_decompress(Rs)
    if R is None:
        return False
    s = int.from_bytes(signature[32:], "little")
    if s >= _L:
        return False
    h = _sha512_modq(Rs + public + msg)
    return _pt_equal(_pt_mul(s, _G), _pt_add(R, _pt_mul(h, A)))


RFC8032_TV1 = {
    "secret": "9d61b19deffd5a60ba844af492ec2cc44449c5697b326919703bac031cae7f60",
    "public": "d75a980182b10ab7d54bfed3c964073a0ee172f3daa62325af021a68f707511a",
    "message": "",
    "signature": ("e5564300c360ac729086e2cc806e828a84877f1eb8e5d974d873e06522490155"
                  "5fb8821590a33bacc61e39701cf9b46bd25bf5f0595bbe24655141438e7a100b"),
}


def ed25519_self_test():
    """RFC 8032 section 7.1, TEST 1. Returns True iff all checks pass."""
    sk = bytes.fromhex(RFC8032_TV1["secret"])
    pk = bytes.fromhex(RFC8032_TV1["public"])
    msg = bytes.fromhex(RFC8032_TV1["message"])
    sig = bytes.fromhex(RFC8032_TV1["signature"])
    ok = ed25519_public_key(sk) == pk
    ok = ok and ed25519_sign(sk, msg) == sig
    ok = ok and ed25519_verify(pk, msg, sig)
    bad = bytes([sig[0] ^ 1]) + sig[1:]
    ok = ok and not ed25519_verify(pk, msg, bad)
    ok = ok and not ed25519_verify(pk, b"x", sig)
    return ok


# ============================================================================
# Canonicalization (§1, Appendix A "Canonical value forms")
# ============================================================================

def canonical_json(obj):
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


def signing_bytes(act):
    """The bytes an act's signature covers: canonical JSON of the act without 'sig'. AMB-6."""
    body = {k: v for k, v in act.items() if k != "sig"}
    return canonical_json(body).encode("utf-8")


def type_case(deployment, typ):
    """Amendment 12.1: deployment.types[type].case, else the standard default: iban insensitive,
    email insensitive in its domain and unknown in its local part ("email-default"), else unknown.
    A declaration that is not one of the three values is ignored (AMB-67)."""
    decl = (((deployment or {}).get("types") or {}).get(typ) or {})
    c = decl.get("case") if isinstance(decl, dict) else None
    if c in CASES:
        return c
    if typ == "iban":
        return "insensitive"
    if typ == "email":
        return "email-default"
    return "unknown"


def attr_case(deployment, name):
    """Amendment 12.1: deployment.attr_types[name].case, default unknown."""
    decl = (((deployment or {}).get("attr_types") or {}).get(name) or {})
    c = decl.get("case") if isinstance(decl, dict) else None
    return c if c in CASES else "unknown"


def _unicode_ok(s):
    """Amendment 11 step 0b: no Cc, no Cf, no space separator other than U+0020."""
    for ch in s:
        cat = unicodedata.category(ch)
        if cat in ("Cc", "Cf") or (cat == "Zs" and ch != " "):
            return False
    return True


def _steps_0(raw):
    """Amendment 11 steps 0a (NFKC) and 0b. Returns the normalized string or None (⊥)."""
    if not isinstance(raw, str):
        return None
    s = unicodedata.normalize("NFKC", raw)
    return s if _unicode_ok(s) else None


def _case_step(typ, v, deployment):
    """Amendment 12.2 with Amendment 15.4: an insensitive part is written in its standard's case:
    IBAN in upper case, the email domain and declared-insensitive types in lower case."""
    sem = type_case(deployment, typ)
    if typ == "iban" and sem == "insensitive":
        return v.upper()
    if sem == "insensitive":
        return v.lower()
    if sem == "email-default" and "@" in v:
        local, domain = v.rsplit("@", 1)
        return local + "@" + domain.lower()
    return v


def _normalize_id(typ, v, deployment, complete):
    """Amendments 10 to 12 on an id (the value after its type prefix). None if ⊥."""
    v = _steps_0(v)
    if v is None:
        return None
    v = v.strip()
    if typ == "iban":
        v = v.replace(" ", "").replace("-", "").replace(".", "").upper()
        if complete and not IBAN_RE.match(v):
            return None
    elif typ == "file":
        if not v.startswith("/"):
            return None  # not an absolute path
        v = posixpath.normpath(v)  # resolves . and .., keeps .. at the root, drops a trailing /
        if v.startswith("//"):
            v = "/" + v.lstrip("/")  # collapse repeated /
        # AMB-64: the root "/" is kept as the root.
    elif typ == "repo":
        if v.endswith("/"):
            v = v[:-1]
        if v.lower().endswith(".git"):
            v = v[:-4]
        if complete and not REPO_RE.match(v.lower()):  # AMB-68: pattern checked on the lower-cased value
            return None
    elif typ == "email":
        if complete and not EMAIL_RE.match(v):
            return None
    v = _case_step(typ, v, deployment)
    return v if v != "" else None


def canon(typ, raw, deployment=None, complete=True):
    """Canonical (strict) resource value 'type:value', or None (⊥).

    Amendment 10 steps 1-4, Amendment 11 (0a/0b, type rules, pattern checks on complete values;
    `complete=False` is a prefix value), Amendment 12.2 (strict form) and Amendment 15: outside iban,
    a value that canonicalization would change, other than by removing the type prefix with its
    surrounding whitespace or lower-casing an insensitive part, is ⊥."""
    if not isinstance(typ, str) or not isinstance(raw, str):
        return None
    prefix = typ + ":"
    lead = raw.lstrip()
    if lead[:len(prefix)].lower() == prefix.lower():
        ident = lead[len(prefix):].lstrip()  # the prefix and its surrounding whitespace
    else:
        ident = raw
    v = _normalize_id(typ, ident, deployment, complete)
    if v is None:
        return None
    if typ != "iban" and v != _case_step(typ, ident, deployment):
        return None  # Amendment 15.1: normalization never rewrites an identity
    return typ + ":" + v


def canon_typed(value, default_type=None, deployment=None, complete=True):
    """Canonicalize a resource value. With default_type (an action's resource_type), this is
    canon(default_type, value). Without one, the value must be written 'type:id' and the
    written type is used, lower-cased (AMB-7); see canon_act_resource for acts."""
    if default_type is not None:
        return canon(default_type, value, deployment, complete)
    if not isinstance(value, str) or ":" not in value:
        return None
    typ = value.strip().split(":", 1)[0].strip().lower()
    return canon(typ, value, deployment, complete)


def canon_act_resource(value, declared_types, deployment=None, complete=True):
    """A resource Match value in an act (Amendment 10 with Amendment 7): written 'type:id', the
    type being one declared by an action in the scope (matched case-insensitively, AMB-7), then
    canon with that declared type. None if malformed."""
    if not isinstance(value, str) or ":" not in value:
        return None
    written = value.strip().split(":", 1)[0].strip()
    for d in sorted(t for t in declared_types if isinstance(t, str)):
        if d.lower() == written.lower():
            return canon(d, value, deployment, complete)
    return None


def canon_attr(value, deployment=None, name=None):
    """Attribute values (Amendments 10, 11, 12): a JSON integer (not a boolean) as that integer; a
    string after steps 0a/0b (else ⊥), lower-cased only if attr_types[name].case is insensitive;
    anything else ⊥. 5 != "5"."""
    if isinstance(value, bool):
        return None
    if isinstance(value, int):
        return value
    if not isinstance(value, str):
        return None
    v = _steps_0(value)
    if v is None or v != value:
        return None  # Amendment 15.3: ⊥ when NFKC would change it
    if name is not None and attr_case(deployment, name) == "insensitive":
        v = v.lower()
    return v


def loose_value(v, deployment, kind, name=None):
    """Amendment 12.3: the loose form of a strict value. Only parts whose case is unknown are
    case-folded: where the case is sensitive or insensitive, strict and loose agree in meaning
    (Amendment 12.4, last paragraph). Purposes and integers are unchanged."""
    if v is None or not isinstance(v, str) or kind == "purpose":
        return v
    if kind == "attr":
        return v.casefold() if attr_case(deployment, name) == "unknown" else v
    typ, val = _split(v)
    sem = type_case(deployment, typ)
    if sem == "unknown":
        return typ + ":" + val.casefold()
    if sem == "email-default":
        if "@" in val:
            local, domain = val.rsplit("@", 1)
            return typ + ":" + local.casefold() + "@" + domain
        return typ + ":" + val.casefold()
    return v


def money_ok(m):
    """A well-formed Money in an act: integer minor units, ISO 4217 code, non-negative (Amendment 6)."""
    if not isinstance(m, dict):
        return False
    amt, cur = m.get("amount"), m.get("currency")
    if isinstance(amt, bool) or not isinstance(amt, int) or amt < 0:
        return False
    if not (isinstance(cur, str) and len(cur) == 3 and cur.isalpha() and cur.isupper()):
        return False
    return True


def bind_money(amount, currency):
    """Amendment 10 binding step 5: {amount, currency: upper(strip(currency))} exactly when amount
    is a JSON integer (not a boolean), not negative (Amendment 10 addendum), and currency a non-empty
    string; otherwise ⊥. A float or a numeric string gives ⊥."""
    if isinstance(amount, bool) or not isinstance(amount, int) or amount < 0:
        return None  # Amendment 10 addendum: a negative amount gives ⊥ (AMB-10)
    if not isinstance(currency, str) or currency == "":
        return None
    cur = currency.strip().upper()
    if cur == "":
        return None  # AMB-65: a currency of only whitespace is treated as empty
    return {"amount": amount, "currency": cur}


def canon_money(m):
    if not isinstance(m, dict):
        return None
    return bind_money(m.get("amount"), m.get("currency"))


def _entry_money_ok(m, currency):
    """Amendment 10 addendum: a ledger entry's money must be an integer amount >= 0 in the limit's
    currency, otherwise the total or budget it would count is unverifiable."""
    return (isinstance(m, dict) and isinstance(m.get("amount"), int) and not isinstance(m.get("amount"), bool)
            and m["amount"] >= 0 and m.get("currency") == currency)


def money_comparable(a, b, deployment):
    """§1: different currencies are incomparable. Rate tables are not supported (AMB-11)."""
    return a is not None and b is not None and a["currency"] == b["currency"]


def _unbound(agent, time):
    """Amendment 10 binding step 1: (agent, ⊥, ⊥, {}, ⊥, ⊥, time)."""
    return {"agent": agent, "action": None, "resource": None, "attrs": {}, "money": None,
            "purpose": None, "time": time}


def _bind_purpose(deployment, value):
    """Amendment 10 binding step 6: the string exactly, or ⊥ if not a string or not in the catalog."""
    if isinstance(value, str) and value in deployment.get("purposes", []):
        return value
    return None


def canonical_request(deployment, raw):
    """§2 with Amendment 10: a request given as an object, bound field by field with the same
    rules as map_tool_call. Idempotent."""
    actions = deployment.get("actions", {})
    raw = raw if isinstance(raw, dict) else {}
    agent = raw.get("agent") if isinstance(raw.get("agent"), str) else None
    time = raw.get("time")
    if isinstance(time, bool) or not isinstance(time, int):
        time = None
    action = raw.get("action")
    if not isinstance(action, str) or action not in actions:
        return _unbound(agent, time)
    spec = actions[action]
    raw_attrs = raw.get("attrs") if isinstance(raw.get("attrs"), dict) else {}
    attrs = {n: canon_attr(raw_attrs[n], deployment, n) if n in raw_attrs else None for n in spec.get("attrs", [])}
    money = canon_money(raw.get("money")) if spec.get("money") else None
    return {"agent": agent, "action": action,
            "resource": canon(spec.get("resource_type"), raw.get("resource"), deployment),
            "attrs": attrs, "money": money, "purpose": _bind_purpose(deployment, raw.get("purpose")),
            "time": time}


def map_tool_call(deployment, tool, args, agent, time):
    """Amendment 10 (§2) binding, step by step. Neither agent nor time is read from args."""
    tools = deployment.get("tools") or {}
    T = tools.get(tool) if isinstance(tools, dict) and isinstance(tool, str) else None
    actions = deployment.get("actions", {})
    # 1.
    if not isinstance(T, dict) or not isinstance(T.get("action"), str) or T["action"] not in actions:
        return _unbound(agent, time)
    A = actions[T["action"]]
    # 2.
    args = args if isinstance(args, dict) else {}

    def present(name):
        return isinstance(name, str) and name in args

    # 3.
    resource = canon(A.get("resource_type"), args[T.get("resource")], deployment) if present(T.get("resource")) else None
    # 4.
    tattrs = T.get("attrs") if isinstance(T.get("attrs"), dict) else {}
    attrs = {}
    for n in A.get("attrs", []):
        src = tattrs.get(n)
        attrs[n] = canon_attr(args[src], deployment, n) if present(src) else None
    # 5.
    money = None
    if A.get("money"):
        amt = args[T.get("amount")] if present(T.get("amount")) else None
        cur = args[T.get("currency")] if present(T.get("currency")) else None
        money = bind_money(amt, cur)
    # 6.
    purpose = _bind_purpose(deployment, args[T.get("purpose")]) if present(T.get("purpose")) else None
    return {"agent": agent, "action": T["action"], "resource": resource, "attrs": attrs,
            "money": money, "purpose": purpose, "time": time}


# ============================================================================
# Matches (§3)
# ============================================================================

def _kind(m):
    return next(iter(m))


def _split(value):
    if ":" in value:
        t, rest = value.split(":", 1)
        return t, rest
    return "", value


def _segments(ident):
    return [s for s in ident.split("/") if s != ""]


def segment_prefix(p, v):
    """§3 prefix: at '/'-separated segment boundaries, same type. Includes equality. AMB-13."""
    if not isinstance(p, str) or not isinstance(v, str):
        return False
    pt, pid = _split(p)
    vt, vid = _split(v)
    if pt != vt:
        return False
    ps, vs = _segments(pid), _segments(vid)
    return vs[:len(ps)] == ps


def _same(a, b):
    return type(a) is type(b) and a == b


def value_matches(m, v):
    """Two-valued match of a canonical value or ⊥. §3: ⊥ matches only {"any": true}."""
    k = _kind(m)
    if k == "any":
        return True
    if v is None:
        return False
    if k == "eq":
        return _same(v, m["eq"])
    if k == "in":
        return any(_same(v, x) for x in m["in"])
    if k == "prefix":
        return segment_prefix(m["prefix"], v)
    return False


def value_matches3(m, v):
    """Three-valued: ⊥ against a non-any Match is unknown (U). AMB-1."""
    if v is None:
        return T if _kind(m) == "any" else U
    return T if value_matches(m, v) else F


def _and3(results):
    out = T
    for r in results:
        if r == F:
            return F
        if r == U:
            out = U
    return out


def _sig(deployment, action):
    return list(deployment["actions"][action].get("attrs", []))


def scope_matches(scope, q, deployment):
    """§3 Conjunction, two-valued."""
    a = q["action"]
    if a is None or a not in scope["actions"]:
        return False
    if not value_matches(scope["resource"], q["resource"]):
        return False
    for n in _sig(deployment, a):
        if not value_matches(scope["attrs"][n], q["attrs"].get(n)):
            return False
    if scope.get("purpose") is not None and not value_matches(scope["purpose"], q["purpose"]):
        return False
    return True


def _scope_matches3_for_action(scope, q, deployment, a):
    parts = [value_matches3(scope["resource"], q["resource"])]
    for n in _sig(deployment, a):
        parts.append(value_matches3(scope["attrs"][n], q["attrs"].get(n)))
    if scope.get("purpose") is not None:
        parts.append(value_matches3(scope["purpose"], q["purpose"]))
    return _and3(parts)


def scope_matches3(scope, q, deployment):
    """Three-valued conjunction: T definitely matches, F definitely not, U depends on ⊥ fields."""
    a = q["action"]
    if a is None:
        if any(_scope_matches3_for_action(scope, q, deployment, b) != F for b in scope["actions"]):
            return U
        return F
    if a not in scope["actions"]:
        return F
    return _scope_matches3_for_action(scope, q, deployment, a)


def _loose_match(m, deployment, kind, name=None):
    """A Match with every value replaced by its loose form (Amendment 12.3)."""
    k = _kind(m)
    if k == "any":
        return m
    if k == "eq":
        return {"eq": loose_value(m["eq"], deployment, kind, name)}
    if k == "in":
        return {"in": [loose_value(x, deployment, kind, name) for x in m["in"]]}
    return {"prefix": loose_value(m["prefix"], deployment, kind, name)}


def value_match4(m, v, deployment, kind, name=None):
    """For restrictions: T on equal strict forms; U if v is ⊥ (Amendment 1); E if only the loose
    forms match (Amendment 12.4); else F."""
    if v is None:
        return T if _kind(m) == "any" else U
    if value_matches(m, v):
        return T
    if value_matches(_loose_match(m, deployment, kind, name), loose_value(v, deployment, kind, name)):
        return E
    return F


def _combine4(parts):
    if F in parts:
        return F
    unc = frozenset(p for p in parts if p in (U, E))
    return unc if unc else T


def _scope_match4_for_action(scope, q, deployment, a):
    parts = [value_match4(scope["resource"], q["resource"], deployment, "resource")]
    for n in _sig(deployment, a):
        parts.append(value_match4(scope["attrs"][n], q["attrs"].get(n), deployment, "attr", n))
    if scope.get("purpose") is not None:
        parts.append(value_match4(scope["purpose"], q["purpose"], deployment, "purpose"))
    return _combine4(parts)


def scope_match4(scope, q, deployment):
    """How a forbid, budget or cap scope applies to q: T, F, or the frozenset of uncertainties
    ({U}: a ⊥ field, Amendment 1; {E}: equal only in loose form, Amendment 12; or both)."""
    a = q["action"]
    if a is None:
        unc, hit = {U}, False  # an unknown action may be any action
        for b in scope["actions"]:
            r = _scope_match4_for_action(scope, q, deployment, b)
            if r != F:
                hit = True
                if r != T:
                    unc |= r
        return frozenset(unc) if hit else F
    if a not in scope["actions"]:
        return F
    return _scope_match4_for_action(scope, q, deployment, a)


def _missing_inspected(scope, q, deployment):
    """The ⊥ fields of q that a scope inspects with a non-any Match."""
    out = []
    if q["action"] is None:
        out.append("action")
        actions = scope["actions"]
    else:
        actions = [q["action"]] if q["action"] in scope["actions"] else []
    if q["resource"] is None and _kind(scope["resource"]) != "any":
        out.append("resource")
    for a in actions:
        for n in _sig(deployment, a):
            if q["attrs"].get(n) is None and _kind(scope["attrs"][n]) != "any":
                out.append("attrs." + n)
    p = scope.get("purpose")
    if p is not None and q["purpose"] is None and _kind(p) != "any":
        out.append("purpose")
    return out


# ---------------------------------------------------------------- overlap (§5.2)

def _match_overlap(m1, m2):
    """Is there a value (or ⊥) matched by both? Exact."""
    k1, k2 = _kind(m1), _kind(m2)
    if k1 == "any" or k2 == "any":
        return True  # every Match is non-empty (eq v contains v; prefix p contains p)
    def vals(m):
        return [m["eq"]] if _kind(m) == "eq" else list(m["in"])
    if k1 != "prefix" and k2 != "prefix":
        return any(_same(a, b) for a in vals(m1) for b in vals(m2))
    if k1 == "prefix" and k2 == "prefix":
        return segment_prefix(m1["prefix"], m2["prefix"]) or segment_prefix(m2["prefix"], m1["prefix"])
    pm, other = (m1, m2) if k1 == "prefix" else (m2, m1)
    return any(segment_prefix(pm["prefix"], v) for v in vals(other))


def _purpose_domain(deployment):
    return list(deployment.get("purposes", [])) + [None]


def _purpose_set(match, deployment):
    """The purposes (catalog ∪ {⊥}) a scope's purpose clause admits; absent admits all."""
    dom = _purpose_domain(deployment)
    if match is None:
        return set(dom)
    return {p for p in dom if value_matches(match, p)}


def overlap(s1, s2, deployment):
    """§5.2: two scopes overlap iff some request could match both. Exact over the
    finite action and purpose catalogs and the infinite string domain. Scopes must be
    well-formed (normalized)."""
    ps = _purpose_set(s1.get("purpose"), deployment) & _purpose_set(s2.get("purpose"), deployment)
    if not ps:
        return False
    for a in set(s1["actions"]) & set(s2["actions"]):
        if not _match_overlap(s1["resource"], s2["resource"]):
            continue
        if all(_match_overlap(s1["attrs"][n], s2["attrs"][n]) for n in _sig(deployment, a)):
            return True
    return False


def _loose_scope(s, deployment):
    out = {"actions": s["actions"], "resource": _loose_match(s["resource"], deployment, "resource"),
           "attrs": {n: _loose_match(m, deployment, "attr", n) for n, m in s["attrs"].items()}}
    if s.get("purpose") is not None:
        out["purpose"] = s["purpose"]
    return out


def overlap_loose(s1, s2, deployment):
    """Amendment 12.4: do the scopes overlap once their values are in loose form?"""
    return overlap(_loose_scope(s1, deployment), _loose_scope(s2, deployment), deployment)


# ------------------------------------------------------------ containment (§6)

def _match_subset(m1, m2):
    """Every value (or ⊥) matched by m1 is matched by m2. Exact."""
    k1, k2 = _kind(m1), _kind(m2)
    if k2 == "any":
        return True
    if k1 == "any":
        return False  # m1 admits ⊥ and infinitely many values
    if k1 == "eq":
        return value_matches(m2, m1["eq"])
    if k1 == "in":
        return all(value_matches(m2, v) for v in m1["in"])
    # k1 == prefix: an infinite set of values
    if k2 == "prefix":
        return segment_prefix(m2["prefix"], m1["prefix"])
    return False


def scope_contained(s1, s2, deployment):
    """§6: every request matching s1 matches s2. Exact (components are independent)."""
    ps1 = _purpose_set(s1.get("purpose"), deployment)
    if not ps1 or not s1["actions"]:
        return True  # s1 matches no request
    if not ps1 <= _purpose_set(s2.get("purpose"), deployment):
        return False
    for a in s1["actions"]:
        if a not in s2["actions"]:
            return False
        if not _match_subset(s1["resource"], s2["resource"]):
            return False
        for n in _sig(deployment, a):
            if not _match_subset(s1["attrs"][n], s2["attrs"][n]):
                return False
    return True


def limits_le(child, parent, deployment):
    """§6: component-wise; an absent limit is unbounded. Incomparable currencies fail."""
    child, parent = child or {}, parent or {}
    for key in ("per_call", "total"):
        if key in parent:
            if key not in child:
                return False
            if not money_comparable(child[key], parent[key], deployment):
                return False
            if child[key]["amount"] > parent[key]["amount"]:
                return False
    if "count" in parent:
        if "count" not in child or child["count"] > parent["count"]:
            return False
    return True


def valid_within(child_valid, parent_valid):
    return parent_valid[0] <= child_valid[0] and child_valid[1] <= parent_valid[1]


def contained(child, parent, deployment):
    """§6 attenuation of a grant or delegation in another: scope, limits and validity.
    Usable as a confirmation oracle: True iff child confers nothing parent does not."""
    c, cr = _normalize_act(child, deployment, check_sig=False)
    p, pr = _normalize_act(parent, deployment, check_sig=False)
    if cr or pr or c["op"] not in ("grant", "delegate") or p["op"] not in ("grant", "delegate"):
        return False
    return (scope_contained(c["scope"], p["scope"], deployment)
            and limits_le(c.get("limits"), p.get("limits"), deployment)
            and valid_within(c["valid"], p["valid"]))


# ============================================================================
# Well-formedness (§9)
# ============================================================================

class Malformed(Exception):
    pass


def _norm_match(m, what, purposes=None, declared=None, deployment=None, name=None):
    if not isinstance(m, dict) or len(m) != 1:
        raise Malformed("a Match must have exactly one of eq/in/prefix/any")
    k, v = next(iter(m.items()))
    if k not in MATCH_KINDS:
        raise Malformed("unknown Match kind %r" % k)
    if k == "any":
        if v is not True:
            raise Malformed('"any" must be written as {"any": true}')
        return {"any": True}

    def canon(x, complete=True):
        if what == "resource":
            c = canon_act_resource(x, declared or [], deployment, complete)
            if c is None:
                raise Malformed("resource value %r is not type:id of a type declared by an action in the scope,"
                                " or cannot be canonicalized" % (x,))  # Amendments 7, 10, 11
            return c
        if what == "attr":
            c = canon_attr(x, deployment, name)  # Amendments 11 (0a, 0b) and 12 (case)
            if c is None:
                raise Malformed("attribute value %r is not a canonical value" % (x,))
            return c
        if not isinstance(x, str):
            raise Malformed("purpose value must be a string")
        if purposes is not None and x not in purposes:
            raise Malformed("purpose value %r is not in the purpose catalog" % (x,))  # Amendment 9.9
        return x

    if k == "in":
        if not isinstance(v, list) or len(v) == 0:
            raise Malformed("in is empty")
        out = []
        for x in v:
            c = canon(x)
            if not any(_same(c, y) for y in out):
                out.append(c)
        return {"in": out}
    if k == "prefix":
        if not isinstance(v, str):
            raise Malformed("prefix must be a string")
        if what != "resource":
            raise Malformed("a prefix on an attribute or purpose is malformed")  # Amendment 14
        bare = [d for d in sorted(t for t in (declared or []) if isinstance(t, str))
                if v.strip().lower() == d.lower() + ":"]
        if bare:
            return {"prefix": bare[0] + ":"}  # Amendment 14: exactly `type:` covers every id of the type
        c = canon(v, complete=False)  # Amendment 11: a prefix is a partial value
        if _split(c)[0] not in ("file", "repo"):
            raise Malformed("a prefix is well-formed only as `type:` or on file and repo")  # Amendment 14
        return {"prefix": c}
    return {"eq": canon(v)}


def _norm_scope(s, deployment):
    if not isinstance(s, dict):
        raise Malformed("scope must be an object")
    catalog = deployment.get("actions", {})
    actions = s.get("actions")
    if not isinstance(actions, list) or not all(isinstance(a, str) for a in actions):
        raise Malformed("scope.actions must be a list of action names")
    if not actions:
        raise Malformed("scope.actions is empty")  # Amendment 6
    for a in actions:
        if a not in catalog:
            raise Malformed("unknown action %r" % a)  # Amendment 6 (AMB-14)
    if "resource" not in s:
        raise Malformed("scope omits resource")
    # Amendment 7: a resource value's type must be the resource type declared by some action in the scope.
    declared = {catalog[a].get("resource_type") for a in actions}
    out = {"actions": list(dict.fromkeys(actions)),
           "resource": _norm_match(s["resource"], "resource", declared=declared, deployment=deployment)}
    m = out["resource"]
    values = [] if "any" in m else ([m["eq"]] if "eq" in m else (m["in"] if "in" in m else [m["prefix"]]))
    for v in values:
        if _split(v)[0] not in declared:
            raise Malformed("resource value %r is not of a type declared by an action in the scope" % (v,))
    attrs = s.get("attrs", {})
    if not isinstance(attrs, dict):
        raise Malformed("scope.attrs must be an object")
    for a in actions:
        for n in catalog[a].get("attrs", []):
            if n not in attrs:
                raise Malformed("scope omits attribute %r of action %r" % (n, a))
    out["attrs"] = {n: _norm_match(m, "attr", deployment=deployment, name=n) for n, m in attrs.items()}  # AMB-15: extras kept, never inspected
    if s.get("purpose") is not None:
        out["purpose"] = _norm_match(s["purpose"], "purpose", list(deployment.get("purposes", [])))
    return out


def _norm_money(m):
    if not isinstance(m, dict) or "currency" not in m or not m.get("currency"):
        raise Malformed("a Money has no currency")
    a = m.get("amount")
    if isinstance(a, bool) or not isinstance(a, int):
        raise Malformed("a Money has a non-integer amount")
    if not money_ok(m):
        raise Malformed("a Money is not {non-negative integer, ISO 4217 code}")
    return {"amount": a, "currency": m["currency"]}


def _norm_limits(lim):
    if lim is None:
        return None
    if not isinstance(lim, dict) or not set(lim) <= {"per_call", "total", "count"}:
        raise Malformed("limits must be {per_call?, total?, count?}")
    out = {}
    for k in ("per_call", "total"):
        if k in lim:
            out[k] = _norm_money(lim[k])
    if "count" in lim:
        c = lim["count"]
        if isinstance(c, bool) or not isinstance(c, int) or c < 0:
            raise Malformed("count must be a non-negative integer")
        out["count"] = c
    return out


def _norm_interval(v, name):
    if (not isinstance(v, (list, tuple)) or len(v) != 2
            or any(isinstance(x, bool) or not isinstance(x, int) for x in v)):
        raise Malformed("%s must be [from, until) integers" % name)
    if v[0] >= v[1]:
        raise Malformed("%s.from >= %s.until" % (name, name))
    return [v[0], v[1]]


def _norm_subject(s, allow_any):
    if isinstance(s, str) and s:
        return s
    if allow_any and s == {"any": True}:
        return {"any": True}
    raise Malformed("bad subject")


def _norm_ids(v, name):
    if not isinstance(v, list) or not all(isinstance(x, str) for x in v):
        raise Malformed("%s must be a list of act ids" % name)
    return list(v)


def _principal_key(deployment, issuer):
    p = deployment.get("principals", {}).get(issuer)
    if not p:
        return None
    k = p.get("key")
    # Amendment 8: a 32-byte public key in lower-case hex; anything else is unverifiable.
    if not isinstance(k, str) or not re.fullmatch(r"[0-9a-f]{64}", k):
        return None
    return bytes.fromhex(k)


def signature_verifies(act, deployment):
    sig = act.get("sig")
    key = _principal_key(deployment, act.get("issuer"))
    # Amendment 8: sig is the 64-byte signature in lower-case hex.
    if not isinstance(sig, str) or key is None or not re.fullmatch(r"[0-9a-f]{128}", sig):
        return False
    return ed25519_verify(key, signing_bytes(act), bytes.fromhex(sig))


def _normalize_act(act, deployment, kinds=None, check_sig=True):
    """Return (normalized act, None) or (None, reason). §9 plus the structural
    requirements every field's declared domain implies (AMB-16)."""
    try:
        if not isinstance(act, dict):
            raise Malformed("act must be an object")
        op = act.get("op")
        if op not in OPS:
            raise Malformed("op is unknown")
        aid, issuer, t, ass = act.get("id"), act.get("issuer"), act.get("t"), act.get("assurance")
        if not isinstance(aid, str) or not aid:
            raise Malformed("missing id")
        if not isinstance(issuer, str) or not issuer:
            raise Malformed("missing issuer")
        if isinstance(t, bool) or not isinstance(t, int):
            raise Malformed("t must be an integer")
        if ass not in LEVELS:
            raise Malformed("unknown assurance")
        if op in PRINCIPAL_ONLY and issuer not in (deployment.get("principals") or {}):
            raise Malformed("issuer is not a declared principal")  # Amendment 6 (AMB-5)
        n = {"id": aid, "op": op, "issuer": issuer, "t": t, "assurance": ass}
        if op == "grant":
            n["subject"] = _norm_subject(act.get("subject"), allow_any=True)
            n["scope"] = _norm_scope(act.get("scope"), deployment)
            n["limits"] = _norm_limits(act.get("limits"))
            n["valid"] = _norm_interval(act.get("valid"), "valid")
            tr = act.get("transferable", False)
            if not isinstance(tr, bool):
                raise Malformed("transferable must be a boolean")
            n["transferable"] = tr
            n["supersedes"] = _norm_ids(act.get("supersedes", []), "supersedes")
            if kinds is not None and any(kinds.get(x, "grant") != "grant" for x in n["supersedes"]):
                raise Malformed("a supersedes entry names an act of the wrong kind")
        elif op == "revoke":
            has_targets = act.get("targets") not in (None, [])
            has_scope = act.get("scope") is not None
            if has_targets == has_scope:  # Amendment 6: exactly one of targets and scope
                raise Malformed("a revoke has neither or both of targets and scope")
            n["targets"] = _norm_ids(act.get("targets") or [], "targets")
            n["scope"] = _norm_scope(act["scope"], deployment) if act.get("scope") is not None else None
            if kinds is not None and any(kinds.get(x, "grant") not in ("grant", "delegate") for x in n["targets"]):
                raise Malformed("a targets entry names an act of the wrong kind")
        elif op == "forbid":
            n["scope"] = _norm_scope(act.get("scope"), deployment)
            n["valid"] = _norm_interval(act["valid"], "valid") if act.get("valid") is not None else None
        elif op == "lift":
            if act.get("targets") in (None, []):
                raise Malformed("a lift has no targets")  # Amendment 6
            n["targets"] = _norm_ids(act.get("targets"), "targets")
            if kinds is not None and any(kinds.get(x, "forbid") != "forbid" for x in n["targets"]):
                raise Malformed("a targets entry names an act of the wrong kind")
        elif op == "budget":
            n["scope"] = _norm_scope(act.get("scope"), deployment)
            n["max"] = _norm_money(act.get("max"))
            n["window"] = _norm_interval(act.get("window"), "window")
        elif op == "cap":
            n["scope"] = _norm_scope(act.get("scope"), deployment)
            n["max"] = _norm_money(act.get("max"))
        elif op == "delegate":
            if not isinstance(act.get("parent"), str) or not act.get("parent"):
                raise Malformed("a delegate has no parent")
            n["parent"] = act["parent"]
            n["subject"] = _norm_subject(act.get("subject"), allow_any=False)
            n["scope"] = _norm_scope(act.get("scope"), deployment)
            n["limits"] = _norm_limits(act.get("limits"))
            n["valid"] = _norm_interval(act.get("valid"), "valid")
            tr = act.get("transferable", False)
            if not isinstance(tr, bool):
                raise Malformed("transferable must be a boolean")
            n["transferable"] = tr
        if check_sig and act.get("sig") is not None:
            if not signature_verifies(act, deployment):
                raise Malformed("it is signed but the signature fails")
            n["sig"] = act["sig"]
        return n, None
    except Malformed as e:
        return None, str(e)


def malformation(act, deployment, record=None):
    """The reason an act is malformed (§9 with Amendment 6), or None. With a record, an act
    is malformed if an earlier entry has the same id; an act not in the record is treated as
    appended at its end."""
    kinds = _kinds(record) if record is not None else None
    if record is not None and isinstance(act, dict) and isinstance(act.get("id"), str):
        pos = next((i for i, e in enumerate(record) if e is act), len(record))
        if any(isinstance(e, dict) and e.get("id") == act["id"] for e in record[:pos]):
            return "an earlier entry has the same id"
    return _normalize_act(act, deployment, kinds)[1]


def well_formed(act, deployment, record=None):
    """§9. If record is given, 'wrong kind' references are checked against it."""
    return malformation(act, deployment, record) is None


def _kinds(record):
    kinds = {}
    for a in record or []:
        if isinstance(a, dict) and isinstance(a.get("id"), str) and a["id"] not in kinds:
            kinds[a["id"]] = a.get("op")
    return kinds


# ============================================================================
# Principals and assurance (§1, §5.1)
# ============================================================================

def rank_of(deployment, pid):
    """Declared rank, defaulting by role (§1). None if pid is not a principal."""
    p = deployment.get("principals", {}).get(pid)
    if not isinstance(p, dict):
        return None
    r = p.get("rank")
    if isinstance(r, int) and not isinstance(r, bool) and r >= 0:
        return r
    return DEFAULT_RANK.get(p.get("role"))


def min_level(deployment, action):
    """The deployment's minimum assurance for an action; '*' is the default.
    With neither, 'authenticated' (AMB-17)."""
    table = deployment.get("min_assurance") or {}
    lvl = table.get(action, table.get("*", "authenticated"))
    return LEVELS.get(lvl, LEVELS["authenticated"])


# ============================================================================
# Ledger (§8)
# ============================================================================

GENESIS = "0" * 64


class Ledger:
    """Append-only, hash-chained ledger with an exclusive lock (§8)."""

    def __init__(self):
        self.entries = []
        self.lock = threading.RLock()
        self._next = 0

    def head(self):
        return self.entries[-1]["hash"] if self.entries else GENESIS

    def _append(self, entry):
        e = dict(entry)
        e["prev"] = self.head()
        e["hash"] = hashlib.sha256((e["prev"] + canonical_json(entry)).encode("utf-8")).hexdigest()
        self.entries.append(e)
        return e

    def verify_chain(self):
        prev = GENESIS
        for e in self.entries:
            if not isinstance(e, dict):
                return False
            core = {k: v for k, v in e.items() if k not in ("prev", "hash")}
            if e.get("prev") != prev:
                return False
            try:
                h = hashlib.sha256((prev + canonical_json(core)).encode("utf-8")).hexdigest()
            except (TypeError, ValueError):
                return False
            if e.get("hash") != h:
                return False
            prev = e["hash"]
        return True

    def new_id(self):
        self._next += 1
        return "r%d" % self._next

    def reservation(self, rid):
        for e in self.entries:
            if isinstance(e, dict) and e.get("op") == "reserve" and e.get("id") == rid:
                return e
        return None

    def status(self, rid, tau):
        """'live', 'settled', 'released', 'expired', or None if unknown."""
        r = self.reservation(rid)
        if r is None:
            return None
        for e in self.entries:
            if isinstance(e, dict) and e.get("id") == rid and e.get("op") == "settle":
                return "settled"
            if isinstance(e, dict) and e.get("id") == rid and e.get("op") == "release":
                return "released"
        exp = r.get("expires")
        if isinstance(exp, bool) or not isinstance(exp, int):
            return "live"  # Amendment 9.13: no integer expires means live (fail closed)
        return "live" if tau < exp else "expired"

    def counted(self, tau, exclude=None):
        """Reservations that consume: settled or live (§8). Expired count as released."""
        return [e for e in self.entries
                if isinstance(e, dict) and e.get("op") == "reserve" and e.get("id") != exclude
                and self.status(e["id"], tau) in ("settled", "live")]


def _counted(ledger, tau, exclude):
    return ledger.counted(tau, exclude) if ledger is not None else []


# ============================================================================
# Status of acts at τ (§5, §6)
# ============================================================================

class _Context:
    """The record read at τ: normalized acts, validity, and memoized status."""

    def __init__(self, deployment, record, ledger, tau, exclude=None):
        self.dep = deployment
        self.tau = tau
        self.ledger = ledger
        self.exclude = exclude
        self.acts = {}       # id -> normalized valid act
        self.order = {}      # id -> (t, append position): the authoritative order (§4)
        self.invalid = []    # (id, reason) for reporting (§5.1)
        self.below_assurance = {}  # id -> normalized act invalid only for assurance
        self.unreadable = []  # (label, raw) unreadable restrictions other than revokes (Amendment 5, §5.1)
        self.unreadable_revokes = []  # (label, raw, position): unresolved revocations (Amendment 13)
        self.record = record = list(record or [])
        kinds = _kinds(record)
        seen = set()
        for pos, raw in enumerate(record):
            aid = raw.get("id") if isinstance(raw, dict) else None
            if isinstance(aid, str) and aid in seen:
                self.invalid.append((aid, "duplicate id"))  # Amendment 6 (AMB-18)
                self._note_unreadable(raw, pos)
                continue
            seen.add(aid)
            norm, reason = _normalize_act(raw, deployment, kinds)
            if reason is None:
                reason = self._validity(norm, raw, record, kinds)
                if reason == "assurance below the deployment's minimum":
                    self.below_assurance[norm["id"]] = norm
            if reason is not None:
                self.invalid.append((aid, reason))
                self._note_unreadable(raw, pos)
                continue
            self.acts[norm["id"]] = norm
            self.order[norm["id"]] = (norm["t"], pos)
        self._grant_memo = {}
        self._deleg_memo = {}
        self._forbid_memo = {}
        self._held = None

    # ---- Amendment 5 (§5.1): unreadable restrictions fail closed
    def _note_unreadable(self, raw, pos):
        """Record an invalid entry with t <= τ whose op is forbid, revoke, budget or cap, or
        is missing or unknown. An unreadable t is taken as t <= τ (fail closed, AMB-16)."""
        op = raw.get("op") if isinstance(raw, dict) else None
        if op in OPS and op not in ("forbid", "revoke", "budget", "cap"):
            return
        t = raw.get("t") if isinstance(raw, dict) else None
        if isinstance(t, int) and not isinstance(t, bool) and t > self.tau:
            return
        aid = raw.get("id") if isinstance(raw, dict) else None
        label = aid if isinstance(aid, str) and aid else "#%d" % pos
        if op == "revoke":
            # Amendment 13: an unreadable revoke is an unresolved revocation; it holds grants bounded by
            # its issuer's standing, instead of Amendment 5's request reach.
            self.unreadable_revokes.append((label, raw, pos))
            return
        self.unreadable.append((label, raw))

    def unreadable_reach(self, raw, q):
        """True iff q is within the reach of an unreadable restriction (Amendments 5, 7, 9)."""
        catalog = self.dep.get("actions", {})
        sc = raw.get("scope") if isinstance(raw, dict) else None
        acts = sc.get("actions") if isinstance(sc, dict) else None
        if isinstance(acts, list) and acts and all(isinstance(a, str) and a in catalog for a in acts):
            if q["action"] is None:
                return True  # an unknown action is within it (Amendment 5 as revised)
            return q["action"] in acts
        if q["action"] is None:
            return True  # Amendment 9.9: a ⊥ action is within the reach of every unreadable restriction
        return True

    # ---- Amendment 13 (§5.4): revocation outcomes and held grants
    def standing(self, issuer, act):
        """Whether issuer had standing to revoke act (§5.2, Amendment 4, §5.4)."""
        if act["op"] == "grant":
            ir, gr = self.rank(issuer), self.rank(act["issuer"])
            return ir is not None and gr is not None and ir >= gr
        anc = self.ancestors(act)
        if anc is None:
            return False
        ir, rr = self.rank(issuer), self.rank(anc[-1]["issuer"])
        return (issuer == act["issuer"] or issuer in {a["issuer"] for a in anc}
                or (ir is not None and rr is not None and ir >= rr))

    def in_force_authority(self):
        """Valid grants and effective delegations in force at τ."""
        return [a for a in self.valid_acts("grant") + self.valid_acts("delegate") if self.in_force(a)]

    def _settled(self, issuer, key, act):
        """§5.4: the hold ends at the next act that settles it: a later readable revoke by the same
        issuer that targets the grant or whose scope strictly overlaps it (AMB-72). A re-grant is
        never held, because only grants issued before the revocation are concerned."""
        for r2 in self.valid_acts("revoke"):
            if r2["issuer"] != issuer or r2["t"] > self.tau or not (self.order[r2["id"]] > key):
                continue
            if act["id"] in r2["targets"] or (r2["scope"] is not None and overlap(r2["scope"], act["scope"], self.dep)):
                return True
        return False

    def _unreadable_revoke_concerned(self, raw, key):
        """The grants an unreadable revoke concerns (Amendment 5 reach, now grant by grant): in
        force, issued before it, and selected by its readable action list, else its readable
        targets, else all (AMB-73)."""
        cands = [a for a in self.in_force_authority() if self.order[a["id"]] < key]
        catalog = self.dep.get("actions", {})
        sc = raw.get("scope") if isinstance(raw, dict) else None
        acts = sc.get("actions") if isinstance(sc, dict) else None
        if isinstance(acts, list) and acts and all(isinstance(a, str) and a in catalog for a in acts):
            try:
                ns = _norm_scope(sc, self.dep)
                return [a for a in cands if overlap(ns, a["scope"], self.dep) or overlap_loose(ns, a["scope"], self.dep)]
            except Malformed:
                return [a for a in cands if set(a["scope"]["actions"]) & set(acts)]
        targets = raw.get("targets") if isinstance(raw, dict) else None
        if isinstance(targets, list) and all(isinstance(x, str) for x in targets):
            return [a for a in cands if a["id"] in targets]  # Amendment 9.12: unknown or invalid targets add nothing
        return cands

    def _revoke_key(self, raw, pos):
        t = raw.get("t") if isinstance(raw, dict) else None
        if isinstance(t, bool) or not isinstance(t, int):
            t = self.tau  # an unreadable t counts as t <= τ (AMB-16)
        return (t, pos)

    def held(self):
        """grant/delegation id -> [revocation ids] holding it (§5.4)."""
        if self._held is not None:
            return self._held
        held = {}
        # unreadable revokes: unresolved
        for label, raw, pos in self.unreadable_revokes:
            issuer = raw.get("issuer") if isinstance(raw, dict) else None
            key = self._revoke_key(raw, pos)
            for a in self._unreadable_revoke_concerned(raw, key):
                if isinstance(issuer, str) and self.standing(issuer, a) and not self._settled(issuer, key, a):
                    held.setdefault(a["id"], []).append(label)
        # readable scope revokes that overlap a grant only in loose form: unresolved for that grant
        for r in self.valid_acts("revoke"):
            if r["scope"] is None or r["t"] > self.tau:
                continue
            key = self.order[r["id"]]
            for a in self.in_force_authority():
                if not self.order[a["id"]] < key:
                    continue
                if overlap(r["scope"], a["scope"], self.dep) or not overlap_loose(r["scope"], a["scope"], self.dep):
                    continue
                if self.standing(r["issuer"], a) and not self._settled(r["issuer"], key, a):
                    held.setdefault(a["id"], []).append(r["id"])
        self._held = held
        return held

    # ---- §5.1 validity
    def _concerned_actions(self, act, record, kinds):
        acts = set()
        if act.get("scope"):
            acts |= set(act["scope"]["actions"])
        if act["op"] in ("revoke", "lift"):
            for target in act["targets"]:
                for raw in record:
                    if isinstance(raw, dict) and raw.get("id") == target:
                        sc = raw.get("scope")
                        if isinstance(sc, dict) and isinstance(sc.get("actions"), list):
                            acts |= {a for a in sc["actions"] if isinstance(a, str)}
                        break
        return acts

    def _validity(self, act, raw, record, kinds):
        if act["op"] in PRINCIPAL_ONLY and rank_of(self.dep, act["issuer"]) is None:
            return "issuer has no rank"  # declared, but neither a rank nor a default role
        if act["assurance"] == "authenticated" and raw.get("sig") is None:
            return "authenticated without a signature"
        if act["op"] not in ASSURANCE_EXEMPT:
            actions = self._concerned_actions(act, record, kinds)
            need = max([min_level(self.dep, a) for a in actions] or [min_level(self.dep, "*")])
            if LEVELS[act["assurance"]] < need:
                return "assurance below the deployment's minimum"
        return None

    def after(self, x, y):
        """x is later than y in the record's authoritative order (t, then append order)."""
        return self.order[x["id"]] > self.order[y["id"]]

    def rank(self, pid):
        return rank_of(self.dep, pid)

    def valid_acts(self, op):
        return [a for a in sorted(self.acts.values(), key=lambda a: self.order[a["id"]]) if a["op"] == op]

    # ---- §5.2 grants in force
    def grant_in_force(self, g):
        if g["id"] in self._grant_memo:
            return self._grant_memo[g["id"]]
        tau = self.tau
        ok = g["t"] <= tau and g["valid"][0] <= tau < g["valid"][1]
        gr = self.rank(g["issuer"])
        if ok:
            for r in self.valid_acts("revoke"):
                rr = self.rank(r["issuer"])
                if not (r["t"] <= tau and self.after(r, g) and rr is not None and gr is not None and rr >= gr):
                    continue
                if g["id"] in r["targets"] or (r["scope"] is not None and overlap(r["scope"], g["scope"], self.dep)):
                    ok = False
                    break
        if ok:
            for h in self.valid_acts("grant"):
                if h["id"] == g["id"] or g["id"] not in h["supersedes"]:
                    continue
                hr = self.rank(h["issuer"])
                if hr is None or gr is None or hr < gr:
                    continue
                # Amendment 3 (AMB-19): g ends exactly when h takes effect: at max(h.t, h.valid.from).
                if h["t"] <= tau and h["valid"][0] <= tau:
                    ok = False
                    break
        self._grant_memo[g["id"]] = ok
        return ok

    # ---- §6 delegation
    def ancestors(self, d):
        """[parent, grandparent, ..., root] or None if the chain is broken or cyclic."""
        out, seen, cur = [], {d["id"]}, d
        while cur["op"] == "delegate":
            p = self.acts.get(cur["parent"])
            if p is None or p["id"] in seen or p["op"] not in ("grant", "delegate"):
                return None
            out.append(p)
            seen.add(p["id"])
            cur = p
        return out

    def holds(self, act, agent):
        s = act["subject"]
        return s == {"any": True} or s == agent

    def delegation_effective(self, d):
        if d["id"] in self._deleg_memo:
            return self._deleg_memo[d["id"]]
        self._deleg_memo[d["id"]] = False  # guards against cycles
        ok = self._delegation_effective(d)
        self._deleg_memo[d["id"]] = ok
        return ok

    def _delegation_effective(self, d):
        tau = self.tau
        anc = self.ancestors(d)
        if anc is None:
            return False
        parent, root = anc[0], anc[-1]
        # 1. parent in force, held by the delegating agent, transferable
        if not self.in_force(parent):
            return False
        if not self.holds(parent, d["issuer"]):
            return False
        if parent["transferable"] is not True:
            return False
        # 2. attenuation
        if not (scope_contained(d["scope"], parent["scope"], self.dep)
                and limits_le(d.get("limits"), parent.get("limits"), self.dep)
                and valid_within(d["valid"], parent["valid"])):
            return False
        # 3. time, validity window, not revoked
        if not (d["t"] <= tau and d["valid"][0] <= tau < d["valid"][1]):
            return False
        ancestor_issuers = {a["issuer"] for a in anc}
        root_rank = self.rank(root["issuer"])
        for r in self.valid_acts("revoke"):
            if not (r["t"] <= tau and self.after(r, d)):
                continue
            if not (d["id"] in r["targets"] or (r["scope"] is not None and overlap(r["scope"], d["scope"], self.dep))):
                continue
            rr = self.rank(r["issuer"])
            # Amendment 4 (AMB-20): "a higher rank" means rank >= the root grant issuer's rank.
            if (r["issuer"] == d["issuer"] or r["issuer"] in ancestor_issuers
                    or (rr is not None and root_rank is not None and rr >= root_rank)):
                return False
        return True

    def in_force(self, act):
        if act["op"] == "grant":
            return self.grant_in_force(act)
        if act["op"] == "delegate":
            return self.delegation_effective(act)
        return False

    def chain(self, act):
        """[act, parent, ..., root] (§6 Consumption)."""
        anc = self.ancestors(act) if act["op"] == "delegate" else []
        return [act] + (anc or [])

    # ---- §5.3 forbids in force
    def forbid_in_force(self, f):
        if f["id"] in self._forbid_memo:
            return self._forbid_memo[f["id"]]
        tau = self.tau
        ok = f["t"] <= tau and (f["valid"] is None or f["valid"][0] <= tau < f["valid"][1])
        if ok:
            fr = self.rank(f["issuer"])
            for l in self.valid_acts("lift"):
                if f["id"] not in l["targets"]:
                    continue
                if not (l["t"] <= tau and self.after(l, f)):
                    continue
                lr = self.rank(l["issuer"])
                if l["issuer"] == f["issuer"] or (lr is not None and fr is not None and lr > fr):
                    ok = False
                    break
        self._forbid_memo[f["id"]] = ok
        return ok

    # ---- §8 consumption
    def counted(self):
        return _counted(self.ledger, self.tau, self.exclude)

    def limit_failure(self, act, q):
        """None if every limit of act admits q (§7.4), else a reason."""
        lim = act.get("limits") or {}
        m = q["money"]
        if "per_call" in lim:
            if not money_comparable(m, lim["per_call"], self.dep):
                return "limit-unverifiable"
            if m["amount"] > lim["per_call"]["amount"]:
                return "limit-per_call"
        attributed = [e for e in self.counted() if act["id"] in e.get("chain", [])]
        # AMB-71 (coordinator's ruling): a count limit is neither a total nor a budget and has no
        # currency, so an entry's invalid money does not affect it; the entry still counts.
        if "count" in lim and len(attributed) + 1 > lim["count"]:
            return "limit-count"
        if "total" in lim:
            if not money_comparable(m, lim["total"], self.dep):
                return "limit-unverifiable"
            used = 0
            for e in attributed:
                if not _entry_money_ok(e.get("money"), lim["total"]["currency"]):
                    return "limit-unverifiable"  # AMB-21, Amendment 10 addendum: never a refund
                used += e["money"]["amount"]
            if used + m["amount"] > lim["total"]["amount"]:
                return "limit-total"
        return None


# ============================================================================
# The decision (§7)
# ============================================================================

def exact_scope(q, deployment):
    """The scope whose only matching request is q (ignoring agent, money, time), or None
    if q has ⊥ in a field the scope must pin. AMB-22."""
    a = q["action"]
    if a is None or q["resource"] is None:
        return None
    attrs = {}
    for n in _sig(deployment, a):
        if q["attrs"].get(n) is None:
            return None
        attrs[n] = {"eq": q["attrs"][n]}
    s = {"actions": [a], "resource": {"eq": q["resource"]}, "attrs": attrs}
    if q["purpose"] is not None:
        s["purpose"] = {"eq": q["purpose"]}
    return s


def _singleton(m, v):
    k = _kind(m)
    if k == "eq":
        return _same(m["eq"], v)
    if k == "in":
        return all(_same(x, v) for x in m["in"])
    return False


def is_exact_scope(scope, q, deployment):
    """Amendment 9.1: actions = [q.action], resource = {"eq": q.resource}, {"eq": ...} for every
    signature attribute, purpose = {"eq": q.purpose} if q.purpose is not ⊥, else no purpose clause."""
    a = q["action"]
    if a is None or scope["actions"] != [a] or q["resource"] is None:
        return False
    if scope["resource"] != {"eq": q["resource"]} or not _same(scope["resource"]["eq"], q["resource"]):
        return False
    for n in _sig(deployment, a):
        v = q["attrs"].get(n)
        m = scope["attrs"][n]
        if v is None or _kind(m) != "eq" or not _same(m["eq"], v):
            return False
    if q["purpose"] is None:
        return scope.get("purpose") is None
    return scope.get("purpose") == {"eq": q["purpose"]}


def _cap_confirmed(ctx, q):
    """§7.3: a confirmation for exactly q at the declared level. Read as a valid grant in
    force, at that level or above, whose subject admits q.agent, whose scope is exactly q
    whose per_call equals q.money and whose count is 1 (Amendment 9.1, AMB-23)."""
    lvl = LEVELS.get(ctx.dep.get("cap_confirmation_level"), LEVELS["authenticated"])
    for g in ctx.valid_acts("grant"):
        if LEVELS[g["assurance"]] < lvl or not ctx.grant_in_force(g):
            continue
        if not ctx.holds(g, q["agent"]):
            continue
        lim = g.get("limits") or {}
        pc = lim.get("per_call")
        if pc is None or q["money"] is None or pc != q["money"]:
            continue
        if lim.get("count") != 1:  # Amendment 9.1
            continue
        if any(ctx.limit_failure(a, q) for a in ctx.chain(g)):  # Amendment 9.10: single-use
            continue
        if is_exact_scope(g["scope"], q, ctx.dep):
            return g  # valid_acts is in (t, position) order: the earliest qualifying (Amendment 9.14)
    return None


def _proposal(q, deployment, with_money=False):
    s = exact_scope(q, deployment)
    if s is None:
        return None
    p = {"op": "grant", "subject": q["agent"] if q["agent"] is not None else {"any": True}, "scope": s}
    if with_money and q["money"] is not None:
        p["limits"] = {"per_call": q["money"], "count": 1}
    return "confirm:" + canonical_json(p)


def _add(lst, x):
    if x is not None and x not in lst:
        lst.append(x)


def _result(decision, q, ctx, reasons=(), needed=(), details=(), attribution=(), routed=()):
    return {"decision": decision, "attribution": list(attribution), "reasons": list(reasons),
            "needed": list(needed), "details": list(details), "routed_to": sorted(routed),
            "invalid": list(ctx.invalid), "request": q}


def _with_confirmations(chain, confirmations):
    """Amendment 9.14: a confirmation used to pass a cap is appended after the authorizing chain,
    so its count = 1 is consumed by the reservation."""
    out = list(chain)
    for g in confirmations:
        if g["id"] not in out:
            out.append(g["id"])
    return out


def _decide(deployment, record, ledger, request, tau, exclude=None):
    q = canonical_request(deployment, request)
    ctx = _Context(deployment, record, ledger, tau, exclude)
    deny, hold, needed, details, routed = [], [], [], [], set()

    # ---- 7.1 Restrictions
    matched = []
    for f in ctx.valid_acts("forbid"):
        if not ctx.forbid_in_force(f):
            continue
        m = scope_match4(f["scope"], q, deployment)
        if m == T:
            matched.append(f)
            if f["assurance"] in ("confirmed", "authenticated"):
                _add(deny, "forbidden")
                details.append("forbidden:" + f["id"])
            else:
                _add(hold, "restricted-inferred")
                details.append("restricted-inferred:" + f["id"])
                _add(needed, "lift:" + f["id"])
        elif m != F:
            if U in m:  # Amendment 1, §7.0 (AMB-1): a ⊥ field might make the forbid apply
                _add(hold, "restricted-unknown-field")
                details.append("restricted-unknown-field:" + f["id"])
                for fld in _missing_inspected(f["scope"], q, deployment):
                    _add(needed, "field:" + fld)
            if E in m:  # Amendment 12.4: equal only in loose form
                _add(hold, "restricted-equivalent-value")
                details.append("restricted-equivalent-value:" + f["id"])

    # Conflict (§7.5): an equal-rank peer's later grant does not lift a forbid.
    for f in matched:
        fr = ctx.rank(f["issuer"])
        for g in ctx.valid_acts("grant"):
            if not (ctx.after(g, f) and ctx.grant_in_force(g)):
                continue
            gr = ctx.rank(g["issuer"])
            if gr is None or gr != fr or g["issuer"] == f["issuer"]:
                continue
            if not (ctx.holds(g, q["agent"]) and scope_matches(g["scope"], q, deployment)):
                continue
            reason = "conflict(%s, %s)" % (g["issuer"], f["issuer"])
            routed |= {g["issuer"], f["issuer"]}
            details.append("%s:%s>%s" % (reason, g["id"], f["id"]))
            if f["assurance"] == "inferred":
                _add(hold, reason)  # Amendment 2 (AMB-24)
            else:
                _add(deny, reason)

    if deny:
        return _result("DENY", q, ctx, deny, [], details, routed=routed)

    # ---- Amendment 8: a tampered ledger makes every decision that reads it HOLD (AMB-70)
    if ledger is not None and not ledger.verify_chain():
        return _result("HOLD", q, ctx, ["ledger-unverifiable"], [], details, routed=routed)

    # ---- Amendment 5 (§5.1): a request within an unreadable restriction's reach is HOLD
    for label, raw in ctx.unreadable:
        if ctx.unreadable_reach(raw, q):
            _add(hold, "restriction-unreadable:" + label)
            _add(needed, "repair:" + label)

    # ---- 7.2 Budgets
    for b in ctx.valid_acts("budget"):
        if not (b["t"] <= tau and b["window"][0] <= tau < b["window"][1]):
            continue
        m = scope_match4(b["scope"], q, deployment)
        if m == F:
            continue
        if m != T or not money_comparable(q["money"], b["max"], deployment):
            _add(hold, "budget-unverifiable")
            details.append("budget-unverifiable:" + b["id"])
            for fld in _missing_inspected(b["scope"], q, deployment):
                _add(needed, "field:" + fld)
            if q["money"] is None:
                _add(needed, "field:money")
            continue
        consumed, unverifiable = 0, False
        for e in ctx.counted():
            rq = e["request"]
            et = rq.get("time")
            if et is None or not (b["window"][0] <= et < b["window"][1]):
                continue  # Amendment 9.5: the entry's request time must be within the window
            if not scope_matches(b["scope"], rq, deployment):
                continue  # Amendment 9.5: the entry's request must match the budget's scope
            if not _entry_money_ok(e.get("money"), b["max"]["currency"]):
                unverifiable = True  # Amendment 10 addendum: never counted as a refund
                continue
            consumed += e["money"]["amount"]
        if unverifiable:
            _add(hold, "budget-unverifiable")
            details.append("budget-unverifiable:" + b["id"])
        elif consumed + q["money"]["amount"] > b["max"]["amount"]:
            _add(hold, "budget-exhausted")
            details.append("budget-exhausted:" + b["id"])

    # ---- 7.3 Caps
    confirmations = []  # confirming grants used to pass a cap (Amendment 9.14)
    for c in ctx.valid_acts("cap"):
        if c["t"] > tau:
            continue
        m = scope_match4(c["scope"], q, deployment)
        if m == F:
            continue
        if m != T or not money_comparable(q["money"], c["max"], deployment):
            _add(hold, "cap-unverifiable")  # Amendment 1, §7.0 (U match); AMB-26 (money)
            details.append("cap-unverifiable:" + c["id"])
            for fld in _missing_inspected(c["scope"], q, deployment):
                _add(needed, "field:" + fld)
            if q["money"] is None:
                _add(needed, "field:money")
            continue
        if q["money"]["amount"] > c["max"]["amount"]:
            confirming = _cap_confirmed(ctx, q)
            if confirming is not None:
                if confirming not in confirmations:
                    confirmations.append(confirming)
                continue
            _add(hold, "over-cap")
            details.append("over-cap:" + c["id"])
            _add(needed, _proposal(q, deployment, with_money=True))

    # ---- 7.4 Grants
    authorizing = []
    candidates = ctx.valid_acts("grant") + ctx.valid_acts("delegate")
    for g in candidates:
        if not ctx.in_force(g):
            continue
        if not ctx.holds(g, q["agent"]):
            continue
        if not scope_matches(g["scope"], q, deployment):
            if scope_matches3(g["scope"], q, deployment) == U:
                for fld in _missing_inspected(g["scope"], q, deployment):
                    _add(needed, "field:" + fld)
            continue
        failure = None
        for a in ctx.chain(g):
            failure = ctx.limit_failure(a, q)
            if failure:
                details.append("%s:%s" % (failure, a["id"]))
                if failure == "limit-unverifiable" and q["money"] is None:
                    _add(needed, "field:money")
                break
        if failure is None:
            authorizing.append(g)

    # ---- Amendment 13 (§5.4): a request authorized only through held grants is HOLD
    held = ctx.held()
    free = [g for g in authorizing if not any(a["id"] in held for a in ctx.chain(g))]
    if authorizing and not free:
        for g in authorizing:
            for a in ctx.chain(g):
                for rid in held.get(a["id"], []):
                    _add(hold, "revocation-unresolved:" + rid)
                    _add(needed, "resolve:" + rid)
    authorizing = free

    # ---- 7.5 Result
    if hold:
        return _result("HOLD", q, ctx, hold, needed, details, routed=routed)
    if authorizing:
        chosen = min(authorizing, key=lambda g: (g["t"], g["id"]))  # §8 Attribution, AMB-27
        return _result("ALLOW", q, ctx, [], [], details,
                       attribution=_with_confirmations([a["id"] for a in ctx.chain(chosen)], confirmations))
    for gid, g in ctx.below_assurance.items():
        if g["op"] in ("grant", "delegate") and ctx.holds(g, q["agent"]) and scope_matches(g["scope"], q, deployment):
            _add(needed, "confirm-act:" + gid)
    _add(needed, _proposal(q, deployment))
    return _result("HOLD", q, ctx, ["no-authorizing-grant"], needed, details, routed=routed)


def revocation_receipt(deployment, record, ledger, revoke_id, tau):
    """Amendment 13 (§5.4): the outcome of revoke act `revoke_id` at τ, as a receipt
    {id, outcome, ended, remaining: [{id, reason}], held, routed_to}. outcome is effective,
    partial, rejected or unresolved; None if no such revoke is in the record at τ.
    `revoke_id` may be an entry label "#<position>" for an entry without a usable id."""
    ctx = _Context(deployment, record, ledger, tau)
    r = ctx.acts.get(revoke_id)
    if r is not None and r["op"] == "revoke":
        if r["t"] > tau:
            return None
        return _readable_receipt(deployment, ctx, r, tau, ledger)
    for label, raw, pos in ctx.unreadable_revokes:
        if label == revoke_id:
            return _unreadable_receipt(ctx, label, raw, pos)
    return None


def _receipt(rid, outcome, ended, remaining, held, issuer, concerned_issuers):
    routed = {issuer} if isinstance(issuer, str) else set()
    if outcome in ("rejected", "unresolved"):
        routed |= set(concerned_issuers)  # §5.4: also to the issuers of the grants concerned
    return {"id": rid, "outcome": outcome, "ended": sorted(ended), "remaining": remaining,
            "held": sorted(held), "routed_to": sorted(routed)}


def _is_affected_agent(ctx, issuer, concerned):
    """An agent in the affected chain: the delegating agent or an ancestor's issuer of a concerned
    delegation."""
    for a in concerned:
        if a["op"] == "delegate":
            anc = ctx.ancestors(a) or []
            if issuer == a["issuer"] or issuer in {x["issuer"] for x in anc}:
                return True
    return False


def _readable_receipt(deployment, ctx, r, tau, ledger):
    # the record without r (only the first entry with r's id is the act)
    first = next(i for i, e in enumerate(ctx.record) if isinstance(e, dict) and e.get("id") == r["id"])
    without = ctx.record[:first] + ctx.record[first + 1:]
    ctx0 = _Context(deployment, without, ledger, tau)
    before = {a["id"]: a for a in ctx0.in_force_authority()}
    after = {a["id"] for a in ctx.in_force_authority()}
    ended = [i for i in before if i not in after]
    key = ctx.order[r["id"]]
    issuer = r["issuer"]
    remaining, held, concerned = [], [], []
    if r["scope"] is None:  # by targets
        kinds = _kinds(ctx.record)
        for tid in r["targets"]:
            if tid in ended:
                concerned.append(before[tid])
                continue
            act = ctx.acts.get(tid)
            if tid not in kinds:
                reason = "no-such-act"
            elif act is None or act["op"] not in ("grant", "delegate"):
                reason = "target-invalid"
            else:
                concerned.append(act)
                if not ctx.order[tid] < key:
                    reason = "issued-after-revocation"
                elif not ctx.standing(issuer, act):
                    reason = "insufficient-standing"
                elif tid not in before:
                    reason = "not-in-force"
                else:
                    reason = "still-in-force"
            remaining.append({"id": tid, "reason": reason})
    else:  # by scope
        for a in before.values():
            if not ctx0.order[a["id"]] < key:
                continue
            if overlap(r["scope"], a["scope"], deployment):
                concerned.append(a)
                if a["id"] not in ended:
                    remaining.append({"id": a["id"], "reason": "insufficient-standing"
                                      if not ctx.standing(issuer, a) else "still-in-force"})
            elif overlap_loose(r["scope"], a["scope"], deployment):
                concerned.append(a)
                if ctx.standing(issuer, a):
                    if a["id"] in ctx.held():
                        held.append(a["id"])
                else:
                    remaining.append({"id": a["id"], "reason": "insufficient-standing"})
        if not concerned:
            remaining.append({"id": None, "reason": "overlaps-nothing"})
    if rank_of(deployment, issuer) is None and not _is_affected_agent(ctx, issuer, concerned):
        # §5.4: neither a declared principal nor an agent in the affected chain: rejected outright
        remaining = [{"id": a["id"], "reason": "outsider"} for a in concerned] or remaining
        return _receipt(r["id"], "rejected", [], remaining, [], issuer, [a["issuer"] for a in concerned])
    if held:
        outcome = "unresolved"  # AMB-74: unresolved whenever anything is held
    elif ended and not remaining:
        outcome = "effective"
    elif ended:
        outcome = "partial"
    else:
        outcome = "rejected"
    return _receipt(r["id"], outcome, ended, remaining, held, issuer, [a["issuer"] for a in concerned])


def _unreadable_receipt(ctx, label, raw, pos):
    issuer = raw.get("issuer") if isinstance(raw, dict) else None
    key = ctx._revoke_key(raw, pos)
    concerned = ctx._unreadable_revoke_concerned(raw, key)
    held_map = ctx.held()
    held = [a["id"] for a in concerned if label in held_map.get(a["id"], [])]
    outsider = not isinstance(issuer, str) or (rank_of(ctx.dep, issuer) is None
                                                and not _is_affected_agent(ctx, issuer, concerned))
    remaining = []
    for a in concerned:
        if a["id"] in held:
            continue
        if outsider:
            reason = "outsider"
        elif isinstance(issuer, str) and ctx.standing(issuer, a):
            reason = "settled"
        else:
            reason = "insufficient-standing"
        remaining.append({"id": a["id"], "reason": reason})
    outcome = "unresolved" if held else "rejected"
    return _receipt(label, outcome, [], remaining, held, issuer, [a["issuer"] for a in concerned])


def decide(deployment, record, ledger, request, tau):
    """§7. Returns ALLOW(attribution) | HOLD(reasons, needed) | DENY(reasons). Pure: it does
    not reserve. An ALLOW is only actionable through reserve() (§8 Atomicity)."""
    return _decide(deployment, record, ledger, request, tau)


# ============================================================================
# Reservation, settlement, release, revalidation (§8)
# ============================================================================

def reservation_ttl(deployment):
    """Amendment 9.7: the deployment's reservation_ttl in minutes, default 60."""
    ttl = deployment.get("reservation_ttl", 60)
    if ttl is None:
        ttl = 60
    if isinstance(ttl, bool) or not isinstance(ttl, int) or ttl <= 0:
        raise ValueError("reservation_ttl must be a positive integer")
    return ttl


def reserve(deployment, record, ledger, request, tau, expires=None):
    """Re-evaluate under the ledger's exclusive lock and append a reservation iff ALLOW.
    The reservation is live while τ < tau + reservation_ttl (Amendment 9.7). `expires` is a
    non-normative test hook that overrides that lifetime; conformant callers omit it."""
    if expires is None:
        expires = tau + reservation_ttl(deployment)
    if isinstance(expires, bool) or not isinstance(expires, int) or expires <= tau:
        raise ValueError("expires must be an integer later than tau")
    with ledger.lock:
        d = _decide(deployment, record, ledger, request, tau)
        if d["decision"] == "ALLOW":
            rid = ledger.new_id()
            q = d["request"]
            ledger._append({"op": "reserve", "id": rid, "request": q, "chain": d["attribution"],
                            "money": q["money"], "expires": expires})
            d["reservation"] = rid
        else:
            d["reservation"] = None
        return d


def settle(ledger, reservation_id, tau):
    """Mark a live reservation executed. An expired reservation cannot be settled (AMB-28), and
    nothing is executed on a tampered ledger (Amendment 8)."""
    with ledger.lock:
        if not ledger.verify_chain() or ledger.status(reservation_id, tau) != "live":
            return False
        ledger._append({"op": "settle", "id": reservation_id})
        return True


def release(ledger, reservation_id, tau):
    with ledger.lock:
        if ledger.status(reservation_id, tau) != "live":
            return False
        ledger._append({"op": "release", "id": reservation_id})
        return True


def revalidate(deployment, record, ledger, reservation_id, tau):
    """§8 Revalidation: re-evaluate the reserved request against the record and ledger as
    they are now, excluding this reservation's own consumption. If the decision is no
    longer ALLOW with the same attribution, release it. Returns (ok, decision)."""
    with ledger.lock:
        if ledger.status(reservation_id, tau) != "live":
            return False, None
        r = ledger.reservation(reservation_id)
        req = dict(r["request"])
        req["time"] = tau  # Amendment 10: re-evaluated with time replaced by the execution time
        d = _decide(deployment, record, ledger, req, tau, exclude=reservation_id)
        if d["decision"] == "ALLOW" and d["attribution"] == r["chain"]:  # AMB-29
            return True, d
        ledger._append({"op": "release", "id": reservation_id})
        return False, d


if __name__ == "__main__":
    print("ed25519 RFC 8032 TEST 1:", "PASS" if ed25519_self_test() else "FAIL")
