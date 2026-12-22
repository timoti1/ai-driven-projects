import { formatWhen, parseDetailAttrs, shortLabel, shortModel } from './format.js';
import { DataTable, escapeHtml as esc, formatNumber as num } from './table.js';
import { PALETTE, attachLineHover, barChartSvg, lineChartSvg, niceTicks } from './charts.js';

let TOKEN = document.querySelector('meta[name="pb-token"]')?.content || '';
const ASSETS = document.querySelector('meta[name="pb-assets"]')?.content || '';
const $ = (sel, root = document) => root.querySelector(sel);
const THEME_KEY = 'pb.theme';
function applyTheme(theme) {
  const t = theme === 'dark' ? 'dark' : 'light';
  try { document.documentElement.dataset.theme = t; } catch { /* stub DOM */ }
  const btn = $('#theme-toggle');
  if (btn) {
    btn.textContent = t === 'dark' ? 'Light theme' : 'Dark theme';
    btn.title = t === 'dark' ? 'Switch to light theme' : 'Switch to dark theme';
    btn.setAttribute('aria-label', btn.title);
  }
}
function initTheme() {
  let saved = null;
  try { saved = localStorage.getItem(THEME_KEY); } catch { /* storage blocked */ }
  if (saved !== 'light' && saved !== 'dark') {
    saved = window.matchMedia && window.matchMedia('(prefers-color-scheme: dark)').matches
      ? 'dark' : 'light';
  }
  applyTheme(saved);
  const btn = $('#theme-toggle');
  if (btn) btn.onclick = () => {
    const next = document.documentElement.dataset.theme === 'dark' ? 'light' : 'dark';
    try { localStorage.setItem(THEME_KEY, next); } catch { /* storage blocked */ }
    applyTheme(next);
  };
}
const state = { options: null, config: null, targets: [], suites: [], job: null, es: null,
  uiSettings: { version: 1, tables: {} }, defaults: {},
  runQueue: { active: false, items: [] }, busy: false };

function tablePrefs(key, defaults) {
  const entry = state.uiSettings?.tables?.[key] || {};
  return {
    columns: Array.isArray(entry.columns) ? entry.columns : defaults,
    columnOrder: Array.isArray(entry.columnOrder) ? entry.columnOrder : [],
    widths: entry.widths && typeof entry.widths === 'object' ? entry.widths : {},
    sort: typeof entry.sort === 'string' ? entry.sort : '',
    order: entry.order === 'asc' ? 'asc' : entry.order === 'desc' ? 'desc' : '',
    pageSize: Number(entry.pageSize) || null,
  };
}

function persistUiSettings() {
  try { localStorage.setItem('pb.ui.settings', JSON.stringify(state.uiSettings)); } catch {}
  clearTimeout(persistUiSettings._timer);
  persistUiSettings._timer = setTimeout(() => {
    api('/api/ui-settings', { method: 'POST', body: JSON.stringify(state.uiSettings) })
      .catch(() => {});
  }, 250);
}

function setTablePrefs(key, patch) {
  const tables = { ...(state.uiSettings.tables || {}) };
  tables[key] = { ...(tables[key] || {}), ...patch };
  state.uiSettings = { ...state.uiSettings, tables };
  persistUiSettings();
}

// ---- run form persistence (survives refresh; stored server-side) ---------
function saveRunForm() {
  const form = $('#run-form');
  if (!form) return;
  try {
    const saved = readRunForm();
    delete saved.api_key;
    saved.preset = $('#preset')?.value || '';
    state.uiSettings = { ...state.uiSettings, run_form: saved };
    persistUiSettings();
  } catch { /* form not fully rendered */ }
}

function queueRunFormSave() {
  clearTimeout(queueRunFormSave._t);
  queueRunFormSave._t = setTimeout(saveRunForm, 400);
}

function applyRunForm() {
  const saved = state.uiSettings?.run_form;
  const form = $('#run-form');
  if (!saved || !Object.keys(saved).length || !form) return;
  for (const [k, v] of Object.entries(saved)) {
    if (k === 'model' || k === 'preset') continue;
    if (k === 'tests') {
      const chosen = new Set(Array.isArray(v) ? v : []);
      form.querySelectorAll('input[name="tests"]').forEach(cb => { cb.checked = chosen.has(cb.value); });
      continue;
    }
    const el = $(`#f-${k}`);
    if (el) el.value = Array.isArray(v) ? v.join(',') : v;
  }
  if (saved.model) {
    const sel = $('#f-model');
    if (sel) {
      const known = Array.from(sel.options).some(o => o.value === saved.model);
      if (known) sel.value = saved.model;
      else {
        sel.value = '__custom__';
        const custom = $('#f-model-custom');
        if (custom) { custom.hidden = false; custom.value = saved.model; }
      }
    }
  }
  if (saved.preset && $('#preset')) $('#preset').value = saved.preset;
}

document.addEventListener('click', (e) => {
  if (!e.target.closest('.col-menu-wrap') && !e.target.closest('.dt-filter-popover')) {
    document.querySelectorAll('.col-menu').forEach(menu => { menu.hidden = true; });
    document.querySelectorAll('[aria-expanded="true"]').forEach(btn => {
      btn.setAttribute('aria-expanded', 'false');
    });
  }
});

async function refreshToken() {
  try {
    const r = await api('/api/session', {}, true);
    if (r?.token) TOKEN = r.token;
  } catch { /* server unreachable */ }
  return TOKEN;
}

async function api(path, opts = {}, retried = false) {
  const method = opts.method || 'GET';
  const headers = { 'Content-Type': 'application/json', ...(opts.headers || {}) };
  if (method !== 'GET') headers['X-Perf-Bench-Token'] = TOKEN;
  const res = await fetch(path, { ...opts, headers });
  const ctype = res.headers.get('content-type') || '';
  const data = ctype.includes('json') ? await res.json() : await res.text();
  // an open tab across a server restart holds the previous request token
  if (res.status === 403 && !retried && method !== 'GET') {
    const before = TOKEN;
    await refreshToken();
    if (TOKEN && TOKEN !== before) return api(path, opts, true);
  }
  if (!res.ok) throw new Error(data?.error?.message || data || res.statusText);
  return data;
}
function toast(msg, bad = false) {
  const el = $('#toast'); el.textContent = msg; el.hidden = false;
  el.classList.toggle('toast-bad', bad);
  clearTimeout(toast._t); toast._t = setTimeout(() => el.hidden = true, 5000);
}

// buttons marked data-needs-idle are disabled while a job is running
function applyBusyButtons() {
  const busy = Boolean(state.busy);
  document.querySelectorAll('[data-needs-idle]').forEach((btn) => {
    if (btn.dataset.idleTitle === undefined) btn.dataset.idleTitle = btn.getAttribute('title') || '';
    btn.disabled = busy;
    const base = btn.dataset.idleTitle;
    btn.title = busy ? 'a job is executing — wait until it finishes' : base;
  });
  // Run stays usable while busy only when it will arm the queue instead of
  // trying to start another job immediately
  const runBtn = $('#run');
  if (runBtn) {
    const queued = (state.runQueue?.items || []).filter(i => i.state === 'queued').length;
    runBtn.disabled = busy && !queued;
    runBtn.title = runBtn.disabled
      ? 'a job is executing — add to queue or wait until it finishes'
      : (queued ? 'Start the queued benchmarks one after another' : '');
  }
}

