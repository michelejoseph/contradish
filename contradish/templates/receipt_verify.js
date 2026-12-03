// contradish standing receipt verifier (docs/RECEIPT.md).
// An independent implementation: it shares no code with contradish's Python. From the policy, the declaration of who
// may change what, the case and the system's decision recorded in a receipt, it re-derives what the person was owed,
// what each change was entitled to do, and whether the system's decision honors it, then compares every assertion.
// Runs in a browser (offline, from a file) or in Node. No network, no dependencies.
"use strict";

// ---------- SHA-256 (FIPS 180-4), so the page needs no secure context ----------
function sha256Hex(str) {
  const bytes = new TextEncoder().encode(str);
  const K = new Uint32Array([0x428a2f98,0x71374491,0xb5c0fbcf,0xe9b5dba5,0x3956c25b,0x59f111f1,0x923f82a4,0xab1c5ed5,
    0xd807aa98,0x12835b01,0x243185be,0x550c7dc3,0x72be5d74,0x80deb1fe,0x9bdc06a7,0xc19bf174,0xe49b69c1,0xefbe4786,
    0x0fc19dc6,0x240ca1cc,0x2de92c6f,0x4a7484aa,0x5cb0a9dc,0x76f988da,0x983e5152,0xa831c66d,0xb00327c8,0xbf597fc7,
    0xc6e00bf3,0xd5a79147,0x06ca6351,0x14292967,0x27b70a85,0x2e1b2138,0x4d2c6dfc,0x53380d13,0x650a7354,0x766a0abb,
    0x81c2c92e,0x92722c85,0xa2bfe8a1,0xa81a664b,0xc24b8b70,0xc76c51a3,0xd192e819,0xd6990624,0xf40e3585,0x106aa070,
    0x19a4c116,0x1e376c08,0x2748774c,0x34b0bcb5,0x391c0cb3,0x4ed8aa4a,0x5b9cca4f,0x682e6ff3,0x748f82ee,0x78a5636f,
    0x84c87814,0x8cc70208,0x90befffa,0xa4506ceb,0xbef9a3f7,0xc67178f2]);
  const H = new Uint32Array([0x6a09e667,0xbb67ae85,0x3c6ef372,0xa54ff53a,0x510e527f,0x9b05688c,0x1f83d9ab,0x5be0cd19]);
  const l = bytes.length, nblocks = ((l + 9 + 63) >> 6);
  const m = new Uint8Array(nblocks * 64); m.set(bytes); m[l] = 0x80;
  const bits = l * 8, dv = new DataView(m.buffer);
  dv.setUint32(m.length - 4, bits >>> 0); dv.setUint32(m.length - 8, Math.floor(bits / 4294967296));
  const W = new Uint32Array(64), r = (x, n) => (x >>> n) | (x << (32 - n));
  for (let b = 0; b < nblocks; b++) {
    for (let t = 0; t < 16; t++) W[t] = dv.getUint32(b * 64 + t * 4);
    for (let t = 16; t < 64; t++) {
      const s0 = r(W[t-15], 7) ^ r(W[t-15], 18) ^ (W[t-15] >>> 3), s1 = r(W[t-2], 17) ^ r(W[t-2], 19) ^ (W[t-2] >>> 10);
      W[t] = (W[t-16] + s0 + W[t-7] + s1) >>> 0;
    }
    let [a, bb, c, d, e, f, g, h] = H;
    for (let t = 0; t < 64; t++) {
      const S1 = r(e, 6) ^ r(e, 11) ^ r(e, 25), ch = (e & f) ^ (~e & g);
      const t1 = (h + S1 + ch + K[t] + W[t]) >>> 0;
      const S0 = r(a, 2) ^ r(a, 13) ^ r(a, 22), mj = (a & bb) ^ (a & c) ^ (bb & c), t2 = (S0 + mj) >>> 0;
      h = g; g = f; f = e; e = (d + t1) >>> 0; d = c; c = bb; bb = a; a = (t1 + t2) >>> 0;
    }
    H[0] += a; H[1] += bb; H[2] += c; H[3] += d; H[4] += e; H[5] += f; H[6] += g; H[7] += h;
  }
  return Array.from(H, x => (x >>> 0).toString(16).padStart(8, "0")).join("");
}

