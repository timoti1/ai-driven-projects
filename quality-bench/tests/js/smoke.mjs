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
globalThis.localStorage = { getItem: () => null, setItem: () => {}, removeItem: () => {} };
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
      draft_tokens: 5, reasoning_effort: 'low', reasoning_budget: 4096 } }] },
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
  '/api/active': { run: null, recent: null },
  '/api/runs/hy4_webtest/progress': { run_name: 'hy4_webtest', active: false,
    status: 'complete', overall: { answered: 100, total: 100, percent: 100 },
    current: { bench: 'gsm8k', label: 'GSM8K', answered: 100, total: 100 },
    index: 1, of: 1, benches: ['gsm8k'] },
  '/api/runs/hy4_webtest/log': { run_name: 'hy4_webtest', source: 'run.log',
    lines: ['=== [1/10] bench=mmlu ===', '-> bash: date +%s'] },
  '/api/dashboard': { candidates: [{ run_name: 'hy4_webtest', config: 'cfg', status: 'complete',
    scored: true, answered: 100, overall_acc: 96, created: '' }],
    runs: [{ run_name: 'hy4_webtest', config: 'cfg', status: 'complete', scored: true,
      overall_acc: 96, benches: { gsm8k: { correct: 96, total: 100, acc: 96, source: 'results' } } }] },
  '/api/runs/hy4_webtest/curve': { run_name: 'hy4_webtest', points: [[1, 100]],
    benches: [{ bench: 'mmlu', label: 'MMLU', short: 'MMLU', start: 1, end: 1,
      answered: 1, total: 200, correct: 1, acc: 100 }], answered: 1, correct: 1,
    overall_acc: 100, excluded: ['humaneval'] },
};

globalThis.fetch = async (path) => {
  const clean = String(path).split('?')[0];
  const body = RESPONSES[clean] ?? {};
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