function pageName() {
  return (location.hash.replace(/^#\/?/, '') || 'run').split('/')[0];
}

let busyRequest = false;
async function refreshBusy() {
  if (busyRequest) return;
  busyRequest = true;
  try {
    const act = await api('/api/active');
    state.busy = Boolean(act.busy);
    applyBusyButtons();
    const chip = $('#active-job');
    if (chip) {
      if (act.job) {
        chip.hidden = false;
        chip.textContent = `${act.job.mode} ${act.job.run_id}`;
      } else if (!state.liveJobId && !state.abJobId && !state.hammerJobId) {
        chip.hidden = true;
      }
    }
    const next = act.queue || { active: false, items: [] };
    const changed = JSON.stringify(next) !== JSON.stringify(state.runQueue);
    state.runQueue = next;
    if (changed && pageName() === 'run') renderRunQueue();
    const job = act.job;
    if (!job) return;
    if (pageName() === 'run' && (job.mode === 'bench' || job.mode === 'llama-bench')
        && state.liveJobId !== job.job_id) {
      startLive(job, { preserve: Boolean(state.chartRows.length) });
    } else if (pageName() === 'ab' && String(job.run_id || '').startsWith('ab-')
               && state.abJobId !== job.job_id) {
      mountAbLive(job);
    } else if (pageName() === 'load' && job.mode === 'hammer' && state.hammerJobId !== job.job_id) {
      startHammerLive(job);
    }
  } catch { /* server/health unavailable */ }
  finally { busyRequest = false; }
}

function openModal(title, bodyHtml, onSubmit) {
  closeModal();
  const wrap = document.createElement('div');
  wrap.className = 'modal-backdrop';
  wrap.innerHTML = `<div class="card modal-card">
    <div class="card-head"><h2 style="margin:0">${esc(title)}</h2>
      <button class="btn btn-sm" type="button" data-close aria-label="Close">✕</button></div>
    <form id="modal-form">${bodyHtml}
      <div class="modal-actions"><button type="button" class="btn" data-close>Cancel</button>
      <button type="submit" class="btn btn-primary">Save</button></div></form></div>`;
  document.body.appendChild(wrap);
  wrap.addEventListener('click', (e) => {
    if (e.target === wrap || e.target.closest('[data-close]')) closeModal();
  });
  const form = wrap.querySelector('#modal-form');
  form.onsubmit = async (e) => {
    e.preventDefault();
    try { await onSubmit(new FormData(form), wrap); }
    catch (err) { toast(err.message, true); }
  };
  wrap.querySelector('input, select, textarea')?.focus();
  return { wrap, form };
}
function closeModal() { document.querySelector('.modal-backdrop')?.remove(); }
function status(msg) { $('#status-message').textContent = msg; }
function fmtDepth(v) { return v === 0 || v === '0' ? '0' : String(v ?? '—'); }
function badge(text, kind = '') { return `<span class="badge ${kind}">${esc(text)}</span>`; }

async function boot() {
  try {
    [state.options, state.config, state.targets, state.suites, state.uiSettings] = await Promise.all([
      api('/api/options'), api('/api/config'), api('/api/targets'), api('/api/suites'),
      api('/api/ui-settings').catch(() => null)
    ]);
    if (!state.uiSettings?.tables || !Object.keys(state.uiSettings.tables).length) {
      try {
        const local = JSON.parse(localStorage.getItem('pb.ui.settings') || 'null');
        if (local?.tables && Object.keys(local.tables).length) state.uiSettings = local;
      } catch {}
    }
    if (!state.uiSettings?.tables) state.uiSettings = { version: 1, tables: {} };
    state.targets = state.targets.targets || [];
    state.suites = state.suites.suites || [];
    state.defaults = state.config.defaults || state.options.defaults || {};
    $('#status-version').textContent = `perf-bench ${state.options.version ? '0.2' : ''}`;
    $('#status-roots').textContent = `roots: ${(state.config.roots || []).map(r => r.split('/').pop()).join(', ') || '—'}`;
    if (state.config.profiles?.length) state.profiles = state.config.profiles;
    window.addEventListener('hashchange', route);
    route();
    checkAssetsVersion();
    setInterval(checkAssetsVersion, 4000);
    refreshBusy();
    setInterval(refreshBusy, 3000);
  } catch (e) { toast(`Failed to load options: ${e.message}`, true); }
}

// hash navigation loads no files, so after the static files change an open tab
// would keep the old JS/CSS: compare the page fingerprint with the server's and
// offer a reload
async function checkAssetsVersion() {
  if (!ASSETS) return;
  try {
    const health = await api('/api/health');
    if (!health?.assets || health.assets === ASSETS) return;
    if (document.querySelector('.topbar-actions #assets-hint')) return;
    const host = document.querySelector('.topbar-actions');
    if (!host) return;
    const btn = document.createElement('button');
    btn.id = 'assets-hint';
    btn.className = 'btn btn-sm';
    btn.type = 'button';
    btn.textContent = 'UI updated — reload';
    btn.title = 'The web files changed since this page was loaded';
    btn.onclick = () => location.reload();
    host.appendChild(btn);
  } catch { /* health unavailable */ }
}

function setNav(name) {
  document.querySelectorAll('[data-nav]').forEach(a =>
    a.setAttribute('aria-current', a.dataset.nav === name ? 'page' : 'false'));
}

function field(name, label, type = 'text', value = '', extra = '') {
  return `<div class="field"><label for="f-${name}" title="${esc(label)}">${esc(label)}</label>
    <input id="f-${name}" name="${name}" type="${type}" value="${esc(value)}" ${extra}></div>`;
}

function modelSelect(id, name, value, label = 'Model id') {
  const current = value ? `<option value="${esc(value)}" selected>${esc(value)}</option>` : '';
  return `<div class="field"><label for="${id}">${esc(label)}</label>
    <select id="${id}" name="${name}" class="model-select">
      <option value="">Select a model…</option>${current}
      <option value="__custom__">Other model id…</option>
    </select>
    <input id="${id}-custom" class="model-custom" type="text" placeholder="type a model id" hidden></div>`;
}

function setModelOptions(select, models, current) {
  if (!select) return;
  const values = Array.from(new Set([current, ...(models || []).map(m => m.id)].filter(v => v && v !== '__custom__')));
  select.innerHTML = '<option value="">Select a model…</option>' +
    values.map(v => `<option value="${esc(v)}" ${v === current ? 'selected' : ''}>${esc(v)}</option>`).join('') +
    '<option value="__custom__">Other model id…</option>';
  select.value = current || '';
  const custom = document.getElementById(`${select.id}-custom`);
  if (custom) custom.hidden = select.value !== '__custom__';
}

function runForm() {
  const d = state.defaults || state.options?.defaults || {};
  const suites = state.suites || [];
  const selectedTests = new Set(d.tests?.length ? d.tests : ['full']);
  const testBoxes = suites.map(s => `<label class="chip"><input type="checkbox" name="tests" value="${esc(s.name)}" ${selectedTests.has(s.name) ? 'checked' : ''}> ${esc(s.name)}</label>`).join('');
  return `<div class="page-head"><div><h1>Run a benchmark</h1>
    <p>Measure prefill, decode, cache and speculative decoding. Every CLI option is available here; open Advanced for the less common ones.</p></div>
    <div class="row" style="flex:0 0 auto"><button class="btn" id="preview">Preview plan</button>
    <button class="btn" id="add-queue" title="Remember these settings as the next entry of the run queue">Add to Queue</button>
    <button class="btn btn-primary" id="run">Run</button></div></div>
    <div id="form-error" class="card hidden" style="border-color:var(--danger-border);background:var(--danger-soft)"></div>
    <form id="run-form" class="card">
      <div class="card-head"><h2 style="margin:0">Target</h2><span class="muted">models refresh from the selected server</span></div>
      <div class="row form-grid">
        <div class="field"><label for="preset">Preset</label><select id="preset"><option value="">Custom target</option>${state.targets.map(t => `<option value="${esc(t.name)}">${esc(t.name)}</option>`).join('')}</select></div>
        ${field('host', 'Host', 'text', d.host)}
        ${field('port', 'Port', 'number', d.port)}
        ${field('scheme', 'Scheme', 'text', d.scheme)}
        ${field('path_prefix', 'Path prefix', 'text', d.path_prefix)}
      </div>
      <div class="row form-grid">
        ${modelSelect('f-model', 'model', d.model)}
        <div class="field" style="flex:0 0 auto"><label>&nbsp;</label><button class="btn" id="refresh-models" type="button">Refresh models</button></div>
        ${field('api_key_env', 'API key environment variable', 'text', d.api_key_env)}
        ${field('api_key', 'Literal API key (less secure)', 'password', '')}
      </div>
      <div class="card-head" style="margin-top:18px"><h2 style="margin:0">Suites</h2></div>
      <div class="chips" id="suite-chips">${testBoxes}</div>
      <p class="muted" id="suite-help">Select one or more suites. A custom suite path can be added on the command line.</p>
      <div class="card-head" style="margin-top:18px"><h2 style="margin:0">Run settings</h2></div>
      <div class="row form-grid">
        ${field('tag', 'Tag', 'text', d.tag)}
        ${field('repeat', 'Repetitions', 'number', d.repeat, 'min="1"')}
        ${field('timeout', 'Request timeout (s)', 'number', d.timeout, 'min="1"')}
        ${field('gpu', 'GPU probe', 'text', d.gpu)}
        ${field('out', 'Results directory', 'text', d.out || 'results')}
      </div>
      <details><summary>Advanced</summary>
        <div class="row form-grid">
          ${field('depths', 'Context depths', 'text', (d.depths || []).join(','))}
          ${field('pp_sizes', 'Prefill sizes', 'text', (d.pp_sizes || []).join(','))}
          ${field('prompt_tokens', 'Spec-decode prompt tokens', 'number', d.prompt_tokens)}
          ${field('llama_bench', 'llama-bench executable', 'text', d.llama_bench)}
          ${field('gguf', 'GGUF file', 'text', d.gguf)}
          ${field('bench_args', 'Extra args', 'text', d.bench_args)}
        </div>
      </details>
    </form>
    <div class="card" id="queue-card">
      <div class="card-head"><h2 style="margin:0">Run queue <span class="muted" id="queue-count"></span></h2>
        <button class="btn btn-sm" id="clear-queue" type="button">Clear queue</button></div>
      <div id="queue-list"></div>
      <p class="muted" id="queue-hint" style="margin:6px 0 0">Queue is stored on the server (survives a page refresh). Run starts every queued benchmark one after another; with no queued items Run starts the form above.</p>
    </div>
    <div id="plan-panel" class="card hidden"><div class="card-head"><h2 style="margin:0">Resolved plan</h2></div><pre id="plan-out"></pre></div>
    <div id="live-panel" class="card hidden">
      <div class="card-head"><h2 style="margin:0" id="live-title">Running</h2><button class="btn btn-danger" id="cancel">Cancel</button></div>
      <div class="progress"><span id="live-progress"></span></div>
      <p class="muted" id="live-meta"></p>
      <div class="log" id="live-log" aria-live="polite"></div>
      <h3 style="margin-top:14px">Rows</h3>
      <div id="live-rows-table"></div>
      <div id="live-charts" class="live-charts">
        <div class="card-head"><h3 style="margin:0">Performance charts</h3>
          <label class="chart-kind" for="chart-kind">Chart
            <select id="chart-kind">
              <option value="timeline">Timeline (per condition)</option>
              <option value="cumulative">Cumulative average</option>
              <option value="bars">Bars</option>
            </select></label></div>
        <div class="chart-wrap" id="perf-chart"></div>
        <div class="chart-legend" id="perf-chart-legend"></div>
      </div>
    </div>`;
}

const LIVE_ROW_COLS = [
  { key: 'model', label: 'Model', value: r => r.model || '',
    title: r => r.model || '',
    render: r => `<span title="${esc(r.model || '')}">${esc(shortModel(r.model))}</span>` },
  { key: 'phase', label: 'Phase', value: r => r.phase },
  { key: 'depth', label: 'Depth', numeric: true, value: r => r.depth,
    render: r => esc(fmtDepth(r.depth)) },
  { key: 'metric', label: 'Metric', value: r => r.metric },
  { key: 'value', label: 'Value', numeric: true, value: r => r.value,
    render: r => num(r.value) },
  { key: 'started', label: 'Started', value: r => r.started_at || '',
    render: r => esc(formatWhen(r.started_at)), cellClass: 'muted' },
  { key: 'finished', label: 'Finished', value: r => r.finished_at || '',
    render: r => esc(formatWhen(r.finished_at)), cellClass: 'muted' },
  { key: 'detail', label: 'Detail', value: r => r.detail,
    title: r => r.detail || '', render: r => esc(r.detail || ''), cellClass: 'dt-wrap' },
];
const LIVE_ROW_DEFAULTS = ['model', 'phase', 'depth', 'metric', 'value', 'started', 'finished'];

function mountLiveRows() {
  state.liveTable = new DataTable({
    key: 'live-rows', columns: LIVE_ROW_COLS, rows: [],
    defaultColumns: LIVE_ROW_DEFAULTS, minWidth: 760, pageSize: 30,
    emptyText: 'No rows yet.',
    getPrefs: (key, defaults) => {
      const p = tablePrefs(key, defaults);
      if (Array.isArray(p.columns)) {
        p.columns = p.columns.filter(c => c !== 'test');
        if (!p.columns.includes('model')) p.columns = ['model', ...p.columns];
      }
      return p;
    },
    savePrefs: (key, patch) => setTablePrefs(key, patch),
  });
  state.liveTable.mount($('#live-rows-table'));
}

function fmtElapsed(s) {
  return s >= 60 ? `${Math.floor(s / 60)}m ${s % 60}s` : `${s}s`;
}

function updateLiveMeta() {
  const el = $('#live-meta');
  if (!el) return;
  const rows = state.liveTable ? state.liveTable.rows.length : 0;
  const total = state.liveTotal || 0;
  const elapsed = state.liveT0 ? Math.max(0, Math.round((Date.now() - state.liveT0) / 1000)) : 0;
  el.textContent = `stages: ${rows}${total ? ` / ${total}` : ''} | elapsed: ${fmtElapsed(elapsed)}`;
}

function readRunForm() {
  const f = $('#run-form'); const fd = new FormData(f);
  const req = {};
  for (const [k, v] of fd.entries()) {
    if (k === 'tests') continue;
    if (v === '') continue;
    if (['port', 'repeat', 'timeout', 'prompt_tokens'].includes(k)) req[k] = Number(v);
    else if (['targets', 'depths', 'pp_sizes'].includes(k)) req[k] = String(v).split(',').map(x => x.trim()).filter(Boolean);
    else req[k] = v;
  }
  if (req.model === '__custom__') {
    const custom = $('#f-model-custom')?.value.trim();
    if (custom) req.model = custom; else delete req.model;
  }
  req.tests = fd.getAll('tests');
  if (!req.tests.length) req.tests = ['full'];
  return req;
}

async function route() {
  const h = location.hash.replace(/^#\/?/, '') || 'run';
  const parts = h.split('/').map(decodeURIComponent);
  setNav(parts[0]);
  const main = $('#main');
  if (parts[0] === 'run') { resetLiveSession(); main.innerHTML = runForm(); wireRun(); applyRunForm(); renderRunQueue(); loadRunQueue(); reattachLive(); }
  else if (parts[0] === 'load') { loadView(); applyLoadForm(); reattachHammer(); }
  else if (parts[0] === 'history') { await historyView(); }
  else if (parts[0] === 'runs') { await detailView(parts[1], parts.slice(2).join('/')); }
  else if (parts[0] === 'compare') { await compareView(); }
  else if (parts[0] === 'ab') { await abView(); }
  else if (parts[0] === 'targets') { targetsView(); }
  else if (parts[0] === 'suites') { suitesView(); }
  else if (parts[0] === 'settings') { settingsView(); }
  else if (parts[0] === 'about') { aboutView(); }
  else { main.innerHTML = `<div class="card"><h1>Not found</h1><p><a href="#/run">Start a benchmark</a></p></div>`; }
  main.focus();
  applyBusyButtons();
  refreshBusy();
}

function wireRun() {
  $('#run-form').addEventListener('input', queueRunFormSave);
  $('#run-form').addEventListener('change', queueRunFormSave);
  $('#preset').onchange = (e) => {
    const t = state.targets.find(x => x.name === e.target.value);
    if (!t) return;
    const set = (n, v) => { const el = $(`#f-${n}`); if (el && v != null) el.value = v; };
    set('host', t.host); set('port', t.port); set('scheme', t.scheme || 'http');
    set('path_prefix', t.path_prefix || ''); set('api_key_env', t.api_key_env || '');
    setModelOptions($('#f-model'), [], t.model || '');
  };
  $('#f-model').onchange = (e) => {
    const custom = $('#f-model-custom');
    if (custom) custom.hidden = e.target.value !== '__custom__';
    if (e.target.value === '__custom__') custom?.focus();
  };
  $('#refresh-models').onclick = async () => {
    const b = $('#refresh-models'); b.disabled = true; b.textContent = 'Loading…';
    try {
      const params = new URLSearchParams({ host: $('#f-host').value, port: $('#f-port').value,
        scheme: $('#f-scheme').value, path_prefix: $('#f-path_prefix').value,
        api_key_env: $('#f-api_key_env').value });
      const r = await api('/api/models?' + params);
      const current = r.loaded?.id || $('#f-model').value;
      setModelOptions($('#f-model'), r.models || [], current);
      status(r.error || `${r.models.length} model(s) found`);
      if (r.error) toast(r.error, true);
    } catch (e) { toast(e.message, true); }
    b.disabled = false; b.textContent = 'Refresh models';
  };
  $('#preview').onclick = async () => {
    try {
      const plan = await api('/api/plan', { method: 'POST', body: JSON.stringify(readRunForm()) });
      $('#plan-panel').classList.remove('hidden');
      $('#plan-out').textContent = JSON.stringify(plan, null, 2);
    } catch (e) { showFormError(e.message); }
  };
  const chartKind = $('#chart-kind');
  if (chartKind) chartKind.onchange = renderCharts;
  $('#add-queue').onclick = addToQueue;
  $('#clear-queue').onclick = async () => {
    try {
      await api('/api/queue/clear', { method: 'POST', body: '{}' });
      await loadRunQueue();
      renderRunQueue();
    } catch (e) { toast(e.message, true); }
  };
  $('#run').onclick = startRun;
}

function queueItemLabel(item) {
  const bits = [item.model || 'model'];
  if (item.target) bits.push(item.target.replace(/^https?:\/\//, ''));
  const tests = Array.isArray(item.tests) ? item.tests : [];
  if (tests.length && tests.length < 8) bits.push(tests.join(','));
  if (item.tag) bits.push(`tag ${item.tag}`);
  if (item.run_id) bits.push(`run ${item.run_id}`);
  if (item.note && item.note !== item.tag) bits.push(item.note);
  return bits.join(' · ');
}

function queueItemState(item) {
  if (item.state === 'done') {
    const bits = [];
    if (item.decode_tps != null) bits.push(`decode ${num(item.decode_tps)}`);
    if (item.prefill_tps != null) bits.push(`prefill ${num(item.prefill_tps)}`);
    if (item.mtp_acc != null) bits.push(`mtp ${num(item.mtp_acc, 3)}`);
    return `done${bits.length ? ` · ${bits.join(' · ')}` : ''}`;
  }
  if (item.state === 'failed') return `failed${item.error ? ` · ${item.error}` : ''}`;
  return item.state || 'queued';
}

async function loadRunQueue() {
  try {
    const data = await api('/api/queue');
    const next = { active: Boolean(data.active), items: data.items || [] };
    const changed = JSON.stringify(next) !== JSON.stringify(state.runQueue);
    state.runQueue = next;
    if (changed && pageName() === 'run') renderRunQueue();
  } catch { /* queue unavailable */ }
}

function renderRunQueue() {
  const host = $('#queue-list');
  if (!host) return;
  const items = state.runQueue?.items || [];
  const queued = items.filter(i => i.state === 'queued').length;
  const running = items.some(i => i.state === 'running');
  const count = $('#queue-count');
  if (count) {
    const bits = [];
    if (items.length) bits.push(String(items.length));
    if (state.runQueue?.active && (queued || running)) bits.push('armed');
    count.textContent = bits.length ? `· ${bits.join(' · ')}` : '';
  }
  const runBtn = $('#run');
  if (runBtn) runBtn.textContent = queued ? `Run queue (${queued})` : 'Run';
  applyBusyButtons();
  if (!items.length) {
    host.innerHTML = '<p class="muted" style="margin:0">Queue is empty.</p>';
    return;
  }
  host.innerHTML = items.map((item, i) => `
    <div class="queue-row">
      <span class="muted">${i + 1}.</span>
      <span class="queue-label" title="${esc(queueItemLabel(item))}">${esc(queueItemLabel(item))}</span>
      <span class="badge ${item.state === 'failed' ? 'badge-danger' : item.state === 'running' ? 'badge-info' : item.state === 'done' ? 'badge-success' : ''}">${esc(queueItemState(item))}</span>
      ${item.state === 'running' ? '' : `<button class="btn btn-sm" type="button" data-queue-remove="${esc(item.id)}" aria-label="Remove from queue">✕</button>`}
    </div>`).join('');
  host.querySelectorAll('[data-queue-remove]').forEach(btn => {
    btn.onclick = async () => {
      try {
        await api('/api/queue/remove', { method: 'POST',
          body: JSON.stringify({ id: btn.dataset.queueRemove }) });
        await loadRunQueue();
        renderRunQueue();
      } catch (e) { toast(e.message, true); }
    };
  });
}

async function addToQueue() {
  const req = readRunForm();
  if (!req.model) return showFormError('Pick a model first.');
  $('#form-error').classList.add('hidden');
  try {
    await api('/api/queue/add', { method: 'POST', body: JSON.stringify({ run: req }) });
    await loadRunQueue();
    renderRunQueue();
    status(`queued ${req.model} (${state.runQueue.items.length} in queue)`);
  } catch (e) { toast(e.message, true); }
}

async function startRun() {
  $('#form-error').classList.add('hidden');
  try {
    const queued = (state.runQueue.items || []).filter(i => i.state === 'queued');
    if (queued.length) {
      const res = await api('/api/queue/start', { method: 'POST', body: '{}' });
      if (res.started === false) {
        status('queue armed');
        toast('queue armed — it starts when the current job finishes');
        await loadRunQueue();
        renderRunQueue();
        return;
      }
      if (res.job) startLive(res.job);
      await loadRunQueue();
      renderRunQueue();
      status(`queue started: ${res.queue?.items?.length || queued.length} run(s)`);
      return;
    }
    const req = readRunForm();
    if (!req.model) return showFormError('Pick a model first.');
    const res = await api('/api/runs', { method: 'POST', body: JSON.stringify(req) });
    startLive(res);
  } catch (e) { showFormError(e.message); }
}
function showFormError(msg) { const el = $('#form-error'); el.textContent = msg; el.classList.remove('hidden'); }

function inferJobModel(res) {
  const targets = res?.plan?.targets || res?.targets || [];
  return String(targets[0]?.model || res?.plan?.model || $('#f-model')?.value || '').trim();
}

function resetLiveSession() {
  state.chartRows = [];
  state.chartSeen = new Set();
  state.liveModel = '';
  state.liveTable = null;
  const host = $('#perf-chart');
  if (host) host.innerHTML = '';
  const legend = $('#perf-chart-legend');
  if (legend) legend.innerHTML = '';
}

function startLive(res, opts = {}) {
  if (state.liveJobId === res.job_id && state.job?.job_id === res.job_id
      && state.es && state.es.readyState !== 2) return;
  const preserve = Boolean(opts.preserve);
  if (!preserve) resetLiveSession();
  state.job = res;
  state.liveJobId = res.job_id;
  state.liveModel = inferJobModel(res);
  state.busy = true;
  applyBusyButtons();
  $('#active-job').hidden = false;
  $('#active-job').textContent = `running ${res.run_id}`;
  $('#live-panel').classList.remove('hidden');
  $('#live-title').textContent = `Running ${res.run_id}`;
  $('#live-log').textContent = '';
  if (!preserve || !state.liveTable) mountLiveRows();
  $('#live-progress').style.width = '0%';
  state.liveTotal = 0;
  // a re-attached job keeps its original start time
  state.liveT0 = res.created_at ? Date.parse(res.created_at) : Date.now();
  clearInterval(state.liveTicker);
  state.liveTicker = setInterval(updateLiveMeta, 1000);
  updateLiveMeta();
  $('#connection').textContent = 'live';
  $('#cancel').onclick = async () => {
    try { await api(`/api/jobs/${res.job_id}/cancel`, { method: 'POST' }); status('cancelling…'); }
    catch (e) { toast(e.message, true); }
  };
  if (state.es) state.es.close();
  const es = new EventSource(`/api/jobs/${res.job_id}/events`);
  state.es = es;
  es.addEventListener('log', ev => appendLog(JSON.parse(ev.data).message));
  es.addEventListener('row', ev => appendRow(JSON.parse(ev.data).row));
  es.addEventListener('progress', ev => {
    const d = JSON.parse(ev.data);
    state.liveTotal = d.cases_total || state.liveTotal || 0;
    const done = d.cases_done ?? d.rows ?? 0;
    const pct = state.liveTotal
      ? Math.min(100, (done / state.liveTotal) * 100)
      : Math.min(95, done * 4);
    $('#live-progress').style.width = `${pct}%`;
    updateLiveMeta();
  });
  es.addEventListener('status', ev => { const d = JSON.parse(ev.data); status(d.status); });
  es.addEventListener('done', ev => {
    const d = JSON.parse(ev.data);
    finishLive(d.status, d.rows);
    es.close();
    refreshBusy();
    loadRunQueue();
  });
  es.addEventListener('error', ev => {
    let msg = 'job failed'; try { msg = JSON.parse(ev.data).message || msg; } catch {}
    finishLive('failed'); toast(msg, true); es.close();
  });
  es.onerror = () => { $('#connection').textContent = 'reconnecting'; };
}
function appendLog(line) { const el = $('#live-log'); el.textContent += `${line}\n`; el.scrollTop = el.scrollHeight; }
function rowKey(r) {
  return [r.run_id, r.model, r.test, r.phase, r.depth, r.metric, r.repeat,
    r.started_at, r.finished_at, r.value, r.first_token_s].join('|');
}

function appendRow(r) {
  const row = { ...r, model: r.model || state.liveModel || '' };
  if (!state.chartSeen) state.chartSeen = new Set();
  const key = rowKey(row);
  if (state.chartSeen.has(key)) return;
  state.chartSeen.add(key);
  state.chartRows.push(row);
  if (!state.liveTable) mountLiveRows();
  if (state.liveTable) {
    state.liveTable.rows.push(row);
    state.liveTable.renderBody();
  }
  updateLiveMeta();
  renderCharts();
}

function finishLive(statusText, rows) {
  clearInterval(state.liveTicker);
  state.liveJobId = null;
  $('#live-progress').style.width = '100%';
  $('#connection').textContent = 'idle';
  $('#active-job').hidden = true;
  $('#live-title').textContent = `${statusText}${rows != null ? ` · ${rows} rows` : ''}`;
  updateLiveMeta();
  renderCharts();
  status(statusText);
  state.busy = false;
  applyBusyButtons();
  setTimeout(refreshBusy, 300);
}

function chartModelName(model) {
  return shortModel(model || 'model');
}

function chartRowTime(r, index, origin) {
  const raw = r.finished_at || r.started_at || '';
  const t = raw ? Date.parse(raw) : NaN;
  return Number.isFinite(t) ? (t - origin) / 1000 : index + 1;
}

function seriesAvg(points) {
  let sum = 0;
  return points.map((p, i) => { sum += p[1]; return [p[0], sum / (i + 1)]; });
}

function renderLegend(host, items) {
  if (!host) return;
  host.innerHTML = items.map(it => {
    if (it.dash !== undefined) {
      return `<span class="chart-legend-item"><svg width="26" height="8" aria-hidden="true"><line x1="0" y1="4" x2="26" y2="4" stroke="${it.color}" stroke-width="2"${it.dash ? ` stroke-dasharray="${it.dash}"` : ''}/></svg>${esc(it.label)}</span>`;
    }
    return `<span class="chart-legend-item"><span class="chart-swatch" style="background:${it.color}"></span>${esc(it.label)}</span>`;
  }).join('');
}

function renderCharts() {
  const host = $('#perf-chart');
  const legendHost = $('#perf-chart-legend');
  if (!host) return;
  const rows = (state.chartRows || []).filter(r => r && r.metric);
  const kind = ($('#chart-kind') && $('#chart-kind').value) || 'timeline';
  renderChartInto(host, legendHost, rows, kind);
}

// Shared SVG renderer for the live Run charts, run detail and comparison.
function conditionSortKey(r) {
  const phase = String(r.phase || '');
  const order = { health: 0, prefill: 1, decode: 2, 'decode-warm': 2, 'prefill-cold': 1,
    'cache-cold-fill': 3, 'cache-hit': 4, parse: 9 };
  return [order[phase] != null ? order[phase] : 5, phase,
    Number(r.depth) || 0, String(r.test || '')];
}

function conditionLabel(r) {
  const test = String(r.test || '');
  const phase = String(r.phase || '');
  const bits = [];
  if (test) bits.push(test.includes('/') ? test.split('/')[0] : test);
  if (phase && phase !== bits[0]) bits.push(phase);
  if (r.depth) bits.push(String(r.depth));
  return bits.join(' ') || 'measurement';
}

function seriesLabel(r, includeModel) {
  const test = String(r.test || '');
  const phase = String(r.phase || '');
  let core;
  if (!test) core = phase || 'measurement';
  else if (phase && !test.split('/').includes(phase)) core = `${test} · ${phase}`;
  else core = test;
  return includeModel ? `${chartModelName(r.model)} · ${core}` : core;
}

function depthTick(v) {
  const n = Number(v);
  if (!Number.isFinite(n)) return String(v);
  if (n >= 1000000) return `${Math.round(n / 10000) / 100}M`;
  if (n >= 1000) return `${Math.round(n / 100) / 10}k`;
  return String(Math.round(n));
}

function metricValue(r, mk) {
  if (mk === 'decode' && r.metric === 'decode_tps') return Number(r.value);
  if (mk === 'prefill' && r.metric === 'prefill_tps') return Number(r.value);
  if (mk === 'ttft' && r.metric === 'decode_tps' && r.first_token_s != null) return Number(r.first_token_s);
  if (mk === 'cache' && r.metric === 'cache_hit_tps') return Number(r.value);
  return null;
}

// Shared SVG renderer for live Run charts, run detail and comparison.
// Line charts use context/depth as the x axis whenever several depths exist,
// so speed-vs-context decay is visible directly; otherwise they use ordered
// measurement conditions. Throughput and first-token latency are separate charts
// with their own single y axis (never mixed on one scale).
function renderChartInto(host, legendHost, rawRows, kind = 'timeline', fallbackModel = '') {
  if (!host) return;
  const chartWidth = Math.max(360, Math.round(host.clientWidth
    || (host.parentElement && host.parentElement.clientWidth) || 960));
  const rows = (rawRows || []).filter(r => r && r.metric)
    .map(r => ({ ...r, model: r.model || fallbackModel || 'model' }));
  if (!rows.length) {
    host.innerHTML = '<p class="muted" style="margin:8px 0">Waiting for measurements…</p>';
    if (legendHost) legendHost.innerHTML = '';
    return;
  }
  const models = [];
  for (const r of rows) if (!models.includes(r.model)) models.push(r.model);
  const single = models.length === 1;
  const metricLabel = { decode: 'decode tok/s', prefill: 'prefill tok/s', ttft: 'first token (s)', cache: 'cache hit tok/s' };
  const fmtVal = (metric, v) => metric === 'ttft' ? `${num(v, 2)} s` : `${num(v, 1)} tok/s`;

  const measured = rows.filter(r => metricValue(r, 'decode') != null || metricValue(r, 'prefill') != null);
  const depths = [...new Set(measured.map(r => Number(r.depth) || 0).filter(d => d > 0))].sort((a, b) => a - b);
  const useDepth = depths.length >= 2;
  const conditionMap = new Map();
  for (const r of rows) {
    const k = `${r.test || ''}|${r.phase || ''}|${r.depth || 0}`;
    if (!conditionMap.has(k)) conditionMap.set(k, { key: k, row: r, label: conditionLabel(r) });
  }
  const conditions = [...conditionMap.values()].sort((a, b) => {
    const ka = conditionSortKey(a.row), kb = conditionSortKey(b.row);
    for (let i = 0; i < ka.length; i++) {
      if (ka[i] < kb[i]) return -1;
      if (ka[i] > kb[i]) return 1;
    }
    return 0;
  });
  const condIndex = new Map(conditions.map((c, i) => [c.key, i]));
  const xOf = r => useDepth ? (Number(r.depth) || 0) : (condIndex.get(`${r.test || ''}|${r.phase || ''}|${r.depth || 0}`) || 0);
  const xMax = useDepth ? Math.max(1, ...depths)
    : Math.max(1, conditions.length - 1);
  const xTicks = useDepth ? (depths.length <= 10 ? depths : niceTicks(xMax, 6)) : conditions.map((_, i) => i);
  const xFormat = useDepth ? v => depthTick(v)
    : v => conditions[Math.min(conditions.length - 1, Math.max(0, Math.round(v)))]?.label || '';

  // One series per model + test/phase scenario, averaged at each x position.
  const groups = new Map();
  for (const r of rows) {
    const gkey = `${r.model || 'model'}|${r.test || ''}|${r.phase || ''}`;
    if (!groups.has(gkey)) groups.set(gkey, { key: gkey, model: r.model, row: r, rows: [] });
    groups.get(gkey).rows.push(r);
  }
  const groupOrder = [...groups.values()].sort((a, b) => {
    const ka = conditionSortKey(a.row), kb = conditionSortKey(b.row);
    for (let i = 0; i < ka.length; i++) {
      if (ka[i] < kb[i]) return -1;
      if (ka[i] > kb[i]) return 1;
    }
    return String(a.model).localeCompare(String(b.model));
  });
  const modelIndex = m => Math.max(0, models.indexOf(m));
  const groupIndex = g => Math.max(0, groupOrder.findIndex(x => x.key === g.key));
  const dashByMetric = { decode: '', prefill: '6 4', ttft: '', cache: '10 4 2 4' };
  const colorForGroup = (g, mk) => {
    if (!single) return PALETTE[modelIndex(g.model) % PALETTE.length];
    return PALETTE[groupIndex(g) % PALETTE.length];
  };

  function groupSeries(mk) {
    const out = [];
    for (const g of groupOrder) {
      const buckets = new Map();
      for (const r of g.rows) {
        const val = metricValue(r, mk);
        if (val == null || !Number.isFinite(val) || val < 0) continue;
        if ((mk === 'decode' || mk === 'prefill' || mk === 'cache') && val <= 0) continue;
        const x = xOf(r);
        if (!buckets.has(x)) buckets.set(x, { sum: 0, n: 0 });
        const b = buckets.get(x);
        b.sum += val; b.n += 1;
      }
      if (!buckets.size) continue;
      const pts = [...buckets.entries()].map(([x, b]) => [x, b.sum / b.n]).sort((a, b) => a[0] - b[0]);
      const color = colorForGroup(g, mk);
      const dash = !single ? dashByMetric[mk] : (mk === 'prefill' ? '6 4' : '');
      out.push({ name: seriesLabel(g.row, !single), color, dash, points: pts,
        metric: mk, model: g.model, group: g.key });
    }
    return out;
  }

  if (kind === 'bars') {
    const buildBars = metricKeys => {
      const byModel = new Map(models.map(m => [m, []]));
      for (const mk of metricKeys) {
        for (const s of groupSeries(mk)) {
          const avg = s.points.reduce((a, p) => a + p[1], 0) / s.points.length;
          byModel.get(s.model).push({ mk, avg });
        }
      }
      const groupsOut = [];
      for (const mk of metricKeys) {
        const bars = [];
        for (const m of models) {
          const vals = byModel.get(m).filter(x => x.mk === mk).map(x => x.avg);
          if (!vals.length) continue;
          const avg = vals.reduce((a, b) => a + b, 0) / vals.length;
          const color = single
            ? (mk === 'decode' ? '#2563eb' : mk === 'prefill' ? '#059669' : '#d97706')
            : PALETTE[modelIndex(m) % PALETTE.length];
          bars.push({ name: chartModelName(m), value: avg, color,
            tip: `${chartModelName(m)} · ${metricLabel[mk]}: ${fmtVal(mk, avg)}` });
        }
        if (bars.length) groupsOut.push({ label: metricLabel[mk], bars });
      }
      return groupsOut;
    };
    const throughput = buildBars(['decode', 'prefill']);
    const latency = buildBars(['ttft']);
    const parts = [];
    let maxThroughput = 1;
    for (const g of throughput) for (const b of g.bars) maxThroughput = Math.max(maxThroughput, b.value);
    if (throughput.length) {
      parts.push('<div class="chart-section-title">Throughput (mean per model, tok/s)</div>');
      parts.push(barChartSvg({ groups: throughput, width: chartWidth, height: 240,
        yMax: maxThroughput * 1.15, yTicks: niceTicks(maxThroughput * 1.15, 5),
        yFormat: v => num(v, 0), title: 'throughput bars by model' }));
    }
    if (latency.length) {
      let maxLat = 1;
      for (const g of latency) for (const b of g.bars) maxLat = Math.max(maxLat, b.value);
      parts.push('<div class="chart-section-title">First-token latency (mean per model, s)</div>');
      parts.push(barChartSvg({ groups: latency, width: chartWidth, height: 200,
        yMax: maxLat * 1.15, yTicks: niceTicks(maxLat * 1.15, 5),
        yFormat: v => num(v, 2), title: 'latency bars by model' }));
    }
    host.innerHTML = parts.length ? parts.join('') : '<p class="muted" style="margin:8px 0">No throughput or latency measurements yet.</p>';
    renderLegend(legendHost, models.map(m => ({ color: single
      ? (models.length === 1 ? '#2563eb' : PALETTE[modelIndex(m) % PALETTE.length])
      : PALETTE[modelIndex(m) % PALETTE.length], label: chartModelName(m) })));
    return;
  }

  const cumulative = kind === 'cumulative';
  const prep = list => list.map(s => ({ ...s, points: cumulative ? seriesAvg(s.points) : s.points }));
  const throughputSeries = prep([...groupSeries('decode'), ...groupSeries('prefill')]);
  const latencySeries = prep(groupSeries('ttft'));
  const allSeries = [...throughputSeries, ...latencySeries];
  if (!allSeries.length) {
    host.innerHTML = '<p class="muted" style="margin:8px 0">No chartable measurements yet.</p>';
    renderLegend(legendHost, []);
    return;
  }
  let yTok = 1, yLat = 1;
  for (const s of throughputSeries) for (const p of s.points) yTok = Math.max(yTok, p[1]);
  for (const s of latencySeries) for (const p of s.points) yLat = Math.max(yLat, p[1]);
  yTok *= 1.15; yLat *= 1.15;
  const suffix = cumulative ? ' · running average' : '';
  const xName = useDepth ? 'context / prompt tokens' : 'measurement condition';
  host.innerHTML = '';

  const throughputHost = document.createElement('div');
  throughputHost.className = 'chart-wrap chart-part';
  const title1 = document.createElement('div');
  title1.className = 'chart-section-title';
  title1.textContent = `Throughput · tok/s vs ${xName}${suffix}`;
  host.appendChild(title1);
  host.appendChild(throughputHost);
  if (throughputSeries.length) {
    throughputHost.innerHTML = lineChartSvg({
      series: throughputSeries, xMax, xTicks, xFormat, width: chartWidth, height: 280,
      yMax: yTok, yTicks: niceTicks(yTok, 5), yFormat: v => num(v, 0),
      leftLabel: 'tok/s',
    });
    attachLineHover(throughputHost, { series: throughputSeries, xMax, width: chartWidth,
      formatX: v => useDepth ? `context ${Math.round(v)} tokens` : xFormat(v),
      formatValue: (s, v) => fmtVal(s.metric, v) });
  } else {
    throughputHost.innerHTML = '<p class="muted">No throughput measurements yet.</p>';
  }

  const latencyHost = document.createElement('div');
  latencyHost.className = 'chart-wrap chart-part';
  const title2 = document.createElement('div');
  title2.className = 'chart-section-title';
  title2.textContent = `First-token latency · seconds vs ${xName}${suffix}`;
  host.appendChild(title2);
  host.appendChild(latencyHost);
  if (latencySeries.length) {
    latencyHost.innerHTML = lineChartSvg({
      series: latencySeries, xMax, xTicks, xFormat, width: chartWidth, height: 220,
      yMax: yLat, yTicks: niceTicks(yLat, 5), yFormat: v => num(v, 2),
      leftLabel: 'first token (s)',
    });
    attachLineHover(latencyHost, { series: latencySeries, xMax, width: chartWidth,
      formatX: v => useDepth ? `context ${Math.round(v)} tokens` : xFormat(v),
      formatValue: (s, v) => fmtVal(s.metric, v) });
  } else {
    latencyHost.innerHTML = '<p class="muted">No first-token latency measurements yet.</p>';
  }
  renderLegend(legendHost, allSeries.map(s => ({ color: s.color, dash: s.dash, label: s.name })));
}

// after a refresh (or navigating back) re-attach to a job still running on
// the server; the events endpoint replays the buffer, so log/rows/progress
// are fully restored
async function reattachLive() {
  try {
    const jobs = (await api('/api/jobs')).jobs || [];
    const job = jobs.find(j => (j.status === 'queued' || j.status === 'running')
      && (j.mode === 'bench' || j.mode === 'llama-bench'));
    if (job) startLive(job);
  } catch { /* job list unavailable */ }
}

const HISTORY_COLUMNS = [
  { key: 'select', label: '', always: true, filter: false, sortable: false,
    render: r => `<input type="checkbox" class="cmp" data-id="${esc(r.root)}/${esc(r.run_id)}">` },
  { key: 'run', label: 'Run', value: r => r.run_id,
    render: r => `<a href="#/runs/${encodeURIComponent(r.root)}/${encodeURIComponent(r.run_id)}">${esc(r.run_id)}</a>` },
  { key: 'root', label: 'Root', value: r => r.root, render: r => esc(r.root), cellClass: 'muted' },
  { key: 'when', label: 'When', value: r => formatWhen(r.ts), render: r => esc(formatWhen(r.ts)), cellClass: 'muted' },
  { key: 'tag', label: 'Tag', value: r => r.tag || '—', render: r => esc(r.tag || '—') },
  { key: 'model', label: 'Model', value: r => shortModel(r.model),
    title: r => r.model || '',
    render: r => `<span title="${esc(r.model || '')}">${esc(shortModel(r.model))}</span>` },
  { key: 'status', label: 'Status', value: r => r.status === 'legacy' ? 'historical' : r.status,
    render: r => {
      const status = r.status === 'legacy' ? 'historical' : r.status;
      const kind = r.status === 'completed' ? 'badge-success'
        : (r.status === 'partial' || r.status === 'legacy') ? 'badge-warning' : '';
      return badge(status, kind);
    } },
  { key: 'decode', label: 'Decode tok/s', numeric: true, value: r => r.metrics?.decode_tps ?? null,
    render: r => num(r.metrics?.decode_tps) },
  { key: 'prefill', label: 'Prefill tok/s', numeric: true, value: r => r.metrics?.prefill_tps ?? null,
    render: r => num(r.metrics?.prefill_tps) },
  { key: 'mtp', label: 'MTP acc', numeric: true, value: r => r.metrics?.mtp_acc ?? null,
    render: r => num(r.metrics?.mtp_acc, 3) },
];

async function historyView() {
  const main = $('#main');
  main.innerHTML = `<div class="page-head"><div><h1>History</h1><p>Read-only view over every configured results root, including nested experiment directories.</p></div></div>
    <div class="card">
      <div class="row history-toolbar">
        <div class="field"><label for="h-q">Search</label><input id="h-q" placeholder="run id, tag, model, engine"></div>
        <div class="field"><label for="h-status">Status</label><select id="h-status"><option value="">all</option><option>completed</option><option>partial</option><option>cancelled</option><option value="legacy">historical</option></select></div>
        <div class="field" style="flex:0 0 auto"><label>&nbsp;</label><button class="btn" id="h-refresh">Refresh</button></div>
      </div>
      <div id="history-warnings"></div>
      <div id="history-table"></div>
    </div>`;
  const load = async () => {
    const p = new URLSearchParams({ limit: '500' });
    if ($('#h-q').value) p.set('q', $('#h-q').value);
    if ($('#h-status').value) p.set('status', $('#h-status').value);
    const r = await api('/api/runs?' + p);
    $('#history-warnings').innerHTML = (r.warnings || []).map(w => `<div class="card" style="border-color:var(--warning-border);background:var(--warning-soft)">Skipped ${esc(w.path)}: ${esc(w.reason)}</div>`).join('');
    new DataTable({
      key: 'history', columns: HISTORY_COLUMNS, rows: r.runs || [],
      minWidth: 900, pageSize: 30, emptyText: 'No runs yet. Start a benchmark.',
      getPrefs: (key, defaults) => tablePrefs(key, defaults),
      savePrefs: (key, patch) => setTablePrefs(key, patch),
    }).mount($('#history-table'));
    status(`${r.total} run(s)`);
  };
  $('#h-refresh').onclick = load;
  $('#h-q').onkeydown = e => { if (e.key === 'Enter') load(); };
  await load();
}

const DETAIL_TIME_COL = {
  key: 'when', label: 'When', value: r => formatWhen(r.when),
  render: r => esc(formatWhen(r.when)), cellClass: 'muted',
};
const DETAIL_MODEL_COL = {
  key: 'model', label: 'Model', value: r => r.model || '',
  title: r => r.model || '',
  render: r => `<span title="${esc(r.model || '')}">${esc(shortModel(r.model))}</span>`,
};
const DETAIL_METRIC_COLS = [
  DETAIL_TIME_COL,
  DETAIL_MODEL_COL,
  { key: 'test', label: 'Test', value: r => r.test },
  { key: 'phase', label: 'Phase', value: r => r.phase },
  { key: 'depth', label: 'Depth', numeric: true, value: r => r.depth },
  { key: 'metric', label: 'Metric', value: r => r.metric },
  { key: 'variant', label: 'Variant', value: r => r.variant },
  { key: 'median', label: 'Median', numeric: true, value: r => r.median, render: r => num(r.median) },
  { key: 'min', label: 'Min', numeric: true, value: r => r.min, render: r => num(r.min) },
  { key: 'max', label: 'Max', numeric: true, value: r => r.max, render: r => num(r.max) },
  { key: 'spread', label: 'Spread', numeric: true, value: r => r.spread, render: r => `${num(r.spread)}%` },
  { key: 'n', label: 'N', numeric: true, value: r => r.n },
];
const DETAIL_ATTR_ORDER = [
  'first_token_s', 'total_s', 'completion', 'elapsed', 'prompt_tokens', 'cache_n',
  'target', 'src', 'spread', 'round', 'health_s', 'code', 'error', 'cache_bust',
  'draft_tokens', 'draft_per_out', 'acc_per_out', 'mean_draft_len', 'reps', 'gen',
  'calibrated', 'prefix_tokens', 'speedup_vs_cold', 'hits', 'slots', 'draft',
  'max-n', 'batch', 'ubatch', 'ftype', 'model', 'models',
];
const DETAIL_ROW_COLS = [
  DETAIL_TIME_COL,
  DETAIL_MODEL_COL,
  { key: 'test', label: 'Test', value: r => r.test },
  { key: 'phase', label: 'Phase', value: r => r.phase },
  { key: 'metric', label: 'Metric', value: r => r.metric },
  { key: 'value', label: 'Value', numeric: true, value: r => r.value, render: r => num(r.value) },
  { key: 'detail', label: 'Detail', value: r => r.detail, cellClass: 'dt-wrap', title: r => r.detail },
];

function detailAttrColumns(rows) {
  const seen = new Map();
  for (const r of rows) {
    for (const [k, v] of Object.entries(r.detail_attrs || {})) {
      if (!seen.has(k)) seen.set(k, []);
      seen.get(k).push(String(v));
    }
  }
  const keys = [...seen.keys()].sort((a, b) => {
    const ia = DETAIL_ATTR_ORDER.indexOf(a), ib = DETAIL_ATTR_ORDER.indexOf(b);
    if (ia >= 0 || ib >= 0) return (ia < 0 ? 999 : ia) - (ib < 0 ? 999 : ib);
    return a.localeCompare(b);
  });
  return keys.map(k => {
    const vals = seen.get(k) || [];
    const numeric = vals.length > 0 && vals.every(v => /^-?\d+(?:\.\d+)?$/.test(v));
    const long = k === 'models' || k === 'error';
    return {
      key: `attr:${k}`, label: k === 'model' ? 'detail.model' : k,
      numeric, value: r => r.detail_attrs?.[k] ?? '',
      title: r => r.detail_attrs?.[k] ?? '',
      render: r => esc(r.detail_attrs?.[k] ?? ''),
      cellClass: long ? 'dt-wrap' : '',
    };
  });
}

async function detailView(root, id) {
  const main = $('#main');
  try {
    const e = await api(`/api/runs/${encodeURIComponent(root)}/${encodeURIComponent(id)}`);
    const metrics = e.metrics || {};
    e.rows_preview = (e.rows_preview || []).map(r => {
      const idx = (r.detail || '').indexOf(' model=');
      if (idx < 0) return r;
      const shown = shortModel(r.detail.slice(idx + 7)).split(' ').slice(0, 2).join(' ');
      return { ...r, detail: r.detail.slice(0, idx) + ' model=' + shown };
    });
    const runWhen = e.ts || e.started_at || e.finished_at || '';
    const runModel = e.model || '';
    const metricRows = (e.pivot || []).flatMap(k => (k.cells || []).filter(c => c.n).map(c => ({
      when: runWhen, model: runModel,
      test: k.test, phase: k.phase, depth: k.depth, metric: k.metric,
      variant: c.label, median: c.median, min: c.min, max: c.max,
      spread: c.spread_pct, n: c.n,
    })));
    const rawRows = (e.rows_preview || []).map(r => ({
      when: r.started_at || r.finished_at || runWhen,
      model: r.model || runModel,
      test: r.test, phase: r.phase, metric: r.metric, value: r.value, detail: r.detail,
      detail_attrs: parseDetailAttrs(r.detail),
    }));
    let chartRows = e.rows_preview || [];
    try {
      const full = await api(`/api/runs/${encodeURIComponent(root)}/${encodeURIComponent(id)}/rows?limit=5000`);
      if (full && Array.isArray(full.rows) && full.rows.length) chartRows = full.rows;
    } catch { /* fall back to the preview rows */ }
    main.innerHTML = `<div class="page-head"><div><h1>${esc(e.run_id)} ${e.tag ? `· ${esc(e.tag)}` : ''}</h1>
      <p>${esc(e.target || '—')} · <span title="${esc(e.model || '')}">${esc(shortModel(e.model))}</span> · ${esc(e.engine || 'no engine identity')}</p></div>
      <div class="row" style="flex:0 0 auto"><a class="btn" href="/api/runs/${encodeURIComponent(root)}/${encodeURIComponent(id)}/export?format=csv">CSV</a>
      <a class="btn" href="/api/runs/${encodeURIComponent(root)}/${encodeURIComponent(id)}/export?format=json">JSON</a>
      <a class="btn" href="#/history">Back</a></div></div>
      <div class="grid-3">${['prefill_tps','decode_tps','mtp_acc'].map(k => `<div class="metric"><span>${esc(k)}</span><b>${num(metrics[k], k === 'mtp_acc' ? 3 : 1)}</b></div>`).join('')}</div>
      <div class="card"><div class="card-head"><h2 style="margin:0">Performance charts</h2>
        <label class="chart-kind" for="detail-chart-kind">Chart
          <select id="detail-chart-kind">
            <option value="timeline">Timeline (per condition)</option>
            <option value="cumulative">Cumulative average</option>
            <option value="bars">Bars</option>
          </select></label></div>
        <div class="chart-wrap" id="detail-chart"></div>
        <div class="chart-legend" id="detail-chart-legend"></div></div>
      <div class="card"><div class="card-head"><h2 style="margin:0">Metrics</h2>${badge(e.status, e.status === 'completed' ? 'badge-success' : 'badge-warning')}</div>
        <div id="detail-metrics-table"></div></div>
      <div class="card"><div class="card-head"><h2 style="margin:0">Raw rows (first 50)</h2></div>
        <div id="detail-rows-table"></div></div>`;
    new DataTable({
      key: 'detail-metrics-v2', columns: DETAIL_METRIC_COLS, rows: metricRows,
      minWidth: 900, pageSize: 30, emptyText: 'No metric rows.',
      getPrefs: (key, defaults) => tablePrefs(key, defaults),
      savePrefs: (key, patch) => setTablePrefs(key, patch),
    }).mount($('#detail-metrics-table'));
    const detailCols = [...DETAIL_ROW_COLS.slice(0, -1),
      ...detailAttrColumns(rawRows), DETAIL_ROW_COLS[DETAIL_ROW_COLS.length - 1]];
    new DataTable({
      key: 'detail-rows-v2', columns: detailCols, rows: rawRows,
      minWidth: 900, pageSize: 30, emptyText: 'No raw rows.',
      getPrefs: (key, defaults) => tablePrefs(key, defaults),
      savePrefs: (key, patch) => setTablePrefs(key, patch),
    }).mount($('#detail-rows-table'));
    const detailDraw = () => renderChartInto($('#detail-chart'), $('#detail-chart-legend'),
      chartRows, ($('#detail-chart-kind') && $('#detail-chart-kind').value) || 'timeline', e.model || '');
    const detailKind = $('#detail-chart-kind');
    if (detailKind) detailKind.onchange = detailDraw;
    detailDraw();
  } catch (err) { main.innerHTML = `<div class="card"><h1>Run not found</h1><p>${esc(err.message)}</p><p><a href="#/history">Back to history</a></p></div>`; }
}

const COMPARE_BASE = [
  {key: 'test', label: 'Test'},
  {key: 'phase', label: 'Phase'},
  {key: 'depth', label: 'Depth'},
  {key: 'metric', label: 'Metric'},
];

function compareKeyLabel(k) {
  const test = String(k.test || '');
  const suite = test.includes('/') ? test.split('/')[0] : test;
  const phase = String(k.phase || '');
  const bits = [];
  if (suite) bits.push(suite);
  if (phase && phase !== suite) bits.push(phase);
  if (k.depth) bits.push(String(k.depth));
  return bits.join(' ') || String(k.metric || '');
}

function renderCompareCharts(result) {
  const card = $('#compare-charts');
  if (!card) return;
  const keys = result.keys || [];
  const labels = result.labels || [];
  const metrics = [...new Set(keys.map(k => k.metric).filter(Boolean))];
  if (!metrics.length || !labels.length) { card.hidden = true; return; }
  card.hidden = false;
  const metricSel = $('#cmp-chart-metric');
  const kindSel = $('#cmp-chart-kind');
  const preferred = ['decode_tps', 'prefill_tps', 'mtp_acc', 'cache_hit_tps', 'first_token_s', 'health_ok'];
  const keep = metricSel.value;
  const options = [...new Set([...preferred.filter(m => metrics.includes(m)), ...metrics])];
  const prev = options.includes(keep) ? keep : (options[0] || '');
  metricSel.innerHTML = options.map(m => `<option value="${esc(m)}"${m === prev ? ' selected' : ''}>${esc(m)}</option>`).join('');
  metricSel.value = prev;
  const draw = () => {
    const host = $('#cmp-chart');
    const legendHost = $('#cmp-chart-legend');
    if (!host) return;
    const metric = metricSel.value;
    const kind = kindSel.value || 'bars';
    const picked = keys.filter(k => k.metric === metric);
    if (!picked.length) {
      host.innerHTML = '<p class="muted" style="margin:8px 0">No values for this metric.</p>';
      if (legendHost) legendHost.innerHTML = '';
      return;
    }
    const chartWidth = Math.max(360, Math.round(host.clientWidth
      || (host.parentElement && host.parentElement.clientWidth) || 960));
    if (kind === 'lines') {
      const ordered = [...picked].sort((a, b) => (Number(a.depth) - Number(b.depth))
        || String(a.phase || '').localeCompare(String(b.phase || ''))
        || String(a.test || '').localeCompare(String(b.test || '')));
      const depths = [...new Set(ordered.map(k => Number(k.depth) || 0).filter(d => d > 0))].sort((a, b) => a - b);
      const useDepth = depths.length >= 2;
      const xOfKey = k => useDepth ? (Number(k.depth) || 0)
        : (ordered.indexOf(k));
      const testGroups = [...new Set(ordered.map(k => `${k.test || ''}|${k.phase || ''}`))];
      const series = [];
      labels.forEach((lab, li) => {
        testGroups.forEach((tg, ti) => {
          const pts = [];
          for (const k of ordered) {
            if (`${k.test || ''}|${k.phase || ''}` !== tg) continue;
            const c = (k.cells || [])[li];
            if (c && c.median != null && Number.isFinite(Number(c.median))) pts.push([xOfKey(k), Number(c.median)]);
          }
          if (!pts.length) return;
          pts.sort((a, b) => a[0] - b[0]);
          const first = ordered.find(k => `${k.test || ''}|${k.phase || ''}` === tg) || {};
          const extra = testGroups.length > 1 ? ` · ${compareKeyLabel({ ...first, depth: 0 })}` : '';
          const dash = testGroups.length > 1 ? ['', '6 4', '2 4', '10 4 2 4'][ti % 4] : '';
          series.push({ name: `${shortLabel(lab)}${extra}`, label: lab,
            color: PALETTE[li % PALETTE.length], dash, points: pts });
        });
      });
      if (!series.length) {
        host.innerHTML = '<p class="muted" style="margin:8px 0">No values for this metric.</p>';
        return;
      }
      let yMax = 1;
      for (const s of series) for (const p of s.points) yMax = Math.max(yMax, p[1]);
      yMax *= 1.15;
      const xMax = useDepth ? Math.max(1, ...depths) : Math.max(1, ordered.length - 1);
      const xTicks = useDepth
        ? (depths.length <= 10 ? depths : niceTicks(xMax, 6))
        : (ordered.length <= 12 ? ordered.map((_, i) => i) : niceTicks(xMax, 6));
      const xFormat = useDepth ? v => depthTick(v)
        : v => compareKeyLabel(ordered[Math.min(ordered.length - 1, Math.max(0, Math.round(v)))] || {});
      host.dataset.rightAxis = '0';
      host.innerHTML = lineChartSvg({
        series, xMax, xTicks, xFormat,
        yMax, yTicks: niceTicks(yMax, 5), yFormat: v => num(v, 1),
        leftLabel: useDepth ? `${metric} vs context tokens` : metric,
        width: chartWidth, height: 320,
      });
      renderLegend(legendHost, series.map(s => ({ color: s.color, dash: s.dash, label: s.name })));
      attachLineHover(host, { series, xMax, width: chartWidth,
        formatX: v => useDepth ? `context ${Math.round(v)} tokens` : xFormat(v),
        formatValue: (s, v) => num(v, 2) });
      return;
    }
    const groups = [];
    let yMax = 1;
    for (const k of picked) {
      const bars = [];
      labels.forEach((lab, li) => {
        const c = (k.cells || [])[li];
        if (c && c.median != null && Number.isFinite(Number(c.median))) {
          const val = Number(c.median);
          yMax = Math.max(yMax, val);
          bars.push({ name: shortLabel(lab), value: val, color: PALETTE[li % PALETTE.length],
            tip: `${shortLabel(lab)} · ${compareKeyLabel(k)}: ${num(val, 2)}` });
        }
      });
      if (bars.length) groups.push({ label: compareKeyLabel(k), bars });
    }
    if (!groups.length) {
      host.innerHTML = '<p class="muted" style="margin:8px 0">No values for this metric.</p>';
      if (legendHost) legendHost.innerHTML = '';
      return;
    }
    yMax *= 1.15;
    host.dataset.rightAxis = '0';
    host.innerHTML = barChartSvg({ groups, width: chartWidth, height: 280, yMax,
      yTicks: niceTicks(yMax, 5), yFormat: v => num(v, 1),
      title: `comparison ${metric}` });
    renderLegend(legendHost, labels.map((lab, li) => ({ color: PALETTE[li % PALETTE.length], label: shortLabel(lab) })));
  };
  metricSel.onchange = draw;
  kindSel.onchange = draw;
  draw();
}

async function compareView() {
  const main = $('#main');
  main.innerHTML = `<div class="page-head"><div><h1>Compare</h1><p>Median values with spread warnings and best-value highlight.</p></div>
    <button class="btn" id="save-md">Save markdown</button></div>
    <div class="card" id="compare-card">Loading…</div>
    <div class="card" id="compare-charts" hidden>
      <div class="card-head"><h2 style="margin:0">Comparison charts</h2>
        <div class="row" style="flex:0 0 auto;gap:10px;align-items:flex-end">
          <label class="chart-kind" for="cmp-chart-kind">Chart
            <select id="cmp-chart-kind"><option value="bars">Bars</option><option value="lines">Lines</option></select></label>
          <label class="chart-kind" for="cmp-chart-metric">Metric
            <select id="cmp-chart-metric"></select></label>
        </div></div>
      <div class="chart-wrap" id="cmp-chart"></div>
      <div class="chart-legend" id="cmp-chart-legend"></div>
    </div>`;
  try {
    const r = await api('/api/summary?group_by=tag,model&last=6');
    if (!r.labels?.length) {
      $('#compare-card').innerHTML = '<p class="muted">No runs to compare.</p>';
      return;
    }
    const rows = r.keys.map(k => ({ ...k, cells: k.cells || [] }));
    const used = new Map();
    const labelColumns = r.labels.map((full, i) => {
      const short = shortLabel(full);
      const base = `label:${short}`;
      const n = (used.get(base) || 0) + 1;
      used.set(base, n);
      const key = n === 1 ? base : `${base}#${n}`;
      const render = (row) => {
        const c = row.cells[i] || {};
        if (c.median == null) return '';
        const value = `${c.best ? '<b>' : ''}${num(c.median)}${c.best ? '</b>' : ''}${c.low_confidence ? ' ⚠' : ''}`;
        return value;
      };
      return {
        key, label: short, headerTitle: full, numeric: true,
        value: (row) => row.cells[i]?.median ?? null,
        render,
      };
    });
    const columns = [
      { ...COMPARE_BASE[0], value: row => row.test },
      { ...COMPARE_BASE[1], value: row => row.phase },
      { ...COMPARE_BASE[2], numeric: true, value: row => row.depth },
      { ...COMPARE_BASE[3], value: row => row.metric },
      ...labelColumns,
    ];
    const container = document.createElement('div');
    container.id = 'compare-table';
    $('#compare-card').innerHTML = '';
    $('#compare-card').appendChild(container);
    renderCompareCharts(r);
    new DataTable({
      key: 'compare', columns, rows, minWidth: 900, pageSize: 30,
      emptyText: 'No comparison rows.',
      getPrefs: (key, defaults) => tablePrefs(key, defaults),
      savePrefs: (key, patch) => setTablePrefs(key, patch),
    }).mount(container);
    $('#save-md').onclick = async () => {
      try { const s = await api('/api/summary', { method: 'POST', body: JSON.stringify({ group_by: 'tag,model', last: 6, out: 'summary.md' }) }); toast(`written ${s.path}`); }
      catch (e) { toast(e.message, true); }
    };
  } catch (e) { $('#compare-card').textContent = e.message; }
}

const AB_ARM_PARAMS = [
  ['batch_size', 'Batch size'], ['ubatch_size', 'Ubatch size'],
  ['ctx_size', 'Context size'], ['spec_type', 'Spec type'],
  ['draft_n_max', 'Draft max-n'], ['draft_p_min', 'Draft p-min'],
  ['threads', 'Threads'],
];

const AB_CHART_COLORS = ['#2563eb', '#dc2626', '#059666', '#d97706'];

function abPhase(line) {
  if (/round \d+: arm \S+/.test(line)) return 'measuring arm…';
  if (line.includes('waiting for arm to come up')) return 'waiting for server to be ready…';
  if (line.includes('ready after')) return 'server ready, calibrating…';
  if (line.includes('prompt calibrated')) return 'running reps…';
  if (line.includes('gpu during measurement')) return 'sampling GPU…';
  if (/prefill=.*decode=/.test(line)) return 'rep done, next…';
  return null;
}

function drawAbChart() {
  const el = $('#ab-chart');
  if (!el) return;
  const pts = state.abChartPts || [];
  const arms = [...new Set(pts.map(p => p.arm))];
  if (!arms.length) { el.classList.add('hidden'); el.innerHTML = ''; return; }
  el.classList.remove('hidden');
  const W = 760, H = 280, padL = 56, padR = 18, padT = 14, padB = 34;
  const rounds = [...new Set(pts.map(p => p.round))].sort((a, b) => a - b);
  const lastRound = rounds.length ? rounds[rounds.length - 1] : 0;
  const span = Math.max(1, lastRound);
  const vals = pts.flatMap(p => [p.prefill, p.decode]).filter(v => v != null);
  const maxV = Math.max(1, ...vals) * 1.15;
  const x = (r) => padL + (span ? (r / span) * (W - padL - padR) : (W - padL - padR) / 2);
  const y = (v) => padT + (1 - v / maxV) * (H - padT - padB);
  let grid = '';
  for (let i = 0; i <= 4; i++) {
    const v = (maxV / 4) * i;
    grid += `<line x1="${padL}" y1="${y(v).toFixed(1)}" x2="${W - padR}" y2="${y(v).toFixed(1)}" stroke="var(--border)"/>
      <text x="${padL - 8}" y="${(y(v) + 4).toFixed(1)}" text-anchor="end" font-size="11" fill="var(--muted)">${Math.round(v)}</text>`;
  }
  let xlabels = rounds.map(r =>
    `<text x="${x(r).toFixed(1)}" y="${H - padB + 18}" text-anchor="middle" font-size="11" fill="var(--muted)">round ${r + 1}</text>`).join('');
  let lines = '', dots = '';
  arms.forEach((arm, ai) => {
    const color = AB_CHART_COLORS[ai % AB_CHART_COLORS.length];
    for (const [metric, dash] of [['prefill', ''], ['decode', '6 4']]) {
      const series = pts.filter(p => p.arm === arm && p[metric] != null)
        .sort((a, b) => a.round - b.round);
      if (!series.length) continue;
      const d = series.map((p, i) => `${i ? 'L' : 'M'}${x(p.round).toFixed(1)},${y(p[metric]).toFixed(1)}`).join(' ');
      lines += `<path d="${d}" fill="none" stroke="${color}" stroke-width="2"${dash ? ` stroke-dasharray="${dash}"` : ''}/>`;
      for (const p of series)
        dots += `<circle cx="${x(p.round).toFixed(1)}" cy="${y(p[metric]).toFixed(1)}" r="3.5" fill="${color}"/>`;
    }
  });
  const legend = arms.map((arm, ai) => {
    const color = AB_CHART_COLORS[ai % AB_CHART_COLORS.length];
    return `<span class="ab-legend-item"><svg width="26" height="8" aria-hidden="true"><line x1="0" y1="4" x2="26" y2="4" stroke="${color}" stroke-width="2"/></svg>${esc(arm)} · prefill</span>
      <span class="ab-legend-item"><svg width="26" height="8" aria-hidden="true"><line x1="0" y1="4" x2="26" y2="4" stroke="${color}" stroke-width="2" stroke-dasharray="6 4"/></svg>${esc(arm)} · decode</span>`;
  }).join('');
  el.innerHTML = `<h3 style="margin:14px 0 4px">Prefill vs decode, tok/s by round</h3>
    <svg viewBox="0 0 ${W} ${H}" class="ab-chart-svg" role="img" aria-label="A/B prefill and decode tok/s per round">${grid}${xlabels}${lines}${dots}</svg>
    <div class="ab-legend">${legend}</div>`;
}

const AB_ROW_COLS = [
  { key: 'round', label: 'Round', numeric: true, value: r => r.round },
  { key: 'arm', label: 'Arm', value: r => r.arm },
  { key: 'prefill', label: 'Prefill tok/s', numeric: true, value: r => r.prefill, render: r => r.prefill == null ? '—' : num(r.prefill) },
  { key: 'decode', label: 'Decode tok/s', numeric: true, value: r => r.decode, render: r => r.decode == null ? '—' : num(r.decode, 2) },
  { key: 'mtp_acc', label: 'MTP acc', numeric: true, value: r => r.mtp_acc, render: r => r.mtp_acc == null ? '—' : num(r.mtp_acc, 3) },
  { key: 'error', label: 'Error', value: r => r.error || '', render: r => r.error ? esc(r.error) : '—', cellClass: 'dt-wrap' },
];

function abDefaultName(model) {
  const d = new Date();
  const p = (n) => String(n).padStart(2, '0');
  const stamp = `${d.getFullYear()}${p(d.getMonth() + 1)}${p(d.getDate())}-${p(d.getHours())}${p(d.getMinutes())}`;
  return `${model || 'ab'}__${stamp}`;
}

function abArmFields(prefix, saved) {
  const s = saved || {};
  return `<div class="card" style="margin-top:12px"><div class="card-head"><h3 style="margin:0">Arm ${prefix.slice(-1)}</h3></div>
    <div class="row form-grid">${field(prefix + '-name', 'Arm name', 'text', s.name || '')}
    ${AB_ARM_PARAMS.map(([k, label]) => field(`${prefix}-${k}`, label, 'text', s[k] || '')).join('')}
    ${field(prefix + '-extra', 'Extra flags', 'text', s.extra || '')}</div></div>`;
}

function readAbForm() {
  const v = (id) => $(`#f-${id}`)?.value.trim() || '';
  const numOr = (id) => { const n = Number(v(id)); return v(id) && Number.isFinite(n) ? n : undefined; };
  const arm = (p) => {
    const a = { name: v(p + '-name') };
    for (const [k] of AB_ARM_PARAMS) { const val = v(`${p}-${k}`); if (val) a[k] = val; }
    if (v(p + '-extra')) a.extra = v(p + '-extra');
    return a;
  };
  return {
    host: v('ab-host'), ssh_user: v('ab-ssh') || 'timoti', model: v('ab-model'),
    port: numOr('ab-port'), prompt_tokens: numOr('ab-pt'), ready_timeout: numOr('ab-rt'),
    arms: [arm('ab-a'), arm('ab-b')],
  };
}

function saveAbForm() {
  try {
    const form = readAbForm();
    state.uiSettings = { ...state.uiSettings, ab_form: form };
    persistUiSettings();
  } catch { /* not rendered */ }
}

function queueAbFormSave() {
  clearTimeout(queueAbFormSave._t);
  queueAbFormSave._t = setTimeout(saveAbForm, 400);
}

async function abView() {
  const main = $('#main');
  const specs = (await api('/api/ab/specs')).specs || [];
  const run = state.uiSettings?.run_form || {};
  const d = state.defaults || {};
  const saved = state.uiSettings?.ab_form || {};
  let modelOptions = [];
  try { modelOptions = (await api('/api/ab/models')).models || []; } catch { /* offline */ }
  const initialModel = saved.model || run.model || d.model || '';
  const modelSelect = `<div class="field"><label for="f-ab-model" title="Model id (llama-swap)">Model (llama-swap)</label>
    <select id="f-ab-model" name="ab-model">${modelOptions.map(m => `<option value="${esc(m)}"${m === initialModel ? ' selected' : ''}>${esc(m)}</option>`).join('')}${initialModel && !modelOptions.includes(initialModel) ? `<option value="${esc(initialModel)}" selected>${esc(initialModel)} (not in config)</option>` : ''}</select></div>`;
  main.innerHTML = `<div class="page-head"><div><h1>A/B comparison</h1>
    <p>Build a two-arm spec from the llama-swap config, tune parameters per arm, save it and run. Saved specs also appear below for direct runs.</p></div></div>
    <form id="ab-form" class="card">
      <div class="card-head"><h2 style="margin:0">Target</h2><span class="muted">pre-filled from your Run settings</span></div>
      <div class="row form-grid">
        ${field('ab-host', 'Server host', 'text', saved.host || run.host || d.host || '')}
        ${field('ab-ssh', 'SSH user', 'text', saved.ssh_user || 'timoti')}
        ${modelSelect}
        ${field('ab-port', 'Port', 'number', saved.port || 5806)}
        ${field('ab-pt', 'Prompt tokens', 'number', saved.prompt_tokens || 8000)}
        ${field('ab-rt', 'Ready timeout (s)', 'number', saved.ready_timeout || 600)}
      </div>
      ${abArmFields('ab-a', (saved.arms || [])[0])}
      ${abArmFields('ab-b', (saved.arms || [])[1])}
      <div class="card-head" style="margin-top:18px"><h2 style="margin:0">Run settings</h2></div>
      <div class="row form-grid">
        ${field('ab-name', 'Save spec as', 'text', saved.name || abDefaultName(initialModel))}
        ${field('ab-reps', 'Repetitions', 'number', '3')}${field('ab-rounds', 'Rounds', 'number', '2')}${field('ab-gen', 'Generated tokens', 'number', '1024')}${field('ab-timeout', 'Timeout (s)', 'number', '1800')}${field('ab-tag', 'Tag', 'text', '')}
      </div>
      <div class="row" style="margin-top:12px;gap:8px">
        <button class="btn" id="ab-preview" type="button">Preview spec</button>
        <button class="btn" id="ab-save" type="button">Save spec</button>
        <button class="btn btn-primary" id="ab-start" type="button" data-needs-idle>Save &amp; run</button>
      </div>
    </form>
    <div id="ab-plan-panel" class="card hidden"><div class="card-head"><h2 style="margin:0">Generated spec</h2></div><pre id="ab-plan-out"></pre></div>
    ${specs.length ? `<div class="card"><div class="card-head"><h2 style="margin:0">Saved specs</h2></div>
      <div class="row" style="flex-wrap:wrap;gap:6px">${specs.map(s => `<button class="btn btn-sm run-saved-spec" data-spec="${esc(s.name)}" type="button" data-needs-idle>${esc(s.name)} (${esc(s.mode)})</button>`).join('')}</div></div>` : ''}
    <div id="ab-live" class="card hidden">
      <div class="card-head"><h2 style="margin:0" id="ab-title">Running</h2><button class="btn btn-danger" id="ab-cancel" type="button">Cancel</button></div>
      <div class="progress"><span id="ab-progress"></span></div>
      <p class="muted" id="ab-meta"></p>
      <h3 style="margin:10px 0 4px">Results so far</h3>
      <div id="ab-table"></div>
      <h3 style="margin:14px 0 4px">Log</h3>
      <div class="log" id="ab-log" aria-live="polite"></div>
      <div id="ab-chart" class="hidden"></div>
    </div>`;
  $('#ab-form').addEventListener('input', queueAbFormSave);
  $('#ab-form').addEventListener('change', queueAbFormSave);
  const fillArmDefaults = async (model, onlyEmpty) => {
    if (!model) return;
    let defs = {};
    try {
      defs = (await api(`/api/ab/defaults?model=${encodeURIComponent(model)}`)).defaults || {};
    } catch { return; }
    let filled = false;
    for (const p of ['ab-a', 'ab-b']) {
      for (const [k] of AB_ARM_PARAMS) {
        const el = $(`#f-${p}-${k}`);
        if (el && defs[k] != null && (!onlyEmpty || el.value === '')) {
          el.value = defs[k]; filled = true;
        }
      }
    }
    if (filled) saveAbForm();
  };
  await fillArmDefaults($('#f-ab-model').value, true);
  let autoName = $('#f-ab-name').value;
  $('#f-ab-model').onchange = () => {
    fillArmDefaults($('#f-ab-model').value, false);
    const nameEl = $('#f-ab-name');
    if (!nameEl.value.trim() || nameEl.value === autoName) {
      autoName = abDefaultName($('#f-ab-model').value);
      nameEl.value = autoName;
    }
  };
  $('#ab-preview').onclick = async () => {
    try {
      const r = await api('/api/ab/build', { method: 'POST', body: JSON.stringify(readAbForm()) });
      $('#ab-plan-panel').classList.remove('hidden');
      $('#ab-plan-out').textContent = JSON.stringify(r.spec, null, 1);
    } catch (e) { toast(e.message, true); }
  };
  const saveSpec = async () => {
    const built = await api('/api/ab/build', { method: 'POST', body: JSON.stringify(readAbForm()) });
    const name = $('#f-ab-name').value.trim();
    if (!name) throw new Error('enter a spec name first');
    return api('/api/ab/save', { method: 'POST', body: JSON.stringify({ name, spec: built.spec }) });
  };
  $('#ab-save').onclick = async () => {
    try { const r = await saveSpec(); toast(`saved ${r.saved}`); } catch (e) { toast(e.message, true); }
  };
  $('#ab-start').onclick = async () => {
    try {
      const savedSpec = await saveSpec();
      startAbRun(savedSpec.name);
    } catch (e) { toast(e.message, true); }
  };
  document.querySelectorAll('.run-saved-spec').forEach(btn =>
    btn.onclick = () => startAbRun(btn.dataset.spec));
  reattachAb();
}

async function startAbRun(specName) {
  const body = { spec: specName, mode: 'ab', reps: +$('#f-ab-reps').value || 3,
    rounds: +$('#f-ab-rounds').value || 2, gen: +$('#f-ab-gen').value || 1024,
    prompt_tokens: +$('#f-ab-pt').value || 8000, timeout: +$('#f-ab-timeout').value || 1800,
    tag: $('#f-ab-tag').value };
  try {
    const res = await api('/api/ab/runs', { method: 'POST', body: JSON.stringify(body) });
    mountAbLive(res);
  } catch (e) { toast(e.message, true); }
}

function mountAbLive(res) {
  state.abJobId = res.job_id;
  state.busy = true;
  applyBusyButtons();
  $('#ab-live').classList.remove('hidden');
  const specPath = typeof res.spec === 'string' ? res.spec : (res.spec?.spec || '');
  $('#ab-title').textContent = `Running ${res.mode} · ${specPath.split('/').pop() || res.job_id}`;
  $('#ab-log').textContent = '';
  $('#ab-progress').style.width = '0%';
  $('#ab-meta').textContent = '';
  state.abTotal = 0;
  state.abChartPts = [];
  const cancelBtn = $('#ab-cancel');
  cancelBtn.classList.remove('hidden');
  cancelBtn.disabled = false;
  cancelBtn.textContent = 'Cancel';
  if (!state.abTable) {
    state.abTable = new DataTable({
      key: 'ab-rows', columns: AB_ROW_COLS, rows: [],
      minWidth: 640, pageSize: 20, emptyText: 'No measurements yet.',
      getPrefs: (key, defaults) => tablePrefs(key, defaults),
      savePrefs: (key, patch) => setTablePrefs(key, patch),
    });
    state.abTable.mount($('#ab-table'));
  } else { state.abTable.rows = []; state.abTable.renderBody(); }
  cancelBtn.onclick = async () => {
    cancelBtn.disabled = true;
    cancelBtn.textContent = 'Cancelling…';
    try { await api(`/api/jobs/${res.job_id}/cancel`, { method: 'POST' }); status('cancelling…'); }
    catch (e) { toast(e.message, true); cancelBtn.disabled = false; cancelBtn.textContent = 'Cancel'; }
  };
  if (state.abEs) state.abEs.close();
  const es = new EventSource(`/api/jobs/${res.job_id}/events`);
  state.abEs = es;
  es.addEventListener('log', ev => {
    const msg = JSON.parse(ev.data).message;
    const l = $('#ab-log'); l.textContent += msg + '\n'; l.scrollTop = l.scrollHeight;
    const phase = abPhase(msg);
    if (phase) $('#ab-meta').textContent = phase;
  });
  es.addEventListener('progress', ev => {
    const d = JSON.parse(ev.data);
    state.abTotal = d.total || state.abTotal;
    const pct = state.abTotal ? Math.min(100, (d.done / state.abTotal) * 100) : 0;
    $('#ab-progress').style.width = `${pct}%`;
    $('#ab-meta').textContent = `arms done: ${d.done}${state.abTotal ? ` / ${state.abTotal}` : ''}`
      + (d.arm ? ` | current: ${d.arm}` : '');
  });
  es.addEventListener('row', ev => {
    const r = JSON.parse(ev.data).row;
    state.abTable.rows.push(r);
    state.abTable.renderBody();
    state.abChartPts.push(r);
    drawAbChart();
  });
  es.addEventListener('done', ev => {
    $('#ab-progress').style.width = '100%';
    $('#ab-title').textContent = `Done: ${JSON.parse(ev.data).status}`;
    $('#ab-cancel').classList.add('hidden');
    state.abJobId = null;
    es.close();
    refreshBusy();
  });
  es.addEventListener('error', ev => {
    let msg = 'job failed'; try { msg = JSON.parse(ev.data).message || msg; } catch {}
    if (msg !== 'job failed') toast(msg, true);
    es.close();
  });
}

async function reattachAb() {
  try {
    const jobs = (await api('/api/jobs')).jobs || [];
    const job = jobs.find(j => String(j.run_id || '').startsWith('ab-')
      && (j.status === 'queued' || j.status === 'running'));
    if (job) mountAbLive(job);
  } catch { /* job list unavailable */ }
}

const HAMMER_COLS = [
  { key: 'done', label: 'Finished', value: r => r.done, render: r => esc(formatWhen(r.done)) },
  { key: 'ok', label: 'Status', value: r => r.ok ? 'ok' : 'error',
    render: r => badge(r.ok ? 'ok' : 'error', r.ok ? 'badge-success' : 'badge-warning') },
  { key: 'ttft_s', label: 'TTFT (s)', numeric: true, value: r => r.ttft_s, render: r => r.ttft_s == null ? '—' : num(r.ttft_s, 2) },
  { key: 'prefill_tps', label: 'Prefill tok/s', numeric: true,
    value: r => r.ttft_s > 0 ? r.prompt_tokens / r.ttft_s : null,
    render: r => r.ttft_s > 0 ? num(r.prompt_tokens / r.ttft_s) : '—' },
  { key: 'gen_tps', label: 'Decode tok/s', numeric: true, value: r => r.gen_tps, render: r => r.gen_tps == null ? '—' : num(r.gen_tps) },
  { key: 'prompt_tokens', label: 'Prompt tok', numeric: true, value: r => r.prompt_tokens, render: r => num(r.prompt_tokens, 0) },
  { key: 'completion_tokens', label: 'Completion tok', numeric: true, value: r => r.completion_tokens, render: r => num(r.completion_tokens, 0) },
  { key: 'draft_acc_pct', label: 'Draft acc %', numeric: true, value: r => r.draft_acc_pct,
    render: r => r.draft_acc_pct == null ? '—' : num(r.draft_acc_pct) },
  { key: 'gpu', label: 'GPU used MB', value: r => gpuUsed(r.gpu), render: r => esc(gpuUsed(r.gpu) || '—'), title: r => esc(JSON.stringify(r.gpu || {})) },
];

function gpuUsed(gpu) {
  const values = Object.values(gpu || {});
  if (!values.length) return '';
  return values.map(v => v && v.used_mb != null ? v.used_mb : null).filter(v => v != null).join(', ');
}

function loadView() {
  const d = state.defaults || state.options.defaults;
  const L = state.config?.load || {};
  $('#main').innerHTML = `<div class="page-head"><div><h1>Load generator</h1><p>Saturate an OpenAI-compatible endpoint to create real background load.</p></div></div>
    <form id="load-form" class="card"><div class="row form-grid">${field('l-host','Host','text',d.host)}${field('l-port','Port','number',d.port)}${modelSelect('l-model','model',d.model, 'Model')}
    <div class="field" style="flex:0 0 auto"><label>&nbsp;</label><button class="btn" id="load-refresh-models" type="button">Refresh models</button></div>
    ${field('l-prefix','Path prefix','text',d.path_prefix)}${field('l-max','Max tokens','number',L.max_tokens ?? 512)}${field('l-conc','Concurrency','number',L.concurrency ?? 2)}${field('l-dur','Duration (s)','number',L.duration ?? 120)}${field('l-timeout','Timeout (s)','number',L.timeout ?? 900)}${field('l-temp','Temperature','number',L.temperature ?? 0.7)}
    <div class="field"><label for="l-poll">Poll interval</label><select id="l-poll">${[0,1,2,3,5,10].map(n => `<option value="${n}" ${n === 1 ? 'selected' : ''}>${n === 0 ? 'off' : n + ' s'}</option>`).join('')}</select></div></div>
    <div class="field"><label for="l-prompt">Prompt</label><textarea id="l-prompt">${esc(L.prompt || 'Write a long, detailed essay about distributed systems, cache coherence, and the failure modes of replicated logs.')}</textarea></div>
    <button class="btn btn-primary" id="load-start" type="submit" data-needs-idle>Start</button></form>
    <div id="load-live" class="card hidden">
      <div class="card-head"><h2 style="margin:0" id="load-title">Running</h2><button class="btn btn-danger" id="load-cancel" type="button">Cancel</button></div>
      <p class="muted" id="load-meta"></p>
      <h3 style="margin:10px 0 4px">Generated text</h3>
      <div class="log" id="load-text" aria-live="polite"></div>
      <h3 style="margin:14px 0 4px">Log</h3>
      <div class="log" id="load-log"></div>
      <h3 style="margin:14px 0 4px">Measurements</h3>
      <div id="load-table"></div>
    </div>`;
  $('#l-model').onchange = (e) => {
    const custom = $('#l-model-custom');
    if (custom) custom.hidden = e.target.value !== '__custom__';
    if (e.target.value === '__custom__') custom?.focus();
  };
  $('#load-form').addEventListener('input', queueLoadFormSave);
  $('#load-form').addEventListener('change', queueLoadFormSave);
  $('#load-refresh-models').onclick = async () => {
    const b = $('#load-refresh-models'); b.disabled = true; b.textContent = 'Loading…';
    try {
      const params = new URLSearchParams({ host: $('#f-l-host').value, port: $('#f-l-port').value, path_prefix: $('#f-l-prefix').value });
      const r = await api('/api/models?' + params);
      setModelOptions($('#l-model'), r.models || [], r.loaded?.id || $('#l-model').value);
      status(r.error || `${r.models.length} model(s) found`);
      if (r.error) toast(r.error, true);
    } catch (err) { toast(err.message, true); }
    b.disabled = false; b.textContent = 'Refresh models';
  };
  $('#load-form').onsubmit = async (e) => {
    e.preventDefault();
    const selectedModel = $('#l-model').value === '__custom__'
      ? $('#l-model-custom').value.trim() : $('#l-model').value;
    const body = { host: $('#f-l-host').value, port: +$('#f-l-port').value, model: selectedModel, path_prefix: $('#f-l-prefix').value, prompt: $('#l-prompt').value, max_tokens: +$('#f-l-max').value, concurrency: +$('#f-l-conc').value, duration: +$('#f-l-dur').value, timeout: +$('#f-l-timeout').value, temperature: +$('#f-l-temp').value, poll: +$('#l-poll').value };
    try {
      const res = await api('/api/hammer/runs', { method: 'POST', body: JSON.stringify(body) });
      startHammerLive(res);
    } catch (err) { toast(err.message, true); }
  };
}

function mountHammerTable() {
  state.hammerTable = new DataTable({
    key: 'hammer-rows', columns: HAMMER_COLS, rows: [],
    minWidth: 760, pageSize: 20, emptyText: 'No measurements yet.',
    getPrefs: (key, defaults) => tablePrefs(key, defaults),
    savePrefs: (key, patch) => setTablePrefs(key, patch),
  });
  state.hammerTable.mount($('#load-table'));
}

function updateHammerMeta() {
  const el = $('#load-meta');
  if (!el) return;
  const p = state.hammerProgress || {};
  const rows = state.hammerTable ? state.hammerTable.rows.length : 0;
  el.textContent = `ok: ${p.ok ?? 0} | errors: ${p.errors ?? 0} | measurements: ${rows}`
    + (p.elapsed_s != null ? ` | elapsed: ${fmtElapsed(p.elapsed_s)}` : '');
}

function startHammerLive(res) {
  state.hammerJobId = res.job_id;
  state.busy = true;
  applyBusyButtons();
  state.hammerProgress = {};
  $('#load-live').classList.remove('hidden');
  $('#load-title').textContent = `Running ${res.job_id}`;
  $('#load-log').textContent = '';
  $('#load-text').textContent = '';
  mountHammerTable();
  clearInterval(state.hammerPoll);
  const pollMs = Number(res.poll != null ? res.poll : 1) * 1000;
  if (pollMs > 0) {
    state.hammerPoll = setInterval(() => {
      api(`/api/jobs/${res.job_id}`).then(job => {
        state.hammerProgress = job.progress || {};
        updateHammerMeta();
      }).catch(() => {});
    }, pollMs);
  }
  $('#load-cancel').onclick = async () => {
    try { await api(`/api/jobs/${res.job_id}/cancel`, { method: 'POST' }); status('cancelling…'); }
    catch (e) { toast(e.message, true); }
  };
  if (state.hammerEs) state.hammerEs.close();
  const es = new EventSource(`/api/jobs/${res.job_id}/events`);
  state.hammerEs = es;
  es.addEventListener('log', ev => { const l = $('#load-log'); l.textContent += JSON.parse(ev.data).message + '\n'; l.scrollTop = l.scrollHeight; });
  es.addEventListener('text', ev => {
    const t = $('#load-text');
    t.textContent = JSON.parse(ev.data).text;
    t.scrollTop = t.scrollHeight;
  });
  es.addEventListener('row', ev => {
    if (!state.hammerTable) return;
    state.hammerTable.rows.push(JSON.parse(ev.data).row);
    state.hammerTable.renderBody();
    updateHammerMeta();
  });
  es.addEventListener('progress', ev => {
    state.hammerProgress = JSON.parse(ev.data);
    updateHammerMeta();
  });
  es.addEventListener('done', ev => {
    clearInterval(state.hammerPoll);
    state.hammerJobId = null;
    $('#load-title').textContent = `Done: ${JSON.parse(ev.data).status}`;
    es.close();
    refreshBusy();
  });
  es.addEventListener('error', ev => { clearInterval(state.hammerPoll); es.close(); });
}

async function reattachHammer() {
  try {
    const jobs = (await api('/api/jobs')).jobs || [];
    const job = jobs.find(j => j.mode === 'hammer' && (j.status === 'queued' || j.status === 'running'));
    if (job) startHammerLive(job);
  } catch { /* job list unavailable */ }
}

function saveLoadForm() {
  const form = $('#load-form');
  if (!form) return;
  try {
    const fd = new FormData(form);
    const saved = {};
    for (const [k, v] of fd.entries()) if (v !== '') saved[k] = v;
    const model = $('#l-model')?.value;
    if (model === '__custom__') saved.l_model = $('#l-model-custom')?.value.trim() || '';
    else if (model) saved.l_model = model;
    state.uiSettings = { ...state.uiSettings, load_form: saved };
    persistUiSettings();
  } catch { /* form not fully rendered */ }
}

function queueLoadFormSave() {
  clearTimeout(queueLoadFormSave._t);
  queueLoadFormSave._t = setTimeout(saveLoadForm, 400);
}

function applyLoadForm() {
  const form = $('#load-form');
  if (!form) return;
  // shared target config: Run page values seed the load form, load_form wins
  const run = state.uiSettings?.run_form || {};
  const saved = { ...(run.host ? { 'l-host': run.host } : {}),
                  ...(run.port ? { 'l-port': run.port } : {}),
                  ...(run.path_prefix ? { 'l-prefix': run.path_prefix } : {}),
                  ...(run.model ? { l_model: run.model } : {}),
                  ...(state.uiSettings?.load_form || {}) };
  if (!Object.keys(saved).length) return;
  for (const [k, v] of Object.entries(saved)) {
    if (k === 'l_model') continue;
    const el = $(`#${k}`);
    if (el) el.value = v;
  }
  const sel = $('#l-model');
  if (sel && saved.l_model) {
    const known = Array.from(sel.options).some(o => o.value === saved.l_model);
    if (known) sel.value = saved.l_model;
    else {
      sel.value = '__custom__';
      const custom = $('#l-model-custom');
      if (custom) { custom.hidden = false; custom.value = saved.l_model; }
    }
  }
}

function targetsView() {
  $('#main').innerHTML = `<div class="page-head"><div><h1>Targets</h1>
    <p>Presets saved in <code>presets/targets.json</code>. Edits apply to the running server and persist across restarts.</p></div>
    <div class="row" style="flex:0 0 auto"><button class="btn btn-primary" id="add-target" type="button">Add target</button></div></div>
    <div class="card" id="targets-table"></div>`;
  const rows = state.targets.map(t => ({ ...t, model_short: shortModel(t.model) }));
  const columns = [
    { key: 'name', label: 'Name', value: r => r.name },
    { key: 'host', label: 'Host', value: r => r.host },
    { key: 'port', label: 'Port', numeric: true, value: r => r.port },
    { key: 'scheme', label: 'Scheme', value: r => r.scheme || 'http' },
    { key: 'model', label: 'Model', value: r => r.model_short,
      title: r => r.model || '', render: r => `<span title="${esc(r.model || '')}">${esc(r.model_short)}</span>` },
    { key: 'api_key_env', label: 'Key env', value: r => r.api_key_env || '—', render: r => esc(r.api_key_env || '—') },
    { key: 'action', label: '', filter: false, sortable: false, always: true,
      render: r => `<div class="row" style="gap:6px;flex-wrap:nowrap">
        <button class="btn btn-sm use-target" data-name="${esc(r.name)}" type="button">Use</button>
        <button class="btn btn-sm edit-target" data-name="${esc(r.name)}" type="button">Edit</button>
        <button class="btn btn-sm btn-danger del-target" data-name="${esc(r.name)}" type="button">Delete</button></div>` },
  ];
  new DataTable({
    key: 'targets', columns, rows, minWidth: 700, pageSize: 30,
    emptyText: 'No target presets.',
    getPrefs: (key, defaults) => tablePrefs(key, defaults),
    savePrefs: (key, patch) => setTablePrefs(key, patch),
  }).mount($('#targets-table'));
  $('#targets-table').addEventListener('click', (e) => {
    const use = e.target.closest('.use-target');
    if (use) {
      const t = state.targets.find(x => x.name === use.dataset.name);
      if (!t) return;
      location.hash = '#/run';
      setTimeout(() => {
        const set = (n, v) => { const el = $(`#f-${n}`); if (el && v != null) el.value = v; };
        set('host', t.host); set('port', t.port); set('scheme', t.scheme || 'http'); set('path_prefix', t.path_prefix || '');
        set('api_key_env', t.api_key_env || ''); setModelOptions($('#f-model'), [], t.model || '');
      }, 30);
      return;
    }
    const edit = e.target.closest('.edit-target');
    if (edit) {
      const t = state.targets.find(x => x.name === edit.dataset.name);
      if (t) editTargetModal(t.name, t);
    }
    const del = e.target.closest('.del-target');
    if (del && confirm(`Delete target preset '${del.dataset.name}'?`)) {
      const map = targetsMap();
      delete map[del.dataset.name];
      savePresets(map).then(refreshTargets);
    }
  });
  $('#add-target').onclick = () => editTargetModal('', {});
}

function targetsMap() {
  const map = {};
  for (const t of state.targets) {
    map[t.name] = Object.fromEntries(Object.entries(t).filter(([k]) =>
      !['name', 'model_short'].includes(k)));
  }
  return map;
}

function editTargetModal(oldName, t) {
  const v = (k) => esc(t[k] ?? '');
  openModal(oldName ? `Edit target: ${oldName}` : 'Add target', `
    <div class="row form-grid">
      ${field('t-name', 'Name', 'text', oldName)}
      ${field('t-host', 'Host', 'text', v('host'), 'required')}
      ${field('t-port', 'Port', 'number', v('port') || 8080)}
      ${field('t-scheme', 'Scheme', 'text', v('scheme') || 'http')}
      ${field('t-path_prefix', 'Path prefix', 'text', v('path_prefix'))}
      ${field('t-model', 'Model id', 'text', v('model'))}
      ${field('t-api_key_env', 'API key env var', 'text', v('api_key_env'))}
    </div>`, async (fd) => {
    const name = String(fd.get('t-name') || '').trim();
    if (!name) throw new Error('name is required');
    const map = targetsMap();
    if (oldName && oldName !== name) delete map[oldName];
    map[name] = Object.fromEntries(['host', 'port', 'scheme', 'path_prefix', 'model', 'api_key_env']
      .map(k => [k, String(fd.get('t-' + k) || '').trim()])
      .filter(([, val]) => val !== ''));
    if (map[name].port) map[name].port = Number(map[name].port);
    await savePresets(map);
    closeModal();
    await refreshTargets();
    toast(`saved '${name}'`);
  });
}

async function savePresets(map) {
  await api('/api/targets', { method: 'PUT', body: JSON.stringify({ presets: map }) });
}

async function refreshTargets() {
  state.targets = (await api('/api/targets')).targets || [];
  targetsView();
}

function suitesView() {
  $('#main').innerHTML = `<div class="page-head"><div><h1>Suites</h1>
    <p>Definitions from tests/*.json. Edits are saved to the file and used by every client.</p></div>
    <div class="row" style="flex:0 0 auto"><button class="btn btn-primary" id="add-suite" type="button">New suite</button></div></div>
    ${state.suites.map(s => `<div class="card" data-suite="${esc(s.name)}">
      <div class="card-head"><h2 style="margin:0">${esc(s.name)}</h2>
        <span class="row" style="flex:0 0 auto;gap:6px">
          <button class="btn btn-sm edit-suite" type="button">Edit</button>
          <button class="btn btn-sm btn-danger del-suite" type="button">Delete</button>
          <span class="muted">${esc(s.path)}</span></span></div>
      <p>${esc(s.description)}</p>
      <pre data-view>${esc(JSON.stringify({ description: s.description, cases: s.cases }, null, 2))}</pre></div>`).join('')}`;
  $('#add-suite').onclick = () => editSuiteModal('', { description: '', cases: {} });
  $('#main').querySelectorAll('[data-suite]').forEach(card => {
    const name = card.dataset.suite;
    const suite = state.suites.find(s => s.name === name);
    card.querySelector('.edit-suite').onclick = () =>
      editSuiteModal(name, { description: suite.description, cases: suite.cases });
    card.querySelector('.del-suite').onclick = async () => {
      if (!confirm(`Delete suite '${name}'? This removes tests/${name}.json.`)) return;
      try { await api(`/api/suites/${encodeURIComponent(name)}`, { method: 'DELETE' });
        await refreshSuites(); toast(`deleted '${name}'`); }
      catch (e) { toast(e.message, true); }
    };
  });
}

function editSuiteModal(oldName, data) {
  openModal(oldName ? `Edit suite: ${oldName}` : 'New suite', `
    ${oldName ? '' : field('s-name', 'Suite name (file tests/<name>.json)', 'text', '', 'required pattern="[A-Za-z0-9][A-Za-z0-9._-]*"')}
    ${field('s-desc', 'Description', 'text', data.description || '')}
    <div class="field"><label for="s-cases">Cases (JSON)</label>
    <textarea id="s-cases" spellcheck="false">${esc(JSON.stringify(data.cases, null, 2))}</textarea></div>`,
  async (fd) => {
    let cases;
    try { cases = JSON.parse(fd.get('s-cases')); } catch { throw new Error('cases is not valid JSON'); }
    if (!cases || typeof cases !== 'object' || Array.isArray(cases)) throw new Error('cases must be a JSON object');
    const body = { data: { description: String(fd.get('s-desc') || ''), cases } };
    if (oldName) {
      await api(`/api/suites/${encodeURIComponent(oldName)}`, { method: 'PUT', body: JSON.stringify(body) });
    } else {
      const name = String(fd.get('s-name') || '').trim();
      if (!name) throw new Error('name is required');
      await api('/api/suites', { method: 'POST', body: JSON.stringify({ name, ...body }) });
    }
    closeModal();
    await refreshSuites();
    toast('suite saved');
  });
}

async function refreshSuites() {
  state.suites = (await api('/api/suites')).suites || [];
  suitesView();
}
function resetUiSettings() {
  if (!confirm('Reset all table layouts for this user?')) return;
  state.uiSettings = { version: 1, tables: {} };
  localStorage.removeItem('pb.ui.settings');
  api('/api/ui-settings', { method: 'POST', body: JSON.stringify(state.uiSettings) })
    .then(() => toast('table layout reset'))
    .catch((e) => toast(e.message, true));
  settingsView();
}

function settingsView() {
  $('#main').innerHTML = `<div class="page-head"><div><h1>Settings</h1><p>Resolved configuration and storage paths. Edit the files on disk; the server reads them at startup.</p></div>
    <button class="btn" id="reset-ui">Reset table layout</button></div>
    <div class="card"><div class="card-head"><h2 style="margin:0">Configuration file</h2>
      <span class="muted">${esc(state.config.path || 'not found — saving creates perf-bench.json in the repo')}</span></div>
      <textarea id="cfg-edit" class="config-editor" spellcheck="false">${esc(JSON.stringify(state.config.values, null, 1))}</textarea>
      <div class="modal-actions"><button class="btn btn-primary" id="cfg-save" type="button">Save configuration</button></div></div>
    <div class="card"><h2>Effective form defaults</h2><pre>${esc(JSON.stringify(state.config.defaults, null, 2))}</pre></div>
    <div class="card"><h2>History roots</h2><pre>${esc(JSON.stringify(state.config.roots, null, 2))}</pre></div>
    <div class="card"><div class="card-head"><h2 style="margin:0">UI preferences</h2><span class="muted">${esc(state.config.ui_settings || 'not configured')}</span></div>
      <pre>${esc(JSON.stringify(state.uiSettings, null, 2))}</pre></div>
    <div class="card"><h2>Profiles</h2><pre>${esc(JSON.stringify(state.config.profiles, null, 2))}</pre></div>`;
  $('#reset-ui').onclick = resetUiSettings;
  $('#cfg-save').onclick = async () => {
    let values;
    try { values = JSON.parse($('#cfg-edit').value); } catch { return toast('configuration is not valid JSON', true); }
    if (!values || typeof values !== 'object' || Array.isArray(values)) return toast('configuration must be a JSON object', true);
    try {
      const r = await api('/api/config', { method: 'PUT', body: JSON.stringify({ values }) });
      state.config = await api('/api/config');
      state.targets = (await api('/api/targets')).targets || [];
      toast(`saved ${r.saved} — applies to new runs after reload`);
      settingsView();
    } catch (e) { toast(e.message, true); }
  };
}

function aboutView() {
  $('#main').innerHTML = `<div class="page-head"><div><h1>About perf-bench</h1>
    <p>A portable, dependency-free performance harness for OpenAI-compatible inference servers.</p></div></div>
    <div class="grid-2">
      <div class="card"><h2>What it measures</h2>
        <p>Prefill and decode throughput, first-token latency, prompt-cache speedup and speculative-decoding acceptance. Results are written as run JSON plus a shared <code>runs.csv</code>.</p>
        <p>It works with llama.cpp, llama-swap, vLLM, LM Studio, Ollama <code>/v1</code> and hosted endpoints. The harness only talks HTTP; GPU counters are probed best-effort on the host.</p></div>
      <div class="card"><h2>Project</h2>
        <p>Version 0.2.0 · first commit 20 October 2026.</p>
        <p>Three clients share one execution core: the command line, the terminal UI and this web UI. The core is Python standard library only.</p>
        <p class="muted">No authentication is configured. The server binds loopback by default and stores results on the local filesystem.</p></div>
    </div>
    <div class="card"><h2>How to use it</h2>
      <p>Choose a target, pick a model from the live server list, select suites and run. History is read-only and preserves nested experiment roots; comparison uses medians and flags spread above 10%.</p>
      <div class="row"><a class="btn btn-primary" href="#/run">Run a benchmark</a><a class="btn" href="#/history">Open history</a><a class="btn" href="#/settings">Settings</a></div>
    </div>`;
}

initTheme();
boot();
