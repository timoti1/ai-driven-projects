// Reusable table: column filters, sorting, pagination, visibility and widths.
export function escapeHtml(value) {
  return String(value ?? '').replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
}

export function formatNumber(value, digits = 1) {
  const n = Number(value);
  return Number.isFinite(n) ? n.toFixed(digits) : '—';
}

export function uniqueValues(rows, column) {
  const seen = new Map();
  for (const row of rows) {
    const raw = column.value ? column.value(row) : row[column.key];
    const text = raw == null || raw === '' ? '—' : String(raw);
    if (!seen.has(text)) seen.set(text, text);
  }
  return [...seen.values()].sort((a, b) => {
    if (column.numeric) return Number(a) - Number(b);
    return a.localeCompare(b, undefined, { numeric: true });
  });
}

export function filterRows(rows, filters, columns = []) {
  const active = Object.entries(filters || {}).filter(([, values]) => values && values.size);
  if (!active.length) return rows;
  return rows.filter(row => active.every(([key, values]) => {
    const column = columns.find(c => c.key === key);
    const raw = column?.value ? column.value(row) : row[key];
    const value = raw == null || raw === '' ? '—' : String(raw);
    return values.has(value);
  }));
}

export function sortRows(rows, sortKey, order, columns) {
  if (!sortKey) return rows;
  const column = columns.find(c => c.key === sortKey);
  const read = column?.value || ((row) => row[sortKey]);
  const dir = order === 'desc' ? -1 : 1;
  return [...rows].sort((a, b) => {
    const av = read(a), bv = read(b);
    if (av == null && bv == null) return 0;
    if (av == null) return 1;
    if (bv == null) return -1;
    if (column?.numeric) return (Number(av) - Number(bv)) * dir;
    return String(av).localeCompare(String(bv), undefined, { numeric: true }) * dir;
  });
}

export function pageWindow(page, totalPages) {
  if (totalPages <= 7) return Array.from({ length: totalPages }, (_, i) => i + 1);
  const out = [1];
  const start = Math.max(2, page - 1);
  const end = Math.min(totalPages - 1, page + 1);
  if (start > 2) out.push('…');
  for (let i = start; i <= end; i += 1) out.push(i);
  if (end < totalPages - 1) out.push('…');
  out.push(totalPages);
  return out;
}

export function orderColumns(columns, savedOrder) {
  if (!Array.isArray(savedOrder) || !savedOrder.length) return columns;
  const rank = new Map(savedOrder.map((key, i) => [key, i]));
  return [...columns].sort((a, b) => {
    const ra = rank.has(a.key) ? rank.get(a.key) : Number.MAX_SAFE_INTEGER;
    const rb = rank.has(b.key) ? rank.get(b.key) : Number.MAX_SAFE_INTEGER;
    return ra - rb;
  });
}

export class DataTable {
  constructor(options) {
    this.key = options.key;
    this.columns = options.columns || [];
    this.rows = options.rows || [];
    this.pageSizeDefault = options.pageSize || 30;
    this.minWidth = options.minWidth || 860;
    this.emptyText = options.emptyText || 'No rows.';
    this.getPrefs = options.getPrefs || (() => ({}));
    this.savePrefs = options.savePrefs || (() => {});
    this.defaultColumns = Array.isArray(options.defaultColumns) ? options.defaultColumns : null;
    this.prefs = this.getPrefs(this.key, this.columns.map(c => c.key));
    // a user-chosen column order wins over the definition order
    this.columns = orderColumns(this.columns, this.prefs.columnOrder);
    const stored = Array.isArray(this.prefs.columns) && this.prefs.columns.length
      ? this.prefs.columns
      : (this.defaultColumns
        ? this.columns.filter(c => c.always || this.defaultColumns.includes(c.key)).map(c => c.key)
        : this.columns.map(c => c.key));
    this.visible = new Set(stored);
    this.columns.filter(c => c.always).forEach(c => this.visible.add(c.key));
    this.widths = { ...(this.prefs.widths || {}) };
    // widths the browser measured for columns the user has not resized yet
    this.autoWidths = {};
    this.fitPending = true;
    this.sortKey = this.prefs.sort || '';
    this.order = this.prefs.order === 'desc' ? 'desc' : 'asc';
    this.pageSize = [10, 20, 30, 50, 100].includes(Number(this.prefs.pageSize))
      ? Number(this.prefs.pageSize) : this.pageSizeDefault;
    this.page = 1;
    this.filters = {};
    this.el = null;
  }

  visibleColumns() {
    return this.columns.filter(c => this.visible.has(c.key));
  }