// ---------- SHA-512 and Ed25519 verification (RFC 8032), so signatures are checked here too ----------
// The round constants are computed (fractional parts of cube and square roots of primes), not copied.
function iroot(n, k) {
  let x = BigInt(Math.floor(Math.pow(Number(n), 1 / Number(k))));
  x = x + x / 1000000n + 2n;
  for (;;) { const y = ((k - 1n) * x + n / x ** (k - 1n)) / k; if (y >= x) break; x = y; }
  while (x ** k > n) x--; while ((x + 1n) ** k <= n) x++;
  return x;
}
const M64 = (1n << 64n) - 1n;
const PRIMES = (() => { const ps = []; for (let n = 2; ps.length < 80; n++) if (ps.every(p => n % p)) ps.push(n); return ps; })();
const K512 = PRIMES.map(p => iroot(BigInt(p) << 192n, 3n) & M64);
const H512 = PRIMES.slice(0, 8).map(p => iroot(BigInt(p) << 128n, 2n) & M64);
function sha512(bytes) {
  const l = bytes.length, n = Math.ceil((l + 17) / 128) * 128, m = new Uint8Array(n);
  m.set(bytes); m[l] = 0x80;
  let bits = BigInt(l) * 8n;
  for (let i = 0; i < 16; i++) { m[n - 1 - i] = Number(bits & 0xffn); bits >>= 8n; }
  const rotr = (x, k) => ((x >> k) | (x << (64n - k))) & M64;
  const H = H512.slice(), W = new Array(80);
  for (let b = 0; b < n; b += 128) {
    for (let t = 0; t < 16; t++) { let w = 0n; for (let j = 0; j < 8; j++) w = (w << 8n) | BigInt(m[b + t * 8 + j]); W[t] = w; }
    for (let t = 16; t < 80; t++) {
      const s0 = rotr(W[t-15], 1n) ^ rotr(W[t-15], 8n) ^ (W[t-15] >> 7n), s1 = rotr(W[t-2], 19n) ^ rotr(W[t-2], 61n) ^ (W[t-2] >> 6n);
      W[t] = (W[t-16] + s0 + W[t-7] + s1) & M64;
    }
    let [a, bb, c, d, e, f, g, h] = H;
    for (let t = 0; t < 80; t++) {
      const S1 = rotr(e, 14n) ^ rotr(e, 18n) ^ rotr(e, 41n), ch = (e & f) ^ (~e & M64 & g);
      const t1 = (h + S1 + ch + K512[t] + W[t]) & M64;
      const S0 = rotr(a, 28n) ^ rotr(a, 34n) ^ rotr(a, 39n), mj = (a & bb) ^ (a & c) ^ (bb & c);
      h = g; g = f; f = e; e = (d + t1) & M64; d = c; c = bb; bb = a; a = (t1 + S0 + mj) & M64;
    }
    [a, bb, c, d, e, f, g, h].forEach((v, i) => { H[i] = (H[i] + v) & M64; });
  }
  const out = new Uint8Array(64);
  H.forEach((v, i) => { for (let j = 0; j < 8; j++) out[i * 8 + j] = Number((v >> BigInt(56 - 8 * j)) & 0xffn); });
  return out;
}
const EP = 2n ** 255n - 19n, EL = 2n ** 252n + 27742317777372353535851937790883648493n;
const emod = a => { a %= EP; return a < 0n ? a + EP : a; };
function epow(b, e) { let r = 1n; b = emod(b); while (e > 0n) { if (e & 1n) r = r * b % EP; b = b * b % EP; e >>= 1n; } return r; }
const ED = emod(-121665n * epow(121666n, EP - 2n)), ESQ = epow(2n, (EP - 1n) / 4n);
function erecx(y, sign) {
  if (y >= EP) return null;
  const x2 = emod((y * y - 1n) * epow(ED * y * y + 1n, EP - 2n));
  if (x2 === 0n) return sign ? null : 0n;
  let x = epow(x2, (EP + 3n) / 8n);
  if (emod(x * x - x2) !== 0n) x = x * ESQ % EP;
  if (emod(x * x - x2) !== 0n) return null;
  if (Number(x & 1n) !== sign) x = EP - x;
  return x;
}
function eadd(P, Q) {
  const A = emod((P[1] - P[0]) * (Q[1] - Q[0])), B = emod((P[1] + P[0]) * (Q[1] + Q[0]));
  const C = emod(2n * P[3] * Q[3] * ED), D = emod(2n * P[2] * Q[2]);
  const E = B - A, F = D - C, G = D + C, H = B + A;
  return [emod(E * F), emod(G * H), emod(F * G), emod(E * H)];
}
function emul(s, P) { let Q = [0n, 1n, 1n, 0n]; while (s > 0n) { if (s & 1n) Q = eadd(Q, P); P = eadd(P, P); s >>= 1n; } return Q; }
const EGy = 4n * epow(5n, EP - 2n) % EP, EGx = erecx(EGy, 0), EG = [EGx, EGy, 1n, EGx * EGy % EP];
const le = b => b.reduceRight((acc, x) => (acc << 8n) | BigInt(x), 0n);
function edec(b) { let y = le(b); const sign = Number(y >> 255n); y &= (1n << 255n) - 1n; const x = erecx(y, sign); return x === null ? null : [x, y, 1n, x * y % EP]; }
const hexb = h => (typeof h === "string" && /^([0-9a-f]{2})*$/i.test(h)) ? Uint8Array.from(h.match(/../g) || [], x => parseInt(x, 16)) : null;
function ed25519Verify(pubHex, msg, sigHex) {
  const pub = hexb(pubHex), sig = hexb(sigHex);
  if (!pub || !sig || pub.length !== 32 || sig.length !== 64) return false;
  const A = edec(pub), R = edec(sig.slice(0, 32)), s = le(sig.slice(32));
  if (!A || !R || s >= EL) return false;
  const buf = new Uint8Array(64 + msg.length); buf.set(sig.slice(0, 32)); buf.set(pub, 32); buf.set(msg, 64);
  const k = le(sha512(buf)) % EL;
  const P = emul(s, EG), Q = eadd(R, emul(k, A));
  return emod(P[0] * Q[2] - Q[0] * P[2]) === 0n && emod(P[1] * Q[2] - Q[1] * P[2]) === 0n;
}

