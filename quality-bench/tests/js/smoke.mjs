// Boots the real app.js against a minimal DOM stub and visits every route.
// Catches runtime failures (a page that dies on load) that `node --check` cannot.
const ROUTES = ['#/run', '#/history', '#/runs/hy4_webtest', '#/compare', '#/report',
  '#/tools', '#/settings', '#/about', '#/nope'];

class El {
  constructor(sel) {
    this.sel = sel;
    this.innerHTML = '';
    this.textContent = '';
    this.hidden = false;
    this.value = '';
    this.checked = false;
    this.href = '';
    this.style = {};
    this.dataset = {};
    this.classList = { add() {}, remove() {}, toggle() {}, contains() { return false; } };
  }
  // any selector resolves to a stub element: the real DOM always has one after
  // a render, and returning null would only test the stub, not the app
  querySelector(sel) { return node(`${this.sel} ${sel}`); }
  querySelectorAll() { return []; }
  addEventListener() {}
  removeEventListener() {}
  focus() {}
  closest() { return null; }
  setAttribute() {}
  getAttribute() { return null; }
  insertAdjacentHTML(_where, html) { this.innerHTML += html; }
  getBoundingClientRect() { return { width: 100, left: 0, top: 0, bottom: 0 }; }
}

const nodes = new Map();
function node(sel) {
  if (!nodes.has(sel)) nodes.set(sel, new El(sel));
  return nodes.get(sel);
}

const listeners = {};
globalThis.document = {
  querySelector: (sel) => node(sel),
  querySelectorAll: () => [],
  addEventListener: (name, fn) => { (listeners[name] ||= []).push(fn); },
  createElement: () => new El('created'),
  body: new El('body'),
};
globalThis.window = {
  addEventListener: (name, fn) => { (listeners[name] ||= []).push(fn); },
};
const storage = new Map();
globalThis.localStorage = {
  getItem: (k) => (storage.has(k) ? storage.get(k) : null),
  setItem: (k, v) => { storage.set(k, String(v)); },
  removeItem: (k) => { storage.delete(k); },
};
globalThis.FormData = class {
  constructor() { this.values = []; }
  entries() { return this.values[Symbol.iterator](); }
  getAll() { return []; }
};
globalThis.location = { hash: '' };
globalThis.EventSource = class { addEventListener() {} close() {} };

