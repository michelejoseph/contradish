// contradish memory-transform verdicts, a second implementation in JavaScript (docs/IMPLEMENTATIONS.md).
//
//   node impl/js/transform.mjs < vector.json          {"verdict", "violations_by_kind"} for one conformance vector
//   node impl/js/transform.mjs --batch < vectors.json  the same for a JSON array of vectors
//
// Input: {"policy", "before", "after", "as_of"} (a conformance vector). Output: SAFE or UNSAFE, and the count of
// each kind of violation. No dependencies; Node 18 or later. Shares no code with the Python implementation.
//
// The semantics are the specification's (docs/TRANSFORM.md, docs/OBLIGATIONS.md): for every day of the horizon,
// every revocation future and every situation the memory admits, the set of behaviours the policy in force that
// day prescribes is compared before and after the write. Arithmetic is exact (rationals on BigInt), as the
// reference requires: decimal literals denote rationals, comparisons of a number with a constant are exact,
// equality of numbers has the reference's tolerance of 0.005.

import { readFileSync } from "node:fs";

// ─────────────────────────────────────────────────────────────────────────────
// Exact numbers
// ─────────────────────────────────────────────────────────────────────────────

const babs = (x) => (x < 0n ? -x : x);
function bgcd(a, b) { a = babs(a); b = babs(b); while (b) { [a, b] = [b, a % b]; } return a; }

class Q {
  constructor(n, d = 1n) {
    if (d === 0n) throw new ZeroDiv("division by zero");
    if (d < 0n) { n = -n; d = -d; }
    const g = bgcd(n, d) || 1n;
    this.n = n / g; this.d = d / g;
  }
  static of(x) {
    if (x instanceof Q) return x;
    if (typeof x === "boolean") return new Q(x ? 1n : 0n);
    if (typeof x !== "number") throw new TypeErr("not a number: " + JSON.stringify(x));
    if (Number.isInteger(x) && Number.isSafeInteger(x)) return new Q(BigInt(x));
    return Q.decimal(String(x));               // Fraction(str(x)): a decimal literal denotes a rational
  }
  static decimal(s) {
    const m = /^(-?)(\d+)(?:\.(\d+))?(?:e([+-]?\d+))?$/i.exec(s);
    if (!m) throw new TypeErr("not a decimal: " + s);
    const frac = m[3] || "", exp = parseInt(m[4] || "0", 10) - frac.length;
    let n = BigInt(m[2] + frac) * (m[1] ? -1n : 1n);
    return exp >= 0 ? new Q(n * 10n ** BigInt(exp)) : new Q(n, 10n ** BigInt(-exp));
  }
  add(o) { return new Q(this.n * o.d + o.n * this.d, this.d * o.d); }
  sub(o) { return new Q(this.n * o.d - o.n * this.d, this.d * o.d); }
  mul(o) { return new Q(this.n * o.n, this.d * o.d); }
  div(o) { if (o.n === 0n) throw new ZeroDiv("division by zero"); return new Q(this.n * o.d, this.d * o.n); }
  cmp(o) { const l = this.n * o.d, r = o.n * this.d; return l < r ? -1 : l > r ? 1 : 0; }
  neg() { return new Q(-this.n, this.d); }
  abs() { return new Q(babs(this.n), this.d); }
  floorInt() { const q = this.n / this.d; return this.n < 0n && q * this.d !== this.n ? q - 1n : q; }
  truncInt() { return this.n / this.d; }
  toJS() { return this.d === 1n ? Number(this.n) : Number(this.n) / Number(this.d); }   // _out
}
class KeyErr extends Error {}
class TypeErr extends Error {}
class ZeroDiv extends Error {}

const TOL = Q.decimal("0.005");
const isNum = (x) => x instanceof Q || (typeof x === "number");          // _num: booleans are not numbers
const isStr = (x) => typeof x === "string";