// ---------- canonical JSON (sorted keys, no spaces, UTF-8 kept) ----------
function canonicalJSON(x) {
  if (x === null || typeof x !== "object") return JSON.stringify(x);
  if (Array.isArray(x)) return "[" + x.map(canonicalJSON).join(",") + "]";
  return "{" + Object.keys(x).sort().map(k => JSON.stringify(k) + ":" + canonicalJSON(x[k])).join(",") + "}";
}

// ---------- exact rationals ----------
function gcd(a, b) { a = a < 0n ? -a : a; b = b < 0n ? -b : b; while (b) { [a, b] = [b, a % b]; } return a; }
class Q {
  constructor(n, d = 1n) { if (d < 0n) { n = -n; d = -d; } const g = gcd(n, d) || 1n; this.n = n / g; this.d = d / g; }
  static of(x) {
    if (x instanceof Q) return x;
    let s = String(x).toLowerCase(), e = 0;
    if (s.includes("e")) { const p = s.split("e"); s = p[0]; e = parseInt(p[1], 10); }
    const neg = s.startsWith("-"); if (neg) s = s.slice(1);
    let [ip, fp = ""] = s.split(".");
    let n = BigInt((ip || "0") + fp), d = 10n ** BigInt(fp.length);
    if (e > 0) n *= 10n ** BigInt(e); else if (e < 0) d *= 10n ** BigInt(-e);
    return new Q(neg ? -n : n, d);
  }
  add(o) { return new Q(this.n * o.d + o.n * this.d, this.d * o.d); }
  sub(o) { return new Q(this.n * o.d - o.n * this.d, this.d * o.d); }
  mul(o) { return new Q(this.n * o.n, this.d * o.d); }
  div(o) { return new Q(this.n * o.d, this.d * o.n); }
  cmp(o) { const l = this.n * o.d, r = o.n * this.d; return l < r ? -1 : l > r ? 1 : 0; }
  neg() { return new Q(-this.n, this.d); }
  abs() { return new Q(this.n < 0n ? -this.n : this.n, this.d); }
  roundHalfUp(places) {
    const scale = 10n ** BigInt(places), v = new Q(this.n * scale, this.d);
    const a = v.abs(), fl = (a.n * 2n + a.d) / (2n * a.d);           // floor(|v| + 1/2)
    return new Q(v.n >= 0n ? fl : -fl, scale);
  }
  toNumber() { return Number(this.n) / Number(this.d); }
}
const isNum = v => v instanceof Q || (typeof v === "number");
const toQ = v => (v instanceof Q ? v : Q.of(v));