const MODELS = ['hy4-flash-sq64', 'qwen4-35b-a3b'];
const RESPONSES = {
  '/api/config': {
    path: '/q/q.json',
    values: { host: 'h', swap_models: ['a'], model_files: {}, swap_config: '/c.yml' },
    defaults: { host: 'h', port: 8080, scheme: 'http', path_prefix: '', model: '',
      api_key_env: '', provider: '', api: 'openai-completions', seed: 1234,
      temperature: '', retries: 2, ctx: '', ssh_target: '', skip_file_lookup: false },
    roots: { runs: '/q/runs' },
  },
  '/api/benches': { benches: [{ key: 'gsm8k', label: 'GSM8K', short: 'GSM8K', questions: 100 }],
    order: ['gsm8k'] },
  '/api/ui-settings': { version: 1, tables: {}, run_form: {} },
  '/api/health': { status: 'ok', python: '3.12', runs: 1, scored: 1 },
  '/api/models': { target: 't', models: MODELS.map(id => ({ id, context_length: 32768 })) },
  '/api/runs': { runs: [{ run_name: 'hy4_webtest', config: 'cfg', status: 'complete',
    scored: true, answered: 100, total: 100, overall_acc: 96, time_s: 10,
    context_size: 32768, compactions: 0, seed: 1234, notes: '', created: '2026-12-15T00:00:00',
    params: { engine: 'llama-server', kv: 'q4_0/q4_0', spec: 'draft-dflash',
      draft_tokens: 5, reasoning_effort: 'low', reasoning_budget: 4096 } },
    { run_name: 'hy4_partial', config: 'cfg', status: 'partial', scored: false,
      answered: 10, total: 100, overall_acc: null, time_s: null, context_size: null,
      compactions: 0, seed: 1234, notes: '', created: '2026-12-16T00:00:00',
      active: false, params: {} }] },
  '/api/runs/hy4_webtest': { run_name: 'hy4_webtest', config: 'cfg', model: 'm',
    status: 'complete', scored: true, overall_acc: 96, answered: 100, total: 100,
    created: '2026-12-15T00:00:00', notes: '', files: [{ name: 'answers.json', bytes: 1 }],
    per_bench: { gsm8k: { answered: 100, total: 100 } }, times: { gsm8k: 10 },
    results: { per_benchmark: { GSM8K: { acc: 96 } } }, bench_labels: { gsm8k: 'GSM8K' },
    meta: { context_size: 32768 },
    params: { engine: 'llama-server', kv: 'q4_0/q4_0', spec: 'draft-dflash',
      draft_tokens: 5, reasoning_effort: 'low', reasoning_budget: 4096 } },
  '/api/compare': { rows: [{ run_name: 'hy4_webtest', config: 'cfg',
    scores: { GSM8K: 96 }, overall_acc: 96, time_s: 10, context_size: 32768,
    compactions: 0, seed: 1234, notes: '' }] },
  '/api/report': { reports: [{ run_name: 'hy4_webtest', config: 'cfg',
    detail: [{ bench: 'GSM8K', correct: 96, total: 100, acc: 96, time_s: 10 }],
    overall: { acc: 96, time_s: 10 }, meta: { context_size: 32768 } }] },
  '/api/archive': { runs: [{ run_name: 'old', scored: true, modified: '2026-01-01T00:00:00' }] },
  '/api/jobs': { jobs: [] },
  '/api/jobs/j-live': { job_id: 'j-live', run_name: 'hy4_webtest', mode: 'run',
    status: 'running', created_at: '2026-12-16T00:00:00', command: [],
    progress: { bench: '', index: 0, total: 0 },
    questions: { overall: { answered: 5, total: 100, percent: 5 }, current: null },
    queue: { total: 1, index: 1, done: [], pending: [] } },
  '/api/active': { run: null, recent: null },
  '/api/runs/hy4_webtest/progress': { run_name: 'hy4_webtest', active: false,
    status: 'complete', overall: { answered: 100, total: 100, percent: 100 },
    current: { bench: 'gsm8k', label: 'GSM8K', answered: 100, total: 100 },
    index: 1, of: 1, benches: ['gsm8k'] },
  '/api/runs/hy4_partial': {
    run_name: 'hy4_partial', config: 'cfg', model: 'cfg', status: 'partial',
    scored: false, overall_acc: null, answered: 10, total: 100,
    created: '2026-12-16T00:00:00', notes: '', files: [],
    per_bench: { gsm8k: { answered: 10, total: 100 } }, times: {},
    results: {}, bench_labels: { gsm8k: 'GSM8K' }, meta: {}, params: {},
    active: false,
    resume: { model: 'cfg', run_id: '20261216-010000', seed: '1234',
      benches: ['gsm8k'], resumable: true } },
  '/api/runs/hy4_webtest/log': { run_name: 'hy4_webtest', source: 'run.log',
    lines: ['=== [1/10] bench=mmlu ===', '-> bash: date +%s'] },
  '/api/queue': { active: false, items: [
    { id: 'q1', model: 'm1', state: 'queued', run_id: '', note: '', benches: ['gsm8k'] },
    { id: 'q2', model: 'm2', state: 'queued', run_id: '', note: '', benches: ['gsm8k'] }] },
  '/api/dashboard': { candidates: [{ run_name: 'hy4_webtest', config: 'cfg', status: 'complete',
    scored: true, answered: 100, overall_acc: 96, created: '' }],
    runs: [{ run_name: 'hy4_webtest', config: 'cfg', status: 'complete', scored: true,
      overall_acc: 96, benches: { gsm8k: { correct: 96, total: 100, acc: 96, source: 'results' } } }] },
  '/api/runs/hy4_webtest/curve': { run_name: 'hy4_webtest', points: [[1, 100]],
    benches: [{ bench: 'mmlu', label: 'MMLU', short: 'MMLU', start: 1, end: 1,
      answered: 1, total: 200, correct: 1, acc: 100 }], answered: 1, correct: 1,
    overall_acc: 100, excluded: ['humaneval'] },
};

