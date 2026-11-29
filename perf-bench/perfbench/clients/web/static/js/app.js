const TOKEN = document.querySelector('meta[name="pb-token"]')?.content || '';
const $ = (sel, root = document) => root.querySelector(sel);
const esc = (v) => String(v ?? '').replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const state = { options: null, config: null, targets: [], suites: [], job: null, es: null };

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
function num(v, d = 1) { const n = Number(v); return Number.isFinite(n) ? n.toFixed(d) : '—'; }
function fmtDepth(v) { return v === 0 || v === '0' ? '0' : String(v ?? '—'); }
function badge(text, kind = '') { return `<span class="badge ${kind}">${esc(text)}</span>`; }

async function boot() {
  try {
    [state.options, state.config, state.targets, state.suites] = await Promise.all([
      api('/api/options'), api('/api/config'), api('/api/targets'), api('/api/suites')
    ]);
    state.targets = state.targets.targets || [];
    state.suites = state.suites.suites || [];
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
  return `<div class="field"><label for="f-${name}">${esc(label)}</label>
    <input id="f-${name}" name="${name}" type="${type}" value="${esc(value)}" ${extra}></div>`;
}

function runForm() {
  const d = state.options?.defaults || {};
  const suites = state.suites || [];
  const testBoxes = suites.map(s => `<label class="chip"><input type="checkbox" name="tests" value="${esc(s.name)}" ${s.name === 'full' ? 'checked' : ''}> ${esc(s.name)}</label>`).join('');
  return `<div class="page-head"><div><h1>Run a benchmark</h1>
    <p>Measure prefill, decode, cache and speculative decoding. Every CLI option is available here; open Advanced for the less common ones.</p></div>
    <div class="row" style="flex:0 0 auto"><button class="btn" id="preview">Preview plan</button>
    <button class="btn btn-primary" id="run">Run</button></div></div>
    <div id="form-error" class="card hidden" style="border-color:#fecaca;background:var(--danger-soft)"></div>
    <form id="run-form" class="card">
      <div class="card-head"><h2 style="margin:0">Target</h2><span class="muted">models refresh from the selected server</span></div>
      <div class="row">
        <div class="field"><label for="preset">Preset</label><select id="preset"><option value="">Custom target</option>${state.targets.map(t => `<option value="${esc(t.name)}">${esc(t.name)}</option>`).join('')}</select></div>
        ${field('targets', 'Target(s): preset name or host:port, comma separated', 'text', '')}
        ${field('host', 'Host', 'text', d.host)}
        ${field('port', 'Port', 'number', d.port)}
        ${field('scheme', 'Scheme', 'text', d.scheme)}
        ${field('path_prefix', 'Path prefix', 'text', d.path_prefix)}
      </div>
      <div class="row">
        ${field('model', 'Model id', 'text', d.model, 'list="model-list"')}
        <div class="field" style="flex:0 0 auto"><label>&nbsp;</label><button class="btn" id="refresh-models" type="button">Refresh models</button></div>
        <datalist id="model-list"></datalist>
        ${field('api_key_env', 'API key environment variable', 'text', d.api_key_env)}
        ${field('api_key', 'Literal API key (less secure)', 'password', '')}
      </div>
      <div class="card-head" style="margin-top:18px"><h2 style="margin:0">Suites</h2></div>
      <div class="chips" id="suite-chips">${testBoxes}</div>
      <p class="muted" id="suite-help">Select one or more suites. A custom suite path can be added on the command line.</p>
      <div class="card-head" style="margin-top:18px"><h2 style="margin:0">Run settings</h2></div>
      <div class="row">
        ${field('tag', 'Tag', 'text', d.tag)}
        ${field('repeat', 'Repetitions', 'number', d.repeat, 'min="1"')}
        ${field('timeout', 'Request timeout (s)', 'number', d.timeout, 'min="1"')}
        ${field('gpu', 'GPU probe', 'text', d.gpu)}
        ${field('out', 'Results directory', 'text', d.out || 'results')}
      </div>
      <details><summary>Advanced</summary>
        <div class="row">
          ${field('depths', 'Context depths (comma separated)', 'text', (d.depths || []).join(','))}
          ${field('pp_sizes', 'Prefill sizes (comma separated)', 'text', (d.pp_sizes || []).join(','))}
          ${field('prompt_tokens', 'Spec-decode prompt tokens', 'number', d.prompt_tokens)}
          ${field('llama_bench', 'llama-bench executable', 'text', d.llama_bench)}
          ${field('gguf', 'GGUF file', 'text', d.gguf)}
          ${field('bench_args', 'llama-bench extra args', 'text', d.bench_args)}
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
  req.tests = fd.getAll('tests');
  if (!req.tests.length) req.tests = ['full'];
  // A preset already carries its connection details; do not append the default
  // host as a second target. An explicitly edited host still wins.
  if (req.targets?.length && req.host === '127.0.0.1' && Number(req.port) === 8080) {
    delete req.host; delete req.port; delete req.scheme; delete req.path_prefix;
  }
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
    set('path_prefix', t.path_prefix || ''); set('model', t.model || '');
    set('api_key_env', t.api_key_env || '');
  };
  $('#refresh-models').onclick = async () => {
    const b = $('#refresh-models'); b.disabled = true; b.textContent = 'Loading…';
    try {
      const params = new URLSearchParams({ host: $('#f-host').value, port: $('#f-port').value,
        scheme: $('#f-scheme').value, path_prefix: $('#f-path_prefix').value,
        api_key_env: $('#f-api_key_env').value });
      const r = await api('/api/models?' + params);
      $('#model-list').innerHTML = (r.models || []).map(m => `<option value="${esc(m.id)}"></option>`).join('');
      if (r.loaded?.id) $('#f-model').value = r.loaded.id;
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

async function historyView() {
  const main = $('#main');
  main.innerHTML = `<div class="page-head"><div><h1>History</h1><p>Read-only view over every configured results root, including nested experiment directories.</p></div></div>
    <div class="card"><div class="row"><div class="field"><label for="h-q">Search</label><input id="h-q" placeholder="run id, tag, model, engine"></div>
    <div class="field"><label for="h-status">Status</label><select id="h-status"><option value="">all</option><option>completed</option><option>partial</option><option>cancelled</option><option>legacy</option></select></div>
    <div class="field" style="flex:0 0 auto"><label>&nbsp;</label><button class="btn" id="h-refresh">Refresh</button></div></div>
    <div id="history-warnings"></div><div style="overflow:auto"><table><thead><tr><th></th><th>run</th><th>root</th><th>when</th><th>tag</th><th>model</th><th>status</th><th>decode</th><th>prefill</th><th>mtp</th></tr></thead><tbody id="history-rows"></tbody></table></div></div>`;
  const load = async () => {
    const p = new URLSearchParams({ limit: '200' });
    if ($('#h-q').value) p.set('q', $('#h-q').value);
    if ($('#h-status').value) p.set('status', $('#h-status').value);
    const r = await api('/api/runs?' + p);
    $('#history-warnings').innerHTML = (r.warnings || []).map(w => `<div class="card" style="border-color:#fde68a;background:var(--warning-soft)">Skipped ${esc(w.path)}: ${esc(w.reason)}</div>`).join('');
    $('#history-rows').innerHTML = (r.runs || []).map(e => `<tr>
      <td><input type="checkbox" class="cmp" data-id="${esc(e.root)}/${esc(e.run_id)}"></td>
      <td><a href="#/runs/${encodeURIComponent(e.root)}/${encodeURIComponent(e.run_id)}">${esc(e.run_id)}</a></td>
      <td class="muted">${esc(e.root)}</td><td class="muted">${esc((e.ts || '').replace('T', ' ').slice(0, 19))}</td>
      <td>${esc(e.tag || '—')}</td><td>${esc(e.model || '—')}</td>
      <td>${badge(e.status, e.status === 'completed' ? 'badge-success' : e.status === 'partial' || e.status === 'legacy' ? 'badge-warning' : '')}</td>
      <td class="num">${num(e.metrics?.decode_tps)}</td><td class="num">${num(e.metrics?.prefill_tps)}</td><td class="num">${num(e.metrics?.mtp_acc, 3)}</td></tr>`).join('') || `<tr><td colspan="10" class="muted">No runs yet. Start a benchmark.</td></tr>`;
    status(`${r.total} run(s)`);
  };
  $('#h-refresh').onclick = load; $('#h-q').onkeydown = e => { if (e.key === 'Enter') load(); };
  await load();
}

async function detailView(root, id) {
  const main = $('#main');
  try {
    const e = await api(`/api/runs/${encodeURIComponent(root)}/${encodeURIComponent(id)}`);
    const metrics = e.metrics || {};
    main.innerHTML = `<div class="page-head"><div><h1>${esc(e.run_id)} ${e.tag ? `· ${esc(e.tag)}` : ''}</h1>
      <p>${esc(e.target || '—')} · ${esc(e.model || '—')} · ${esc(e.engine || 'no engine identity')}</p></div>
      <div class="row" style="flex:0 0 auto"><a class="btn" href="/api/runs/${encodeURIComponent(root)}/${encodeURIComponent(id)}/export?format=csv">CSV</a>
      <a class="btn" href="/api/runs/${encodeURIComponent(root)}/${encodeURIComponent(id)}/export?format=json">JSON</a>
      <a class="btn" href="#/history">Back</a></div></div>
      <div class="grid-3">${['prefill_tps','decode_tps','mtp_acc'].map(k => `<div class="metric"><span>${esc(k)}</span><b>${num(metrics[k], k === 'mtp_acc' ? 3 : 1)}</b></div>`).join('')}</div>
      <div class="card"><div class="card-head"><h2 style="margin:0">Metrics</h2>${badge(e.status, e.status === 'completed' ? 'badge-success' : 'badge-warning')}</div>
      <div style="overflow:auto"><table><thead><tr><th>test</th><th>phase</th><th>depth</th><th>metric</th><th>variant</th><th>median</th><th>min</th><th>max</th><th>spread</th><th>n</th></tr></thead><tbody>
      ${(e.pivot || []).flatMap(k => (k.cells || []).filter(c => c.n).map(c => `<tr><td>${esc(k.test)}</td><td>${esc(k.phase)}</td><td class="num">${esc(k.depth)}</td><td>${esc(k.metric)}</td><td>${esc(c.label)}</td><td class="num">${num(c.median)}</td><td class="num">${num(c.min)}</td><td class="num">${num(c.max)}</td><td class="num">${num(c.spread_pct)}%</td><td class="num">${c.n}</td></tr>`)).join('')}
      </tbody></table></div></div>
      <div class="card"><div class="card-head"><h2 style="margin:0">Raw rows (first 50)</h2></div><div style="overflow:auto"><table><thead><tr><th>test</th><th>phase</th><th>metric</th><th>value</th><th>detail</th></tr></thead><tbody>
      ${(e.rows_preview || []).map(r => `<tr><td>${esc(r.test)}</td><td>${esc(r.phase)}</td><td>${esc(r.metric)}</td><td class="num">${esc(r.value)}</td><td class="muted">${esc(r.detail)}</td></tr>`).join('')}
      </tbody></table></div></div>`;
  } catch (err) { main.innerHTML = `<div class="card"><h1>Run not found</h1><p>${esc(err.message)}</p><p><a href="#/history">Back to history</a></p></div>`; }
}

async function compareView() {
  const main = $('#main');
  main.innerHTML = `<div class="page-head"><div><h1>Compare</h1><p>Median values with spread warnings and best-value highlight.</p></div>
    <button class="btn" id="save-md">Save markdown</button></div><div class="card" id="compare-card">Loading…</div>`;
  try {
    const r = await api('/api/summary?group_by=tag,model&last=6');
    $('#compare-card').innerHTML = r.labels?.length
      ? `<div style="overflow:auto"><table><thead><tr><th>test</th><th>phase</th><th>depth</th><th>metric</th>${r.labels.map(l => `<th>${esc(l)}</th>`).join('')}</tr></thead><tbody>
        ${r.keys.map(k => `<tr><td>${esc(k.test)}</td><td>${esc(k.phase)}</td><td class="num">${esc(k.depth)}</td><td>${esc(k.metric)}</td>${k.cells.map(c => `<td class="num">${c.median == null ? '' : (c.best ? '<b>' : '') + num(c.median) + (c.best ? '</b>' : '')}${c.low_confidence ? ' ⚠' : ''}</td>`).join('')}</tr>`).join('')}
      </tbody></table></div>` : `<p class="muted">No runs to compare.</p>`;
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
    <form id="ab-form" class="card"><div class="row"><div class="field"><label for="ab-spec">Spec</label><select id="ab-spec" name="spec">${specs.map(s => `<option value="${esc(s.name)}">${esc(s.name)} (${esc(s.mode)})</option>`).join('')}</select></div>
    <div class="field"><label for="ab-mode">Mode</label><select id="ab-mode" name="mode"><option>ab</option><option>probe</option></select></div>
    ${field('ab-reps','Repetitions','number','3')}${field('ab-rounds','Rounds','number','2')}${field('ab-gen','Generated tokens','number','1024')}${field('ab-pt','Prompt tokens','number','8000')}${field('ab-port','Port','number','')}${field('ab-rt','Ready timeout','number','')}${field('ab-timeout','Timeout','number','1800')}${field('ab-tag','Tag','text','')}</div>
    <button class="btn btn-primary" type="submit">Start</button></form>
    <div id="ab-live" class="card hidden"><h2 id="ab-title">Running</h2><div class="log" id="ab-log"></div></div>`;
  $('#ab-form').onsubmit = async (e) => {
    e.preventDefault();
    const body = { spec: $('#ab-spec').value, mode: $('#ab-mode').value, reps: +$('#ab-reps').value, rounds: +$('#ab-rounds').value, gen: +$('#ab-gen').value, prompt_tokens: +$('#ab-pt').value, timeout: +$('#ab-timeout').value, tag: $('#ab-tag').value };
    for (const [k, id] of [['port','ab-port'],['ready_timeout','ab-rt']]) if ($('#'+id).value) body[k] = +$('#'+id).value;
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
  const d = state.options.defaults;
  $('#main').innerHTML = `<div class="page-head"><div><h1>Load generator</h1><p>Saturate an OpenAI-compatible endpoint to create real background load.</p></div></div>
    <form id="load-form" class="card"><div class="row">${field('l-host','Host','text',d.host)}${field('l-port','Port','number',d.port)}${field('l-model','Model','text','')}${field('l-prefix','Path prefix','text','')}${field('l-max','Max tokens','number','512')}${field('l-conc','Concurrency','number','2')}${field('l-dur','Duration (s)','number','120')}${field('l-timeout','Timeout (s)','number','900')}${field('l-temp','Temperature','number','0.7')}</div>
    <div class="field"><label for="l-prompt">Prompt</label><textarea id="l-prompt">Write a long, detailed essay about distributed systems, cache coherence, and the failure modes of replicated logs.</textarea></div>
    <button class="btn btn-primary" type="submit">Start</button></form><div id="load-live" class="card hidden"><h2 id="load-title">Running</h2><div class="log" id="load-log"></div></div>`;
  $('#load-form').onsubmit = async (e) => {
    e.preventDefault();
    const body = { host: $('#l-host').value, port: +$('#l-port').value, model: $('#l-model').value, path_prefix: $('#l-prefix').value, prompt: $('#l-prompt').value, max_tokens: +$('#l-max').value, concurrency: +$('#l-conc').value, duration: +$('#l-dur').value, timeout: +$('#l-timeout').value, temperature: +$('#l-temp').value };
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
    <div class="card"><table><thead><tr><th>name</th><th>host</th><th>port</th><th>scheme</th><th>model</th><th>key env</th><th></th></tr></thead><tbody>
    ${state.targets.map(t => `<tr><td>${esc(t.name)}</td><td>${esc(t.host)}</td><td class="num">${esc(t.port)}</td><td>${esc(t.scheme || 'http')}</td><td>${esc(t.model || '—')}</td><td>${esc(t.api_key_env || '—')}</td><td><button class="btn btn-sm use-target" data-name="${esc(t.name)}">Use</button></td></tr>`).join('')}
    </tbody></table></div>`;
  document.querySelectorAll('.use-target').forEach(b => b.onclick = () => {
    const t = state.targets.find(x => x.name === b.dataset.name);
    location.hash = '#/run';
    setTimeout(() => {
      const set = (n, v) => { const el = $(`#f-${n}`); if (el && v != null) el.value = v; };
      set('host', t.host); set('port', t.port); set('scheme', t.scheme || 'http'); set('path_prefix', t.path_prefix || ''); set('model', t.model || ''); set('api_key_env', t.api_key_env || '');
    }, 30);
  });
}
function suitesView() {
  $('#main').innerHTML = `<div class="page-head"><div><h1>Suites</h1><p>Definitions from tests/*.json. Files are the source of truth.</p></div></div>
    ${state.suites.map(s => `<div class="card"><div class="card-head"><h2 style="margin:0">${esc(s.name)}</h2><span class="muted">${esc(s.path)}</span></div><p>${esc(s.description)}</p><pre>${esc(JSON.stringify(s.cases, null, 2))}</pre></div>`).join('')}`;
}
function aboutView() {
  $('#main').innerHTML = `<div class="page-head"><div><h1>About</h1><p>Dependency-free harness, local filesystem storage, no authentication.</p></div></div>
    <div class="card"><h2>Resolved configuration</h2><pre>${esc(JSON.stringify(state.config, null, 2))}</pre></div>
    <div class="card"><h2>Roots</h2><pre>${esc(JSON.stringify(state.config.roots, null, 2))}</pre></div>`;
}

boot();