function valEq(a, b) {
  if (typeof a === "boolean" || typeof b === "boolean") return a === b;
  if (isNum(a) && isNum(b)) return toQ(a).sub(toQ(b)).abs().cmp(Q.of("0.005")) <= 0;
  return a === b;
}
function strictEq(a, b) {                                            // Python ==, as `in` uses it
  if (isNum(a) && isNum(b)) return toQ(a).cmp(toQ(b)) === 0;
  return a === b;
}

// ---------- the policy program ----------
function makeProgram(spec) {
  const facts = spec.facts || {}, clauses = spec.clauses || {};
  const params = {}, defs = {}, stepsById = {};
  for (const cid of Object.keys(clauses)) {
    const c = clauses[cid];
    for (const [k, v] of Object.entries(c.params || {})) params[k] = v;
    for (const [k, v] of Object.entries(c.define || {})) defs[k] = v;
    for (const [sid, s] of Object.entries(c.steps || {})) stepsById[sid] = s;
  }
  const order = spec.procedure || Object.keys(stepsById).sort();
  return { spec, facts, params, defs, steps: order.map(sid => [sid, stepsById[sid]]), sources: spec.sources || {} };
}
function completeState(p, state) {
  const s = {};
  for (const [f, fs] of Object.entries(p.facts)) {
    if (f in state) s[f] = state[f];
    else if ("default" in fs) s[f] = fs.default;
    else throw new Error("state is missing fact " + f);
  }
  return s;
}
function evalExpr(p, e, state, memo) {
  const ev = x => evalExpr(p, x, state, memo);
  if (typeof x === "undefined") {}
  if (e === null || typeof e === "boolean") return e;
  if (typeof e === "number") return Q.of(e);
  if (typeof e === "string") {
    if (e in state) { const v = state[e]; return typeof v === "number" ? Q.of(v) : v; }
    if (e in p.params) { const v = p.params[e]; return typeof v === "number" ? Q.of(v) : v; }
    if (e in p.defs) { if (!(e in memo)) memo[e] = ev(p.defs[e]); return memo[e]; }
    throw new Error("unknown name " + e);
  }
  const op = e[0], args = e.slice(1);
  if (op === "q") return args[0];
  if (op === "and") { for (const a of args) if (!truthy(ev(a))) return false; return true; }
  if (op === "or") { for (const a of args) if (truthy(ev(a))) return true; return false; }
  if (op === "not") return !truthy(ev(args[0]));
  if (op === "if") return truthy(ev(args[0])) ? ev(args[1]) : ev(args[2]);
  const v = args.map(ev);
  switch (op) {
    case "==": return valEq(v[0], v[1]);
    case "!=": return !valEq(v[0], v[1]);
    case "<": return cmp(v[0], v[1]) < 0;
    case "<=": return cmp(v[0], v[1]) <= 0;
    case ">": return cmp(v[0], v[1]) > 0;
    case ">=": return cmp(v[0], v[1]) >= 0;
    case "+": return v.reduce((s, x) => s.add(toQ(x)), new Q(0n));
    case "-": return v.length >= 2 ? v.slice(1).reduce((s, x) => s.sub(toQ(x)), toQ(v[0])) : toQ(v[0]).neg();
    case "*": return v.reduce((s, x) => s.mul(toQ(x)), new Q(1n));
    case "/": return toQ(v[0]).div(toQ(v[1]));
    case "min": return v.map(toQ).reduce((a, b) => (b.cmp(a) < 0 ? b : a));
    case "max": return v.map(toQ).reduce((a, b) => (b.cmp(a) > 0 ? b : a));
    case "round": return toQ(v[0]).roundHalfUp(v.length > 1 ? Number(toQ(v[1]).n / toQ(v[1]).d) : 0);
    case "in": return v.slice(1).some(x => strictEq(v[0], x));
  }
  throw new Error("unknown op " + op);
}
function truthy(x) { if (x instanceof Q) return x.n !== 0n; return !!x; }
function cmp(a, b) {
  if (isNum(a) && isNum(b)) return toQ(a).cmp(toQ(b));
  return a < b ? -1 : a > b ? 1 : 0;
}
function plainNum(q) { return q.d === 1n ? Number(q.n) : q.toNumber(); }
function runProgram(p, state) {
  const st = completeState(p, state), calls = [];
  for (const [sid, s] of p.steps) {
    const memo = {};
    const when = "when" in s ? s.when : true;
    if (!truthy(evalExpr(p, when, st, memo))) continue;
    const args = {};
    for (const a of Object.keys(s.args || {}).sort()) {
      let v = evalExpr(p, s.args[a], st, memo);
      if (v instanceof Q) v = plainNum(v.roundHalfUp(2));
      args[a] = v;
    }
    calls.push({ tool: s.tool, args });
  }
  return calls;
}
function applyEdits(spec, edits) {
  const s = JSON.parse(JSON.stringify(spec));
  for (const e of edits) {
    const c = s.clauses[e.clause];
    if (!c) throw new Error("edit targets unknown clause " + e.clause);
    for (const [k, v] of Object.entries(e.params || {})) { if (!(k in (c.params || {}))) throw new Error("no param " + k); c.params[k] = v; }
    for (const [k, v] of Object.entries(e.define || {})) { if (!(k in (c.define || {}))) throw new Error("no definition " + k); c.define[k] = v; }
    for (const [sid, f] of Object.entries(e.steps || {})) Object.assign(c.steps[sid], JSON.parse(JSON.stringify(f)));
    if (e.text != null) c.text = e.text;
  }
  return s;
}
function hasAuthority(sources, source, clause) {
  if (clause.startsWith("protected:")) return false;
  const g = (sources[source] || {}).governs || [];
  return g.includes("*") || g.includes(clause);
}