let ACTIVE_JOBS = [];
let ACTIVE_RUN = null;
let FAIL_MODELS = false;
let ACTIVE_PENDING = [];
let STALE_TOKEN = false;
let SESSION_TOKEN = 'fresh-token';
let STALE_403_USED = false;
let LAST_RUN_POST = null;
let LAST_QUEUE_POST = null;
let LAST_QUEUE_CALL = null;
globalThis.fetch = async (path, opts = {}) => {
  const clean = String(path).split('?')[0];
  if (clean === '/api/queue/add' && (opts.method || 'GET') === 'POST') {
    LAST_QUEUE_CALL = clean + ':' + JSON.stringify(JSON.parse(opts.body || '{}').run || {}).slice(0, 60);
    const ok = { item: { id: 'q-legacy', state: 'queued' }, active: false, items: [] };
    return { ok: true, status: 200, headers: { get: () => 'application/json' },
      json: async () => ok, text: async () => JSON.stringify(ok) };
  }
  if (clean === '/api/queue/start' && (opts.method || 'GET') === 'POST') {
    LAST_QUEUE_POST = JSON.parse(opts.body || '{}');
    const job = { job_id: 'j-queue', run_name: 'm1_ts', mode: 'run',
      status: 'running', created_at: new Date().toISOString(), started: true,
      questions: { overall: { answered: 0, total: 100, percent: 0 }, current: null },
      queue: { total: 2, index: 1, done: [], pending: ['m2_ts'] } };
    ACTIVE_JOBS = [job];
    return { ok: true, status: 202, headers: { get: () => 'application/json' },
      json: async () => job, text: async () => JSON.stringify(job) };
  }
  if (clean === '/api/queue/cancel' && (opts.method || 'GET') === 'POST') {
    LAST_QUEUE_CALL = clean;
    ACTIVE_JOBS = [];
    const ok = { cancelled: true, active: false, items: RESPONSES['/api/queue'].items };
    return { ok: true, status: 200, headers: { get: () => 'application/json' },
      json: async () => ok, text: async () => JSON.stringify(ok) };
  }
  if (clean.startsWith('/api/queue/') && (opts.method || 'GET') === 'POST') {
    LAST_QUEUE_CALL = clean;
    const ok = { active: false, items: [] };
    return { ok: true, status: 200, headers: { get: () => 'application/json' },
      json: async () => ok, text: async () => JSON.stringify(ok) };
  }
  if (clean === '/api/runs' && (opts.method || 'GET') === 'POST') {
    LAST_RUN_POST = JSON.parse(opts.body || '{}');
    const job = { job_id: 'j-resume', run_name: 'hy4_partial', mode: 'run',
      status: 'running', created_at: new Date().toISOString(),
      questions: { overall: { answered: 0, total: 100, percent: 0 }, current: null } };
    return { ok: true, status: 202, headers: { get: () => 'application/json' },
      json: async () => job, text: async () => JSON.stringify(job) };
  }
  if (clean === '/api/models' && FAIL_MODELS) throw new Error('timed out');
  if (clean === '/api/session') {
    const body = { token: SESSION_TOKEN };
    return { ok: true, status: 200, headers: { get: () => 'application/json' },
      json: async () => body, text: async () => JSON.stringify(body) };
  }
  // a tab with a token from before a restart gets 403 once, then retries
  if (STALE_TOKEN && clean === '/api/models' && (opts.method || 'GET') !== 'GET'
      && !STALE_403_USED) {
    STALE_403_USED = true;
    const body = { error: { code: 'forbidden',
      message: 'request rejected by the local trust boundary' } };
    return { ok: false, status: 403, headers: { get: () => 'application/json' },
      json: async () => body, text: async () => JSON.stringify(body) };
  }
  let body = RESPONSES[clean] ?? {};
  if (clean === '/api/jobs') body = { jobs: ACTIVE_JOBS };
  if (clean === '/api/active') {
    body = { run: ACTIVE_RUN, recent: null, job: ACTIVE_JOBS[0] || null,
      pending: ACTIVE_PENDING,
      busy: Boolean(ACTIVE_RUN || ACTIVE_JOBS.length) };
  }
  return {
    ok: true,
    status: 200,
    headers: { get: () => 'application/json' },
    json: async () => body,
    text: async () => JSON.stringify(body),
  };
};