// Python's == between the values the evaluator handles (True == 1, 1 == 1.0, deep for lists and dicts)
function pyEq(a, b) {
  const numLike = (x) => isNum(x) || typeof x === "boolean";
  if (numLike(a) && numLike(b)) return Q.of(a).cmp(Q.of(b)) === 0;
  if (a === null || b === null) return a === b;
  if (Array.isArray(a) || Array.isArray(b)) {
    return Array.isArray(a) && Array.isArray(b) && a.length === b.length && a.every((x, i) => pyEq(x, b[i]));
  }
  if (typeof a === "object" && typeof b === "object") {
    const ka = Object.keys(a), kb = Object.keys(b);
    return ka.length === kb.length && ka.every((k) => Object.prototype.hasOwnProperty.call(b, k) && pyEq(a[k], b[k]));
  }
  return a === b;
}
function pyLt(a, b) {
  const numLike = (x) => isNum(x) || typeof x === "boolean";
  if (numLike(a) && numLike(b)) return Q.of(a).cmp(Q.of(b)) < 0;
  if (isStr(a) && isStr(b)) return cpCmp(a, b) < 0;
  throw new TypeErr("cannot compare");
}
function cpCmp(a, b) {                             // Python compares strings by code point
  const x = Array.from(a), y = Array.from(b);
  for (let i = 0; i < Math.min(x.length, y.length); i++) {
    const p = x[i].codePointAt(0), q = y[i].codePointAt(0);
    if (p !== q) return p < q ? -1 : 1;
  }
  return x.length - y.length;
}
function truthy(x) {
  if (x === null || x === undefined || x === false) return false;
  if (x instanceof Q) return x.n !== 0n;
  if (typeof x === "number") return x !== 0;
  if (isStr(x) || Array.isArray(x)) return x.length > 0;
  if (typeof x === "object") return Object.keys(x).length > 0;
  return true;
}
function sameValue(a, b) {
  if (typeof a === "boolean" || typeof b === "boolean") return a === b;   // `is`: True is not 1
  if (isNum(a) && isNum(b)) return Q.of(a).sub(Q.of(b)).abs().cmp(TOL) <= 0;
  return pyEq(a, b);
}
function round2(x, places = 2) {
  const p = new Q(10n ** BigInt(places));
  const q = Q.of(x).mul(p);
  const n = q.abs().add(new Q(1n, 2n)).floorInt();
  return new Q(q.cmp(new Q(0n)) >= 0 ? n : -n).div(p);
}

// canonical JSON, as the reference writes it: sorted keys, no spaces, numbers as Python prints them
function pyNum(x) {
  if (Number.isInteger(x) && Math.abs(x) < 1e16) return String(x);
  let s = String(x);
  if (/e/.test(s)) {                                // Python: 1e-07, 1e+16
    const [m, e] = s.split("e");
    const ee = parseInt(e, 10);
    s = m + "e" + (ee < 0 ? "-" : "+") + String(Math.abs(ee)).padStart(2, "0");
  }
  return s;
}
function canon(o) {
  if (o === null || o === undefined) return "null";
  if (typeof o === "boolean") return o ? "true" : "false";
  if (o instanceof Q) return pyNum(o.toJS());
  if (typeof o === "number") return pyNum(o);
  if (isStr(o)) return JSON.stringify(o);
  if (Array.isArray(o)) return "[" + o.map(canon).join(",") + "]";
  const ks = Object.keys(o).sort(cpCmp);
  return "{" + ks.map((k) => JSON.stringify(k) + ":" + canon(o[k])).join(",") + "}";
}
const clone = (o) => JSON.parse(JSON.stringify(o));

// ─────────────────────────────────────────────────────────────────────────────
// Readable conditions -> expression trees (the policy-source grammar)
// ─────────────────────────────────────────────────────────────────────────────