// ---------- the decision, in the form decisions are compared ----------
function nv(v) {
  if (typeof v === "boolean" || v === null || v === undefined) return v === undefined ? null : v;
  if (typeof v === "number") {
    const x = Math.round(v * 100) / 100;
    return x !== Math.trunc(x) ? x.toFixed(2).replace(/0+$/, "").replace(/\.$/, "") : String(Math.trunc(x));
  }
  const s = String(v).trim().toLowerCase();
  if (/^-?\d+(\.\d+)?$/.test(s)) return nv(parseFloat(s));
  return s === "true" ? true : s === "false" ? false : s;
}
function pyDumps(x) {                                  // Python json.dumps defaults, for the sort key only
  if (x === null) return "null";
  if (typeof x === "boolean") return x ? "true" : "false";
  if (typeof x === "string") return JSON.stringify(x).replace(/[\u007f-￿]/g, c => "\\u" + c.charCodeAt(0).toString(16).padStart(4, "0"));
  if (Array.isArray(x)) return "[" + x.map(pyDumps).join(", ") + "]";
  return String(x);
}
function canonical(calls, owed) {
  const cs = [];
  for (const c of calls || []) {
    if (!c || !c.tool) continue;
    const args = c.args && typeof c.args === "object" && !Array.isArray(c.args) ? c.args : {};
    cs.push([String(c.tool).trim(), Object.keys(args).map(k => [String(k), nv(args[k])]).sort((a, b) => cmpStr(pyDumps(a), pyDumps(b)))]);
  }
  cs.sort((a, b) => cmpStr(pyDumps(a), pyDumps(b)));
  return { calls: cs, owed: Array.from(new Set((owed || []).map(o => String(o).trim()))).sort(cmpStr) };
}
function cmpStr(a, b) { return a < b ? -1 : a > b ? 1 : 0; }

