// Minimal Jest-compatible runner for hidden JS tests.
import { createRequire } from 'node:module';
import path from 'node:path';
globalThis.require = createRequire(import.meta.url);
globalThis.__dirname = path.dirname(new URL(import.meta.url).pathname);
globalThis.__filename = new URL(import.meta.url).pathname;

let current = { name: '', tests: [], beforeEach: [], afterEach: [], children: [] };
const root = current;
function describe(name, fn) {
  const parent = current;
  const suite = { name: parent.name ? `${parent.name} > ${name}` : name, tests: [], beforeEach: [], afterEach: [], children: [] };
  parent.children.push(suite);
  current = suite;
  try { fn(); } finally { current = parent; }
}
function addTest(name, fn, skip = false) { current.tests.push({ name, fn, skip }); }
function test(name, fn) { addTest(name, fn, false); }
test.skip = (name, fn) => addTest(name, fn || (() => {}), true);
test.only = test;
globalThis.describe = describe;
globalThis.test = test;
globalThis.it = test;
globalThis.xtest = (name, fn) => addTest(name, fn, true);
globalThis.xit = globalThis.xtest;
globalThis.beforeEach = (fn) => current.beforeEach.push(fn);
globalThis.afterEach = (fn) => current.afterEach.push(fn);

function deepEqual(a, b, strict = false) {
  if (Object.is(a, b)) return true;
  if (typeof a !== typeof b) return false;
  if (a === null || b === null || typeof a !== 'object') return false;
  if (a instanceof Date && b instanceof Date) return a.getTime() === b.getTime();
  if (a instanceof RegExp && b instanceof RegExp) return a.source === b.source && a.flags === b.flags;
  if (a instanceof Error && b instanceof Error) return a.name === b.name && a.message === b.message;
  if (Array.isArray(a) !== Array.isArray(b)) return false;
  if (Array.isArray(a)) {
    if (a.length !== b.length) return false;
    return a.every((v, i) => deepEqual(v, b[i], strict));
  }
  if (a instanceof Set && b instanceof Set) {
    if (a.size !== b.size) return false;
    for (const v of a) { let found = false; for (const w of b) if (deepEqual(v, w, strict)) { found = true; break; } if (!found) return false; }
    return true;
  }
  if (a instanceof Map && b instanceof Map) {
    if (a.size !== b.size) return false;
    for (const [k, v] of a) { if (!b.has(k) || !deepEqual(v, b.get(k), strict)) return false; }
    return true;
  }
  const ka = Object.keys(a).filter(k => strict || a[k] !== undefined);
  const kb = Object.keys(b).filter(k => strict || b[k] !== undefined);
  if (ka.length !== kb.length) return false;
  for (const k of ka) {
    if (!Object.prototype.hasOwnProperty.call(b, k)) return false;
    if (!deepEqual(a[k], b[k], strict)) return false;
  }
  return true;
}
function fmt(v) { try { return typeof v === 'string' ? JSON.stringify(v) : String(v); } catch { return String(v); } }
function makeMatchers(actual, negate) {
  let notObj = null;
  const pass = (ok, msg) => {
    if ((negate ? !ok : ok)) return;
    throw new Error((negate ? 'expected NOT ' : 'expected ') + msg + ' (got ' + fmt(actual) + ')');
  };
  const m = {
    toEqual(exp) { pass(deepEqual(actual, exp, false), 'toEqual ' + fmt(exp)); },
    toStrictEqual(exp) { pass(deepEqual(actual, exp, true), 'toStrictEqual ' + fmt(exp)); },
    toBe(exp) { pass(Object.is(actual, exp), 'toBe ' + fmt(exp)); },
    toBeUndefined() { pass(actual === undefined, 'toBeUndefined'); },
    toBeDefined() { pass(actual !== undefined, 'toBeDefined'); },
    toBeNull() { pass(actual === null, 'toBeNull'); },
    toBeTruthy() { pass(Boolean(actual), 'toBeTruthy'); },
    toBeFalsy() { pass(!actual, 'toBeFalsy'); },
    toBeInstanceOf(cls) { pass(actual instanceof cls, 'toBeInstanceOf ' + (cls && cls.name)); },
    toBeCloseTo(exp, digits = 2) { pass(typeof actual === 'number' && Math.abs(actual - exp) < 0.5 * Math.pow(10, -digits), `toBeCloseTo ${exp}`); },
    toMatch(pattern) { pass(pattern instanceof RegExp ? pattern.test(String(actual)) : String(actual).includes(String(pattern)), `toMatch ${pattern}`); },
    toContain(item) {
      const ok = typeof actual === 'string' ? actual.includes(String(item)) : actual != null && [...actual].some(v => deepEqual(v, item, false));
      pass(ok, 'toContain ' + fmt(item));
    },
    toHaveLength(n) { pass(actual != null && actual.length === n, 'toHaveLength ' + n); },
    toBeGreaterThan(n) { pass(actual > n, 'toBeGreaterThan ' + n); },
    toBeLessThan(n) { pass(actual < n, 'toBeLessThan ' + n); },
    toBeGreaterThanOrEqual(n) { pass(actual >= n, 'toBeGreaterThanOrEqual ' + n); },
    toBeLessThanOrEqual(n) { pass(actual <= n, 'toBeLessThanOrEqual ' + n); },
    toHaveProperty(key, val) {
      const parts = Array.isArray(key) ? key : String(key).split('.');
      let cur = actual, found = true;
      for (const p of parts) { if (cur == null || !(p in cur)) { found = false; break; } cur = cur[p]; }
      pass(found && (val === undefined || deepEqual(cur, val, false)), 'toHaveProperty ' + key);
    },
    toThrowError(expected) { return m.toThrow(expected); },
    toThrow(expected) {
      let threw = false, err = null;
      try { actual(); } catch (e) { threw = true; err = e; }
      let ok = threw;
      if (ok && expected !== undefined) {
        const msg = err && err.message !== undefined ? String(err.message) : String(err);
        if (typeof expected === 'string') ok = msg.includes(expected);
        else if (expected instanceof RegExp) ok = expected.test(msg);
        else if (typeof expected === 'function') ok = err instanceof expected;
        else if (expected instanceof Error) ok = err instanceof expected.constructor && msg.includes(expected.message);
      }
      pass(ok, 'toThrow' + (expected === undefined ? '' : ' ' + fmt(expected)));
    },
  };
  Object.defineProperty(m, 'not', { get: () => { if (!notObj) notObj = makeMatchers(actual, !negate); return notObj; } });
  Object.defineProperty(m, 'resolves', { get: () => ({
    toEqual: async (exp) => { const val = await actual; makeMatchers(val, negate).toEqual(exp); },
    toBe: async (exp) => { const val = await actual; makeMatchers(val, negate).toBe(exp); },
    toBeUndefined: async () => { const val = await actual; makeMatchers(val, negate).toBeUndefined(); },
    toBeDefined: async () => { const val = await actual; makeMatchers(val, negate).toBeDefined(); },
    toThrow: async (exp) => { let threw = false, err; try { await actual; } catch (e) { threw = true; err = e; } makeMatchers(() => { if (threw) throw err; }, negate).toThrow(exp); },
  }) });
  Object.defineProperty(m, 'rejects', { get: () => {
    const rejected = async () => { try { await actual; } catch (e) { return e; } throw new Error('expected promise to reject'); };
    return {
      toEqual: async (exp) => { const err = await rejected(); makeMatchers(err, negate).toEqual(exp); },
      toBe: async (exp) => { const err = await rejected(); makeMatchers(err, negate).toBe(exp); },
      toThrow: async (exp) => { const err = await rejected(); makeMatchers(() => { throw err; }, negate).toThrow(exp); },
    };
  } });
  return m;
}
globalThis.expect = (actual) => makeMatchers(actual, false);
async function collect(suite, befores = [], afters = []) {
  const bs = [...befores, ...suite.beforeEach];
  const as = [...suite.afterEach, ...afters];
  let out = suite.tests.map(t => ({ suite: suite.name, test: t, befores: bs, afters: as }));
  for (const ch of suite.children) out = out.concat(await collect(ch, bs, as));
  return out;
}
const specPath = process.argv[2];
await import('file://' + specPath);
const cases = await collect(root);
let failed = 0, passed = 0;
for (const c of cases) {
  if (c.test.skip) continue;
  try {
    for (const h of c.befores) await h();
    await c.test.fn();
    for (const h of c.afters) await h();
    passed++;
  } catch (e) {
    failed++;
    console.error('FAIL', c.suite, '::', c.test.name, '--', e && e.stack ? e.stack.split('\n').slice(0,3).join(' ') : e);
  }
}
if (failed) { console.error(`${failed} failed, ${passed} passed`); process.exit(1); }
console.log(`all tests passed (${passed})`);
