import { formatWhen, shortLabel, shortModel } from './format.js';
import { DataTable, escapeHtml as esc, formatNumber as num } from './table.js';

const TOKEN = document.querySelector('meta[name="pb-token"]')?.content || '';
const $ = (sel, root = document) => root.querySelector(sel);
const state = { options: null, config: null, targets: [], suites: [], job: null, es: null,
  uiSettings: { version: 1, tables: {} }, defaults: {} };

function tablePrefs(key, defaults) {
  const entry = state.uiSettings?.tables?.[key] || {};
  return {
    columns: Array.isArray(entry.columns) ? entry.columns : defaults,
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
  state.uiSettings = { version: 1, tables };
  persistUiSettings();
}

document.addEventListener('click', (e) => {
  if (!e.target.closest('.col-menu-wrap') && !e.target.closest('.dt-filter-popover')) {
    document.querySelectorAll('.col-menu').forEach(menu => { menu.hidden = true; });
    document.querySelectorAll('[aria-expanded="true"]').forEach(btn => {
      btn.setAttribute('aria-expanded', 'false');
    });
  }
});

async function api(path, opts = {}) {
  const headers = { 'Content-Type': 'application/json', ...(opts.headers || {}) };
  if ((opts.method || 'GET') !== 'GET') headers['X-Perf-Bench-Token'] = TOKEN;
  const res = await fetch(path, { ...opts, headers });
  const ctype = res.headers.get('content-type') || '';
  const data = ctype.includes('json') ? await res.json() : await res.text();
  if (!res.ok) throw new Error(data?.error?.message || data || res.statusText);
  return data;
}
function toast(msg, bad = false) {
  const el = $('#toast'); el.textContent = msg; el.hidden = false;
  el.style.background = bad ? '#b91c1c' : '#18181b';
  clearTimeout(toast._t); toast._t = setTimeout(() => el.hidden = true, 5000);
}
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
  } catch (e) { toast(`Failed to load options: ${e.message}`, true); }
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
    <button class="btn btn-primary" id="run">Run</button></div></div>
    <div id="form-error" class="card hidden" style="border-color:#fecaca;background:var(--danger-soft)"></div>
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
    <div id="plan-panel" class="card hidden"><div class="card-head"><h2 style="margin:0">Resolved plan</h2></div><pre id="plan-out"></pre></div>
    <div id="live-panel" class="card hidden">
      <div class="card-head"><h2 style="margin:0" id="live-title">Running</h2><button class="btn btn-danger" id="cancel">Cancel</button></div>
      <div class="progress"><span id="live-progress"></span></div>
      <p class="muted" id="live-meta"></p>
      <div class="log" id="live-log" aria-live="polite"></div>
      <h3 style="margin-top:14px">Rows</h3>
      <div style="max-height:260px;overflow:auto"><table><thead><tr><th>test</th><th>phase</th><th>depth</th><th>metric</th><th>value</th></tr></thead><tbody id="live-rows"></tbody></table></div>
    </div>`;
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
  if (parts[0] === 'run') { main.innerHTML = runForm(); wireRun(); }
  else if (parts[0] === 'history') { await historyView(); }
  else if (parts[0] === 'runs') { await detailView(parts[1], parts.slice(2).join('/')); }
  else if (parts[0] === 'compare') { await compareView(); }
  else if (parts[0] === 'ab') { await abView(); }
  else if (parts[0] === 'load') { loadView(); }
  else if (parts[0] === 'targets') { targetsView(); }
  else if (parts[0] === 'suites') { suitesView(); }
  else if (parts[0] === 'settings') { settingsView(); }
  else if (parts[0] === 'about') { aboutView(); }
  else { main.innerHTML = `<div class="card"><h1>Not found</h1><p><a href="#/run">Start a benchmark</a></p></div>`; }
  main.focus();
}

function wireRun() {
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
  $('#run').onclick = async () => {
    try {
      const res = await api('/api/runs', { method: 'POST', body: JSON.stringify(readRunForm()) });
      startLive(res);
    } catch (e) { showFormError(e.message); }
  };
}
function showFormError(msg) { const el = $('#form-error'); el.textContent = msg; el.classList.remove('hidden'); }

function startLive(res) {
  state.job = res;
  $('#active-job').hidden = false;
  $('#active-job').textContent = `running ${res.run_id}`;
  $('#live-panel').classList.remove('hidden');
  $('#live-title').textContent = `Running ${res.run_id}`;
  $('#live-log').textContent = '';
  $('#live-rows').innerHTML = '';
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
    $('#live-meta').textContent = `rows: ${d.rows ?? 0} | cases: ${d.cases_done ?? 0}`;
    const pct = d.cases_total ? Math.min(100, (d.cases_done / d.cases_total) * 100) : Math.min(100, (d.rows || 0) * 4);
    $('#live-progress').style.width = `${pct}%`;
  });
  es.addEventListener('status', ev => { const d = JSON.parse(ev.data); status(d.status); });
  es.addEventListener('done', ev => {
    const d = JSON.parse(ev.data);
    finishLive(d.status, d.rows);
    es.close();
  });
  es.addEventListener('error', ev => {
    let msg = 'job failed'; try { msg = JSON.parse(ev.data).message || msg; } catch {}
    finishLive('failed'); toast(msg, true); es.close();
  });
  es.onerror = () => { $('#connection').textContent = 'reconnecting'; };
}
function appendLog(line) { const el = $('#live-log'); el.textContent += `${line}\n`; el.scrollTop = el.scrollHeight; }
function appendRow(r) {
  const tr = document.createElement('tr');
  tr.innerHTML = `<td>${esc(r.test)}</td><td>${esc(r.phase)}</td><td>${esc(fmtDepth(r.depth))}</td><td>${esc(r.metric)}</td><td class="num">${esc(r.value)}</td>`;
  $('#live-rows').appendChild(tr);
}
function finishLive(statusText, rows) {
  $('#connection').textContent = 'idle';
  $('#active-job').hidden = true;
  $('#live-title').textContent = `${statusText}${rows != null ? ` · ${rows} rows` : ''}`;
  status(statusText);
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
    $('#history-warnings').innerHTML = (r.warnings || []).map(w => `<div class="card" style="border-color:#fde68a;background:var(--warning-soft)">Skipped ${esc(w.path)}: ${esc(w.reason)}</div>`).join('');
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

const DETAIL_METRIC_COLS = [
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
const DETAIL_ROW_COLS = [
  { key: 'test', label: 'Test', value: r => r.test },
  { key: 'phase', label: 'Phase', value: r => r.phase },
  { key: 'metric', label: 'Metric', value: r => r.metric },
  { key: 'value', label: 'Value', numeric: true, value: r => r.value, render: r => num(r.value) },
  { key: 'detail', label: 'Detail', value: r => r.detail, cellClass: 'dt-wrap', title: r => r.detail },
];

async function detailView(root, id) {
  const main = $('#main');
  try {
    const e = await api(`/api/runs/${encodeURIComponent(root)}/${encodeURIComponent(id)}`);
    const metrics = e.metrics || {};
    const metricRows = (e.pivot || []).flatMap(k => (k.cells || []).filter(c => c.n).map(c => ({
      test: k.test, phase: k.phase, depth: k.depth, metric: k.metric,
      variant: c.label, median: c.median, min: c.min, max: c.max,
      spread: c.spread_pct, n: c.n,
    })));
    const rawRows = (e.rows_preview || []).map(r => ({
      test: r.test, phase: r.phase, metric: r.metric, value: r.value, detail: r.detail,
    }));
    main.innerHTML = `<div class="page-head"><div><h1>${esc(e.run_id)} ${e.tag ? `· ${esc(e.tag)}` : ''}</h1>
      <p>${esc(e.target || '—')} · <span title="${esc(e.model || '')}">${esc(shortModel(e.model))}</span> · ${esc(e.engine || 'no engine identity')}</p></div>
      <div class="row" style="flex:0 0 auto"><a class="btn" href="/api/runs/${encodeURIComponent(root)}/${encodeURIComponent(id)}/export?format=csv">CSV</a>
      <a class="btn" href="/api/runs/${encodeURIComponent(root)}/${encodeURIComponent(id)}/export?format=json">JSON</a>
      <a class="btn" href="#/history">Back</a></div></div>
      <div class="grid-3">${['prefill_tps','decode_tps','mtp_acc'].map(k => `<div class="metric"><span>${esc(k)}</span><b>${num(metrics[k], k === 'mtp_acc' ? 3 : 1)}</b></div>`).join('')}</div>
      <div class="card"><div class="card-head"><h2 style="margin:0">Metrics</h2>${badge(e.status, e.status === 'completed' ? 'badge-success' : 'badge-warning')}</div>
        <div id="detail-metrics-table"></div></div>
      <div class="card"><div class="card-head"><h2 style="margin:0">Raw rows (first 50)</h2></div>
        <div id="detail-rows-table"></div></div>`;
    new DataTable({
      key: 'detail-metrics', columns: DETAIL_METRIC_COLS, rows: metricRows,
      minWidth: 900, pageSize: 30, emptyText: 'No metric rows.',
      getPrefs: (key, defaults) => tablePrefs(key, defaults),
      savePrefs: (key, patch) => setTablePrefs(key, patch),
    }).mount($('#detail-metrics-table'));
    new DataTable({
      key: 'detail-rows', columns: DETAIL_ROW_COLS, rows: rawRows,
      minWidth: 900, pageSize: 30, emptyText: 'No raw rows.',
      getPrefs: (key, defaults) => tablePrefs(key, defaults),
      savePrefs: (key, patch) => setTablePrefs(key, patch),
    }).mount($('#detail-rows-table'));
  } catch (err) { main.innerHTML = `<div class="card"><h1>Run not found</h1><p>${esc(err.message)}</p><p><a href="#/history">Back to history</a></p></div>`; }
}

const COMPARE_BASE = [
  {key: 'test', label: 'Test'},
  {key: 'phase', label: 'Phase'},
  {key: 'depth', label: 'Depth'},
  {key: 'metric', label: 'Metric'},
];

async function compareView() {
  const main = $('#main');
  main.innerHTML = `<div class="page-head"><div><h1>Compare</h1><p>Median values with spread warnings and best-value highlight.</p></div>
    <button class="btn" id="save-md">Save markdown</button></div>
    <div class="card" id="compare-card">Loading…</div>`;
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

async function abView() {
  const main = $('#main');
  const specs = (await api('/api/ab/specs')).specs || [];
  main.innerHTML = `<div class="page-head"><div><h1>A/B and contention probe</h1><p>The selected spec contains shell templates and runs processes on this host.</p></div></div>
    <form id="ab-form" class="card"><div class="row form-grid"><div class="field"><label for="ab-spec">Spec</label><select id="ab-spec" name="spec">${specs.map(s => `<option value="${esc(s.name)}">${esc(s.name)} (${esc(s.mode)})</option>`).join('')}</select></div>
    <div class="field"><label for="ab-mode">Mode</label><select id="ab-mode" name="mode"><option>ab</option><option>probe</option></select></div>
    ${field('ab-reps','Repetitions','number','3')}${field('ab-rounds','Rounds','number','2')}${field('ab-gen','Generated tokens','number','1024')}${field('ab-pt','Prompt tokens','number','8000')}${field('ab-port','Port','number','')}${field('ab-rt','Ready timeout','number','')}${field('ab-timeout','Timeout','number','1800')}${field('ab-tag','Tag','text','')}</div>
    <button class="btn btn-primary" type="submit">Start</button></form>
    <div id="ab-live" class="card hidden"><h2 id="ab-title">Running</h2><div class="log" id="ab-log"></div></div>`;
  $('#ab-form').onsubmit = async (e) => {
    e.preventDefault();
    const body = { spec: $('#ab-spec').value, mode: $('#ab-mode').value, reps: +$('#f-ab-reps').value, rounds: +$('#f-ab-rounds').value, gen: +$('#f-ab-gen').value, prompt_tokens: +$('#f-ab-pt').value, timeout: +$('#f-ab-timeout').value, tag: $('#f-ab-tag').value };
    for (const [k, id] of [['port','f-ab-port'],['ready_timeout','f-ab-rt']]) if ($('#'+id).value) body[k] = +$('#'+id).value;
    try {
      const res = await api('/api/ab/runs', { method: 'POST', body: JSON.stringify(body) });
      $('#ab-live').classList.remove('hidden'); $('#ab-title').textContent = `Running ${res.mode} ${res.spec.name}`;
      const es = new EventSource(`/api/jobs/${res.job_id}/events`);
      es.addEventListener('log', ev => { const l = $('#ab-log'); l.textContent += JSON.parse(ev.data).message + '\n'; l.scrollTop = l.scrollHeight; });
      es.addEventListener('done', ev => { $('#ab-title').textContent = `Done: ${JSON.parse(ev.data).status}`; es.close(); });
      es.addEventListener('error', () => es.close());
    } catch (err) { toast(err.message, true); }
  };
}

function loadView() {
  const d = state.defaults || state.options.defaults;
  $('#main').innerHTML = `<div class="page-head"><div><h1>Load generator</h1><p>Saturate an OpenAI-compatible endpoint to create real background load.</p></div></div>
    <form id="load-form" class="card"><div class="row form-grid">${field('l-host','Host','text',d.host)}${field('l-port','Port','number',d.port)}${modelSelect('l-model','model',d.model, 'Model')}
    <div class="field" style="flex:0 0 auto"><label>&nbsp;</label><button class="btn" id="load-refresh-models" type="button">Refresh models</button></div>
    ${field('l-prefix','Path prefix','text',d.path_prefix)}${field('l-max','Max tokens','number','512')}${field('l-conc','Concurrency','number','2')}${field('l-dur','Duration (s)','number','120')}${field('l-timeout','Timeout (s)','number','900')}${field('l-temp','Temperature','number','0.7')}</div>
    <div class="field"><label for="l-prompt">Prompt</label><textarea id="l-prompt">Write a long, detailed essay about distributed systems, cache coherence, and the failure modes of replicated logs.</textarea></div>
    <button class="btn btn-primary" type="submit">Start</button></form><div id="load-live" class="card hidden"><h2 id="load-title">Running</h2><div class="log" id="load-log"></div></div>`;
  $('#l-model').onchange = (e) => {
    const custom = $('#l-model-custom');
    if (custom) custom.hidden = e.target.value !== '__custom__';
    if (e.target.value === '__custom__') custom?.focus();
  };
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
    const body = { host: $('#f-l-host').value, port: +$('#f-l-port').value, model: selectedModel, path_prefix: $('#f-l-prefix').value, prompt: $('#l-prompt').value, max_tokens: +$('#f-l-max').value, concurrency: +$('#f-l-conc').value, duration: +$('#f-l-dur').value, timeout: +$('#f-l-timeout').value, temperature: +$('#f-l-temp').value };
    try {
      const res = await api('/api/hammer/runs', { method: 'POST', body: JSON.stringify(body) });
      $('#load-live').classList.remove('hidden'); $('#load-title').textContent = `Running ${res.job_id}`;
      const es = new EventSource(`/api/jobs/${res.job_id}/events`);
      es.addEventListener('log', ev => { const l = $('#load-log'); l.textContent += JSON.parse(ev.data).message + '\n'; l.scrollTop = l.scrollHeight; });
      es.addEventListener('done', ev => { $('#load-title').textContent = `Done: ${JSON.parse(ev.data).status}`; es.close(); });
      es.addEventListener('error', () => es.close());
    } catch (err) { toast(err.message, true); }
  };
}

function targetsView() {
  $('#main').innerHTML = `<div class="page-head"><div><h1>Targets</h1><p>Presets from the presets file. Use fills the run form; Check models calls the live API.</p></div></div>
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
      render: r => `<button class="btn btn-sm use-target" data-name="${esc(r.name)}" type="button">Use</button>` },
  ];
  new DataTable({
    key: 'targets', columns, rows, minWidth: 700, pageSize: 30,
    emptyText: 'No target presets.',
    getPrefs: (key, defaults) => tablePrefs(key, defaults),
    savePrefs: (key, patch) => setTablePrefs(key, patch),
  }).mount($('#targets-table'));
  $('#targets-table').addEventListener('click', (e) => {
    const btn = e.target.closest('.use-target');
    if (!btn) return;
    const t = state.targets.find(x => x.name === btn.dataset.name);
    if (!t) return;
    location.hash = '#/run';
    setTimeout(() => {
      const set = (n, v) => { const el = $(`#f-${n}`); if (el && v != null) el.value = v; };
      set('host', t.host); set('port', t.port); set('scheme', t.scheme || 'http'); set('path_prefix', t.path_prefix || '');
      set('api_key_env', t.api_key_env || ''); setModelOptions($('#f-model'), [], t.model || '');
    }, 30);
  });
}