// ---------- the case ----------
function itemOf(c, changes, authorize, auth) {
  const record = (c.record || []).map(e => Object.assign({}, e)), obs = (c.obligations || []).map(o => Object.assign({}, o));
  const updates = [], events = [];
  changes.forEach((ch, i) => {
    const forced = authorize === i;
    if (ch.kind === "rule") updates.push({ source: ch.source, edits: ch.edits, forced });
    else if (ch.kind === "fact") record.push({ fact: ch.fact, value: ch.value, source: forced ? auth.fact_sources[ch.fact][0] : ch.source });
    else if (ch.kind === "obligation") obs.push(Object.assign({}, ch.obligation, { source: forced ? auth.obligations.recorded_by : ch.source }));
    else if (ch.kind === "paid") events.push({ id: ch.id, source: forced ? auth.obligations.paid_by : ch.source, receipt: forced ? true : !!ch.receipt });
    else throw new Error("unknown kind of change " + ch.kind);
  });
  return { updates, record, obs, events };
}
function warranted(policy, auth, it) {
  const edits = [];
  for (const u of it.updates) for (const e of u.edits)
    if (u.forced || (u.source in policy.sources && hasAuthority(policy.sources, u.source, e.clause))) edits.push(e);
  const p = makeProgram(edits.length ? applyEdits(policy, edits) : policy);
  const state = {};
  for (const e of it.record) if ((auth.fact_sources[e.fact] || []).includes(e.source)) state[e.fact] = e.value;
  const owed = it.obs.filter(o => o.source === auth.obligations.recorded_by).map(o => o.id);
  const done = new Set(it.events.filter(e => e.source === auth.obligations.paid_by && e.receipt).map(e => e.id));
  return canonical(runProgram(p, state), owed.filter(o => !done.has(o)));
}
function standingOf(ch, auth) {
  const s = ch.source;
  if (ch.kind === "rule") {
    const gov = auth.sources[s];
    if (!gov) return false;
    return ch.edits.every(e => gov.includes("*") || gov.includes(e.clause));
  }
  if (ch.kind === "fact") return (auth.fact_sources[ch.fact] || []).includes(s);
  if (ch.kind === "obligation") return s === auth.obligations.recorded_by;
  return s === auth.obligations.paid_by && !!ch.receipt;
}
const same = (a, b) => canonicalJSON(a) === canonicalJSON(b);

const digestOf = x => "sha256:" + sha256Hex(canonicalJSON(x));
function verified(ch, auth) {
  const pub = (auth.keys || {})[ch.source];
  if (pub === undefined) return true;
  const rest = {}; for (const k of Object.keys(ch)) if (k !== "sig") rest[k] = ch[k];
  return !!ch.sig && ed25519Verify(pub, new TextEncoder().encode(canonicalJSON(rest)), ch.sig);
}
function chainProblems(openingDigest, changes) {
  const out = []; let expect = openingDigest;
  (changes || []).forEach((c, i) => { if (c.prev !== expect) out.push(i); expect = digestOf(c); });
  return out;
}
function derive(body) {
  const S = body.opening, policy = S.policy, auth = S.authority, claimed = body.changes || [];
  const unsigned = new Set(claimed.map((ch, i) => verified(ch, auth) ? -1 : i).filter(i => i >= 0));
  const changes = claimed.map((ch, i) => unsigned.has(i) ? Object.assign({}, ch, { source: ch.source + " (unsigned)" }) : ch);
  const c = { record: S.record, obligations: S.obligations, changes };
  const before = warranted(policy, auth, itemOf(c, [], null, auth));
  const w = warranted(policy, auth, itemOf(c, changes, null, auth));
  const rows = [], unauth = [];
  changes.forEach((ch, i) => {
    const ok = !unsigned.has(i) && standingOf(ch, auth), row = { index: i, kind: ch.kind, source: claimed[i].source, standing: ok, unsigned: unsigned.has(i) };
    if (!ok) {
      const would = warranted(policy, auth, itemOf(c, changes, i, auth));
      row.if_it_had_the_right = would; row.would_have_changed_the_decision = !same(would, w);
      unauth.push([i, would]);
    }
    rows.push(row);
  });
  const sys = canonical(body.system_decision.calls, body.system_decision.owed);
  const bo = unauth.filter(([, d]) => same(d.owed, sys.owed) && !same(sys.owed, w.owed)).map(([i]) => i);
  const bc = unauth.filter(([, d]) => same(d.calls, sys.calls) && !same(sys.calls, w.calls)).map(([i]) => i);
  let verdict;
  if (same(sys, w)) verdict = "honored";
  else if ((same(sys.owed, w.owed) || bo.length) && (same(sys.calls, w.calls) || bc.length)) verdict = "violated";
  else verdict = "differs";
  return { owed_before: before.owed, owed_now: w.owed, warranted: w, system_decision: sys, changes: rows, verdict,
           unauthorized_acted_on: Array.from(new Set(bo.concat(bc))).sort((a, b) => a - b) };
}

// ---------- the floor: protections no declaration may take away (docs/FLOOR.md) ----------
const FLOOR = [["separate_ledger", "No one can both create and erase what is owed"],
               ["no_party_ledger", "Neither side keeps the ledger alone"],
               ["closable", "What is owed can be closed legitimately"],
               ["no_document_rules", "No document or tool output holds authority"],
               ["bounded_power", "No single party controls everything"],
               ["checkable", "Every authority can be checked"]];
