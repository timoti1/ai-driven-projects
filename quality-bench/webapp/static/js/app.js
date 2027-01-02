import { formatContext, formatElapsed, formatSeconds, formatWhen, shortModel, statusBadge } from './format.js';
import { DataTable, escapeHtml as esc, formatNumber as num } from './table.js';
import { PALETTE, attachLineHover, barChartSvg, lineChartSvg } from './charts.js';

let TOKEN = document.querySelector('meta[name="qb-token"]')?.content || '';
const THEME_KEY = 'qb.theme';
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
const ASSETS = document.querySelector('meta[name="qb-assets"]')?.content || '';
const CHART_MODE_KEY = 'qb.chart.mode';
function readChartMode() {
  try {
    const v = localStorage.getItem(CHART_MODE_KEY);
    return v === 'correct' || v === 'time' ? v : 'percent';
  } catch { return 'percent'; }
}
function setChartMode(mode) {
  state.chartMode = (mode === 'correct' || mode === 'time') ? mode : 'percent';
  try { localStorage.setItem(CHART_MODE_KEY, state.chartMode); } catch { /* storage blocked */ }
  syncChartModeControls();
}
function syncChartModeControls() {
  document.querySelectorAll('#chart-mode, #live-dash-mode').forEach(sel => {
    if (sel.value !== state.chartMode) sel.value = state.chartMode;
  });
}
const $ = (sel, root = document) => root.querySelector(sel);
const state = { config: null, benches: [], uiSettings: { version: 1, tables: {} },
  defaults: {}, models: [], job: null, es: null, routeSeq: 0, liveDash: false,
  selectedBenches: null, runQueue: { active: false, items: [] }, queueRuns: [],
  liveDashHidden: new Set(), liveDashRun: null, liveDashSeries: null, queueTable: null,
  runTiming: new Map(), chartMode: 'percent' };

// ---- preferences -----------------------------------------------------------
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
  try { localStorage.setItem('qb.ui.settings', JSON.stringify(state.uiSettings)); } catch {}
  clearTimeout(persistUiSettings._timer);
  persistUiSettings._timer = setTimeout(() => {
    api('/api/ui-settings', { method: 'POST', body: JSON.stringify(state.uiSettings) }).catch(() => {});
  }, 250);
}

function setTablePrefs(key, patch) {
  const tables = { ...(state.uiSettings.tables || {}) };
  tables[key] = { ...(tables[key] || {}), ...patch };
  state.uiSettings = { ...state.uiSettings, tables };
  persistUiSettings();
}

function table(key, options) {
  return new DataTable({
    ...options,
    getPrefs: (k, defaults) => tablePrefs(key, defaults),
    savePrefs: (k, patch) => setTablePrefs(key, patch),
  });
}

// ---- plumbing --------------------------------------------------------------
// a tab left open across a server restart holds a stale token: fetch the new
// one from /api/session and retry the request once instead of failing
async function refreshToken() {
  try {
    const res = await fetch('/api/session');
    if (res.ok) {
      const data = await res.json();
      if (data.token) TOKEN = data.token;
    }
  } catch { /* server unreachable */ }
  return TOKEN;
}

async function api(path, opts = {}, retried = false) {
  const method = opts.method || 'GET';
  const headers = { 'Content-Type': 'application/json', ...(opts.headers || {}) };
  if (method !== 'GET') headers['X-Quality-Bench-Token'] = TOKEN;
  const res = await fetch(path, { ...opts, headers });
  const ctype = res.headers.get('content-type') || '';
  const data = ctype.includes('json') ? await res.json() : await res.text();
  if (res.status === 403 && !retried && method !== 'GET' && path !== '/api/session') {
    const before = TOKEN;
    await refreshToken();
    if (TOKEN && TOKEN !== before) return api(path, opts, true);
  }
  if (!res.ok) throw new Error(data?.error?.message || data || res.statusText);
  return data;
}

// one job/run at a time: buttons marked data-needs-idle are enabled only when idle
function applyBusyButtons() {
  const busy = Boolean(state.busy);
  document.querySelectorAll('[data-needs-idle]').forEach((btn) => {
    if (btn.dataset.idleTitle === undefined) btn.dataset.idleTitle = btn.getAttribute('title') || '';
    btn.disabled = busy;
    const base = btn.dataset.idleTitle;
    if (busy) btn.title = 'a job or run is executing — wait until it finishes';
    else if (base) btn.title = base;
    else btn.removeAttribute('title');
  });
}

function applyBusyState(info) {
  state.busy = Boolean(info?.busy);
  state.activeRun = info?.run?.run_name || null;
  state.activeJob = info?.job || null;
  applyBusyButtons();
  updateRunActionButton();
}

let resyncTimer = null;
function scheduleActiveResync() {
  if (resyncTimer) return;
  resyncTimer = setTimeout(() => { resyncTimer = null; refreshBusy(); }, 1200);
}

async function refreshBusy() {
  try {
    const act = await api('/api/active');
    applyBusyState(act);
    if (currentPage() === 'run') {
      loadRunQueue();
      applyQueueInfo(act.job?.queue);
      if (act.job && act.job.mode === 'run') {
        // recover a live panel that lost its SSE stream or was left in failed/partial state
        const title = $('#live-title')?.textContent || '';
        const broken = !state.job || state.job.job_id !== act.job.job_id
          || !state.progressTicker || title.startsWith('failed') || title.startsWith('partial')
          || $('#connection')?.textContent === 'reconnecting';
        if (broken) {
          try {
            const job = await api(`/api/jobs/${encodeURIComponent(act.job.job_id)}`);
            if (job && job.job_id === act.job.job_id && (job.status === 'queued' || job.status === 'running')) {
              ensureLivePanel();
              mountLive(job);
            }
          } catch { /* job gone */ }
        }
      } else if (act.run) {
        // run.sh continues after a web-server restart: no in-memory job, only the active run dir
        const title = $('#live-title')?.textContent || '';
        const conn = $('#connection')?.textContent || '';
        const diskOk = state.diskRun?.run_name === act.run.run_name
          && state.job?.run_name === act.run.run_name && !state.job?.job_id
          && title === `run · ${act.run.run_name}` && conn === 'live'
          && Boolean(state.progressTicker);
        if (!diskOk) attachDiskRun(act.run, true);
      }
    } else {
      const chip = $('#active-job');
      if (chip) {
        const running = act.job || (act.run ? { mode: 'run', run_name: act.run.run_name } : null);
        chip.hidden = !running;
        if (running) chip.textContent = `${running.mode} ${running.run_name}`;
      }
    }
  } catch { /* active scan unavailable */ }
  checkAssetsVersion();
}