const failures = [];
function fail(msg) { failures.push(msg); }

// an old browser-local queue (qb.run.queue) must be migrated into the server queue
storage.set('qb.run.queue', JSON.stringify([{ model: 'legacy-model', benches: ['gsm8k'] }]));

await import('../../webapp/static/js/app.js');
await new Promise(r => setTimeout(r, 50));

const main = node('#main');
if (main.innerHTML.includes('Failed to load') || main.innerHTML.includes('Failed to start')) {
  fail(`boot failed: ${main.innerHTML.replace(/<[^>]*>/g, ' ').trim().slice(0, 160)}`);
}

const hashchange = (listeners.hashchange || [])[0];
for (const route of ROUTES) {
  globalThis.location.hash = route;
  main.innerHTML = '';
  if (hashchange) {
    try {
      await hashchange();
    } catch (e) {
      fail(`${route}: ${e.stack}`);
      continue;
    }
  }
  await new Promise(r => setTimeout(r, 10));
  if (main.innerHTML.includes('Failed to load')) {
    fail(`${route}: ${main.innerHTML.replace(/<[^>]*>/g, ' ').trim().slice(0, 160)}`);
  }
  if (!main.innerHTML.length) fail(`${route}: rendered nothing`);
}

// the run queue lives on the server: loaded on page open (a refresh keeps it),
// Run starts the queued items via /api/queue/start
if (storage.get('qb.run.queue') !== undefined) fail('legacy localStorage queue was not cleared after migration');
if (String(LAST_QUEUE_CALL || '').indexOf('legacy-model') === -1) {
  fail('legacy localStorage queue was not migrated to /api/queue/add: ' + LAST_QUEUE_CALL);
}
LAST_QUEUE_POST = null;
LAST_QUEUE_CALL = null;
globalThis.location.hash = '#/run';
main.innerHTML = '';
if (hashchange) await hashchange();
await new Promise(r => setTimeout(r, 80));
const queueBody = node('#queue-list [data-dt-body]').innerHTML;
if (!queueBody.includes('m1')) fail('server run queue is not rendered on the Run page');
if (!queueBody.includes('m2')) fail('second queue item missing');
if (!queueBody.includes('data-queue-move')) fail('queue rows have no reorder controls');
if (node('#run').textContent !== 'Run queue (2)') fail('Run button does not show the queued count');
node('#clear-queue').onclick();
await new Promise(r => setTimeout(r, 60));
if (LAST_QUEUE_CALL !== '/api/queue/clear') fail('Clear queue did not call /api/queue/clear');
node('#run').onclick();
await new Promise(r => setTimeout(r, 80));
if (LAST_QUEUE_POST === null) fail('Run with a non-empty queue did not call /api/queue/start');
if (!node('#live-title').textContent.includes('m1_ts')) fail('queued job was not mounted in the live panel');
if (node('#run').textContent !== 'Cancel queue') fail('running queue did not turn Run into Cancel queue');
LAST_QUEUE_CALL = null;
node('#run').onclick();
await new Promise(r => setTimeout(r, 80));
if (LAST_QUEUE_CALL !== '/api/queue/cancel') fail('Cancel queue did not call /api/queue/cancel');
if (String(node('#run').textContent).startsWith('Cancel')) fail('Cancel queue left the toggle in Cancel state');
ACTIVE_JOBS = [];

// leaving and returning to the Run page re-attaches a running job by itself,
// while other pages never get the live components (only the top-bar chip)
ACTIVE_JOBS = [{ job_id: 'j-live', run_name: 'hy4_webtest', mode: 'run',
  status: 'running', created_at: new Date().toISOString(),
  questions: { overall: { answered: 5, total: 100, percent: 5 }, current: null } }];