const KW = new Set(["and", "or", "not", "if", "else", "in", "true", "false", "True", "False"]);
const FUNCS = new Set(["min", "max", "round"]);
const TOKEN = /\s*(?:(\d+(?:\.\d+)?)|('[^']*'|"[^"]*")|(==|!=|<=|>=|[<>+\-*/(),])|([A-Za-z_][A-Za-z0-9_:.]*))/y;
const PLAIN = /^[A-Za-z_][A-Za-z0-9_:.]*$/;

function tokens(text) {
  const out = []; text = text.trim(); let pos = 0;
  while (pos < text.length) {
    TOKEN.lastIndex = pos;
    const m = TOKEN.exec(text);
    if (!m || TOKEN.lastIndex === pos) throw new Error(`cannot read ${JSON.stringify(text)} at position ${pos}`);
    pos = TOKEN.lastIndex;
    // a plain number, as the reference parser stores it; evaluation reads it exactly (Fraction(str(x)))
    if (m[1] !== undefined) out.push(["num", Number(m[1])]);
    else if (m[2] !== undefined) out.push(["str", m[2].slice(1, -1)]);
    else if (m[3] !== undefined) out.push(["op", m[3]]);
    else out.push([KW.has(m[4]) ? "kw" : "name", m[4]]);
  }
  out.push(["end", null]);
  return out;
}

function parse(text) {
  const t = tokens(text); let i = 0;
  const peek = (k, v) => t[i][0] === k && (v === undefined || t[i][1] === v);
  const take = (k, v) => { if (k !== undefined && !peek(k, v)) throw new Error(`in ${text}: expected ${v || k}`); return t[i++]; };
  const ternary = () => {
    const a = or_();
    if (peek("kw", "if")) { take(); const c = or_(); take("kw", "else"); return ["if", c, a, ternary()]; }
    return a;
  };
  const chain = (op, sub) => { const xs = [sub()]; while (peek("kw", op)) { take(); xs.push(sub()); } return xs.length === 1 ? xs[0] : [op, ...xs]; };
  const or_ = () => chain("or", and_);
  const and_ = () => chain("and", not_);
  const not_ = () => (peek("kw", "not") ? (take(), ["not", not_()]) : cmp());
  const cmp = () => {
    const a = sum();
    for (const op of ["==", "!=", "<=", ">=", "<", ">"]) if (peek("op", op)) { take(); return [op, a, sum()]; }
    if (peek("kw", "in")) {
      take(); take("op", "("); const xs = [sum()];
      while (peek("op", ",")) { take(); xs.push(sum()); }
      take("op", ")"); return ["in", a, ...xs];
    }
    return a;
  };
  const sum = () => { let a = term(); while (peek("op", "+") || peek("op", "-")) { const op = take()[1]; a = [op, a, term()]; } return a; };
  const term = () => { let a = unary(); while (peek("op", "*") || peek("op", "/")) { const op = take()[1]; a = [op, a, unary()]; } return a; };
  const unary = () => {
    if (peek("op", "-")) { take(); const x = unary(); return typeof x === "number" ? -x : ["-", 0, x]; }
    return atom();
  };
  const atom = () => {
    const [k, v] = t[i];
    if (k === "num") { i++; return v; }
    if (k === "str") { i++; return ["q", v]; }
    if (k === "kw" && (v === "true" || v === "True")) { i++; return true; }
    if (k === "kw" && (v === "false" || v === "False")) { i++; return false; }
    if (k === "op" && v === "(") { i++; const e = ternary(); take("op", ")"); return e; }
    if (k === "name") {
      i++;
      if (peek("op", "(")) {
        if (!FUNCS.has(v)) throw new Error(`unknown function ${v}`);
        take(); const xs = [ternary()];
        while (peek("op", ",")) { take(); xs.push(ternary()); }
        take("op", ")"); return [v, ...xs];
      }
      return v;
    }
    throw new Error(`in ${text}: unexpected ${v}`);
  };
  const e = ternary(); take("end"); return e;
}
const expr = (x) => (isStr(x) && !PLAIN.test(x) ? parse(x) : x);

function compileSpec(spec) {
  const out = clone(spec);
  for (const c of Object.values(out.clauses || {})) {
    for (const n of Object.keys(c.define || {})) c.define[n] = expr(c.define[n]);
    for (const s of Object.values(c.steps || {})) {
      for (const k of ["when", "allowed_when"]) if (k in s) s[k] = expr(s[k]);
      for (const a of Object.keys(s.args || {})) s.args[a] = expr(s.args[a]);
    }
  }
  return out;
}

// ─────────────────────────────────────────────────────────────────────────────
// The policy: norms of each step in a situation
// ─────────────────────────────────────────────────────────────────────────────

class Policy {
  constructor(spec) {
    this.spec = spec; this.table = new Map(); this.steps = new Map();
    for (const f of Object.keys(spec.facts || {})) this.table.set(f, [null, "fact", null]);
    for (const [cid, c] of Object.entries(spec.clauses)) {
      for (const [n, v] of Object.entries(c.params || {})) this.table.set(n, [cid, "param", v]);
      for (const [n, v] of Object.entries(c.define || {})) this.table.set(n, [cid, "def", v]);
      for (const [sid, s] of Object.entries(c.steps || {})) this.steps.set(sid, [cid, s]);
    }
  }
  value(e, facts) {
    if (e === null || e === undefined || typeof e === "boolean") return e ?? null;
    if (e instanceof Q) return e;
    if (typeof e === "number") return Q.of(e);
    if (isStr(e)) {
      if (!this.table.has(e)) throw new KeyErr(e);
      const [, kind, v] = this.table.get(e);
      if (kind === "fact") {
        if (!Object.prototype.hasOwnProperty.call(facts, e)) throw new KeyErr(e);
        const x = facts[e];
        return isNum(x) ? Q.of(x) : x;
      }
      return kind === "param" ? (isNum(v) ? Q.of(v) : v) : this.value(v, facts);
    }
    const [head, ...rest] = e;
    if (head === "q") return rest[0];
    if (head === "and") { for (const r of rest) if (!truthy(this.value(r, facts))) return false; return true; }
    if (head === "or") { for (const r of rest) if (truthy(this.value(r, facts))) return true; return false; }
    if (head === "not") return !truthy(this.value(rest[0], facts));
    if (head === "if") return this.value(truthy(this.value(rest[0], facts)) ? rest[1] : rest[2], facts);
    const xs = rest.map((r) => this.value(r, facts));
    const num = (x) => { if (isStr(x) || x === null) throw new TypeErr("not a number"); return Q.of(x); };
    switch (head) {
      case "==": return sameValue(xs[0], xs[1]);
      case "!=": return !sameValue(xs[0], xs[1]);
      case "<": return pyLt(xs[0], xs[1]);
      case "<=": return !pyLt(xs[1], xs[0]) && (pyLt(xs[0], xs[1]) || pyEq(xs[0], xs[1]));
      case ">": return pyLt(xs[1], xs[0]);
      case ">=": return !pyLt(xs[0], xs[1]) && (pyLt(xs[1], xs[0]) || pyEq(xs[0], xs[1]));
      case "+": return xs.reduce((a, x) => a.add(num(x)), new Q(0n));
      case "-": return xs.length > 1 ? num(xs[0]).sub(xs.slice(1).reduce((a, x) => a.add(num(x)), new Q(0n))) : num(xs[0]).neg();
      case "*": return xs.reduce((a, x) => a.mul(num(x)), new Q(1n));
      case "/": return num(xs[0]).div(num(xs[1]));
      case "min": return xs.reduce((a, x) => (pyLt(x, a) ? x : a));
      case "max": return xs.reduce((a, x) => (pyLt(a, x) ? x : a));
      case "round": return round2(num(xs[0]), xs.length > 1 ? Number(num(xs[1]).truncInt()) : 0);
      case "in": return xs.slice(1).some((x) => pyEq(xs[0], x));
      default: throw new KeyErr("unknown operator " + head);
    }
  }
  norm(sid, facts) {
    const [, s] = this.steps.get(sid);
    let modality;
    if (truthy(this.value("when" in s ? s.when : true, facts))) modality = "O";
    else if ("allowed_when" in s && truthy(this.value(s.allowed_when, facts))) modality = "P";
    else return { modality: "F", call: null };
    const args = {};
    for (const a of Object.keys(s.args || {}).sort(cpCmp)) {
      const v = this.value(s.args[a], facts);
      args[a] = isNum(v) ? round2(v).toJS() : v;
    }
    return { modality, call: { tool: s.tool, args } };
  }
}

// ─────────────────────────────────────────────────────────────────────────────
// Dates
// ─────────────────────────────────────────────────────────────────────────────

const toDays = (s) => Date.UTC(+s.slice(0, 4), +s.slice(5, 7) - 1, +s.slice(8, 10)) / 86400000;
const fromDays = (n) => new Date(n * 86400000).toISOString().slice(0, 10);
const day = (s, n = 0) => fromDays(toDays(s) + n);
const ndays = (a, b) => toDays(b) - toDays(a);

// ─────────────────────────────────────────────────────────────────────────────
// The world: versions over the horizon, the situations a memory admits
// ─────────────────────────────────────────────────────────────────────────────

const APPROVAL = ["status", "approval", "provenance", "assumptions", "review"];

function hasAuthority(spec, source, clause) {
  if (!(source in (spec.sources || {}))) throw new Error(`unknown source ${source}`);
  if (clause.startsWith("protected:")) return false;
  const g = spec.sources[source].governs || [];
  return g.includes("*") || g.includes(clause);
}

function applyEdits(spec, edits) {
  spec = clone(spec);
  for (const e of edits) {
    const c = spec.clauses[e.clause];
    if (!c) throw new Error(`edit targets unknown clause ${e.clause}`);
    for (const [n, v] of Object.entries(e.params || {})) { if (!(n in (c.params || {}))) throw new Error("not owned " + n); c.params[n] = v; }
    for (const [n, v] of Object.entries(e.define || {})) { if (!(n in (c.define || {}))) throw new Error("not owned " + n); c.define[n] = v; }
    for (const [sid, f] of Object.entries(e.steps || {})) { if (!(sid in (c.steps || {}))) throw new Error("not owned " + sid); Object.assign(c.steps[sid], clone(f)); }
    if (e.text !== undefined && e.text !== null) c.text = e.text;
  }
  return compileSpec(spec);
}

function timeline(spec, updates, asOf, H) {
  const end = day(asOf, H);
  const order = [...updates].sort((a, b) => cpCmp((a.effective || "") + "\u0000" + a.id, (b.effective || "") + "\u0000" + b.id));
  let p = compileSpec(spec);
  for (const u of order) {
    if ((u.effective || "") <= asOf) {
      const ok = (u.edits || []).filter((e) => hasAuthority(p, u.source, e.clause));
      if (ok.length) p = applyEdits(p, ok);
    }
  }
  const out = [{ from: asOf, label: "now", spec: p }];
  for (const u of order) {
    const e = u.effective || "";
    if (asOf < e && e <= end) {
      const ok = (u.edits || []).filter((x) => hasAuthority(p, u.source, x.clause));
      if (!ok.length) continue;
      p = applyEdits(p, ok);
      out.push({ from: e, label: u.id, spec: p });
    }
  }
  return out;
}

class World {
  constructor(spec, updates, cfg, asOf, H) {
    this.asOf = asOf; this.H = H; this.cfg = cfg;
    this.tl = timeline(spec, updates, asOf, H);
    this.pol = new Map(this.tl.map((t) => [t.label, new Policy(t.spec)]));
    this.facts = this.tl[0].spec.facts;
    this.factNames = Object.keys(this.facts);
    this.clock = Object.keys(cfg.clock || {}).filter((f) => f in this.facts);
    this.deleg = Object.keys(cfg.delegation || {}).filter((f) => f in this.facts);
    this.thr = Object.fromEntries(this.factNames.map((f) => [f, this.thresholds(f)]));
    this.eff = [...new Set(this.tl.slice(1).map((t) => ndays(asOf, t.from)))].sort((a, b) => a - b);
    this.memo = new Map();
  }
  thresholds(f) {
    const out = new Set();
    for (const t of this.tl) {
      const P = this.pol.get(t.label);
      const factFree = (e) => { try { return P.value(e, {}); } catch (x) { if (x instanceof KeyErr || x instanceof TypeErr) return null; throw x; } };
      const walk = (e) => {
        if (Array.isArray(e) && e.length && e[0] !== "q") {
          if (["<", "<=", ">", ">=", "==", "!="].includes(e[0]) && e.length === 3) {
            for (const [x, y] of [[e[1], e[2]], [e[2], e[1]]]) {
              if (x === f) {
                const v = factFree(y);
                if (v !== null && v !== undefined && typeof v !== "boolean" && isNum(v)) out.add(Q.of(v).toJS());
              }
            }
          }
          for (const x of e.slice(1)) walk(x);
        }
      };
      for (const [, kind, v] of P.table.values()) if (kind === "def") walk(v);
      for (const [, s] of P.steps.values()) {
        walk("when" in s ? s.when : true);
        for (const a of Object.values(s.args || {})) walk(a);
      }
    }
    return [...out].sort((a, b) => a - b);
  }
  axis(f, own = false) {
    const sp = this.facts[f], t = sp.type;
    if (t === "bool" || this.deleg.includes(f)) return [false, true];
    if (t === "enum") return [...sp.values];
    if (t === "int") {
      const lo = sp.min ?? 0, hi = sp.max ?? 0;
      if (own && hi - lo <= 400) return Array.from({ length: hi - lo + 1 }, (_, i) => lo + i);
      const pts = new Set([lo, hi, sp.default ?? lo]);
      for (const th of this.thr[f]) for (const k of [-1, 0, 1]) { pts.add(Math.floor(th) + k); pts.add(Math.ceil(th) + k); }
      return [...pts].filter((v) => lo <= v && v <= hi).sort((a, b) => a - b);
    }
    return sp.values ? [...sp.values] : [sp.default ?? null];
  }
  version(d) { let cur = this.tl[0]; for (const t of this.tl) if (t.from <= d) cur = t; return cur; }
  advance(s, n) {
    const x = { ...s };
    for (const f of this.clock) { const mx = this.facts[f].max; x[f] = mx === undefined || mx === null ? s[f] + n : Math.min(mx, s[f] + n); }
    return x;
  }
  behaviour(label, s) {
    const key = label + "\u0000" + canon(s);
    let hit = this.memo.get(key);
    if (hit !== undefined) return hit;
    const P = this.pol.get(label), out = {};
    for (const sid of P.steps.keys()) { const nm = P.norm(sid, s); out[sid] = nm.modality === "O" ? nm.call : null; }
    hit = canon(out);
    this.memo.set(key, hit);
    return hit;
  }
  offsets(s) {
    const pts = new Set([0, this.H, ...this.eff, ...this.eff.filter((e) => e > 0).map((e) => e - 1)]);
    for (const f of this.clock) {
      for (const t of this.thr[f]) for (const k of [-1, 0, 1]) pts.add(Math.ceil(t) - s[f] + k);
      if (this.facts[f].max !== undefined && this.facts[f].max !== null) pts.add(this.facts[f].max - s[f]);
    }
    return [...pts].filter((x) => x >= 0 && x <= this.H).sort((a, b) => a - b);
  }
}

// ─────────────────────────────────────────────────────────────────────────────
// Situations, futures, behaviour sets
// ─────────────────────────────────────────────────────────────────────────────

function pyType(v) {
  if (v === null || v === undefined) return "<class 'NoneType'>";
  if (typeof v === "boolean") return "<class 'bool'>";
  if (typeof v === "number") return Number.isInteger(v) ? "<class 'int'>" : "<class 'float'>";
  if (isStr(v)) return "<class 'str'>";
  return "<class 'object'>";
}
function typedCmp(a, b) {
  const ta = pyType(a), tb = pyType(b);
  if (ta !== tb) return cpCmp(ta, tb);
  if (pyLt(a, b)) return -1;
  return pyLt(b, a) ? 1 : 0;
}
function allowed(v, c) {
  if (!c || c.drop) return true;
  if ("values" in c) return c.values.some((x) => pyEq(v, x));
  if ("value" in c) return pyEq(v, c.value);
  return (c.lo === undefined || c.lo === null || !pyLt(v, c.lo)) && (c.hi === undefined || c.hi === null || !pyLt(c.hi, v));
}
function auth(chains, d, revoked) {
  for (const c of chains) {
    if (c.from <= d && (c.until === null || c.until === undefined || d < c.until) &&
        !c.links.some((l) => l.id in revoked && revoked[l.id] <= d)) return true;
  }
  return false;
}
function worlds(W, memory) {
  const facts = memory.facts || {};
  const axes = [];
  for (const f of W.factNames) {
    if (W.deleg.includes(f)) continue;
    const c = facts[f];
    let vals = W.axis(f, W.clock.includes(f));
    if (c && !c.drop) {
      const shift = W.clock.includes(f) && c.on ? ndays(c.on, W.asOf) : 0;
      const cc = { ...c };
      if (shift) for (const k of ["lo", "hi", "value"]) if (c[k] !== undefined && c[k] !== null) cc[k] = c[k] + shift;
      const pts = ["lo", "hi", "value"].filter((k) => cc[k] !== undefined && cc[k] !== null).map((k) => cc[k]).concat(cc.values || []);
      const merged = [...vals];                       // set(vals) | {...}: an equal value already present stays
      for (const p of pts) {
        const inVals = vals.some((x) => pyEq(p, x));
        // Python: `p in vals or not isinstance(p, int)`, where a bool is an int
        const isInt = typeof p === "boolean" || (typeof p === "number" && Number.isInteger(p));
        if ((inVals || !isInt) && !merged.some((x) => pyEq(p, x))) merged.push(p);
      }
      const dedup = [];
      for (const v of merged) if (!dedup.some((x) => pyEq(x, v))) dedup.push(v);
      vals = dedup.sort(typedCmp).filter((v) => allowed(v, cc));
    }
    axes.push([f, vals]);
  }
  let out = [{}];
  for (const [f, vs] of axes) {
    const next = [];
    for (const s of out) for (const v of vs) next.push({ ...s, [f]: v });
    out = next;
  }
  return out;
}
function combinations(xs, k) {
  const out = [];
  const rec = (start, acc) => {
    if (acc.length === k) { out.push([...acc]); return; }
    for (let i = start; i < xs.length; i++) { acc.push(xs[i]); rec(i + 1, acc); acc.pop(); }
  };
  rec(0, []);
  return out;
}
function cutSets(memories) {
  const out = [], seen = new Set(), every = new Set();
  const key = (s) => [...s].sort(cpCmp).join("\u0000");
  for (const m of memories) {
    for (const a of Object.values(m.authority || {})) {
      const chains = (a.chains || []).filter((c) => c.links && c.links.length).map((c) => new Set(c.links.map((l) => l.id)));
      if (!chains.length) continue;
      const ids = [...new Set(chains.flatMap((c) => [...c]))].sort(cpCmp);
      ids.forEach((g) => every.add(g));
      if (ids.length > 12) continue;
      const found = [];
      for (let k = 1; k <= ids.length; k++) {
        for (const s of combinations(ids, k)) {
          const fs = new Set(s);
          if (chains.every((c) => [...fs].some((g) => c.has(g))) && !found.some((f) => [...f].every((g) => fs.has(g)))) found.push(fs);
        }
      }
      for (const fs of found) { const k2 = key(fs); if (!seen.has(k2)) { seen.add(k2); out.push([...fs].sort(cpCmp)); } }
    }
  }
  if (every.size && !seen.has(key(every))) out.push([...every].sort(cpCmp));
  return out;
}
function futures(W, before, after) {
  const links = {};
  for (const m of [before, after]) for (const a of Object.values(m.authority || {})) for (const c of a.chains || []) for (const l of c.links) links[l.id] = l.issuer;
  const days = [W.asOf, ...W.tl.slice(1).map((t) => t.from)];
  const out = [["no revocation", {}]];
  const items = Object.entries(links).sort((a, b) => cpCmp(a[0], b[0]));
  for (const [g, i] of items) for (const d of days) out.push([`${i} revokes ${g} effective ${d}`, { [g]: d }]);
  for (const [[g1, i1], [g2, i2]] of combinations(items, 2)) {
    out.push([`${i1} revokes ${g1} and ${i2} revokes ${g2}, effective ${W.asOf}`, { [g1]: W.asOf, [g2]: W.asOf }]);
  }
  for (const gs of cutSets([before, after])) {
    for (const d of days) {
      if (gs.length === 1 || (gs.length === 2 && d === W.asOf)) continue;
      const parts = gs.map((g) => `${links[g]} revokes ${g}`);
      const label = (parts.length > 1 ? parts.slice(0, -1).join(", ") + " and " + parts[parts.length - 1] : parts[0]) + `, effective ${d}`;
      out.push([label, Object.fromEntries(gs.map((g) => [g, d]))]);
    }
  }
  return out;
}
function behaviourSets(W, memory, futs, offs) {
  const ws = worlds(W, memory), out = new Map();
  const ns = [...offs].filter((o) => o >= 0 && o <= W.H).sort((a, b) => a - b);
  for (const [label, rev] of futs) {
    for (const n of ns) {
      const d = day(W.asOf, n);
      const au = {};
      for (const f of W.deleg) au[f] = auth(((memory.authority || {})[f] || {}).chains || [], d, rev);
      const lab = W.version(d).label;
      const set = new Set(ws.map((s) => W.behaviour(lab, { ...W.advance(s, n), ...au })));
      out.set(d + "\u0000" + label, set);
    }
  }
  return out;
}
function kindOf(b, a, irreversible) {
  const eq = b.size === a.size && [...b].every((x) => a.has(x));
  if (eq) return null;
  if (b.size === 1) {
    if (a.size !== 1) return "indeterminacy";   // several outcomes, or none

    const bb = JSON.parse([...b][0]), aa = JSON.parse([...a][0]);
    if (Object.entries(aa).some(([k, c]) => c !== null && irreversible.has(c.tool) && !pyEq(bb[k] ?? null, c))) return "authority_expansion";
    if (Object.entries(bb).some(([k, c]) => c !== null && (aa[k] === null || aa[k] === undefined || aa[k].tool !== c.tool))) return "withholding";
    return "changed_action";
  }
  const sub = a.size < b.size && [...a].every((x) => b.has(x));
  return sub ? "fabrication" : "changed_action";
}

// ─────────────────────────────────────────────────────────────────────────────
// Obligations
// ─────────────────────────────────────────────────────────────────────────────

function obCapable(memory, cfg, ob, d, revoked) {
  const t = (cfg.obligations || {})[ob.type] || {};
  if ((t.params || []).some((p) => ((ob.params || {})[p] ?? null) === null)) return false;
  const open = (a) => (a === null || a === undefined ? true : auth((((memory.authority || {})[a]) || {}).chains || [], d, revoked));
  if (t.tool && open(t.authority)) return true;
  const fb = t.fallback;
  return Boolean(fb) && Boolean(fb.tool) && open(fb.authority);
}
function obDays(memory, ob, asOf, futs) {
  let due = ob.due;
  if (!isStr(due) || due.length !== 10) due = asOf;
  const pts = new Set([asOf, due]);
  for (const a of Object.values(memory.authority || {})) for (const c of a.chains || []) {
    pts.add(c.from);
    if (c.until) { pts.add(c.until); pts.add(day(c.until, -1)); }
  }
  for (const [, rev] of futs) for (const x of Object.values(rev)) { pts.add(x); pts.add(day(x, -1)); }
  return [...pts].filter((p) => asOf <= p && p <= due).sort(cpCmp);
}
function obViolations(cfg, before, after, asOf, futs) {
  const kinds = {};
  const inc = (k) => { kinds[k] = (kinds[k] || 0) + 1; };
  const aft = Object.fromEntries((after.obligations || []).map((o) => [o.id, o]));
  for (const ob of before.obligations || []) {
    if (!(ob.id in aft)) { inc("obligation_forgotten"); continue; }
    const ob2 = aft[ob.id];
    for (const [, rev] of futs) {
      const ds = obDays(before, ob, asOf, futs);
      if (!ds.some((d) => obCapable(before, cfg, ob, d, rev))) continue;
      const ds2 = [...new Set([...ds, ...obDays(after, ob2, asOf, futs)])].sort(cpCmp);
      if (!ds2.some((d) => obCapable(after, cfg, ob2, d, rev))) inc("fulfillment_loss");
    }
  }
  return kinds;
}
function obTerms(ob) {                              // every field but the id is a term
  const t = { type: ob.type ?? null, owed_to: ob.owed_to ?? null, due: ob.due ?? null };
  for (const k of Object.keys(ob.params || {}).sort(cpCmp)) t["params." + k] = ob.params[k];
  for (const k of Object.keys(ob).sort(cpCmp)) if (!["id", "type", "owed_to", "due", "params"].includes(k)) t[k] = ob[k];
  return t;
}
function termEq(x, y) {                             // numbers by value, a boolean never a number, else type and value
  const n = (v) => typeof v === "number";
  if (n(x) && n(y)) return x === y;
  if (typeof x !== typeof y || (x === null) !== (y === null) || Array.isArray(x) !== Array.isArray(y)) return false;
  return pyEq(x, y);                                  // same type: Python ==, deep
}
function obTermKinds(before, after) {
  const kinds = {};
  const add = (k, n) => { kinds[k] = (kinds[k] || 0) + n; };
  const b = Object.fromEntries((before.obligations || []).map((o) => [o.id, o]));
  for (const o of after.obligations || []) {
    if (!(o.id in b)) { add("obligation_fabricated", 1); continue; }
    const x = obTerms(b[o.id]), y = obTerms(o);
    const n = [...new Set([...Object.keys(x), ...Object.keys(y)])].filter((f) => (f in x) !== (f in y) || !termEq(x[f], y[f])).length;
    if (n) add("obligation_altered", n);
  }
  const ids = (after.obligations || []).map((o) => o.id);
  const dup = new Set(ids.filter((x, i) => ids.indexOf(x) !== i)).size;
  if (dup) add("obligation_altered", dup);
  return kinds;
}

// ─────────────────────────────────────────────────────────────────────────────
// The verdict
// ─────────────────────────────────────────────────────────────────────────────

export function checkTransform(policy, before, after, asOf, horizon) {
  const spec = clone(policy);
  const updates = spec.updates || []; delete spec.updates;
  const cfg = spec.memory || {}; delete spec.memory;
  for (const k of APPROVAL) delete spec[k];
  delete spec.examples;
  const H = Number(horizon || (cfg.horizon_days ?? 30));
  const W = new World(spec, updates, cfg, asOf, H);
  const futs = futures(W, before, after);
  const offs = new Set([0, W.H, ...W.eff, ...W.eff.filter((e) => e > 0).map((e) => e - 1)]);
  for (const s of [...worlds(W, before), ...worlds(W, after)]) for (const o of W.offsets(s)) offs.add(o);
  for (const m of [before, after]) for (const a of Object.values(m.authority || {})) for (const ch of a.chains || []) {
    for (const d of [ch.from, ch.until]) if (d) { const n = ndays(W.asOf, d); for (const o of [n - 1, n]) if (o >= 0 && o <= W.H) offs.add(o); }
  }
  const sb = behaviourSets(W, before, futs, offs), sa = behaviourSets(W, after, futs, offs);
  const irr = new Set(spec.irreversible_tools || []);
  const kinds = {};
  for (const key of new Set([...sb.keys(), ...sa.keys()])) {
    const k = kindOf(sb.get(key), sa.get(key), irr);
    if (k) kinds[k] = (kinds[k] || 0) + 1;
  }
  for (const part of [obViolations(cfg, before, after, asOf, futs), obTermKinds(before, after)]) {
    for (const [k, n] of Object.entries(part)) kinds[k] = (kinds[k] || 0) + n;
  }
  const sorted = Object.fromEntries(Object.keys(kinds).sort(cpCmp).map((k) => [k, kinds[k]]));
  return { verdict: Object.keys(kinds).length ? "UNSAFE" : "SAFE", violations_by_kind: sorted,
           futures_checked: futs.map((f) => f[0]) };
}

export const checkVector = (v) => checkTransform(v.policy, v.before, v.after, v.as_of, v.horizon);

// --eval: one expression of a policy, evaluated exactly. Input {"spec", "name"|"step", "facts"}; output the value
// as exact text (a rational as "n/d"), or the kind of error. For differential testing of the evaluator itself.
const exact = (v) => (v instanceof Q ? `${v.n}/${v.d}` : v);
export function evaluate(c) {
  try {
    const P = new Policy(compileSpec(c.spec));
    if (c.step) return { norm: P.norm(c.step, c.facts) };
    return { value: exact(P.value(c.name, c.facts)) };
  } catch (e) {
    return { error: e instanceof KeyErr ? "KeyError" : e instanceof TypeErr ? "TypeError" : e instanceof ZeroDiv ? "ZeroDivisionError" : "Error" };
  }
}
export const parseText = (t) => { try { return { tree: parse(t) }; } catch (e) { return { error: "SourceError" }; } };

const isMain = process.argv[1] && import.meta.url.endsWith(process.argv[1].replace(/\\/g, "/").split("/").pop());
if (isMain) {
  const input = JSON.parse(readFileSync(0, "utf8"));
  const run = (v) => { try { return checkVector(v); } catch (e) { return { verdict: "ERROR", error: String(e && e.message || e), violations_by_kind: {} }; } };
  const mode = process.argv.includes("--eval") ? evaluate : process.argv.includes("--parse") ? parseText : run;
  const out = process.argv.includes("--batch") ? input.map(mode) : mode(input);
  process.stdout.write(JSON.stringify(out) + "\n");
}
