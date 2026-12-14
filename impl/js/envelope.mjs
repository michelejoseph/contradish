// The standing envelope (docs/SPEC-envelope-1.md), a second implementation written from the specification.
// Node 18 or later, no dependencies. Reads {"message", "trusted"} on stdin, writes the answer on stdout.
import { createHash, createPublicKey, verify } from 'node:crypto';

const KEY = 'com.contradish/standing';
const CONTEXT = 'com.contradish/standing/1\n';
const HEX64 = /^[0-9a-f]{64}$/;
const HEX128 = /^[0-9a-f]{128}$/;

// RFC 8785: JSON.stringify already serializes numbers and strings as the scheme requires, and the default sort
// compares UTF-16 code units.
export function canon(v) {
  if (v === null || typeof v !== 'object') {
    if (typeof v === 'number' && !Number.isFinite(v)) throw new Error('NaN and Infinity have no JSON form');
    return JSON.stringify(v);
  }
  if (Array.isArray(v)) return '[' + v.map(canon).join(',') + ']';
  return '{' + Object.keys(v).sort().map((k) => JSON.stringify(k) + ':' + canon(v[k])).join(',') + '}';
}

function subject(message) {
  const s = {};
  for (const k of Object.keys(message)) if (k !== '_meta') s[k] = message[k];
  return s;
}

export function digest(message) {
  return 'sha256:' + createHash('sha256').update(canon(subject(message)), 'utf8').digest('hex');
}

function signingBytes(env) {
  const body = {};
  for (const k of Object.keys(env)) if (k !== 'sig') body[k] = env[k];
  return Buffer.from(CONTEXT + canon(body), 'utf8');
}

function shape(env) {
  if (env === null || typeof env !== 'object' || Array.isArray(env)) return 'the envelope is not an object';
  if (env.v !== 1) return 'unknown version';
  if (typeof env.message !== 'string' || !env.message.startsWith('sha256:') || !HEX64.test(env.message.slice(7)))
    return 'message is not sha256:<64 hex>';
  if (typeof env.register !== 'string' || !HEX64.test(env.register)) return 'register is not 64 lower-case hex';
  if (typeof env.sig !== 'string' || !HEX128.test(env.sig)) return 'sig is not 128 lower-case hex';
  if (!Array.isArray(env.effects)) return 'effects is not a list';
  const seen = new Set();
  for (const e of env.effects) {
    if (e === null || typeof e !== 'object' || typeof e.target !== 'string' || !e.target ||
        typeof e.counts !== 'boolean' || ('why' in e && typeof e.why !== 'string'))
      return 'an effect is not {target, counts, why?}';
    if (seen.has(e.target)) return `target ${e.target} appears twice`;
    seen.add(e.target);
  }
  for (const k of ['from', 'at', 'head']) if (k in env && typeof env[k] !== 'string') return `${k} is not a string`;
  return '';
}

function verifySig(registerHex, data, sigHex) {
  const der = Buffer.concat([Buffer.from('302a300506032b6570032100', 'hex'), Buffer.from(registerHex, 'hex')]);
  try {
    return verify(null, data, createPublicKey({ key: der, format: 'der', type: 'spki' }), Buffer.from(sigHex, 'hex'));
  } catch {
    return false;
  }
}

export function decide(message, trusted) {
  const out = { changes: [], unchanged: [] };
  const env = message && message._meta ? message._meta[KEY] : undefined;
  if (env === undefined || env === null) return { ...out, envelope: 'absent' };
  let bad = shape(env);
  if (!bad && digest(message) !== env.message) bad = 'the envelope is for a different message';
  if (!bad && !verifySig(env.register, signingBytes(env), env.sig)) bad = 'the signature does not verify';
  if (!bad && !Object.prototype.hasOwnProperty.call(trusted, env.register)) bad = 'the register is not trusted';
  if (bad) return { ...out, envelope: 'invalid', error: bad };
  const scope = trusted[env.register];
  for (const e of env.effects) {
    if (!e.counts) out.unchanged.push({ target: e.target, why: e.why ?? '' });
    else if (scope.includes('*') || scope.includes(e.target)) out.changes.push(e.target);
    else out.unchanged.push({ target: e.target, why: 'the register is not trusted for this target' });
  }
  out.changes.sort();
  out.unchanged.sort((a, b) => (a.target < b.target ? -1 : a.target > b.target ? 1 : 0));
  return { ...out, envelope: 'valid' };
}

const chunks = [];
process.stdin.on('data', (c) => chunks.push(c));
process.stdin.on('end', () => {
  const req = JSON.parse(Buffer.concat(chunks).toString('utf8'));
  if (req.canon !== undefined) process.stdout.write(JSON.stringify({ canonical: canon(req.canon) }));
  else process.stdout.write(JSON.stringify(decide(req.message, req.trusted)));
});