node('#live-title').textContent = '';
globalThis.location.hash = '#/history';
main.innerHTML = '';
if (hashchange) await hashchange();
await new Promise(r => setTimeout(r, 80));
if (node('#live-title').textContent !== '') {
  fail('History page mounted the live run components');
}
if (node('#active-job').hidden !== false
    || !node('#active-job').textContent.includes('hy4_webtest')) {
  fail('top-bar chip does not point at the running job on History');
}
if (!node('#runs-table [data-dt-body]').innerHTML.includes('data-resume="hy4_partial"')) {
  fail('History row for a partial run has no Resume button');
}
globalThis.location.hash = '#/run';
main.innerHTML = '';
if (hashchange) await hashchange();
await new Promise(r => setTimeout(r, 80));
if (!node('#live-title').textContent.includes('hy4_webtest')) {
  fail('run page did not re-attach the running job after navigation');
}
if (node('#live-dashboard').hidden !== false) {
  fail('Live Dashboard button is hidden for a running run job');
}
if (!String(node('#run').textContent).startsWith('Cancel')) {
  fail('running job did not turn Run into Cancel');
}
// the open Live Dashboard is remembered across navigation and reload
node('#live-dash-panel').hidden = true;
node('#live-dashboard').onclick();
await new Promise(r => setTimeout(r, 40));
if (node('#live-dash-panel').hidden !== false) fail('Live Dashboard did not open on click');
if (storage.get('qb.live.dashboard') !== 'hy4_webtest') {
  fail('Live Dashboard open state was not persisted: ' + storage.get('qb.live.dashboard'));
}
globalThis.location.hash = '#/history';
main.innerHTML = '';
if (hashchange) await hashchange();
await new Promise(r => setTimeout(r, 40));
globalThis.location.hash = '#/run';
main.innerHTML = '';
if (hashchange) await hashchange();
await new Promise(r => setTimeout(r, 80));
if (node('#live-dash-panel').hidden !== false) {
  fail('Live Dashboard did not come back after navigating away and back');
}
// an explicit close is remembered as well
node('#live-dashboard').onclick();
await new Promise(r => setTimeout(r, 30));
if (node('#live-dash-panel').hidden !== true) fail('Live Dashboard did not close on click');
if (storage.get('qb.live.dashboard') !== undefined) fail('closed state was not persisted');
globalThis.location.hash = '#/history';
if (hashchange) await hashchange();
globalThis.location.hash = '#/run';
if (hashchange) await hashchange();
await new Promise(r => setTimeout(r, 80));
if (node('#live-dash-panel').hidden !== true) {
  fail('closed Live Dashboard reopened after navigation');
}
ACTIVE_JOBS = [];
globalThis.location.hash = '#/history';
if (hashchange) await hashchange();
await new Promise(r => setTimeout(r, 30));
node('#live-dashboard').hidden = true;
node('#live-log').textContent = 'sentinel';
globalThis.location.hash = '#/run';
if (hashchange) await hashchange();
await new Promise(r => setTimeout(r, 80));
if (node('#live-log').textContent !== 'sentinel') {
  fail('an idle server/run must not mount the live panel');
}
if (node('#live-dashboard').hidden !== true) {
  fail('idle Run page must not un-hide the live panel buttons');
}

// a stale token after a server restart is refreshed and the request retried
STALE_TOKEN = true;
STALE_403_USED = false;
node('#toast').hidden = true;
node('#toast').textContent = '';
globalThis.location.hash = '#/history';
if (hashchange) await hashchange();
globalThis.location.hash = '#/run';
if (hashchange) await hashchange();
await new Promise(r => setTimeout(r, 60));
node('#refresh-models').onclick();
await new Promise(r => setTimeout(r, 120));
if (!STALE_403_USED) fail('stale-token 403 path was not exercised');
if (node('#toast').hidden !== true) {
  fail('retry after a stale token raised a toast: ' + node('#toast').textContent);
}
STALE_TOKEN = false;