  mount(el) {
    this.el = el;
    this.el.innerHTML = `
      <div class="dt-toolbar">
        <span class="dt-total" data-dt-total></span>
        <div class="dt-actions">
          <button class="btn btn-sm" type="button" data-dt-clear>Clear filters</button>
          <div class="col-menu-wrap">
            <button class="btn btn-sm" type="button" data-dt-cols aria-expanded="false">Columns ▾</button>
            <div class="col-menu" data-dt-colmenu hidden>${this.columns.map(c =>
              `<label><input type="checkbox" data-dt-col value="${escapeHtml(c.key)}" ${this.visible.has(c.key) ? 'checked' : ''} ${c.always ? 'disabled' : ''}> ${escapeHtml(c.label)}</label>`).join('')}</div>
          </div>
        </div>
      </div>
      <div class="table-scroll"><table class="data-table dt-table" style="min-width:${this.minWidth}px">
        <thead><tr data-dt-head></tr></thead><tbody data-dt-body></tbody>
      </table></div>
      <div class="dt-footer" data-dt-footer></div>`;
    this.bindToolbar();
    this.renderAll();
  }

  bindToolbar() {
    const colsBtn = this.el.querySelector('[data-dt-cols]');
    const menu = this.el.querySelector('[data-dt-colmenu]');
    colsBtn.onclick = (e) => {
      e.stopPropagation();
      menu.hidden = !menu.hidden;
      colsBtn.setAttribute('aria-expanded', String(!menu.hidden));
    };
    this.el.querySelectorAll('[data-dt-col]').forEach(cb => cb.onchange = () => {
      const checked = new Set(Array.from(this.el.querySelectorAll('[data-dt-col]'))
        .filter(x => x.checked).map(x => x.value));
      this.visible = new Set(this.columns.filter(c => c.always || checked.has(c.key)).map(c => c.key));
      this.columns.filter(c => c.always).forEach(c => this.visible.add(c.key));
      if (!this.visible.size && this.columns.length) this.visible.add(this.columns[0].key);
      this.savePrefs(this.key, { columns: [...this.visible] });
      this.fitPending = true;
      this.renderAll();
    });
    this.el.querySelector('[data-dt-clear]').onclick = () => {
      this.filters = {};
      this.page = 1;
      this.renderBody();
      this.renderHeader();
    };
  }

  renderAll() {
    this.renderHeader();
    this.renderBody();
    if (this.fitPending) {
      this.fitPending = false;
      this.autoFit();
    } else {
      this.applyWidths();
    }
  }

  // auto-fit columns to their single-line content unless the user set a width
  autoFit() {
    const table = this.el?.querySelector('.dt-table');
    if (!table) return;
    const cols = this.visibleColumns();
    if (!cols.length) return;
    if (typeof table.cloneNode !== 'function' || !document.body?.appendChild) {
      this.applyWidths();
      return;
    }
    const wrap = document.createElement('div');
    wrap.className = 'dt-measure';
    const clone = table.cloneNode(true);
    clone.classList.remove('fixed-layout');
    clone.style.width = 'max-content';
    clone.style.minWidth = '0';
    clone.querySelectorAll('th').forEach(th => {
      th.style.width = '';
      th.style.minWidth = '';
      th.style.whiteSpace = 'nowrap';
    });
    wrap.appendChild(clone);
    document.body.appendChild(wrap);
    const ths = Array.from(clone.querySelectorAll('thead th'));
    const bodyEl = clone.querySelector('tbody');
    const widths = [];
    if (bodyEl) bodyEl.style.display = 'none';
    ths.forEach((th, i) => { widths[i] = th.getBoundingClientRect().width; });
    if (bodyEl) bodyEl.style.display = '';
    const full = ths.map((th, i) => Math.max(widths[i] || 0, th.getBoundingClientRect().width));
    wrap.remove();
    cols.forEach((col, i) => {
      let w = full[i];
      if (!Number.isFinite(w) || w <= 0) w = 80;
      if (String(col.cellClass || '').includes('dt-wrap')) {
        w = Math.min(w, Math.max(widths[i] || 0, 360));
      }
      this.autoWidths[col.key] = Math.ceil(w) + 2;
    });
    this.applyWidths();
  }

  // write saved or auto widths onto the headers and size the table to their sum
  applyWidths() {
    const table = this.el?.querySelector('.dt-table');
    if (!table) return;
    const cols = this.visibleColumns();
    const ths = table.querySelectorAll('thead th');
    let total = 0;
    cols.forEach((col, i) => {
      const width = this.widths[col.key] || this.autoWidths[col.key];
      if (typeof ths[i]?.style?.setProperty === 'function') {
        if (width) {
          ths[i].style.width = `${width}px`;
          ths[i].style.minWidth = `${width}px`;
        }
      }
      if (width) total += Number(width) || 0;
    });
    if (!total) return;
    table.classList.add('fixed-layout');
    table.style.width = '100%';
    table.style.minWidth = `${total}px`;
  }