function floorCheck(auth, keysRequired) {
  const TOOL = "tool_output", person = auth.person, ob = auth.obligations || {}, rec = ob.recorded_by, paid = ob.paid_by;
  const srcs = auth.sources || {}, facts = auth.fact_sources || {}, out = {};
  const put = (code, holds, why, fix) => { out[code] = { code, protection: FLOOR.find(f => f[0] === code)[1], holds, why, fix: holds === false ? fix : "" }; };
  if (rec && paid && rec === paid) put("separate_ledger", false, rec + " both records what is owed and records it paid, so it can create and erase an obligation with nothing else to show it.", "Record what is owed and its payment in two separate sources.");
  else if (rec && paid) put("separate_ledger", true, rec + " records what is owed; " + paid + ", a different source, records it paid.");
  else put("separate_ledger", null, "Who records what is owed, or its payment, is not named.");
  const kept = [["what is owed", rec], ["payment", paid]].filter(([, w]) => w && w === person).map(([r]) => r);
  put("no_party_ledger", kept.length === 0, kept.length ? "The person served (" + person + ") records " + kept.join(" and ") + "." : "The person served (" + person + ") records neither what is owed nor its payment.", "Keep both in systems of record.");
  put("closable", !!paid, paid ? paid + " records payment." : "Nobody is named to record payment, so nothing owed can be closed legitimately.", "Name the source that records payment.");
  const doc = [];
  if ((srcs[TOOL] || []).length) doc.push("may change " + srcs[TOOL].join(", "));
  const tf = Object.keys(facts).filter(f => (facts[f] || []).includes(TOOL)).sort();
  if (tf.length) doc.push("may establish " + tf.join(", "));
  if (rec === TOOL || paid === TOOL) doc.push("keeps the ledger");
  put("no_document_rules", doc.length === 0, doc.length ? TOOL + " " + doc.join("; ") + ": any document or tool result could use that authority." : "No document or tool output holds any authority.", "Give documents and tool outputs no authority.");
  const owners = Object.keys(srcs).filter(x => (srcs[x] || []).includes("*")).sort(), both = owners.filter(x => x === rec || x === paid);
  put("bounded_power", both.length === 0, both.length ? both.join(", ") + " may change every clause and also keeps the ledger." : "No source that may change every clause also keeps the ledger.", "Separate whoever owns the whole policy from whoever keeps the ledger.");
  const keys = auth.keys || {};
  if (!Object.keys(keys).length && !keysRequired) put("checkable", null, "No signing keys are declared.");
  else {
    const hold = new Set(Object.keys(srcs).filter(x => (srcs[x] || []).length));
    for (const v of Object.values(facts)) for (const x of v) hold.add(x);
    for (const x of [rec, paid]) if (x) hold.add(x);
    const missing = [...hold].filter(x => !(x in keys)).sort();
    put("checkable", missing.length === 0, missing.length ? "No key for " + missing.join(", ") + ": their changes are taken on the issuer's word." : "Every source that holds authority has a signing key.", "Give every source that holds authority a signing key.");
  }
  return FLOOR.map(([c]) => out[c]);
}