// a failing automatic model-list refresh stays quiet; the button reports it
FAIL_MODELS = true;
node('#toast').hidden = true;
node('#toast').textContent = '';
node('#f-model').outerHTML = '';
node('#f-model').value = '';
node('#f-ctx').value = '';
globalThis.location.hash = '#/history';
if (hashchange) await hashchange();
globalThis.location.hash = '#/run';
if (hashchange) await hashchange();
await new Promise(r => setTimeout(r, 80));
if (node('#toast').hidden !== true) {
  fail('automatic model refresh raised a toast: ' + node('#toast').textContent);
}
node('#refresh-models').onclick();
await new Promise(r => setTimeout(r, 40));
if (node('#toast').hidden !== false || !node('#toast').textContent.startsWith('models:')) {
  fail('manual model refresh button did not report the error');
}
FAIL_MODELS = false;
node('#toast').hidden = true;
node('#toast').textContent = '';

// Tools page and the run detail page offer Resume for an incomplete run
LAST_RUN_POST = null;
globalThis.location.hash = '#/tools';
main.innerHTML = '';
if (hashchange) await hashchange();
await new Promise(r => setTimeout(r, 40));
if (!main.innerHTML.includes('id="resume-go"')) fail('Tools page has no Resume button');
node('#verify-run').value = 'hy4_partial';
node('#resume-go').onclick();
await new Promise(r => setTimeout(r, 60));
if (!LAST_RUN_POST || LAST_RUN_POST.resume !== true
    || LAST_RUN_POST.run_id !== '20261216-010000' || LAST_RUN_POST.model !== 'cfg') {
  fail('Tools Resume did not start RESUME=1 for the run: ' + JSON.stringify(LAST_RUN_POST));
}
if (globalThis.location.hash !== '#/run') fail('Tools Resume did not go to the Run page');

LAST_RUN_POST = null;
globalThis.location.hash = '#/runs/hy4_partial';
main.innerHTML = '';
if (hashchange) await hashchange();
await new Promise(r => setTimeout(r, 60));
if (/id="resume-run"[^>]*hidden/.test(main.innerHTML)) {
  fail('partial run detail hides the Resume button');
}
node('#resume-run').onclick();
await new Promise(r => setTimeout(r, 60));
if (!LAST_RUN_POST || LAST_RUN_POST.resume !== true) {
  fail('detail Resume did not start RESUME=1');
}
if (globalThis.location.hash !== '#/run') fail('detail Resume did not go to the Run page');

// History shows the model launch parameters collected at run time
globalThis.location.hash = '#/history';
main.innerHTML = '';
if (hashchange) await hashchange();
await new Promise(r => setTimeout(r, 60));
const historyHtml = node('#runs-table [data-dt-body]').innerHTML;
if (!historyHtml.includes('q4_0/q4_0')) fail('history table has no KV cache value');
if (!historyHtml.includes('draft-dflash ×5')) fail('history table has no spec/draft summary');
if (!historyHtml.includes('low / budget 4096')) fail('history table has no reasoning summary');

// the dashboard must render a real run name in its legend, not "[object Object]"
globalThis.location.hash = '#/runs/hy4_webtest';
main.innerHTML = '';
if (hashchange) await hashchange();
await new Promise(r => setTimeout(r, 100));
const legendHtml = node('#chart-legend').innerHTML;
if (legendHtml.includes('[object Object]') || node('#chart-area').innerHTML.includes('[object Object]')) {
  fail('dashboard chart rendered [object Object]');
}
if (!legendHtml.includes('hy4_webtest')) fail('dashboard legend has no run name');

globalThis.location.hash = '#/run';
main.innerHTML = '';
if (hashchange) await hashchange();
main.innerHTML = '';
if (hashchange) await hashchange();
const formHtml = main.innerHTML + node('#f-model').outerHTML
  + node('#f-model-custom').outerHTML + node('#f-model').innerHTML;
for (const id of MODELS) {
  if (!formHtml.includes(id)) fail(`run form has no model option for ${id}`);
}

if (failures.length) {
  console.log(failures.join('\n'));
  process.exit(1);
}
console.log('OK');
process.exit(0);   // stop the app's polling timers from keeping Node alive