  renderHeader() {
    document.querySelectorAll('.dt-filter-popover').forEach(el => el.remove());
    const head = this.el.querySelector('[data-dt-head]');
    head.innerHTML = this.visibleColumns().map(col => {
      const width = this.widths[col.key] || this.autoWidths[col.key];
      const style = width ? ` style="width:${width}px;min-width:${width}px"` : '';
      const sortable = col.sortable !== false;
      const active = sortable && this.sortKey === col.key;
      const ariaSort = active ? (this.order === 'asc' ? 'ascending' : 'descending') : 'none';
      const headTitle = col.headerTitle ? ` title="${escapeHtml(col.headerTitle)}"` : '';
      const ind = sortable
        ? `<span class="dt-sort-ind${active ? ` active ${this.order}` : ''}" aria-hidden="true">${active ? (this.order === 'asc' ? '▲' : '▼') : '⇅'}</span>`
        : '';
      return `<th data-col="${escapeHtml(col.key)}" draggable="true" class="${col.numeric ? 'num' : ''}${sortable ? ' sortable' : ''}"${sortable ? ` data-dt-sort="${escapeHtml(col.key)}"` : ''} aria-sort="${ariaSort}"${style}${headTitle}>
        <span class="dt-head-label">${escapeHtml(col.label)}</span>
        ${col.filter === false ? '' : `<button class="dt-filter-btn ${this.filters[col.key]?.size ? 'active' : ''}" type="button" data-dt-filter="${escapeHtml(col.key)}" aria-label="Filter ${escapeHtml(col.label)}" title="Filter ${escapeHtml(col.label)}"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M3 5h18l-7 8v6l-4 2v-8z"/></svg></button>`}
        ${ind}
        <span class="col-resize" role="separator" aria-orientation="vertical" tabindex="0" data-dt-resize="${escapeHtml(col.key)}"></span>
      </th>`;
    }).join('');
    head.querySelectorAll('th[data-dt-sort]').forEach(th => th.onclick = (e) => {
      if (this.dragged) return;
      if (e.target.closest('[data-dt-filter]') || e.target.closest('.col-resize')) return;
      const key = th.dataset.dtSort;
      if (this.sortKey === key) this.order = this.order === 'asc' ? 'desc' : 'asc';
      else { this.sortKey = key; this.order = 'asc'; }
      this.savePrefs(this.key, { sort: this.sortKey, order: this.order });
      this.page = 1;
      this.renderHeader();
      this.renderBody();
    });
    head.querySelectorAll('[data-dt-filter]').forEach(btn => btn.onclick = (e) => {
      e.stopPropagation();
      this.openFilter(btn.dataset.dtFilter, btn);
    });
    head.querySelectorAll('[data-dt-resize]').forEach(handle => this.bindResize(handle));
    head.querySelectorAll('th[data-col]').forEach(th => this.bindColumnDrag(th));
  }

  // drag a header sideways to move that column anywhere in the table
  bindColumnDrag(th) {
    th.addEventListener('pointerdown', (e) => {
      // buttons inside the header (filter, resize handle) keep their own pointer work
      th.draggable = !e.target.closest('[data-dt-filter], .col-resize');
    });
    th.addEventListener('dragstart', (e) => {
      this.dragKey = th.dataset.col;
      this.dragged = true;
      if (e.dataTransfer) {
        e.dataTransfer.effectAllowed = 'move';
        e.dataTransfer.setData('text/plain', this.dragKey);
      }
      th.classList.add('dt-dragging');
    });
    th.addEventListener('dragover', (e) => {
      if (!this.dragKey || this.dragKey === th.dataset.col) return;
      e.preventDefault();
      if (e.dataTransfer) e.dataTransfer.dropEffect = 'move';
      const rect = th.getBoundingClientRect();
      const after = e.clientX > rect.left + rect.width / 2;
      this.dropTarget = { key: th.dataset.col, after };
      this.el.querySelectorAll('.dt-drop-before, .dt-drop-after').forEach(x => {
        x.classList.remove('dt-drop-before', 'dt-drop-after');
      });
      th.classList.add(after ? 'dt-drop-after' : 'dt-drop-before');
    });
    th.addEventListener('drop', (e) => {
      if (!this.dragKey || this.dragKey === th.dataset.col) return;
      e.preventDefault();
      const target = this.dropTarget || { key: th.dataset.col, after: false };
      this.moveColumn(this.dragKey, target.key, target.after);
    });
    th.addEventListener('dragend', () => {
      th.classList.remove('dt-dragging');
      this.el.querySelectorAll('.dt-drop-before, .dt-drop-after').forEach(x => {
        x.classList.remove('dt-drop-before', 'dt-drop-after');
      });
      this.dragKey = null;
      this.dropTarget = null;
      setTimeout(() => { this.dragged = false; }, 0);
    });
  }

  moveColumn(key, targetKey, after) {
    if (!key || !targetKey || key === targetKey) return;
    const moving = this.columns.find(c => c.key === key);
    if (!moving) return;
    const rest = this.columns.filter(c => c.key !== key);
    const at = rest.findIndex(c => c.key === targetKey);
    if (at < 0) return;
    rest.splice(after ? at + 1 : at, 0, moving);
    this.columns = rest;
    this.savePrefs(this.key, { columnOrder: this.columns.map(c => c.key) });
    this.renderAll();
  }

  bindResize(handle) {
    const key = handle.dataset.dtResize;
    const th = handle.closest('th');
    const save = () => {
      this.widths[key] = Math.round(th.getBoundingClientRect().width);
      this.savePrefs(this.key, { widths: this.widths });
      this.applyWidths();
    };
    handle.addEventListener('pointerdown', (ev) => {
      ev.preventDefault();
      ev.stopPropagation();
      const startX = ev.clientX;
      const startWidth = th.getBoundingClientRect().width;
      this.el.querySelector('.dt-table').classList.add('fixed-layout');
      const move = (e) => {
        const next = Math.max(48, Math.min(1200, startWidth + e.clientX - startX));
        th.style.width = `${next}px`;
        th.style.minWidth = `${next}px`;
      };
      const up = () => {
        document.removeEventListener('pointermove', move);
        document.removeEventListener('pointerup', up);
        save();
      };
      document.addEventListener('pointermove', move);
      document.addEventListener('pointerup', up);
    });
    handle.addEventListener('keydown', (ev) => {
      if (ev.key !== 'ArrowLeft' && ev.key !== 'ArrowRight') return;
      ev.preventDefault();
      const next = Math.max(48, Math.min(1200, th.getBoundingClientRect().width + (ev.key === 'ArrowRight' ? 12 : -12)));
      this.el.querySelector('.dt-table').classList.add('fixed-layout');
      th.style.width = `${next}px`;
      th.style.minWidth = `${next}px`;
      this.widths[key] = Math.round(next);
      this.savePrefs(this.key, { widths: this.widths });
      this.applyWidths();
    });
  }

  value(col, row) {
    return col.value ? col.value(row) : row[col.key];
  }

  filtered() {
    const rows = filterRows(this.rows, this.filters, this.columns);
    return sortRows(rows, this.sortKey, this.order, this.columns);
  }

  renderBody() {
    const all = this.filtered();
    const totalPages = Math.max(1, Math.ceil(all.length / this.pageSize));
    this.page = Math.min(Math.max(1, this.page), totalPages);
    const start = (this.page - 1) * this.pageSize;
    const pageRows = all.slice(start, start + this.pageSize);
    const body = this.el.querySelector('[data-dt-body]');
    if (!pageRows.length) {
      body.innerHTML = `<tr><td colspan="${this.visibleColumns().length}" class="muted">${escapeHtml(this.emptyText)}</td></tr>`;
    } else {
      body.innerHTML = pageRows.map(row => `<tr>${this.visibleColumns().map(col => {
        const content = col.render ? col.render(row, this) : escapeHtml(this.value(col, row));
        const title = col.title ? ` title="${escapeHtml(col.title(row))}"` : '';
        return `<td data-col="${escapeHtml(col.key)}" class="${col.numeric ? 'num' : ''} ${col.cellClass || ''}"${title}>${content}</td>`;
      }).join('')}</tr>`).join('');
    }
    this.el.querySelector('[data-dt-total]').textContent = `${all.length} row${all.length === 1 ? '' : 's'}`;
    this.renderFooter(all.length, start, pageRows.length, totalPages);
  }

  renderFooter(total, start, count, totalPages) {
    const footer = this.el.querySelector('[data-dt-footer]');
    const from = total ? start + 1 : 0;
    const to = total ? start + count : 0;
    const pages = pageWindow(this.page, totalPages).map(p => p === '…'
      ? '<span class="dt-ellipsis">…</span>'
      : `<button class="btn btn-sm ${p === this.page ? 'btn-primary' : ''}" type="button" data-dt-page="${p}">${p}</button>`).join('');
    footer.innerHTML = `<span class="dt-info">${from}–${to} of ${total}</span>
      <label class="dt-size">Rows <select data-dt-size>${[10, 20, 30, 50, 100].map(n => `<option value="${n}" ${n === this.pageSize ? 'selected' : ''}>${n}</option>`).join('')}</select></label>
      <div class="dt-pages">
        <button class="btn btn-sm" type="button" data-dt-page="1" ${this.page === 1 ? 'disabled' : ''}>«</button>
        <button class="btn btn-sm" type="button" data-dt-page="${this.page - 1}" ${this.page === 1 ? 'disabled' : ''}>‹</button>
        ${pages}
        <button class="btn btn-sm" type="button" data-dt-page="${this.page + 1}" ${this.page === totalPages ? 'disabled' : ''}>›</button>
        <button class="btn btn-sm" type="button" data-dt-page="${totalPages}" ${this.page === totalPages ? 'disabled' : ''}>»</button>
      </div>`;
    footer.querySelector('[data-dt-size]').onchange = (e) => {
      this.pageSize = Number(e.target.value);
      this.savePrefs(this.key, { pageSize: this.pageSize });
      this.page = 1;
      this.renderBody();
    };
    footer.querySelectorAll('[data-dt-page]').forEach(btn => btn.onclick = () => {
      const p = Number(btn.dataset.dtPage);
      if (!Number.isFinite(p)) return;
      this.page = Math.min(Math.max(1, p), totalPages);
      this.renderBody();
    });
  }

  openFilter(key, anchor) {
    const col = this.columns.find(c => c.key === key);
    if (!col) return;
    document.querySelectorAll('.dt-filter-popover').forEach(el => el.remove());
    const selected = this.filters[key] || new Set();
    const values = uniqueValues(this.rows, col);
    const pop = document.createElement('div');
    pop.className = 'dt-filter-popover';
    pop.innerHTML = `<div class="dt-filter-title">Filter: ${escapeHtml(col.label)}</div>
      <input class="dt-filter-search" type="search" placeholder="Type to filter values…" aria-label="Filter values">
      <div class="dt-filter-options">${values.map(v =>
        `<label title="${escapeHtml(v)}"><input type="checkbox" value="${escapeHtml(v)}" ${selected.has(v) ? 'checked' : ''}> ${escapeHtml(v)}</label>`).join('') || '<p class="muted">No values</p>'}</div>
      <div class="dt-filter-actions"><button class="btn btn-sm" type="button" data-all>Select all</button><button class="btn btn-sm" type="button" data-none>Clear</button></div>`;
    document.body.appendChild(pop);
    const rect = anchor.getBoundingClientRect();
    const popHeight = pop.offsetHeight || 320;
    let top = rect.bottom + 6;
    if (top + popHeight > window.innerHeight - 8) {
      // not enough space below: open upwards instead of squashing the list
      top = Math.max(8, Math.min(rect.top - popHeight - 6, window.innerHeight - popHeight - 8));
    }
    pop.style.top = `${top}px`;
    pop.style.left = `${Math.max(8, Math.min(rect.left, window.innerWidth - pop.offsetWidth - 16))}px`;
    const update = () => {
      const set = new Set();
      pop.querySelectorAll('.dt-filter-options input:checked').forEach(cb => set.add(cb.value));
      this.filters[key] = set;
      this.page = 1;
      this.renderBody();
      this.el.querySelectorAll('[data-dt-filter]').forEach(btn => {
        btn.classList.toggle('active', Boolean((this.filters[btn.dataset.dtFilter] || new Set()).size));
      });
    };
    pop.querySelectorAll('.dt-filter-options input').forEach(cb => cb.onchange = update);
    pop.querySelector('[data-all]').onclick = () => {
      pop.querySelectorAll('.dt-filter-options input').forEach(cb => { cb.checked = true; });
      update();
    };
    pop.querySelector('[data-none]').onclick = () => {
      pop.querySelectorAll('.dt-filter-options input').forEach(cb => { cb.checked = false; });
      update();
    };
    const search = pop.querySelector('.dt-filter-search');
    search.oninput = () => {
      const needle = search.value.toLowerCase();
      pop.querySelectorAll('.dt-filter-options label').forEach(label => {
        label.hidden = needle && !label.textContent.toLowerCase().includes(needle);
      });
    };
    search.focus();
    const close = (e) => {
      if (!pop.contains(e.target) && e.target !== anchor) {
        pop.remove();
        document.removeEventListener('click', close);
      }
    };
    setTimeout(() => document.addEventListener('click', close), 0);
  }
}