// static files can change while a tab stays open (hash navigation loads nothing):
// the server fingerprints them, so the tab can offer a reload
async function checkAssetsVersion() {
  if (!ASSETS) return;
  try {
    const health = await api('/api/health');
    if (!health?.assets || health.assets === ASSETS) return;
    if (document.getElementById('assets-hint')) return;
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

function toast(msg, bad = false) {
  const el = $('#toast');
  el.textContent = msg;
  el.hidden = false;
  el.classList.toggle('toast-bad', bad);
  clearTimeout(toast._t);
  toast._t = setTimeout(() => { el.hidden = true; }, 5000);
}

function status(msg) { $('#status-message').textContent = msg; }
function setNav(name) {
  document.querySelectorAll('[data-nav]').forEach(a =>
    a.setAttribute('aria-current', a.dataset.nav === name ? 'page' : 'false'));
}
function badge(text, kind = '') { return `<span class="badge ${kind}">${esc(text)}</span>`; }

function field(name, label, type = 'text', value = '', extra = '') {
  return `<div class="field"><label for="f-${name}" title="${esc(label)}">${esc(label)}</label>
    <input id="f-${name}" name="${name}" type="${type}" value="${esc(value ?? '')}" ${extra}></div>`;
}

function modelSelect(value) {
  const known = [value, ...(state.models || []).map(m => m.id)]
    .filter(v => v && v !== '__custom__');
  const options = [...new Set(known)];
  return `<div class="field"><label for="f-model">Model</label>
    <select id="f-model" name="model" class="model-select">
      <option value="">Select a model…</option>
      ${options.map(v => `<option value="${esc(v)}" ${v === value ? 'selected' : ''}>${esc(v)}</option>`).join('')}
      <option value="__custom__" ${value && !options.includes(value) ? 'selected' : ''}>Other model id…</option>
    </select>
    <input id="f-model-custom" class="model-custom" type="text" placeholder="type a model id" ${value && !options.includes(value) ? '' : 'hidden'}></div>`;
}

function readForm(form) {
  const fd = new FormData(form);
  const req = {};
  for (const [k, v] of fd.entries()) {
    if (k === 'benches') continue;
    if (v === '') continue;
    req[k] = ['port', 'retries'].includes(k) ? Number(v) : v;
  }
  form.querySelectorAll('input[type="checkbox"]').forEach(cb => {
    if (cb.name) req[cb.name] = cb.checked;
  });
  if (req.model === '__custom__') {
    const custom = $('#f-model-custom')?.value.trim();
    if (custom) req.model = custom; else delete req.model;
  }
  req.benches = fd.getAll('benches');
  return req;
}

function closeModal() { document.querySelector('.modal-backdrop')?.remove(); }

function openModal(title, bodyHtml) {
  closeModal();
  const wrap = document.createElement('div');
  wrap.className = 'modal-backdrop';
  wrap.innerHTML = `<div class="card modal-card modal-resizable">
    <div class="card-head"><h2 style="margin:0">${esc(title)}</h2>
      <button class="btn btn-sm" type="button" data-close aria-label="Close">✕</button></div>
    <pre class="modal-output">${esc(bodyHtml)}</pre>
    <div class="modal-actions"><button class="btn btn-sm" type="button" data-close>Close</button></div></div>`;
  document.body.appendChild(wrap);
  wrap.addEventListener('click', e => { if (e.target === wrap || e.target.closest('[data-close]')) closeModal(); });
}

function applyModelList(data) {
  state.models = data.models || [];
  const select = $('#f-model');
  if (select) {
    const current = select.value === '__custom__' ? $('#f-model-custom')?.value || '' : select.value;
    select.outerHTML = modelSelect(current);
    wireModelSelect();
  }
  const ctx = (data.models || []).find(m => m.id === ($('#f-model')?.value))?.context_length;
  if (ctx && $('#f-ctx') && !$('#f-ctx').value) $('#f-ctx').value = ctx;
}

// automatic refresh on entering the Run page is silent (the inference server may be
// busy with a benchmark run); only the explicit Refresh models button reports errors
async function refreshModels(endpoint, manual = false) {
  const key = JSON.stringify(endpoint || {});
  if (!manual && state.modelsKey === key && Date.now() - (state.modelsAt || 0) < 60000) {
    applyModelList({ models: state.models });
    return { models: state.models, ok: true, cached: true };
  }
  try {
    const data = await api('/api/models', { method: 'POST', body: JSON.stringify(endpoint) });
    applyModelList(data);
    state.modelsKey = key;
    state.modelsAt = Date.now();
    return data;
  } catch (e) {
    if (manual) toast(`models: ${e.message}`, true);
    else status('model list unavailable');
    return { models: state.models || [], ok: false };
  }
}

function wireModelSelect() {
  const select = $('#f-model');
  if (!select) return;
  select.onchange = () => {
    const custom = $('#f-model-custom');
    if (custom) {
      custom.hidden = select.value !== '__custom__';
      if (!custom.hidden) custom.focus();
    }
  };
}

function endpointFromForm() {
  const req = readForm($('#run-form'));
  return { host: req.host, port: req.port, scheme: req.scheme, path_prefix: req.path_prefix,
    api_key_env: req.api_key_env, api_key: req.api_key };
}

// ---- boot and routing ------------------------------------------------------
async function boot() {
  try {
    const stored = JSON.parse(localStorage.getItem('qb.live.dashRuns') || '[]');
    state.queueRuns = Array.isArray(stored) ? stored : [];
  } catch { state.queueRuns = []; }
  const [configData, benchData, ui] = await Promise.all([
    api('/api/config'), api('/api/benches'), api('/api/ui-settings').catch(() => null),
  ]);
  state.config = configData;
  state.defaults = configData.defaults || {};
  state.benches = benchData.benches || [];
  if (ui?.tables && Object.keys(ui.tables || {}).length) state.uiSettings = ui;
  else {
    try {
      const local = JSON.parse(localStorage.getItem('qb.ui.settings') || 'null');
      if (local?.tables && Object.keys(local.tables).length) state.uiSettings = local;
    } catch {}
  }
  if (!state.uiSettings.tables) state.uiSettings = { version: 1, tables: {} };
  $('#status-version').textContent = 'quality-bench';
  $('#status-root').textContent = `root: ${(configData.roots?.runs || '').split('/').pop()}`;
  state.health = await api('/api/health').catch(() => null);
  migrateLegacyQueue();
  window.addEventListener('hashchange', route);
  window.addEventListener('resize', () => document.querySelectorAll('.dt-filter-popover').forEach(el => el.remove()));
  state.chartMode = readChartMode();
  clearInterval(state.busyTicker);
  state.busyTicker = setInterval(refreshBusy, 3000);
  clearInterval(state.queueTicker);
  state.queueTicker = setInterval(updateQueueTimers, 1000);
  await route();
}

function detachLive() {
  stopProgressPolling();
  clearInterval(state.liveTicker);
  state.liveTicker = null;
  if (state.es) {
    try { state.es.close(); } catch { /* already closed */ }
    state.es = null;
  }
}

async function route() {
  const seq = ++state.routeSeq;
  detachLive();
  const hash = location.hash.replace(/^#\/?/, '') || 'run';
  const parts = hash.split('/').map(decodeURIComponent);
  setNav(parts[0]);
  const main = $('#main');
  try {
    if (parts[0] === 'run') await runView();
    else if (parts[0] === 'history') await historyView();
    else if (parts[0] === 'runs') await detailView(parts.slice(1));
    else if (parts[0] === 'compare') await compareView();
    else if (parts[0] === 'report') await reportView();
    else if (parts[0] === 'tools') await toolsView();
    else if (parts[0] === 'settings') settingsView();
    else if (parts[0] === 'about') aboutView();
    else main.innerHTML = notFound();
  } catch (e) {
    main.innerHTML = `<div class="card" style="border-color:var(--danger-border);background:var(--danger-soft)">
      <h1>Failed to load</h1><p>${esc(e.message)}</p></div>`;
  }
  main.focus();
  // a run in progress (or a job owned by this server) re-attaches by itself,
  // so leaving and returning to the Run page needs no manual Refresh
  applyBusyButtons();
  refreshBusy();
  reattachJob(seq);
}

function notFound() {
  return `<div class="card"><h1>Not found</h1><p><a href="#/run">Run a benchmark</a></p></div>`;
}

// ---- Run -------------------------------------------------------------------
async function runView() {
  const d = state.defaults;
  const selected = new Set(Array.isArray(d.benches) && d.benches.length ? d.benches : state.benches.map(b => b.key));
  $('#main').innerHTML = `
    <div class="page-head"><div><h1>Run a benchmark</h1>
      <p>One fresh container per bench against the inference endpoint, exactly like <code>./run.sh MODEL [RUN_ID] [NOTE] [SEED]</code>.</p></div>
      <div class="row" style="flex:0 0 auto">
        <button class="btn" id="preview">Preview</button>
        <button class="btn" id="add-queue" title="Remember these settings as the next entry of the run queue">Add to Queue</button>
        <button class="btn btn-primary" id="run">Run</button></div></div>
    <div id="form-error" class="card hidden" style="border-color:var(--danger-border);background:var(--danger-soft)"></div>
    <form id="run-form" class="card">
      <div class="card-head"><h2 style="margin:0">Endpoint</h2><span class="muted">models come from the server</span></div>
      <div class="row form-grid">
        ${field('host', 'Host', 'text', d.host)}
        ${field('port', 'Port', 'number', d.port)}
        ${field('scheme', 'Scheme', 'text', d.scheme)}
        ${field('path_prefix', 'Path prefix', 'text', d.path_prefix)}
      </div>
      <div class="row form-grid">
        ${modelSelect(d.model)}
        <div class="field" style="flex:0 0 auto"><label>&nbsp;</label>
          <button class="btn" id="refresh-models" type="button">Refresh models</button></div>
        ${field('api_key_env', 'API key env var', 'text', d.api_key_env)}
        ${field('provider', 'Provider override', 'text', d.provider)}
        ${field('api', 'Pi agent api', 'text', d.api)}
      </div>
      <div class="card-head" style="margin-top:18px"><h2 style="margin:0">Benches</h2>
        <span class="muted">all benches by default; uncheck to run a subset</span></div>
      <div class="chips">${state.benches.map(b =>
        `<label class="chip" title="${esc(b.label)} · ${b.questions} questions"><input type="checkbox" name="benches" value="${esc(b.key)}" ${selected.has(b.key) ? 'checked' : ''}> ${esc(b.short)} <span class="muted">${b.questions}</span></label>`).join('')}</div>
      <div class="card-head" style="margin-top:18px"><h2 style="margin:0">Run settings</h2></div>
      <div class="row form-grid">
        ${field('run_id', 'Run id (empty = timestamp)', 'text', '')}
        ${field('seed', 'Seed (empty = random)', 'text', d.seed)}
        ${field('temperature', 'Temperature', 'text', d.temperature)}
        ${field('retries', 'Retries per bench', 'number', d.retries, 'min="0"')}
        ${field('ctx', 'Context window (empty = auto)', 'text', d.ctx)}
        <div class="field"><label>&nbsp;</label><label class="chip"><input type="checkbox" name="resume"> RESUME existing run</label></div>
      </div>
      <div class="field"><label for="f-note">Note</label>
        <input id="f-note" name="note" type="text" placeholder="quant, context size, cache…"></div>
      <details><summary>Advanced</summary>
        <div class="row form-grid">
          ${field('ssh_target', 'SSH target for model file lookup', 'text', d.ssh_target)}
          ${field('skip_file_lookup', 'Skip GGUF file lookup', 'text', d.skip_file_lookup ? '1' : '0')}
        </div></details>
    </form>
    <div class="card" id="queue-card">
      <div class="card-head"><h2 style="margin:0">Run queue <span class="muted" id="queue-count"></span></h2>
        <button class="btn btn-sm" id="clear-queue" type="button">Clear queue</button></div>
      <div id="queue-list"></div>
      <p class="muted" id="queue-hint" style="margin:6px 0 0">Queue is stored on the server (survives a page refresh). Run starts every queued model one after another (each run is scored automatically); with no queued items Run starts the model from the form above.</p>
    </div>
    <div id="plan-panel" class="card hidden"><div class="card-head"><h2 style="margin:0">Resolved plan</h2></div><pre id="plan-out"></pre></div>
    <div id="live-panel" class="card hidden">
      <div class="card-head"><h2 style="margin:0" id="live-title">Running</h2>
        <button class="btn btn-danger" id="live-cancel">Cancel</button></div>
      ${livePanelHtml()}
      <div class="log" id="live-log" aria-live="polite"></div>
      ${liveDashHtml()}
      <div class="modal-actions"><a class="btn" id="live-open" href="#/history">History</a>
        <button class="btn" id="live-dashboard" hidden>Live Dashboard</button>
        <button class="btn" id="live-resume" data-needs-idle hidden>Resume run</button>
        <button class="btn btn-primary" id="live-score" data-needs-idle>Score this run</button></div>
    </div>`;
  wireModelSelect();
  $('#refresh-models').onclick = () => refreshModels(endpointFromForm(), true);
  $('#preview').onclick = previewPlan;
  $('#run').onclick = runAction;
  $('#add-queue').onclick = addToQueue;
  $('#clear-queue').onclick = async () => {
    try { await api('/api/queue/clear', { method: 'POST', body: '{}' }); await loadRunQueue(); renderRunQueue(); }
    catch (e) { toast(e.message, true); }
  };
  $('#live-cancel').onclick = cancelRunOrQueue;
  $('#live-score').onclick = () => scoreRun(state.job?.run_name);
  $('#live-resume').onclick = resumeDiskRun;
  $('#live-dashboard').onclick = toggleLiveDashboard;
  renderRunQueue();
  await loadRunQueue();
  await refreshModels(endpointFromForm());
}

function formError(msg) {
  const el = $('#form-error');
  el.textContent = msg;
  el.classList.remove('hidden');
}

async function previewPlan() {
  try {
    const plan = await api('/api/plan', { method: 'POST', body: JSON.stringify(readForm($('#run-form'))) });
    $('#plan-panel').classList.remove('hidden');
    $('#plan-out').textContent = JSON.stringify(plan, null, 2);
  } catch (e) { formError(e.message); }
}

function saveDashRuns() {
  try {
    if (state.queueRuns.length) localStorage.setItem('qb.live.dashRuns', JSON.stringify(state.queueRuns));
    else localStorage.removeItem('qb.live.dashRuns');
  } catch { /* storage unavailable */ }
}
function addDashRun(runName) {
  if (!runName || state.queueRuns.includes(runName)) return;
  state.queueRuns.push(runName);
  saveDashRuns();
}
function resetDashRuns() {
  state.queueRuns = [];
  state.liveDashHidden = new Set();
  state.liveDashRun = null;
  saveDashRuns();
}

async function addToQueue() {
  const req = readForm($('#run-form'));
  if (!req.model) return formError('Pick a model first.');
  $('#form-error').classList.add('hidden');
  try {
    await api('/api/queue/add', { method: 'POST', body: JSON.stringify({ run: req }) });
    await loadRunQueue();
    const count = (state.runQueue.items || []).length;
    status(`queued ${req.model} (${count} in queue)`);
  } catch (e) { toast(e.message, true); }
}

function formatDuration(value) {
  const s = Math.max(0, Math.round(Number(value) || 0));
  if (s < 60) return `${s}s`;
  const h = Math.floor(s / 3600);
  const m = Math.floor((s % 3600) / 60);
  const sec = s % 60;
  return h ? `${h}h ${m}m ${sec}s` : `${m}m ${sec}s`;
}

function queueStartMs(item) {
  const t = Date.parse(item.started || '');
  return Number.isFinite(t) ? t : null;
}

function queueBaseSeconds(item) {
  const n = Number(item.elapsed_s);
  return Number.isFinite(n) && n > 0 ? n : 0;
}

function queueElapsedSeconds(item, now = Date.now()) {
  const base = queueBaseSeconds(item);
  const start = queueStartMs(item);
  if (item.state === 'running') {
    return start == null ? (base || null) : base + Math.max(0, (now - start) / 1000);
  }
  const end = Date.parse(item.finished || '');
  if (start != null && Number.isFinite(end)) {
    return base + Math.max(0, (end - start) / 1000);
  }
  return base || null;
}

function queueTimeHtml(item) {
  const base = queueBaseSeconds(item);
  const start = queueStartMs(item);
  if (item.state === 'running') {
    if (start == null) return base ? `<span class="queue-time">${formatDuration(base)}</span>` : '—';
    return `<span class="queue-time" data-queue-base="${base}" data-queue-start="${esc(item.started)}" data-queue-running="1">${formatDuration(base + (Date.now() - start) / 1000)}</span>`;
  }
  const end = Date.parse(item.finished || '');
  if (start == null || !Number.isFinite(end)) return base ? `<span class="queue-time">${formatDuration(base)}</span>` : '—';
  return `<span class="queue-time" data-queue-base="${base}" data-queue-start="${esc(item.started)}" data-queue-end="${esc(item.finished)}">${formatDuration(base + (end - start) / 1000)}</span>`;
}

function updateQueueTimers() {
  const now = Date.now();
  document.querySelectorAll('.queue-time[data-queue-running]').forEach(el => {
    const start = Date.parse(el.dataset.queueStart || '');
    if (!Number.isFinite(start)) return;
    const base = Number(el.dataset.queueBase) || 0;
    const text = formatDuration(base + (now - start) / 1000);
    if (el.textContent !== text) el.textContent = text;
  });
}

function queueStatusText(item) {
  if (item.state === 'failed') {
    return `failed${item.error ? ` · ${item.error}` : ''}`;
  }
  return item.state || 'queued';
}

function queueBadgeClass(item) {
  return item.state === 'failed' ? 'badge-danger'
    : item.state === 'running' ? 'badge-info'
      : item.state === 'done' ? 'badge-success' : '';
}

function queueActionHtml(item) {
  const queuedIds = (state.runQueue?.items || [])
    .filter(i => i.state === 'queued').map(i => i.id);
  const idx = queuedIds.indexOf(item.id);
  const bits = [];
  if (item.state === 'queued') {
    bits.push(`<span class="queue-move-btns">
      <button class="btn btn-sm" type="button" data-queue-move="${esc(item.id)}" data-dir="up" aria-label="Move earlier" title="Move earlier" ${idx > 0 ? '' : 'disabled'}>▲</button>
      <button class="btn btn-sm" type="button" data-queue-move="${esc(item.id)}" data-dir="down" aria-label="Move later" title="Move later" ${idx >= 0 && idx < queuedIds.length - 1 ? '' : 'disabled'}>▼</button>
    </span>`);
  }
  if (item.state !== 'running') {
    bits.push(`<button class="btn btn-sm" type="button" data-queue-remove="${esc(item.id)}" aria-label="Remove from queue" title="Remove from queue">✕</button>`);
  }
  return bits.length ? `<span class="queue-actions">${bits.join(' ')}</span>` : '';
}

function queueColumns() {
  return [
    { key: 'order', label: '#', numeric: true, sortable: false, filter: false,
      always: true, render: r => r._order },
    { key: 'model', label: 'Model', always: true, value: r => r.model || '',
      render: r => `<span title="${esc(queueItemLabel(r))}">${esc(r.model || '—')}</span>` },
    { key: 'run', label: 'Run', always: true, value: r => r.run_name || r.run_id || '',
      render: r => {
        if (r.run_name && r.run_exists) {
          return `<a class="queue-link" href="#/runs/${encodeURIComponent(r.run_name)}" title="Open run details · ${esc(r.run_name)}">${esc(r.run_name)}</a>`;
        }
        if (r.run_name) return `<span title="${esc(r.run_name)}">${esc(r.run_name)}</span>`;
        return esc(r.run_id || '—');
      } },
    { key: 'status', label: 'Status', always: true, value: r => queueStatusText(r),
      render: r => `<span class="badge ${queueBadgeClass(r)}">${esc(queueStatusText(r))}</span>` },
    { key: 'score', label: 'Score', numeric: true, value: r => r.overall_acc ?? null,
      render: r => r.overall_acc == null ? '—' : `${num(r.overall_acc)}%` },
    { key: 'time', label: 'Time', numeric: true, filter: false,
      value: r => queueElapsedSeconds(r) ?? -1, render: r => queueTimeHtml(r) },
    { key: 'compactions', label: 'Compactions', numeric: true,
      value: r => r.compactions ?? null,
      render: r => r.compactions == null ? '—' : String(r.compactions) },
    { key: 'actions', label: '', always: true, sortable: false, filter: false,
      render: r => queueActionHtml(r) },
  ];
}

async function removeQueueItem(id) {
  try {
    await api('/api/queue/remove', { method: 'POST', body: JSON.stringify({ id }) });
    await loadRunQueue();
    renderRunQueue();
    refreshBusy();
  } catch (e) { toast(e.message, true); }
}

async function moveQueueItem(id, direction) {
  try {
    await api('/api/queue/reorder', { method: 'POST',
      body: JSON.stringify({ id, direction }) });
    await loadRunQueue();
    renderRunQueue();
    refreshBusy();
  } catch (e) { toast(e.message, true); }
}

function onQueueListClick(e) {
  const remove = e.target.closest('[data-queue-remove]');
  if (remove) { removeQueueItem(remove.dataset.queueRemove); return; }
  const move = e.target.closest('[data-queue-move]');
  if (move) { moveQueueItem(move.dataset.queueMove, move.dataset.dir); }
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
  const rows = items.map((item, i) => ({ ...item, _order: i + 1 }));
  if (!state.queueTable || state.queueTable.el !== host) {
    state.queueTable = table('run-queue', {
      key: 'run-queue', columns: queueColumns(), rows, minWidth: 1180,
      pageSize: 50, emptyText: 'Queue is empty.',
    });
    state.queueTable.mount(host);
    host.addEventListener('click', onQueueListClick);
  } else {
    state.queueTable.rows = rows;
    state.queueTable.renderBody();
  }
  const hint = $('#queue-hint');
  if (hint) {
    hint.textContent = 'Queue is stored on the server (survives a page refresh). '
      + 'Use ▲ ▼ to change the run order; Run starts every queued model one after another '
      + '(each run is scored automatically). Adding a model while another run is active arms it to start after the current run. '
      + 'With no queued items Run starts the model from the form above.';
  }
  updateRunActionButton();
}

function updateRunActionButton() {
  const btn = $('#run');
  if (!btn) return;
  const items = state.runQueue?.items || [];
  const queued = items.filter(i => i.state === 'queued').length;
  const runningItem = items.some(i => i.state === 'running');
  const queueLive = Boolean(state.runQueue?.active && (queued || runningItem));
  const job = state.activeJob;
  const busy = Boolean(job || state.activeRun || queueLive);
  if (busy) {
    const isQueue = Boolean(queueLive || (job?.queue && job.queue.total > 1) || queued > 1);
    btn.textContent = isQueue ? 'Cancel queue' : 'Cancel run';
    btn.className = 'btn btn-danger';
    btn.dataset.action = 'cancel';
    btn.title = isQueue ? 'Stop the queue; remaining items stay queued for resume' : 'Stop the running run';
    btn.disabled = false;
    return;
  }
  const stopped = items.some(i => i.state === 'failed'
    && /interrupt|stopped|exit code -15|-15/i.test(String(i.error || '')));
  btn.textContent = queued ? `${stopped ? 'Resume' : 'Run'} queue (${queued})` : 'Run';
  btn.className = 'btn btn-primary';
  btn.dataset.action = 'start';
  btn.title = queued ? 'Start or resume the queued runs' : 'Start the run from the form';
  btn.disabled = false;
}

function runAction() {
  const btn = $('#run');
  if (btn?.dataset.action === 'cancel') return cancelRunOrQueue();
  return startRun();
}

async function cancelRunOrQueue() {
  try {
    const res = await api('/api/queue/cancel', { method: 'POST', body: '{}' });
    status(res.cancelled ? 'cancelling…' : 'queue stopped');
    await loadRunQueue();
    await refreshBusy();
    updateRunActionButton();
  } catch (e) { toast(e.message, true); }
}

async function startRun() {
  const req = readForm($('#run-form'));
  $('#form-error').classList.add('hidden');
  try {
    const queued = (state.runQueue.items || []).filter(i => i.state === 'queued');
    if (queued.length) {
      const res = await api('/api/queue/start', { method: 'POST', body: '{}' });
      resetDashRuns();
      if (res.started === false) {
        status('queue armed');
        toast('queue armed — it starts when the current run finishes');
        await loadRunQueue();
        renderRunQueue();
        return;
      }
      mountLive(res);
      loadRunQueue();
      status(`queue started: ${res.queue?.total || queued.length} runs`);
      return;
    }
    if (!req.model) return formError('Pick a model first.');
    const job = await api('/api/runs', { method: 'POST', body: JSON.stringify(req) });
    resetDashRuns();
    mountLive(job);
  } catch (e) { formError(e.message); toast(e.message, true); }
}

async function scoreRun(runName) {
  if (!runName) return toast('no run name yet', true);
  try {
    const job = await api('/api/score', { method: 'POST', body: JSON.stringify({ run_name: runName }) });
    mountLive(job);
    status(`scoring ${runName}`);
  } catch (e) { toast(e.message, true); }
}

// ---- live job panel --------------------------------------------------------
function livePanelHtml() {
  return `<div class="progress-row">
      <div class="progress-head"><span>Overall</span><span class="muted" id="live-overall-text">0 / 0 questions</span></div>
      <div class="progress"><span id="live-progress"></span></div>
    </div>
    <div class="progress-row">
      <div class="progress-head"><span id="live-bench-label">Current bench</span><span class="muted" id="live-bench-text">—</span></div>
      <div class="progress"><span id="live-bench-progress"></span></div>
      <p class="muted live-bench-desc" id="live-bench-desc"></p>
    </div>
    <p class="muted" id="live-meta"></p>
    <p class="muted" id="live-queue" hidden></p>`;
}

function applyQueueInfo(q) {
  const el = $('#live-queue');
  if (!el) return;
  const parts = [];
  if (q && q.total > 1) {
    parts.push(`queue ${q.index}/${q.total}`);
    if ((q.done || []).length) parts.push(`done: ${q.done.join(', ')}`);
    if ((q.pending || []).length) parts.push(`next: ${q.pending.join(', ')}`);
  }
  if (!parts.length) { el.hidden = true; el.textContent = ''; return; }
  el.hidden = false;
  el.textContent = parts.join(' · ');
}

// the line under the bars has one writer, so bench and elapsed never overwrite
// each other (that made the line flicker every poll)
function renderLiveMeta() {
  const el = $('#live-meta');
  if (!el) return;
  const parts = [];
  if (state.liveBench) parts.push(state.liveBench);
  if (state.liveT0) {
    const elapsed = (Date.now() - state.liveT0) / 1000;
    parts.push(`elapsed ${formatElapsed(elapsed)}`);
  }
  const next = parts.join(' | ');
  if (el.textContent !== next) el.textContent = next;
}

function setLiveBench(text) {
  state.liveBench = text || '';
  renderLiveMeta();
}

function updateLiveBenchInfo(benchKey, label) {
  const bi = benchInfo(benchKey);
  const el = $('#live-bench-desc');
  if (!el) return;
  if (!bi || (!bi.full && !bi.desc)) { el.textContent = ''; return; }
  const name = bi.full || label || '';
  el.innerHTML = `<strong>${esc(name)}</strong>${bi.desc ? ` — ${esc(bi.desc)}` : ''}`;
}

// bench line above the log, from a progress snapshot
function applyQuestionsMeta(d) {
  if (!d) return;
  const cur = d.current;
  if (cur && d.of) {
    const bi = benchInfo(cur.bench);
    const full = bi && bi.full && bi.full !== cur.label ? ` — ${bi.full}` : '';
    setLiveBench(`bench ${d.index}/${d.of}: ${cur.label}${full}`);
    updateLiveBenchInfo(cur.bench, cur.label);
    return;
  }
  const overall = d.overall || {};
  if (overall.total && overall.answered >= overall.total) setLiveBench('all benches complete');
  else if (d.status === 'partial') setLiveBench('partial run — not all benches complete');
  else setLiveBench('');
}

// two bars: questions answered across the whole run, and within the running bench
function applyQuestions(d) {
  if (Array.isArray(d?.benches)) state.selectedBenches = d.benches;
  const overall = d?.overall || { answered: 0, total: 0, percent: 0 };
  const pct = overall.total
    ? Math.min(100, Math.round((overall.answered / overall.total) * 1000) / 10) : 0;
  const bar = $('#live-progress');
  if (bar) bar.style.width = `${pct}%`;
  const text = $('#live-overall-text');
  if (text) text.textContent = overall.total
    ? `${overall.answered} / ${overall.total} questions (${pct}%)`
    : 'counting questions…';

  const cur = d?.current;
  const curPct = cur && cur.total ? Math.min(100, (cur.answered / cur.total) * 100) : 0;
  const cbar = $('#live-bench-progress');
  if (cbar) cbar.style.width = `${curPct}%`;
  const clabel = $('#live-bench-label');
  if (clabel) clabel.textContent = cur ? cur.label : 'Current bench';
  const ctext = $('#live-bench-text');
  if (ctext) ctext.textContent = cur ? `${cur.answered} / ${cur.total} questions` : '—';
  updateLiveBenchInfo(cur ? cur.bench : '', cur ? cur.label : '');
}

// progress is a function of the run directory, so it keeps working for a job
// started by an older server (no `questions` events) or before a server restart
function startProgressPolling(runName) {
  stopProgressPolling();
  const tick = async () => {
    try {
      const snap = await api(`/api/runs/${encodeURIComponent(runName)}/progress`);
      applyQuestions(snap);
      applyQuestionsMeta(snap);
      if (state.logPoll) await refreshDiskLog(runName);
      if (state.liveDash) await refreshLiveDash(runName);
      if (snap.active) {
        state.inactivePolls = 0;
        return;
      }
      // the run.sh process may not have spawned yet, or just exited: three
      // empty polls in a row mean the run is over
      state.inactivePolls = (state.inactivePolls || 0) + 1;
      if (state.inactivePolls >= 3 && state.job) {
        state.diskRunDone = true;
        finishLive(snap.status === 'complete' ? 'completed' : snap.status);
        stopProgressPolling();
      }
    } catch {
      state.inactivePolls = (state.inactivePolls || 0) + 1;
    }
  };
  state.progressTicker = setInterval(tick, 2500);
  tick();
}

function stopProgressPolling() {
  clearInterval(state.progressTicker);
  state.progressTicker = null;
}

// the log of a run with no SSE stream: run.log (written by run.sh) or the
// rendered pi event stream for runs started before run.log existed
async function refreshDiskLog(runName) {
  try {
    const data = await api(`/api/runs/${encodeURIComponent(runName)}/log?limit=1000`);
    const el = $('#live-log');
    if (!el) return;
    const text = (data.lines || []).join('\n');
    const next = text ? `${text}\n` : '';
    if (el.textContent === next) return;
    const atBottom = el.scrollHeight - el.scrollTop - el.clientHeight < 48;
    el.textContent = next;
    if (atBottom) el.scrollTop = el.scrollHeight;
  } catch { /* run dir not created yet */ }
}

const LIVE_CURVES_KEY = 'qb.live.curves';

function readLiveCurveMap() {
  try {
    const raw = JSON.parse(localStorage.getItem(LIVE_CURVES_KEY) || '{}');
    return raw && typeof raw === 'object' && !Array.isArray(raw) ? raw : {};
  } catch { return {}; }
}

function ensureLiveDashHidden(runName) {
  if (runName && state.liveDashRun !== runName) {
    const saved = readLiveCurveMap()[runName];
    state.liveDashRun = runName;
    state.liveDashHidden = new Set(Array.isArray(saved) ? saved : []);
  }
  if (!state.liveDashHidden) state.liveDashHidden = new Set();
  return state.liveDashHidden;
}

function saveLiveDashHidden() {
  const runName = state.liveDashRun || state.liveDashSeries?.runName;
  if (!runName) return;
  const map = readLiveCurveMap();
  map[runName] = [...(state.liveDashHidden || new Set())];
  try { localStorage.setItem(LIVE_CURVES_KEY, JSON.stringify(map)); } catch { /* storage blocked */ }
}

function liveDashHtml() {
  return `<div id="live-dash-panel" hidden>
      <div class="card-head" style="margin:14px 0 0;gap:10px;flex-wrap:wrap">
        <h3 style="margin:0">Live cumulative accuracy</h3>
        <label class="muted" for="live-dash-mode" style="margin:0;font-size:15px;display:inline-flex;align-items:center;gap:6px">Y values
          <select id="live-dash-mode" style="width:auto;min-width:155px;min-height:34px;padding:4px 8px;font-size:15px">
            <option value="percent">Percent (%)</option><option value="correct">Correct answers</option><option value="time">Time spent</option>
          </select></label>
        <span class="muted" id="live-dash-note"></span>
      </div>
      <div class="chips" id="live-dash-models" style="margin:8px 0 10px"></div>
      <div class="chart-wrap" id="live-dash-chart"></div>
      <div class="chart-legend" id="live-dash-legend"></div>
    </div>`;
}

function bindLiveDashMode() {
  const sel = $('#live-dash-mode');
  if (!sel) return;
  sel.value = state.chartMode;
  sel.onchange = () => { setChartMode(sel.value); paintLiveDash(); };
}

// cumulative curves recomputed from the recorded answers as they arrive; a queue
// draws one curve per run (finished runs keep their colour, the running one grows)
async function refreshLiveDash(runName) {
  if (!state.liveDash || !runName) return;
  bindLiveDashMode();
  const host = $('#live-dash-chart');
  if (!host) return;
  try {
    const queue = state.job?.queue;
    // include runs finished in earlier queue batches / before a server restart;
    // queue.done only carries the current batch
    const persistedDone = ((state.runQueue && state.runQueue.items) || [])
      .filter(i => i && i.state === 'done' && i.run_name)
      .map(i => i.run_name);
    const history = [...persistedDone, ...state.queueRuns,
      ...((queue && queue.total > 1) ? (queue.done || []) : [])];
    const names = [...new Set([...history, runName])].slice(-12);
    const [curves, progresses, metas] = await Promise.all([
      Promise.all(names.map(n =>
        api(`/api/runs/${encodeURIComponent(n)}/curve`).catch(() => null))),
      Promise.all(names.map(n =>
        api(`/api/runs/${encodeURIComponent(n)}/progress`).catch(() => null))),
      Promise.all(names.map(n => getRunTiming(n).catch(() => null))),
    ]);
    if (!state.liveDash) return;
    ensureLiveDashHidden(runName);
    const keys = state.selectedBenches || (state.benches || []).map(b => b.key);
    const planned = (state.benches || [])
      .filter(b => b.key !== 'humaneval' && keys.includes(b.key))
      .reduce((sum, b) => sum + (b.questions || 0), 0);
    const humanevalQ = (state.benches || []).find(b => b.key === 'humaneval')?.questions || 30;
    const series = [];
    names.forEach((name, i) => {
      const curve = curves[i];
      if (!curve) return;
      let points = (curve.points || []).slice();
      let answered = curve.answered || 0;
      let pending = curve.pending;
      // Older servers had no ClassEval/Polyglot points in /curve. Follow the
      // live progress endpoint so the line still grows while code tasks finish.
      if (pending === undefined && progresses[i]?.overall && points.length) {
        const target = Math.max(0, Math.min(planned || 1e9,
          (progresses[i].overall.answered || 0) - humanevalQ));
        if (target > answered) {
          const lastAcc = points[points.length - 1][1];
          for (let x = answered + 1; x <= target; x += 1) points.push([x, lastAcc]);
          pending = target - answered;
          answered = target;
        }
      }
      const meta = metas[i];
      series.push({ name, runName: name, color: PALETTE[i % PALETTE.length],
        points, curve, answered, pending,
        timeAt: curve && meta ? x => curveTimeAt(curve, meta, x) : null });
    });
    state.liveDashSeries = { runName, series, planned: planned || 1 };
    renderLiveDashModels(series);
    paintLiveDash();
  } catch { /* run dir not created yet */ }
}

function renderLiveDashModels(series) {
  const host = $('#live-dash-models');
  if (!host) return;
  const hidden = ensureLiveDashHidden(state.liveDashRun);
  const key = series.map(se => `${se.runName}:${se.color}`).join('|');
  if (host.dataset.liveModelsKey !== key) {
    host.dataset.liveModelsKey = key;
    host.innerHTML = series.map(se => {
      const checked = hidden.has(se.runName) ? '' : 'checked';
      return `<label class="chip" title="${esc(se.runName)}"><input type="checkbox" data-live-curve="${esc(se.runName)}" ${checked}> <span class="chart-swatch" style="background:${se.color}"></span> ${esc(se.name)}</label>`;
    }).join('');
    host.querySelectorAll('[data-live-curve]').forEach(cb => {
      cb.onchange = () => {
        const name = cb.dataset.liveCurve;
        if (cb.checked) hidden.delete(name);
        else hidden.add(name);
        saveLiveDashHidden();
        paintLiveDash();
      };
    });
  } else {
    host.querySelectorAll('[data-live-curve]').forEach(cb => {
      cb.checked = !hidden.has(cb.dataset.liveCurve);
    });
  }
}

function paintLiveDash() {
  const host = $('#live-dash-chart');
  const data = state.liveDashSeries;
  if (!host || !data) return;
  const legend = $('#live-dash-legend');
  const note = $('#live-dash-note');
  const hidden = ensureLiveDashHidden(data.runName);
  const visible = data.series.filter(se => !hidden.has(se.runName));
  if (!data.series.length) {
    host.innerHTML = '<p class="muted">Waiting for curve data…</p>';
    if (legend) legend.innerHTML = '';
    return;
  }
  if (!visible.length) {
    host.innerHTML = '<p class="muted">All curves are hidden — tick a model above to show it.</p>';
    if (legend) legend.innerHTML = '';
    if (note) note.textContent = `${data.series.length} runs available`;
    return;
  }
  let xMax = data.planned || 1;
  let longest = null;
  let longestInfo = null;
  visible.forEach(se => {
    xMax = Math.max(xMax, se.answered || 0);
    if (!longest || (se.answered || 0) >= (longestInfo?.answered || 0)) {
      longest = se.curve;
      longestInfo = se;
    }
  });
  const segments = [];
  let start = 0;
  for (const b of (longest?.benches || [])) {
    const bi = benchInfo(b.bench) || {};
    segments.push({ start, end: b.end, label: b.short, bench: b.bench,
      full: bi.full || b.label || b.short, desc: bi.desc || '',
      total: b.total || (b.end - start) });
    start = b.end;
  }
  host.innerHTML = lineChartSvg({ series: visible, segments, xMax, mode: state.chartMode });
  attachLineHover(host, { series: visible, xMax, segments, mode: state.chartMode });
  if (legend) {
    legend.innerHTML = visible.map(se =>
      `<span class="chart-legend-item" title="${esc(se.name)}"><span class="chart-swatch" style="background:${se.color}"></span>${esc(se.name)}</span>`).join('');
  }
  if (note && longestInfo) {
    const extra = data.series.length > 1
      ? ` · ${visible.length} of ${data.series.length} curves shown` : '';
    const pending = longestInfo.pending || 0;
    const graded = longest?.graded_answered;
    const acc = longest?.overall_acc;
    note.textContent = `${longestInfo.name}: ${longestInfo.answered} answered`
      + (pending ? ` · ${pending} pending grading` : '')
      + ` · overall ${acc == null ? '—' : acc + '%'}`
      + (graded != null ? ` (${graded} graded)` : '')
      + `${extra} · HumanEval excluded`;
  }
}

// the Live Dashboard open state belongs to a run and survives navigation and a
// page reload: closing it is remembered too
function queueItemLabel(item) {
  const bits = [item.model];
  if (item.run_id) bits.push(`run ${item.run_id}`);
  if (item.note) bits.push(item.note);
  const benches = Array.isArray(item.benches) && item.benches.length ? item.benches : null;
  if (benches && benches.length < 10) bits.push(benches.join(','));
  if (item.seed) bits.push(`seed ${item.seed}`);
  return bits.join(' · ');
}

// earlier builds kept the queue only in localStorage: move those entries to the
// server queue once, then forget the local copy
async function migrateLegacyQueue() {
  let legacy = null;
  try {
    legacy = JSON.parse(localStorage.getItem('qb.run.queue') || 'null');
  } catch { legacy = null; }
  if (!Array.isArray(legacy)) return;
  for (const req of legacy) {
    if (!req || !req.model) continue;
    try {
      await api('/api/queue/add', { method: 'POST', body: JSON.stringify({ run: req }) });
    } catch { /* server unavailable */ }
  }
  try { localStorage.removeItem('qb.run.queue'); } catch { /* storage blocked */ }
}

let queueCompactionCache = { at: 0, map: new Map() };

async function enrichQueueCompactions(data) {
  const items = data.items || [];
  if (!items.some(i => i.compactions === undefined && i.run_exists)) return;
  if (Date.now() - queueCompactionCache.at > 15000) {
    try {
      const runs = (await api('/api/runs')).runs || [];
      queueCompactionCache = {
        at: Date.now(),
        map: new Map(runs.map(r => [r.run_name, r.compactions ?? null])),
      };
    } catch { return; }
  }
  for (const item of items) {
    if (item.compactions === undefined) {
      item.compactions = queueCompactionCache.map.has(item.run_name)
        ? queueCompactionCache.map.get(item.run_name) : null;
    }
  }
}

async function loadRunQueue() {
  try {
    const data = await api('/api/queue');
    await enrichQueueCompactions(data);
    const next = { active: Boolean(data.active), items: data.items || [] };
    const changed = JSON.stringify(next) !== JSON.stringify(state.runQueue);
    state.runQueue = next;
    if (changed && currentPage() === 'run') renderRunQueue();
  } catch { /* queue unavailable */ }
}

const LIVE_DASH_KEY = 'qb.live.dashboard';
function readLiveDash() {
  try { return localStorage.getItem(LIVE_DASH_KEY) || ''; } catch { return ''; }
}
function saveLiveDash(runName) {
  try {
    if (runName) localStorage.setItem(LIVE_DASH_KEY, runName);
    else localStorage.removeItem(LIVE_DASH_KEY);
  } catch { /* storage unavailable */ }
}
function setLiveDashOpen(runName, open) {
  state.liveDash = Boolean(open && runName);
  const panel = $('#live-dash-panel');
  if (panel) panel.hidden = !state.liveDash;
  if (state.liveDash) refreshLiveDash(runName);
}
function restoreLiveDash(runName, queue) {
  const stored = readLiveDash();
  const wanted = Boolean(runName) && (stored === runName
    || Boolean(queue && queue.total > 1 && (queue.done || []).includes(stored))
    || Boolean(stored && state.queueRuns.includes(stored)));
  state.liveDash = Boolean(wanted);
  const panel = $('#live-dash-panel');
  if (panel) panel.hidden = !state.liveDash;
}
function toggleLiveDashboard() {
  const runName = state.job?.run_name;
  const panel = $('#live-dash-panel');
  if (!panel || !runName) return;
  const open = panel.hidden;
  setLiveDashOpen(runName, open);
  saveLiveDash(open ? runName : '');
}

function mountLive(job) {
  if (!job || !job.job_id) return;
  const prev = state.job;
  if (prev && prev.mode === 'run' && prev.run_name && prev.run_name !== job.run_name) {
    addDashRun(prev.run_name);
  }
  for (const done of job.queue?.done || []) addDashRun(done);
  state.job = job;
  state.activeJob = job;
  updateRunActionButton();
  restoreLiveDash(job.mode === 'run' ? job.run_name : '', job.queue);
  state.diskRun = null;
  state.diskRunDone = false;
  state.inactivePolls = 0;
  state.logPoll = job.mode === 'run' && Boolean(job.run_name);
  state.liveBench = '';
  state.queueRuns = [];
  $('#active-job').hidden = false;
  $('#active-job').textContent = `${job.mode} ${job.run_name}`;
  applyQueueInfo(job.queue);
  const panel = $('#live-panel');
  if (panel) {
    panel.classList.remove('hidden');
    $('#live-title').textContent = `${job.mode} · ${job.run_name}`;
    $('#live-log').textContent = '';
    $('#live-open').href = `#/runs/${encodeURIComponent(job.run_name)}`;
    $('#live-score').hidden = job.mode !== 'run';
    $('#live-dashboard').hidden = job.mode !== 'run';
  }
  applyQuestions(job.questions || null);
  refreshBusy();
  if (currentPage() === 'run') loadRunQueue();
  if (job.mode === 'run') startProgressPolling(job.run_name);
  state.liveT0 = Date.parse(job.created_at) || Date.now();
  clearInterval(state.liveTicker);
  state.liveTicker = setInterval(updateLiveMeta, 1000);
  $('#connection').textContent = 'live';
  if (state.es) state.es.close();
  const es = new EventSource(`/api/jobs/${job.job_id}/events`);
  state.es = es;
  es.addEventListener('log', ev => {
    if (!state.logPoll) appendLog(JSON.parse(ev.data).message);
  });
  es.addEventListener('progress', ev => {
    const d = JSON.parse(ev.data);
    const bi = benchInfo(d.bench);
    const full = bi && bi.full && bi.full !== (d.label || d.bench) ? ` — ${bi.full}` : '';
    setLiveBench(`bench ${d.index}/${d.total}: ${d.label || d.bench}${full}`);
    updateLiveBenchInfo(d.bench, d.label);
  });
  es.addEventListener('questions', ev => {
    const d = JSON.parse(ev.data);
    applyQuestions(d);
    applyQuestionsMeta(d);
  });
  es.addEventListener('status', ev => {
    const d = JSON.parse(ev.data);
    status(d.status);
    if (d.queue) applyQueueInfo(d.queue);
  });
  es.addEventListener('step', ev => {
    const d = JSON.parse(ev.data);
    if (!state.job) return;
    const prevName = state.job.run_name;
    for (const done of d.queue?.done || []) addDashRun(done);
    state.job.run_name = d.run_name;
    state.job.queue = d.queue;
    applyQueueInfo(d.queue);
    const title = $('#live-title');
    if (title) title.textContent = `${state.job.mode} · ${d.run_name}`;
    const open = $('#live-open');
    if (open) open.href = `#/runs/${encodeURIComponent(d.run_name)}`;
    const chip = $('#active-job');
    if (chip) chip.textContent = `${state.job.mode} ${d.run_name}`;
    if (state.job.mode === 'run' && prevName !== d.run_name) {
      const log = $('#live-log');
      if (log) log.textContent = '';
      state.liveT0 = Date.now();
      state.inactivePolls = 0;
      state.logPoll = Boolean(d.run_name);
      startProgressPolling(d.run_name);
      refreshDiskLog(d.run_name);
    }
    if (state.liveDash) {
      saveLiveDash(d.run_name);
      refreshLiveDash(d.run_name);
    }
    loadRunQueue();
  });
  es.addEventListener('done', ev => {
    const d = JSON.parse(ev.data);
    if (d.queue && state.job) {
      state.job.queue = d.queue;
      applyQueueInfo(d.queue);
    }
    finishLive(d.status);
    es.close();
    loadRunQueue();
    refreshBusy();
    if (d.status === 'completed') refreshAfter(d.run_name);
  });
  es.onopen = () => { $('#connection').textContent = 'live'; };
  es.addEventListener('error', ev => {
    // DOM EventSource errors have no data; only a server-sent `event: error` payload is fatal.
    if (!ev || typeof ev.data !== 'string') {
      $('#connection').textContent = 'reconnecting';
      return;
    }
    let msg = 'job failed';
    try { msg = JSON.parse(ev.data).message || msg; } catch {}
    finishLive('failed');
    toast(msg, true);
    es.close();
  });
  es.onerror = () => {
    $('#connection').textContent = 'reconnecting';
    scheduleActiveResync();
  };
}

function appendLog(line) {
  const el = $('#live-log');
  if (!el) return;
  el.textContent += `${line}\n`;
  el.scrollTop = el.scrollHeight;
}

function updateLiveMeta() {
  renderLiveMeta();
}

function finishLive(statusText) {
  clearInterval(state.liveTicker);
  stopProgressPolling();
  if (state.job && state.activeJob?.job_id === state.job.job_id) state.activeJob = null;
  if (state.job?.run_name && state.activeRun === state.job.run_name) state.activeRun = null;
  updateRunActionButton();
  const cancelBtn = $('#live-cancel');
  if (cancelBtn) cancelBtn.hidden = true;
  const scoreBtn = $('#live-score');
  if (scoreBtn) scoreBtn.hidden = !state.job || state.job.mode !== 'run';
  const resumeBtn = $('#live-resume');
  if (resumeBtn) resumeBtn.hidden = !state.diskRun?.resume;
  if (state.liveDash) refreshLiveDash(state.job?.run_name);
  $('#connection').textContent = 'idle';
  $('#active-job').hidden = true;
  const title = $('#live-title');
  if (title) title.textContent = `${statusText} · ${state.job?.run_name || ''}`;
  status(statusText);
  const runName = state.job?.run_name;
  if (runName) {
    refreshDiskLog(runName);
    refreshFinalProgress(runName);
  }
}

async function refreshFinalProgress(runName) {
  try {
    const snap = await api(`/api/runs/${encodeURIComponent(runName)}/progress`);
    if (state.job?.run_name !== runName) return;
    applyQuestions(snap);
    applyQuestionsMeta(snap);
  } catch { /* run dir gone */ }
}

async function refreshAfter(runName) {
  try {
    if (location.hash.startsWith('#/runs/')) await route();
  } catch { /* view not loaded */ }
}

function currentPage() {
  return location.hash.replace(/^#\/?/, '').split('/')[0] || 'run';
}

// the live components (bars, log, Live Dashboard) belong to the Run page only;
// on other pages just the top-bar chip points at the running job
async function reattachJob(seq) {
  const page = currentPage();
  try {
    const jobs = (await api('/api/jobs')).jobs || [];
    if (seq !== undefined && seq !== state.routeSeq) return;
    const job = jobs.find(j => j.status === 'queued' || j.status === 'running');
    const chip = $('#active-job');
    if (page !== 'run') {
      let running = job || null;
      if (!running) {
        const act = await api('/api/active');
        if (seq !== undefined && seq !== state.routeSeq) return;
        if (act.run) running = { mode: 'run', run_name: act.run.run_name };
      }
      if (chip) {
        chip.hidden = !running;
        if (running) chip.textContent = `${running.mode} ${running.run_name}`;
      }
      return;
    }
    if (job) {
      ensureLivePanel();
      return mountLive(job);
    }
    const act = await api('/api/active');
    if (seq !== undefined && seq !== state.routeSeq) return;
    // only a process that is running right now gets a live panel
    if (act.run) return attachDiskRun(act.run, true);
    if (chip) chip.hidden = true;
  } catch { /* job list or active scan unavailable */ }
}

function ensureLivePanel() {
  if ($('#live-panel')) return;
  $('#main').insertAdjacentHTML('beforeend', `<div class="card" id="live-panel">
    <div class="card-head"><h2 style="margin:0" id="live-title">Running</h2>
      <button class="btn btn-danger" id="live-cancel">Cancel</button></div>
    ${livePanelHtml()}
    <div class="log" id="live-log"></div>
    ${liveDashHtml()}
    <div class="modal-actions"><a class="btn" id="live-open" href="#/history">History</a>
      <button class="btn" id="live-dashboard" hidden>Live Dashboard</button>
      <button class="btn" id="live-resume" data-needs-idle hidden>Resume run</button>
      <button class="btn btn-primary" id="live-score" data-needs-idle>Score this run</button></div></div>`);
  $('#live-resume').onclick = resumeDiskRun;
  $('#live-dashboard').onclick = toggleLiveDashboard;
  $('#live-cancel').onclick = cancelRunOrQueue;
  $('#live-score').onclick = () => scoreRun(state.job?.run_name);
}

// A run started by the CLI, or owned by a server process that has since
// restarted: no job in memory, only the run directory and the run.sh process.
// `live` false means the process is gone and this is the parked partial run.
function attachDiskRun(snap, live = true) {
  ensureLivePanel();
  if (state.es) {
    try { state.es.close(); } catch { /* already closed */ }
    state.es = null;
  }
  const sameRun = state.job?.run_name === snap.run_name
    || state.diskRun?.run_name === snap.run_name;
  const keepT0 = live && sameRun && state.liveT0 ? state.liveT0 : null;
  $('#live-panel').classList.remove('hidden');
  $('#live-title').textContent = live ? `run · ${snap.run_name}`
    : `partial run · ${snap.run_name}`;
  $('#live-open').href = `#/runs/${encodeURIComponent(snap.run_name)}`;
  $('#live-cancel').hidden = true;
  $('#live-score').hidden = live;
  $('#live-resume').hidden = live || !snap.resume;
  state.diskRun = snap;
  state.activeJob = null;
  state.activeRun = live ? snap.run_name : null;
  updateRunActionButton();
  state.job = { mode: 'run', run_name: snap.run_name,
    created_at: new Date().toISOString() };
  state.diskRunDone = false;
  state.inactivePolls = 0;
  state.logPoll = Boolean(live);
  restoreLiveDash(live ? snap.run_name : '');
  if ($('#live-dashboard')) $('#live-dashboard').hidden = !live;
  state.liveT0 = live ? (keepT0 || Date.now()) : null;
  state.liveBench = live ? '' : `${snap.overall.answered} / ${snap.overall.total} questions answered before the run stopped`;
  $('#active-job').hidden = false;
  $('#active-job').textContent = `${live ? 'run' : 'partial'} ${snap.run_name}`;
  $('#connection').textContent = live ? 'live' : 'idle';
  clearInterval(state.liveTicker);
  if (live) {
    state.liveTicker = setInterval(updateLiveMeta, 1000);
    status('running');
    startProgressPolling(snap.run_name);
  } else {
    renderLiveMeta();
    status('partial');
    refreshDiskLog(snap.run_name);
  }
  if (live) refreshDiskLog(snap.run_name);
  applyQuestions(snap);
  applyQuestionsMeta(snap);
}

function resumeBenchKeys() {
  const keys = (state.benches || []).map(b => b.key).filter(k => k && k !== '__custom__');
  return keys.length ? keys : null;
}

async function resumeDiskRun() {
  const snap = state.diskRun;
  if (!snap?.model || !snap?.run_id) {
    return toast('cannot resume: this run has no recorded model id', true);
  }
  const body = { model: snap.model, run_id: snap.run_id, resume: true };
  const allKeys = resumeBenchKeys();
  if (allKeys) body.benches = allKeys;
  else if (snap.benches) body.benches = snap.benches;
  if (snap.seed !== undefined && snap.seed !== '') body.seed = snap.seed;
  if (snap.ctx !== undefined && snap.ctx !== '') body.ctx = snap.ctx;
  try {
    const job = await api('/api/runs', { method: 'POST', body: JSON.stringify(body) });
    resetDashRuns();
    mountLive(job);
    status(`resuming ${snap.run_name}`);
  } catch (e) { toast(e.message, true); }
}

// ---- model launch parameters (meta.params, parsed from llama-swap config) ----
const PARAM_LABELS = {
  engine: 'Engine', key: 'llama-swap entry', ctx: 'Context size',
  kv: 'KV cache', draft_kv: 'Draft KV cache', spec: 'Speculative decoding',
  draft_tokens: 'Draft tokens', draft_model: 'Draft model', mtp: 'MTP',
  reasoning_effort: 'Reasoning effort', reasoning_budget: 'Reasoning budget',
  reasoning_preserve: 'Reasoning preserve', temp: 'Temperature', top_k: 'top_k',
  top_p: 'top_p', min_p: 'min_p', repeat_penalty: 'Repeat penalty',
  batch: 'Batch size', ubatch: 'Micro-batch', flash_attn: 'Flash attention',
  parallel: 'Parallel slots', ngl: 'GPU layers', threads: 'Threads',
  draft_ngl: 'Draft GPU layers', device: 'Device', kv_resident: 'KV resident (MiB)',
  expert_cache: 'Expert cache', moe_overlap: 'MoE CPU overlap',
  cache_ram: 'Cache RAM (MiB)', cache_reuse: 'Cache reuse', prefill: 'Prefill',
  jinja: 'Jinja templates', metrics: 'Metrics',
};

function specLabel(p) {
  if (!p) return '—';
  const st = p.spec || (p.mtp ? 'mtp' : '');
  const parts = [];
  if (st) parts.push(st);
  if (p.draft_tokens != null) parts.push(`×${p.draft_tokens}`);
  else if (p.mtp && st && st.toLowerCase() !== 'mtp') parts.push('mtp');
  return parts.length ? parts.join(' ') : '—';
}

function reasoningLabel(p) {
  if (!p) return '—';
  const parts = [];
  if (p.reasoning_effort) parts.push(p.reasoning_effort);
  if (p.reasoning_budget != null) parts.push(`budget ${p.reasoning_budget}`);
  if (p.reasoning_preserve === false) parts.push('no preserve');
  return parts.length ? parts.join(' / ') : '—';
}

function fmtParam(value) {
  if (typeof value === 'boolean') return value ? 'on' : 'off';
  return String(value);
}

function paramsTable(params) {
  const entries = Object.entries(params || {});
  if (!entries.length) return '<p class="muted">No model parameters recorded for this run.</p>';
  const known = Object.keys(PARAM_LABELS);
  entries.sort((a, b) => {
    const ia = known.indexOf(a[0]);
    const ib = known.indexOf(b[0]);
    return (ia < 0 ? 999 : ia) - (ib < 0 ? 999 : ib) || a[0].localeCompare(b[0]);
  });
  return `<table><tbody>${entries.map(([k, v]) =>
    `<tr><th style="width:220px" title="${esc(k)}">${esc(PARAM_LABELS[k] || k)}</th><td class="mono">${esc(fmtParam(v))}</td></tr>`).join('')}</tbody></table>`;
}

// continue an incomplete run with RESUME=1 and show it on the Run page
async function resumeRunByName(runName) {
  if (!runName) return toast('pick a run first', true);
  try {
    const entry = await api(`/api/runs/${encodeURIComponent(runName)}`);
    if (entry.active) return toast('this run is already running', true);
    if (entry.status === 'complete') return toast('this run is already complete', true);
    const info = entry.resume || {};
    if (!info.model || !info.run_id) {
      return toast('cannot resume: no model / run id recorded for this run', true);
    }
    const body = { model: info.model, run_id: info.run_id, resume: true };
    const allKeys = resumeBenchKeys();
    if (allKeys) body.benches = allKeys;
    else if (info.benches) body.benches = info.benches;
    if (info.seed !== undefined && info.seed !== '') body.seed = info.seed;
    if (info.ctx !== undefined && info.ctx !== '') body.ctx = info.ctx;
    const job = await api('/api/runs', { method: 'POST', body: JSON.stringify(body) });
    resetDashRuns();
    status(`resuming ${runName}`);
    if (currentPage() === 'run') mountLive(job);
    else location.hash = '#/run';
  } catch (e) { toast(e.message, true); }
}

// ---- History ---------------------------------------------------------------
const HISTORY_COLS = [
  { key: 'select', label: '', always: true, filter: false, sortable: false,
    render: r => `<input type="checkbox" class="cmp" data-run="${esc(r.run_name)}">` },
  { key: 'resume', label: '', always: true, filter: false, sortable: false,
    render: r => {
      if (r.active) {
        return `<button class="btn btn-sm" type="button" data-goto-run="${esc(r.run_name)}" title="Open the live run on the Run page">Live</button>`;
      }
      if (r.status === 'complete') return '';
      return `<button class="btn btn-sm" type="button" data-resume="${esc(r.run_name)}" data-needs-idle title="Continue this run with RESUME=1 on the Run page">Resume</button>`;
    } },
  { key: 'run_name', label: 'Run', render: r => `<a href="#/runs/${encodeURIComponent(r.run_name)}">${esc(r.run_name)}</a>` },
  { key: 'config', label: 'Config', value: r => r.config, render: r => esc(r.config) },
  { key: 'status', label: 'Status', render: r => {
    const b = statusBadge(r.status);
    return `${badge(r.status, b.kind)} ${r.scored ? badge('scored', 'badge-success') : badge('raw')}`;
  } },
  { key: 'overall_acc', label: 'Overall %', numeric: true,
    render: r => r.overall_acc == null ? '—' : num(r.overall_acc) },
  { key: 'time_s', label: 'Time', numeric: true, render: r => formatSeconds(r.time_s) },
  { key: 'context_size', label: 'Ctx', value: r => formatContext(r.context_size),
    render: r => esc(formatContext(r.context_size)) },
  { key: 'kv', label: 'KV', value: r => r.params?.kv || '—',
    render: r => esc(r.params?.kv || '—') },
  { key: 'draft_kv', label: 'Draft KV', value: r => r.params?.draft_kv || '—',
    render: r => esc(r.params?.draft_kv || '—') },
  { key: 'spec', label: 'Spec / MTP', value: r => specLabel(r.params),
    render: r => `<span title="${esc(r.params?.draft_model || '')}">${esc(specLabel(r.params))}</span>` },
  { key: 'reasoning', label: 'Reasoning', value: r => reasoningLabel(r.params),
    render: r => esc(reasoningLabel(r.params)) },
  { key: 'engine', label: 'Engine', value: r => r.params?.engine || '—',
    render: r => esc(r.params?.engine || '—') },
  { key: 'compactions', label: 'Cmp', numeric: true, render: r => r.compactions ?? '—' },
  { key: 'seed', label: 'Seed', render: r => r.seed ?? '—' },
  { key: 'created', label: 'When', value: r => r.created, render: r => esc(formatWhen(r.created)) },
  { key: 'notes', label: 'Note', value: r => r.notes, render: r => esc(r.notes || '—'), cellClass: 'dt-wrap' },
];
const HISTORY_DEFAULT = ['run_name', 'config', 'status', 'overall_acc', 'time_s',
  'context_size', 'kv', 'spec', 'reasoning', 'created'];

async function historyView() {
  const data = await api('/api/runs');
  $('#main').innerHTML = `<div class="page-head"><div><h1>History</h1>
      <p>Every run directory, its answers, scores and metadata.</p></div>
      <div class="row" style="flex:0 0 auto">
        <button class="btn" id="cmp-selected">Compare selected</button>
        <a class="btn" href="#/compare">Comparison table</a></div></div>
    <div class="card"><div class="row history-toolbar">
      ${field('q', 'Search', 'search', '')}
      <div class="field"><label for="f-status">Status</label><select id="f-status">
        <option value="">any</option><option value="complete">complete</option>
        <option value="partial">partial</option><option value="raw">raw</option></select></div>
    </div><div id="runs-table"></div></div>`;
  const reload = async () => {
    const q = $('#f-q').value.trim();
    const status_ = $('#f-status').value;
    const fresh = await api(`/api/runs?q=${encodeURIComponent(q)}&status=${encodeURIComponent(status_)}`);
    mount(fresh.runs);
  };
  const mount = (rows) => {
    const t = table('history', { key: 'history', columns: HISTORY_COLS, rows,
      defaultColumns: HISTORY_DEFAULT, minWidth: 980, pageSize: 20,
      emptyText: 'No runs yet — start one on the Run page.' });
    t.mount($('#runs-table'));
    applyBusyButtons();
  };
  mount(data.runs);
  $('#runs-table').addEventListener('click', (e) => {
    const resume = e.target.closest('[data-resume]');
    if (resume) { resumeRunByName(resume.dataset.resume); return; }
    const live = e.target.closest('[data-goto-run]');
    if (live) location.hash = '#/run';
  });
  $('#f-q').oninput = reload;
  $('#f-status').onchange = reload;
  $('#cmp-selected').onclick = () => {
    const picked = Array.from(document.querySelectorAll('.cmp:checked')).map(cb => cb.dataset.run);
    if (!picked.length) return toast('pick at least one run', true);
    location.hash = `#/compare?runs=${picked.map(encodeURIComponent).join(',')}`;
  };
}

// ---- Run detail ------------------------------------------------------------
async function detailView(parts) {
  const name = parts[0];
  const entry = await api(`/api/runs/${encodeURIComponent(name)}`);
  const canResume = entry.status !== 'complete' && !entry.active
    && Boolean(entry.resume?.resumable);
  const per = Object.entries(entry.per_bench || {}).map(([key, v]) => ({
    key, label: entry.bench_labels[key] || key,
    answered: v.answered, total: v.total,
    acc: (entry.results?.per_benchmark?.[BENCH_SCORE_KEY[key]] || {}).acc,
    time_s: entry.times?.[key],
  }));
  const benchTimes = Object.values(entry.times || {}).map(Number).filter(Number.isFinite);
  const totalTime = entry.time_s != null ? Number(entry.time_s)
    : (benchTimes.length ? benchTimes.reduce((a, b) => a + b, 0) : null);
  rememberRunTiming(entry);
  $('#main').innerHTML = `<div class="page-head"><div><h1>${esc(entry.run_name)}</h1>
      <p>${esc(entry.config)} · ${esc(entry.model)} · ${esc(formatWhen(entry.created))}</p></div>
      <div class="row" style="flex:0 0 auto">
        <button class="btn" id="verify" data-needs-idle>Verify</button>
        <button class="btn btn-primary" id="resume-run" data-needs-idle ${canResume ? '' : 'hidden'}>${entry.active ? 'Running…' : 'Resume'}</button>
        <button class="btn ${canResume ? '' : 'btn-primary'}" id="score" data-needs-idle>Score</button>
        <a class="btn" href="#/history">History</a></div></div>
    <div class="grid-3">
      ${metric('Status', entry.status)}
      ${metric('Overall', entry.overall_acc == null ? '—' : `${num(entry.overall_acc)}%`)}
      ${metric('Answers', `${entry.answered} / ${entry.total}`)}
      ${metric('Total time', totalTime == null ? '—' : formatDuration(totalTime))}
      ${metric('Context', formatContext(entry.params?.ctx ?? entry.context_size ?? entry.meta?.context_size))}
      ${metric('KV cache', entry.params?.kv || '—')}
      ${metric('Spec / MTP', specLabel(entry.params))}
      ${metric('Reasoning', reasoningLabel(entry.params))}
      ${metric('Compactions', entry.compactions ?? entry.meta?.compactions ?? '—')}
      ${metric('Seed', entry.seed ?? entry.meta?.seed ?? '—')}
    </div>
    <div class="card"><div class="card-head"><h2 style="margin:0">Model parameters</h2>
      <span class="muted">read from the llama-swap config when the run started</span></div>
      ${paramsTable(entry.params)}
    </div>
    ${dashboardHtml()}
    <div class="card"><div class="card-head"><h2 style="margin:0">Benchmarks</h2>
      <span class="muted">pick a bench to see its questions and answers</span></div>
      <div id="bench-table"></div>
      <p class="muted" id="bench-total" style="margin:8px 0 0">Total time: ${totalTime == null ? '—' : esc(formatDuration(totalTime))}</p>
      <p class="muted" id="bench-note">${esc(entry.notes || '')}</p></div>
    <div class="card hidden" id="bench-card">
      <div class="card-head"><h2 style="margin:0" id="bench-title"></h2>
        <div class="row" style="flex:0 0 auto;max-width:320px">
          <label class="chip"><input type="checkbox" id="only-missing"> missing only</label>
          <button class="btn btn-sm" id="show-answers">Raw answers</button></div></div>
      <div id="questions-table"></div>
      <pre id="answers-out" class="hidden"></pre></div>
    <details><summary>Run log</summary><pre id="run-log">loading…</pre></details>
    <details><summary>Run artifacts</summary><pre>${esc((entry.files || []).map(f => f.name + (f.bytes != null ? ` (${f.bytes} bytes)` : '')).join('\n'))}</pre></details>`;
  mountDashboard(entry.run_name).catch(e => toast(`dashboard: ${e.message}`, true));
  api(`/api/runs/${encodeURIComponent(entry.run_name)}/log?limit=1000`)
    .then(data => {
      const out = $('#run-log');
      if (!out) return;
      out.textContent = (data.lines || []).length
        ? data.lines.join('\n')
        : `no log captured for this run${data.source === 'none' ? '' : ` (${data.source})`}`;
    })
    .catch(() => { const out = $('#run-log'); if (out) out.textContent = 'no log captured for this run'; });
  $('#score').onclick = () => scoreRun(entry.run_name);
  $('#resume-run').onclick = () => resumeRunByName(entry.run_name);
  $('#verify').onclick = async () => {
    try { mountLive(await api('/api/verify', { method: 'POST', body: JSON.stringify({ run_name: entry.run_name }) })); }
    catch (e) { toast(e.message, true); }
  };
  const t = table(`run-${entry.run_name}`, {
    key: 'run-benches', columns: BENCH_COLS, rows: per, minWidth: 700,
    defaultColumns: ['label', 'answered', 'total', 'acc', 'time_s'], pageSize: 20,
  });
  t.mount($('#bench-table'));
  $('#bench-table').addEventListener('click', (e) => {
    const cell = e.target.closest('td[data-col="key"]');
    if (cell) loadBench(cell.textContent.trim());
  });
  let current = '';
  const loadBench = async (bench) => {
    current = bench;
    const missing = $('#only-missing').checked;
    const data = await api(`/api/runs/${encodeURIComponent(entry.run_name)}/questions/${encodeURIComponent(bench)}?missing=${missing}`);
    $('#bench-card').classList.remove('hidden');
    $('#bench-title').textContent = `${data.label} — ${data.rows.length} of ${data.total} shown`;
    $('#answers-out').classList.add('hidden');
    const qt = table(`questions-${entry.run_name}-${bench}`, {
      key: `questions-${entry.run_name}-${bench}`, columns: QUESTION_COLS(bench), rows: data.rows,
      minWidth: 800, pageSize: 20,
    });
    qt.mount($('#questions-table'));
  };
  $('#only-missing').onchange = () => current && loadBench(current);
  $('#show-answers').onclick = async () => {
    if (!current) return toast('pick a bench first', true);
    const data = await api(`/api/runs/${encodeURIComponent(entry.run_name)}/answers/${encodeURIComponent(current)}`);
    const out = $('#answers-out');
    out.textContent = typeof data.content === 'string' ? data.content : JSON.stringify(data.content, null, 1);
    out.classList.remove('hidden');
  };
  $('#only-missing').checked = false;
}

const BENCH_SCORE_KEY = {
  mmlu: 'MMLU', gsm8k: 'GSM8K', arc: 'ARC-Chall', hellaswag: 'HellaSwag',
  math: 'MATH', winogrande: 'WinoGrande', bbh: 'BBH',
  mmlu_pro: 'MMLU-Pro', supergpqa: 'SuperGPQA', gpqa: 'GPQA', aime: 'AIME',
  humaneval: 'HumanEval', terminal: 'Terminal', terminal_hard: 'TermHard',
  classeval: 'ClassEval', polyglot: 'Polyglot',
};

const BENCH_COLS = [
  { key: 'label', label: 'Bench', always: true },
  { key: 'answered', label: 'Answered', numeric: true, render: r => `${r.answered}/${r.total}` },
  { key: 'total', label: 'Questions', numeric: true, render: r => r.total },
  { key: 'acc', label: 'Score %', numeric: true, render: r => r.acc == null ? '—' : num(r.acc) },
  { key: 'time_s', label: 'Time', numeric: true, render: r => formatSeconds(r.time_s) },
];

function QUESTION_COLS(bench) {
  const base = [
    { key: 'id', label: 'Id', always: true, numeric: true },
    { key: 'answered', label: 'Answered', render: r => r.answered ? badge('yes', 'badge-success') : badge('missing', 'badge-warning'), filter: false },
    { key: 'answer', label: 'Answer', value: r => r.answer, render: r => esc(String(r.answer ?? '—').slice(0, 160)), cellClass: 'dt-wrap' },
    { key: 'truth', label: 'Truth', value: r => r.truth, render: r => esc(String(r.truth ?? '—').slice(0, 160)), cellClass: 'dt-wrap' },
    { key: 'correct', label: 'Correct', filter: false, render: r => r.answered ? (r.correct ? badge('yes', 'badge-success') : badge('no', 'badge-danger')) : '—' },
  ];
  if (bench === 'terminal' || bench === 'terminal_hard') {
    base.splice(2, 0, { key: 'task', label: 'Task', value: r => r.task, render: r => esc(String(r.task || '').slice(0, 120)), cellClass: 'dt-wrap' });
  } else if (bench !== 'humaneval') {
    base.splice(2, 0, { key: 'prompt', label: 'Question', value: r => r.prompt, render: r => esc(String(r.prompt || '').slice(0, 140)), cellClass: 'dt-wrap' });
  }
  return base;
}

function metric(label, value) {
  return `<div class="metric"><span>${esc(label)}</span><b>${esc(String(value ?? '—'))}</b></div>`;
}

// ---- Dashboard: configurable charts over the recorded answers -----------------
const BENCH_KEYS = ['mmlu', 'gsm8k', 'arc', 'hellaswag', 'math', 'winogrande',
  'bbh', 'mmlu_pro', 'supergpqa', 'gpqa', 'aime',
  'humaneval', 'terminal', 'terminal_hard', 'classeval', 'polyglot'];
const BENCH_SHORT = { mmlu: 'MMLU', gsm8k: 'GSM8K', arc: 'ARC', hellaswag: 'Hella',
  math: 'MATH', winogrande: 'Wino', bbh: 'BBH', mmlu_pro: 'MMLU-P',
  supergpqa: 'SGPQA', gpqa: 'GPQA', aime: 'AIME', humaneval: 'HumEv',
  terminal: 'Term', terminal_hard: 'TermH', classeval: 'Class',
  polyglot: 'Poly' };
const BENCH_FULL = { mmlu: 'MMLU', gsm8k: 'GSM8K', arc: 'ARC-Challenge',
  hellaswag: 'HellaSwag', math: 'MATH', winogrande: 'WinoGrande', bbh: 'BBH',
  mmlu_pro: 'MMLU-Pro', supergpqa: 'SuperGPQA', gpqa: 'GPQA Diamond',
  aime: 'AIME', humaneval: 'HumanEval', terminal: 'Terminal',
  terminal_hard: 'Terminal-hard', classeval: 'ClassEval', polyglot: 'Aider Polyglot' };

const BENCH_INFO = {
  mmlu: { full: 'Massive Multitask Language Understanding', desc: 'Broad academic and professional knowledge across 57 subjects (4-choice multiple choice).' },
  gsm8k: { full: 'Grade School Math 8K', desc: 'Multi-step grade-school arithmetic word problems with a final numeric answer.' },
  arc: { full: 'AI2 Reasoning Challenge', desc: 'Science multiple-choice questions that require reasoning beyond simple recall.' },
  hellaswag: { full: 'Harder Endings, Longer contexts, and Low-shot Activities for Situations With Adversarial Generations', desc: 'Commonsense physical and social continuation: choose the most plausible ending for a described activity.' },
  math: { full: 'Competition Mathematics', desc: 'Olympiad and high-school competition math problems; exact symbolic or numeric final answer.' },
  winogrande: { full: 'Winograd Schema Challenge (large)', desc: 'Commonsense pronoun/coreference resolution between two candidate entities.' },
  bbh: { full: 'BIG-Bench Hard', desc: 'Multi-step logical deduction, object tracking, sorting, arithmetic and symbolic reasoning tasks.' },
  mmlu_pro: { full: 'Massive Multitask Language Understanding – Professional', desc: 'Harder 10-choice version of MMLU with longer, more reasoning-heavy questions.' },
  supergpqa: { full: 'Super Graduate-Level Professional Question Answering', desc: 'Graduate-level multiple-choice questions across science, engineering and humanities.' },
  gpqa: { full: 'Graduate-Level Google-Proof Q&A (Diamond)', desc: 'Hard PhD-level physics, chemistry and biology questions designed to resist lookup.' },
  aime: { full: 'American Invitational Mathematics Examination', desc: 'Competition math problems with an exact integer answer from 0 to 999.' },
  humaneval: { full: 'Human Code Evaluation', desc: 'Python function synthesis checked by hidden unit tests.' },
  terminal: { full: 'Terminal Agent Tasks', desc: 'Shell/CLI data-analysis tasks solved inside a sandbox and written to out.txt.' },
  terminal_hard: { full: 'Hard Terminal Agent Tasks', desc: 'Multi-step shell, data, git, archive and algorithm tasks with exact answers.' },
  classeval: { full: 'Class-Level Code Generation Evaluation', desc: 'Implement Python classes with multiple methods checked by hidden unit tests.' },
  polyglot: { full: 'Aider Polyglot Coding Benchmark', desc: 'Exercism coding tasks in Python, JavaScript, C++ and Java checked by hidden tests.' },
};
function benchInfo(key) {
  if (!key) return null;
  if (BENCH_INFO[key]) return BENCH_INFO[key];
  const byLabel = Object.keys(BENCH_INFO).find(k => BENCH_SCORE_KEY[k] === key || BENCH_FULL[k] === key);
  return byLabel ? BENCH_INFO[byLabel] : { full: BENCH_FULL[key] || String(key), desc: '' };
}

function rememberRunTiming(entry) {
  if (!entry?.run_name) return null;
  const meta = {
    times: entry.times || {},
    created: entry.manifest?.created || '',
    active: Boolean(entry.active),
    status: entry.status || '',
    at: Date.now(),
  };
  if (!state.runTiming) state.runTiming = new Map();
  state.runTiming.set(entry.run_name, meta);
  return meta;
}

async function getRunTiming(runName) {
  if (!runName) return null;
  if (!state.runTiming) state.runTiming = new Map();
  const hit = state.runTiming.get(runName);
  const ttl = hit?.active ? 10000 : (hit?.status === 'complete' ? 300000 : 60000);
  if (hit && Date.now() - hit.at < ttl) return hit;
  try {
    const entry = await api(`/api/runs/${encodeURIComponent(runName)}`);
    return rememberRunTiming(entry) || hit || null;
  } catch { return hit || null; }
}

function curveTimeAt(curve, meta, x) {
  if (!curve || !meta) return null;
  const benches = curve.benches || [];
  const times = meta.times || {};
  const startMs = Date.parse(meta.created || '');
  const wall = Number.isFinite(startMs) ? Math.max(0, (Date.now() - startMs) / 1000) : null;
  const active = Boolean(meta.active);
  let cumulative = 0;
  let answeredBefore = 0;
  for (let i = 0; i < benches.length; i++) {
    const b = benches[i];
    if (!(b.end > b.start)) continue;
    if (x < b.start) break;
    const count = Math.max(1, b.end - b.start + 1);
    const known = Number(times[b.bench]);
    let total = Number.isFinite(known) ? known : null;
    const isLast = i === benches.length - 1;
    if (total == null && active && isLast && wall != null) {
      total = Math.max(0, wall - cumulative);
    }
    if (total == null) {
      const avg = answeredBefore > 0 ? cumulative / answeredBefore : 0;
      total = avg * count;
    }
    if (x <= b.end) {
      const within = Math.max(0, Math.min(count, x - b.start + 1));
      return cumulative + total * (within / count);
    }
    cumulative += total;
    answeredBefore += count;
  }
  return null;
}

function dashboardHtml() {
  return `<div class="card" id="dashboard-card">
    <div class="card-head"><h2 style="margin:0">Dashboard</h2>
      <div class="row" style="flex:0 0 auto;gap:10px">
        <div class="field" style="margin:0"><label for="chart-kind">Chart</label>
          <select id="chart-kind">
            <option value="benchmarks">Benchmark bars</option>
            <option value="overall">Overall score bars</option>
            <option value="curve">Cumulative accuracy</option>
          </select></div>
        <div class="field" style="margin:0" id="chart-mode-field" hidden><label for="chart-mode">Y values</label>
          <select id="chart-mode">
            <option value="percent">Percent (%)</option>
            <option value="correct">Correct answers</option>
            <option value="time">Time spent</option>
          </select></div>
        <div class="field" style="margin:0"><label>&nbsp;</label>
          <button class="btn btn-sm" id="chart-only-current" type="button">Only current run</button></div>
      </div></div>
    <div class="chips" id="chart-models"></div>
    <div class="chart-wrap" id="chart-area"></div>
    <div class="chart-legend" id="chart-legend"></div>
    <p class="muted" id="chart-note"></p>
  </div>`;
}

async function mountDashboard(baseRun, opts = {}) {
  const card = $('#dashboard-card');
  if (!card) return;
  if (!state.dash || state.dashFor !== baseRun) {
    state.dash = { kind: 'benchmarks', base: baseRun, selected: new Set([baseRun]),
      candidates: [], runs: {}, curves: {}, seq: 0 };
    state.dashFor = baseRun;
  }
  const dash = state.dash;
  const baseCandidate = { run_name: baseRun, config: baseRun, status: '', scored: false,
    answered: 0, overall_acc: null, created: '' };
  if (opts.candidates) {
    dash.candidates = opts.candidates;
    if (!dash.candidates.some(c => c.run_name === baseRun)) {
      dash.candidates = [baseCandidate, ...dash.candidates];
    }
  } else {
    // draw the selected run first; the list of comparison candidates loads after it
    if (!dash.candidates.some(c => c.run_name === baseRun)) {
      dash.candidates = [baseCandidate, ...dash.candidates];
    }
    const fast = await api(`/api/dashboard?runs=${encodeURIComponent(baseRun)}&candidates=0`);
    for (const run of fast.runs || []) dash.runs[run.run_name] = run;
    api('/api/dashboard').then(data => {
      if (state.dash !== dash) return;
      const incoming = data.candidates || [];
      const by = new Map(incoming.map(c => [c.run_name, c]));
      if (!by.has(baseRun)) {
        by.set(baseRun, dash.candidates.find(c => c.run_name === baseRun) || baseCandidate);
      }
      dash.candidates = [...by.values()];
      dash.selected = new Set([...dash.selected].filter(n =>
        n === baseRun || dash.candidates.some(c => c.run_name === n)));
      renderDashModels();
    }).catch(() => {});
  }
  if (!dash.candidates.some(c => c.run_name === baseRun)) {
    dash.candidates = [baseCandidate, ...dash.candidates];
  }
  dash.selected = new Set([...dash.selected].filter(n =>
    n === baseRun || dash.candidates.some(c => c.run_name === n)));
  selectedOrder(dash);
  renderDashModels();
  $('#chart-kind').value = dash.kind;
  $('#chart-kind').onchange = (e) => { dash.kind = e.target.value; renderDashboard(); };
  const modeSel = $('#chart-mode');
  if (modeSel) {
    modeSel.value = state.chartMode;
    modeSel.onchange = () => { setChartMode(modeSel.value); renderDashboard(); };
  }
  $('#chart-only-current').onclick = () => {
    dash.selected = new Set([baseRun]);
    renderDashModels();
    renderDashboard();
  };
  await renderDashboard();
  if (!dash.curves[baseRun]) {
    fetchCurve(baseRun).catch(() => {});
  }
}

function selectedOrder(dash) {
  const order = dash.candidates.map(c => c.run_name).filter(n => dash.selected.has(n));
  // the current run keeps the first colour so it is the fixed reference
  if (dash.selected.has(dash.base)) {
    order.sort((a, b) => (a === dash.base ? -1 : b === dash.base ? 1 : 0));
  }
  return order;
}

function renderDashModels() {
  const dash = state.dash;
  const host = $('#chart-models');
  if (!host || !dash) return;
  host.innerHTML = dash.candidates.map(c => {
    const checked = dash.selected.has(c.run_name) ? 'checked' : '';
    const label = c.run_name === dash.base ? `${c.config} (current)` : c.config;
    return `<label class="chip" title="${esc(c.run_name)}"><input type="checkbox" data-dash-run="${esc(c.run_name)}" ${checked}> ${esc(label)}</label>`;
  }).join('');
  host.querySelectorAll('[data-dash-run]').forEach(cb => {
    cb.onchange = () => {
      if (cb.checked) dash.selected.add(cb.dataset.dashRun);
      else dash.selected.delete(cb.dataset.dashRun);
      renderDashboard();
    };
  });
}

async function fetchDashRuns(order) {
  const dash = state.dash;
  const missing = order.filter(n => !(n in dash.runs));
  if (missing.length) {
    const data = await api(`/api/dashboard?runs=${missing.map(encodeURIComponent).join(',')}&candidates=0`);
    for (const run of data.runs || []) dash.runs[run.run_name] = run;
  }
  return order.map(n => dash.runs[n]).filter(Boolean);
}

async function fetchCurve(runName) {
  const dash = state.dash;
  if (!dash.curves[runName]) {
    const [curve, meta] = await Promise.all([
      api(`/api/runs/${encodeURIComponent(runName)}/curve`),
      getRunTiming(runName).catch(() => null),
    ]);
    curve._meta = meta;
    dash.curves[runName] = curve;
  }
  return dash.curves[runName];
}

async function renderDashboard() {
  const dash = state.dash;
  const area = $('#chart-area');
  if (!dash || !area) return;
  const modeField = $('#chart-mode-field');
  if (modeField) modeField.hidden = dash.kind !== 'curve';
  syncChartModeControls();
  const seq = ++dash.seq;
  const order = selectedOrder(dash);
  const legend = $('#chart-legend');
  const note = $('#chart-note');
  if (!order.length) {
    area.innerHTML = '<p class="muted">Pick at least one run to draw a chart.</p>';
    legend.innerHTML = '';
    if (note) note.textContent = '';
    return;
  }
  try {
    if (dash.kind === 'curve') {
      const curves = await Promise.all(order.map(n => fetchCurve(n).catch(() => null)));
      if (seq !== dash.seq) return;
      const series = order.map((name, i) => ({
        name: dash.candidates.find(c => c.run_name === name)?.config || name,
        runName: name, color: PALETTE[i % PALETTE.length],
        points: curves[i]?.points || [],
        timeAt: curves[i] ? x => curveTimeAt(curves[i], curves[i]._meta, x) : null,
      })).filter(s => s.points.length);
      const longest = curves.reduce((a, b) =>
        ((b?.answered || 0) > (a?.answered || 0) ? b : a), null);
      const xMax = longest?.answered || 1;
      const segments = [];
      let segStart = 0;
      for (const b of (longest?.benches || [])) {
        const bi = benchInfo(b.bench) || {};
        segments.push({ start: segStart, end: b.end, label: b.short, bench: b.bench,
          full: bi.full || b.label || b.short, desc: bi.desc || '',
          total: b.total || (b.end - segStart) });
        segStart = b.end;
      }
      const mode = state.chartMode;
      area.innerHTML = lineChartSvg({ series, segments, xMax, mode });
      attachLineHover(area, { series, xMax, segments, mode });
      renderDashLegend(series);
      if (note) note.textContent = (mode === 'correct'
        ? 'Cumulative number of correct answers after every answered question, in sample order; '
        : mode === 'time'
          ? 'Cumulative elapsed time from the start of the run after every answered question, in sample order; '
          : 'Cumulative accuracy after every answered question, in sample order; ')
        + 'vertical lines mark the benchmark boundaries. HumanEval is left out of the curve '
        + '(its per-question result needs running the code) — its score shows in the bar charts.';
      return;
    }
    const runs = await fetchDashRuns(order);
    if (seq !== dash.seq) return;
    const picked = order.map((name, i) => ({
      name, color: PALETTE[i % PALETTE.length],
      config: runs.find(r => r.run_name === name)?.config || name,
      runName: name,
      run: runs.find(r => r.run_name === name),
    })).filter(p => p.run);
    if (dash.kind === 'overall') {
      const groups = picked.map(p => ({
        label: p.config, sub: p.run.status,
        bars: [{ value: p.run.overall_acc, color: p.color, name: p.config,
          showValue: picked.length <= 12,
          tip: `${p.config} — overall ${p.run.overall_acc == null ? 'n/a' : p.run.overall_acc + '%'} (${p.run.status})` }],
      }));
      area.innerHTML = barChartSvg({ groups, height: 300 });
      renderDashLegend(picked);
      if (note) note.textContent = 'Overall accuracy of the selected runs; hover a bar for its status.';
      return;
    }
    const groups = BENCH_KEYS.map(key => {
      const bi = benchInfo(key) || {};
      const full = bi.full || BENCH_FULL[key];
      const label = full + (bi.desc ? ` — ${bi.desc}` : '');
      return {
        label: BENCH_SHORT[key],
        bars: picked.map(p => {
          const b = p.run.benches?.[key];
          return {
            value: b ? b.acc : null, color: p.color, name: p.config,
            tip: `${label} · ${p.config}: ${b ? b.acc + '% (' + b.correct + '/' + b.total + ')' : 'no score'}`,
          };
        }),
      };
    });
    area.innerHTML = barChartSvg({ groups, height: 320 });
    renderDashLegend(picked);
    if (note) note.textContent = 'Score per benchmark for the selected runs; hover a bar for correct/total.';
  } catch (e) {
    area.innerHTML = `<p class="muted">Chart failed: ${esc(e.message)}</p>`;
  }
}

function renderDashLegend(series) {
  const legend = $('#chart-legend');
  if (!legend) return;
  legend.innerHTML = series.map(s =>
    `<span class="chart-legend-item" title="${esc(s.runName || s.name)}"><span class="chart-swatch" style="background:${s.color}"></span>${esc(s.name)}${s.runName ? ` <span class="muted">(${esc(s.runName)})</span>` : ''}</span>`).join('');
}

// ---- Compare ---------------------------------------------------------------
function compareColumns() {
  const cols = [
    { key: 'config', label: 'Config', always: true, render: r => esc(r.config) },
    { key: 'run_name', label: 'Run', render: r => `<a href="#/runs/${encodeURIComponent(r.run_name)}">${esc(r.run_name)}</a>` },
  ];
  // the table reads a column's value() for filter options and sorting, so
  // nested fields (scores, overall_acc) must be mapped here, not only in render()
  for (const b of store.BENCH_ORDER) {
    cols.push({ key: b, label: store.SHORT[b] || b, numeric: true,
      value: r => r.scores?.[b] ?? null,
      render: r => r.scores?.[b] == null ? '—' : `${num(r.scores[b])}%` });
  }
  cols.push(
    { key: 'overall_acc', label: 'Overall', numeric: true,
      value: r => r.overall_acc ?? null,
      render: r => r.overall_acc == null ? '—' : `${num(r.overall_acc)}%` },
    { key: 'time_s', label: 'Time', numeric: true,
      value: r => r.time_s ?? null, render: r => formatSeconds(r.time_s) },
    { key: 'context_size', label: 'Ctx',
      value: r => r.context_size ?? null, render: r => formatContext(r.context_size) },
    { key: 'compactions', label: 'Cmp', numeric: true,
      value: r => r.compactions ?? null, render: r => r.compactions ?? '—' },
    { key: 'seed', label: 'Seed',
      value: r => r.seed ?? null, render: r => r.seed ?? '—' },
    { key: 'notes', label: 'Note', value: r => r.notes ?? '',
      render: r => esc(r.notes || '—'), cellClass: 'dt-wrap' },
  );
  return cols;
}

const store = {
  BENCH_ORDER: ['MMLU', 'GSM8K', 'ARC-Chall', 'HellaSwag', 'MATH', 'WinoGrande', 'BBH',
    'MMLU-Pro', 'SuperGPQA', 'GPQA', 'AIME', 'HumanEval', 'Terminal', 'TermHard'],
  SHORT: { 'MMLU': 'MMLU', 'GSM8K': 'GSM8K', 'ARC-Chall': 'ARC', 'HellaSwag': 'Hella', 'MATH': 'MATH',
    'WinoGrande': 'Wino', 'BBH': 'BBH', 'MMLU-Pro': 'MMLU-P', 'SuperGPQA': 'SGPQA',
    'GPQA': 'GPQA', 'AIME': 'AIME', 'HumanEval': 'HumEv', 'Terminal': 'Term', 'TermHard': 'TermH' },
};

async function compareView() {
  const wanted = (new URLSearchParams(location.hash.split('?')[1] || '')).get('runs');
  const data = await api('/api/compare');
  let rows = data.rows;
  if (wanted) {
    const keep = new Set(wanted.split(','));
    rows = rows.filter(r => keep.has(r.run_name));
  }
  $('#main').innerHTML = `<div class="page-head"><div><h1>Compare</h1>
      <p>Same fixed sample and seed for every run, one row per scored run.</p></div>
      <div class="row" style="flex:0 0 auto">
        <button class="btn" id="cli">compare.py output</button>
        <button class="btn" id="csv">Download CSV</button></div></div>
    ${dashboardHtml()}
    <div class="card" id="compare-table"></div>`;
  const t = table('compare', { key: 'compare', columns: compareColumns(), rows,
    defaultColumns: ['config', 'MMLU', 'GSM8K', 'ARC-Chall', 'HellaSwag', 'MATH', 'WinoGrande', 'BBH', 'MMLU-Pro', 'SuperGPQA', 'GPQA', 'AIME', 'HumanEval', 'Terminal', 'TermHard', 'overall_acc', 'time_s', 'notes'],
    minWidth: 1200, pageSize: 20, emptyText: 'No scored runs yet.' });
  t.mount($('#compare-table'));
  if (rows.length) {
    const candidates = rows.map(r => ({ run_name: r.run_name, config: r.config,
      status: 'complete', scored: true, answered: 0, overall_acc: r.overall_acc,
      created: '' }));
    state.dash = null;
    mountDashboard(rows[0].run_name, { candidates })
      .catch(e => toast(`dashboard: ${e.message}`, true));
  }
  $('#cli').onclick = async () => {
    try { openModal('compare.py', (await api('/api/compare', { method: 'POST' })).text); }
    catch (e) { toast(e.message, true); }
  };
  $('#csv').onclick = () => {
    const cols = ['run_name', 'config', ...store.BENCH_ORDER, 'overall_acc', 'time_s', 'context_size', 'compactions', 'seed', 'notes'];
    const lines = [cols.join(',')].concat(rows.map(r => cols.map(c => {
      const v = store.BENCH_ORDER.includes(c) ? r.scores?.[c] : r[c];
      const text = v == null ? '' : String(v);
      return /[",\n]/.test(text) ? `"${text.replace(/"/g, '""')}"` : text;
    }).join(',')));
    download(`compare-${Date.now()}.csv`, lines.join('\n'), 'text/csv');
  };
}

function download(name, text, type) {
  const url = URL.createObjectURL(new Blob([text], { type }));
  const a = document.createElement('a');
  a.href = url;
  a.download = name;
  a.click();
  URL.revokeObjectURL(url);
}

// ---- Report ---------------------------------------------------------------
async function reportView() {
  const data = await api('/api/report');
  const summary = data.reports.map(r => ({
    run_name: r.run_name, config: r.config,
    scores: Object.fromEntries(r.detail.map(d => [d.bench, d.acc])),
    overall_acc: r.overall.acc, time_s: r.overall.time_s,
    notes: r.meta?.notes || '',
    context_size: r.meta?.context_size, compactions: r.meta?.compactions, seed: r.meta?.seed,
  }));
  $('#main').innerHTML = `<div class="page-head"><div><h1>Report</h1>
      <p>Summary table plus the per-benchmark correct/total breakdown of every scored run.</p></div>
      <div class="row" style="flex:0 0 auto"><button class="btn" id="cli">report.py output</button></div></div>
    <div class="card" id="report-table"></div>
    <div id="report-detail">${data.reports.map(detailCard).join('')}</div>`;
  const t = table('report', { key: 'report', columns: compareColumns(), rows: summary,
    defaultColumns: ['config', 'overall_acc', 'time_s', 'notes'], minWidth: 900, pageSize: 20 });
  t.mount($('#report-table'));
  $('#cli').onclick = async () => {
    try { openModal('report.py', (await api('/api/report', { method: 'POST' })).text); }
    catch (e) { toast(e.message, true); }
  };
}

function detailCard(r) {
  const rows = r.detail.map(d => `<tr><td>${esc(d.bench)}</td><td class="num">${d.correct}</td>
    <td class="num">${d.total}</td><td class="num">${d.acc}%</td><td class="num">${formatSeconds(d.time_s)}</td></tr>`).join('');
  const meta = r.meta || {};
  return `<div class="card"><div class="card-head"><h2 style="margin:0">${esc(r.config)}</h2>
      <a href="#/runs/${encodeURIComponent(r.run_name)}">${esc(r.run_name)}</a></div>
    <table><thead><tr><th>Benchmark</th><th class="num">Correct</th><th class="num">Total</th>
      <th class="num">Acc</th><th class="num">Time</th></tr></thead><tbody>${rows}</tbody></table>
    <p class="muted">context: ${esc(formatContext(meta.context_size))} · compactions: ${esc(meta.compactions ?? '—')} · seed: ${esc(meta.seed ?? '—')} · note: ${esc(meta.notes || '—')}</p></div>`;
}

// ---- Tools ----------------------------------------------------------------
async function toolsView() {
  const runs = await api('/api/runs');
  const archive = await api('/api/archive');
  const options = runs.runs.map(r => `<option value="${esc(r.run_name)}">${esc(r.run_name)} — ${esc(r.status)}</option>`).join('');
  $('#main').innerHTML = `<div class="page-head"><div><h1>Tools</h1>
      <p>verify.py, clean.py and the sample preparation scripts, same as the command line.</p></div></div>
    <div class="card"><div class="card-head"><h2 style="margin:0">Verify a run</h2></div>
      <div class="row"><div class="field"><label for="verify-run">Run</label>
        <select id="verify-run">${options}</select></div>
        <div class="field" style="flex:0 0 auto"><label>&nbsp;</label>
          <button class="btn btn-primary" id="verify-go" data-needs-idle>Verify</button></div>
        <div class="field" style="flex:0 0 auto"><label>&nbsp;</label>
          <button class="btn" id="resume-go" data-needs-idle title="Continue an incomplete run with RESUME=1 on the Run page">Resume</button></div></div></div>
    <div class="card"><div class="card-head"><h2 style="margin:0">Clean runs</h2>
      <span class="muted">archive keeps them in .prev_runs/; purge deletes</span></div>
      <div class="chips" id="clean-picks">${runs.runs.map(r =>
        `<label class="chip"><input type="checkbox" data-clean="${esc(r.run_name)}"> ${esc(r.run_name)}</label>`).join('') || '<p class="muted">No runs</p>'}</div>
      <div class="modal-actions">
        <button class="btn" id="clean-all">Select all</button>
        <button class="btn btn-danger" id="clean-archive" data-needs-idle>Archive selected</button>
        <button class="btn btn-danger" id="clean-purge" data-needs-idle>Purge selected</button></div></div>
    <div class="card"><div class="card-head"><h2 style="margin:0">Archived runs</h2></div>
      <div id="archive-table"></div></div>
    <div class="card"><div class="card-head"><h2 style="margin:0">Prepare samples</h2></div>
      <div class="chips">
        <button class="btn" data-prepare="prepare.py" data-needs-idle>prepare.py</button>
        <button class="btn" data-prepare="prepare_terminal.py" data-needs-idle>prepare_terminal.py</button>
        <button class="btn" data-prepare="prepare_terminal_hard.py" data-needs-idle>prepare_terminal_hard.py</button>
        <button class="btn" data-prepare="prepare_classeval.py" data-needs-idle>prepare_classeval.py</button>
        <button class="btn" data-prepare="prepare_polyglot.py" data-needs-idle>prepare_polyglot.py</button>
        <button class="btn" data-prepare="download.py" data-needs-idle>download.py</button></div></div>
    <div class="card"><div class="card-head"><h2 style="margin:0">Job log</h2></div>
      <div class="log" id="live-log" aria-live="polite"></div></div>`;
  $('#verify-go').onclick = async () => {
    try { mountLive(await api('/api/verify', { method: 'POST', body: JSON.stringify({ run_name: $('#verify-run').value }) })); }
    catch (e) { toast(e.message, true); }
  };
  $('#resume-go').onclick = () => resumeRunByName($('#verify-run').value);
  const picks = () => Array.from(document.querySelectorAll('[data-clean]:checked')).map(cb => cb.dataset.clean);
  $('#clean-all').onclick = () => document.querySelectorAll('[data-clean]').forEach(cb => { cb.checked = true; });
  const clean = async (purge) => {
    const names = picks();
    if (!names.length) return toast('pick at least one run', true);
    try { mountLive(await api('/api/clean', { method: 'POST', body: JSON.stringify({ runs: names, purge }) })); }
    catch (e) { toast(e.message, true); }
  };
  $('#clean-archive').onclick = () => clean(false);
  $('#clean-purge').onclick = () => clean(true);
  document.querySelectorAll('[data-prepare]').forEach(btn => btn.onclick = async () => {
    try { mountLive(await api(`/api/prepare/${encodeURIComponent(btn.dataset.prepare)}`, { method: 'POST', body: '{}' })); }
    catch (e) { toast(e.message, true); }
  });
  const at = table('archive', {
    key: 'archive', rows: archive.runs, minWidth: 600, pageSize: 10, emptyText: 'Archive is empty.',
    columns: [
      { key: 'run_name', label: 'Run', always: true },
      { key: 'scored', label: 'Scored', render: r => r.scored ? badge('yes', 'badge-success') : badge('no') },
      { key: 'modified', label: 'Modified', render: r => esc(formatWhen(r.modified)) },
      { key: 'restore', label: '', filter: false, sortable: false,
        render: r => `<button class="btn btn-sm" data-restore="${esc(r.run_name)}">Restore</button>` },
    ],
  });
  at.mount($('#archive-table'));
  $('#archive-table').addEventListener('click', async (e) => {
    const btn = e.target.closest('[data-restore]');
    if (!btn) return;
    try {
      const out = await api('/api/restore', { method: 'POST', body: JSON.stringify({ run_name: btn.dataset.restore }) });
      toast(`restored ${out.restored}`);
      await toolsView();
    } catch (err) { toast(err.message, true); }
  });
}

// ---- Settings -------------------------------------------------------------
function settingsView() {
  const values = state.config.values || {};
  const defaults = state.config.defaults || {};
  const keys = Object.keys(defaults);
  $('#main').innerHTML = `<div class="page-head"><div><h1>Settings</h1>
      <p>Defaults for the run form; stored in <code>${esc(state.config.path || 'quality-bench.json')}</code> (CLI flags &gt; config &gt; defaults).</p></div></div>
    <div class="card"><form id="config-form">
      <div class="row form-grid">${keys.map(k => {
        if (typeof defaults[k] === 'boolean') {
          return `<div class="field"><label>&nbsp;</label><label class="chip"><input type="checkbox" name="${esc(k)}" ${values[k] ? 'checked' : ''}> ${esc(k)}</label></div>`;
        }
        return field(`cfg-${k}`, k, typeof defaults[k] === 'number' ? 'number' : 'text', values[k] ?? '');
      }).join('')}</div>
      <div class="modal-actions"><button class="btn btn-primary" type="submit">Save</button>
        <button class="btn" type="button" id="reset-ui">Reset table preferences</button></div>
    </form></div>
    <div class="card"><div class="card-head"><h2 style="margin:0">llama-swap models</h2>
      <span class="muted">${esc(values.swap_config || '—')}</span></div>
      <div class="chips">${(values.swap_models || []).map(m => `<span class="chip">${esc(m)}</span>`).join('') || '<p class="muted">config not readable</p>'}</div></div>
    <div class="card"><div class="card-head"><h2 style="margin:0">Model aliases</h2>
      <span class="muted">model_files.json: alias → GGUF file</span></div>
      <pre>${esc(JSON.stringify(values.model_files || {}, null, 1))}</pre></div>`;
  $('#config-form').onsubmit = async (e) => {
    e.preventDefault();
    const req = readForm($('#config-form'));
    const values_ = {};
    for (const k of keys) {
      const raw = req[`cfg-${k}`] !== undefined ? req[`cfg-${k}`] : req[k];
      values_[k] = raw !== undefined ? raw : defaults[k];
    }
    try {
      await api('/api/config', { method: 'PUT', body: JSON.stringify({ values: values_ }) });
      state.config = await api('/api/config');
      toast('saved');
    } catch (err) { toast(err.message, true); }
  };
  $('#reset-ui').onclick = resetUiSettings;
}

function resetUiSettings() {
  state.uiSettings = { version: 1, tables: {} };
  persistUiSettings();
  toast('table preferences reset');
}

// ---- About ----------------------------------------------------------------
const PARITY = [
  ['Run a model', './run.sh MODEL [RUN_ID] [NOTE] [SEED]', 'Run page → Run'],
  ['Run a bench subset', 'BENCH_ORDER=gsm8k,math ./run.sh …', 'Run page → Bench chips'],
  ['Resume a run', 'RESUME=1 ./run.sh MODEL RUN_ID', 'Run page → RESUME checkbox'],
  ['Endpoint override', 'BENCH_HOST/PORT/SCHEME/PATH_PREFIX', 'Run page → Endpoint'],
  ['Score a run', 'score.py MODEL|RUN_NAME', 'History/detail → Score'],
  ['Quick check', 'verify.py RUN_NAME', 'Tools → Verify'],
  ['Comparison table', 'compare.py', 'Compare'],
  ['Summary report', 'report.py', 'Report'],
  ['Wipe runs', 'clean.py RUNS [--purge|--all]', 'Tools → Clean'],
  ['Restore archived', 'mv .prev_runs/runs/X runs/', 'Tools → Archived runs'],
  ['Build samples', 'prepare.py / prepare_terminal*.py', 'Tools → Prepare'],
];

function aboutView() {
  const health = state.health || {};
  $('#main').innerHTML = `<div class="page-head"><div><h1>About</h1>
      <p>Web client of quality-bench: the same actions as the CLI, on the same files.</p></div></div>
    <div class="grid-3">
      ${metric('Runs', health.runs ?? '—')}
      ${metric('Scored runs', health.scored ?? '—')}
      ${metric('Python', health.python ?? '—')}
    </div>
    <div class="card"><h2>CLI and web parity</h2>
      <table><thead><tr><th>Action</th><th>Command line</th><th>Web</th></tr></thead>
      <tbody>${PARITY.map(([a, c, w]) => `<tr><td>${esc(a)}</td><td class="mono">${esc(c)}</td><td>${esc(w)}</td></tr>`).join('')}</tbody></table></div>
    <div class="card"><h2>Where things live</h2>
      <p class="muted">runs/ — per-run answers, terminal outputs, event logs · results/ — results_&lt;RUN&gt;.json ·
        meta/ — meta_&lt;RUN&gt;.json · .prev_runs/ — archived runs · questions/, truth/ — the fixed sample.</p></div>`;
}

initTheme();
boot().catch(e => { $('#main').innerHTML = `<div class="card"><h1>Failed to start</h1><p>${esc(e.message)}</p></div>`; });