function suitesView() {
  $('#main').innerHTML = `<div class="page-head"><div><h1>Suites</h1><p>Definitions from tests/*.json. Files are the source of truth.</p></div></div>
    ${state.suites.map(s => `<div class="card"><div class="card-head"><h2 style="margin:0">${esc(s.name)}</h2><span class="muted">${esc(s.path)}</span></div><p>${esc(s.description)}</p><pre>${esc(JSON.stringify(s.cases, null, 2))}</pre></div>`).join('')}`;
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
    <div class="card"><div class="card-head"><h2 style="margin:0">Configuration file</h2><span class="muted">${esc(state.config.path || 'not found')}</span></div>
      <pre>${esc(JSON.stringify(state.config.values, null, 2))}</pre></div>
    <div class="card"><h2>Effective form defaults</h2><pre>${esc(JSON.stringify(state.config.defaults, null, 2))}</pre></div>
    <div class="card"><h2>History roots</h2><pre>${esc(JSON.stringify(state.config.roots, null, 2))}</pre></div>
    <div class="card"><div class="card-head"><h2 style="margin:0">UI preferences</h2><span class="muted">${esc(state.config.ui_settings || 'not configured')}</span></div>
      <pre>${esc(JSON.stringify(state.uiSettings, null, 2))}</pre></div>
    <div class="card"><h2>Profiles</h2><pre>${esc(JSON.stringify(state.config.profiles, null, 2))}</pre></div>`;
  $('#reset-ui').onclick = resetUiSettings;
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

boot();