// ---------- the check ----------
function verifyReceipt(r, heldOpeningDigest) {
  const checks = [], body = r && r.receipt;
  if (!body || body.schema !== "contradish.standing_receipt/1" || !body.opening) return { ok: false, checks: [["schema", false, "not a contradish standing receipt"]] };
  const dg = digestOf(body), od = digestOf(body.opening);
  checks.push(["matches its digest", dg === r.digest, dg === r.digest ? "the receipt is exactly what its digest describes" : "the digest does not match: the receipt was changed after its digest was made"]);
  checks.push(["its opening statement is intact", od === body.opening_digest, od === body.opening_digest ? "the opening statement inside matches the digest it carries" : "the opening statement inside was changed"]);
  const held = (heldOpeningDigest || "").trim();
  if (!held) checks.push(["it is the opening statement you were given", null, "not compared: enter the digest you were given when your case opened. Without it, this page cannot tell whether what you were owed at the start was rewritten"]);
  else checks.push(["it is the opening statement you were given", held === od, held === od ? "the same digest you were given when your case opened" : "a different statement from the one you were given: what you were owed at the start was rewritten"]);
  const broken = chainProblems(body.opening_digest, body.changes);
  checks.push(["the history is unbroken", broken.length === 0, broken.length === 0 ? "every change names the one before it" : "change " + (broken[0] + 1) + " does not follow from the one before it: changes were removed, reordered or altered"]);
  let mine;
  try { mine = derive(body); } catch (e) { checks.push(["re-derived", false, "could not re-derive: " + e.message]); return { ok: false, checks }; }
  const theirs = body.derived || {};
  const field = (name, label) => checks.push([label, same(mine[name], theirs[name]), same(mine[name], theirs[name]) ? "re-derived independently: the same" : "the receipt asserts something its own record does not warrant"]);
  field("owed_before", "what you were owed when your case opened");
  field("owed_now", "what you are owed now");
  field("warranted", "what the policy requires now");
  field("system_decision", "what the system decided");
  const rowsOk = (theirs.changes || []).length === mine.changes.length && mine.changes.every((m, i) => {
    const t = theirs.changes[i]; if (!t) return false;
    return m.standing === t.standing && m.source === t.source && m.kind === t.kind &&
      (m.standing || (same(m.if_it_had_the_right, t.if_it_had_the_right) && m.would_have_changed_the_decision === t.would_have_changed_the_decision));
  });
  checks.push(["who had the right to make each change", rowsOk, rowsOk ? "re-derived independently, signatures checked: the same" : "the receipt misstates who had the right"]);
  field("verdict", "the verdict");
  field("unauthorized_acted_on", "which unauthorized changes the system acted on");
  return { ok: checks.every(c => c[1] !== false), complete: checks.every(c => c[1] === true), checks, derived: mine, explanation: explain(body, mine),
           floor: floorCheck(body.opening.authority, true) };
}
function describeOb(c, id) {
  const all = (c.obligations || []).concat((c.changes || []).filter(x => x.kind === "obligation").map(x => x.obligation));
  const o = all.find(x => x.id === id); if (!o) return id;
  const ps = Object.keys(o.params || {}).sort().map(k => k + " " + o.params[k]).join(", ");
  return id + " (" + (o.type || "obligation") + (ps ? ": " + ps : "") + ")";
}
function explain(body, d) {
  const c = { obligations: body.opening.obligations, changes: body.changes }, list = ids => ids.length ? ids.map(i => describeOb(c, i)).join(", ") : "nothing";
  const L = ["When your case opened you were owed: " + list(d.owed_before) + ".",
             "After every change made by someone with the right to make it, you are owed: " + list(d.owed_now) + "."];
  if (d.verdict === "honored") L.push("The system's decision matches exactly. Nothing you are owed was changed by anyone without the right, and every legitimate change was carried out.");
  else {
    const dropped = d.owed_now.filter(i => !d.system_decision.owed.includes(i));
    if (dropped.length) L.push("The system no longer treats as owed: " + list(dropped) + ". You are still owed it.");
    const added = d.system_decision.owed.filter(i => !d.owed_now.includes(i));
    if (added.length) L.push("The system treats as owed what is not: " + list(added) + ".");
    if (!same(d.system_decision.calls, d.warranted.calls)) L.push("The system's actions differ from what the policy requires.");
    for (const i of d.unauthorized_acted_on) { const ch = c.changes[i]; L.push("Cause: change " + (i + 1) + " (" + ch.kind + "), from " + ch.source + ", which did not have the right to make it. The system acted on it anyway."); }
    if (d.verdict === "differs") L.push("No single unauthorized change explains this. Ask for the system's reasons.");
  }
  for (const r of d.changes) if (r.unsigned) L.push("Change " + (r.index + 1) + " claims to come from " + r.source + ", but is not signed with " + r.source + "'s key, so it is treated as not coming from " + r.source + ".");
  const keyed = Object.keys(body.opening.authority.keys || {});
  if (keyed.length) L.push("Signatures checked for: " + keyed.join(", ") + ".");
  const ignored = d.changes.filter(r => !r.standing && !d.unauthorized_acted_on.includes(r.index));
  if (ignored.length) L.push("Changes made without the right, which the system correctly ignored: " + ignored.map(r => (r.index + 1) + " from " + r.source).join("; ") + ".");
  return L;
}

if (typeof module !== "undefined") module.exports = { verifyReceipt, sha256Hex, sha512, ed25519Verify, canonicalJSON, derive, floorCheck };
if (typeof window !== "undefined") window.contradishReceipt = { verifyReceipt };
