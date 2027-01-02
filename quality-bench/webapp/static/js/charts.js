// Hand-rolled SVG charts (no dependencies, works offline): bars and a line chart.
import { escapeHtml } from './table.js';

export const PALETTE = ['#2563eb', '#dc2626', '#059669', '#d97706', '#7c3aed',
  '#0891b2', '#db2777', '#65a30d'];

export const BAR_GEOM = { W: 960, H: 340, L: 48, R: 14, T: 14, B: 44 };
export const LINE_GEOM = { W: 960, H: 360, L: 50, R: 16, T: 26, B: 48 };

const Y_TICKS = [0, 25, 50, 75, 100];

export function niceTicks(max, count = 6) {
  if (!(max > 0)) return [0];
  const raw = max / count;
  const mag = Math.pow(10, Math.floor(Math.log10(raw)));
  const norm = raw / mag;
  const step = (norm <= 1 ? 1 : norm <= 2 ? 2 : norm <= 2.5 ? 2.5 : norm <= 5 ? 5 : 10) * mag;
  const ticks = [];
  for (let v = 0; v <= max + step * 1e-6; v += step) ticks.push(Math.round(v * 100) / 100);
  return ticks;
}

// groups: [{label, sub?, bars: [{value, color, name, tip}]}]
export function barChartSvg({ groups, height }) {
  const g = { ...BAR_GEOM, H: height || BAR_GEOM.H };
  const plotW = g.W - g.L - g.R;
  const plotH = g.H - g.T - g.B;
  const y = v => g.T + plotH * (1 - Math.min(100, Math.max(0, v)) / 100);
  const out = [`<svg class="chart-svg" viewBox="0 0 ${g.W} ${g.H}" role="img" aria-label="bar chart" preserveAspectRatio="xMidYMid meet">`];
  const bandsW = (g.W - g.L - g.R) / Math.max(1, groups.length);
  groups.forEach((_, i) => {
    if (i % 2 === 1) {
      out.push(`<rect x="${(g.L + bandsW * i).toFixed(1)}" y="${g.T}" width="${bandsW.toFixed(1)}" height="${plotH}" class="chart-band"/>`);
    }
  });
  for (const v of Y_TICKS) {
    out.push(`<line x1="${g.L}" x2="${g.W - g.R}" y1="${y(v)}" y2="${y(v)}" class="chart-grid" stroke-width="1"/>`);
    out.push(`<text x="${g.L - 8}" y="${y(v) + 3}" text-anchor="end" class="chart-tick">${v}%</text>`);
  }
  const n = Math.max(1, groups.length);
  const groupW = plotW / n;
  const maxBars = Math.max(1, ...groups.map(gr => gr.bars.length));
  const barW = Math.max(5, Math.min(30, (groupW * 0.78 - (maxBars - 1) * 3) / maxBars));
  groups.forEach((gr, i) => {
    const totalW = barW * gr.bars.length + 3 * Math.max(0, gr.bars.length - 1);
    const x0 = g.L + groupW * i + (groupW - totalW) / 2;
    gr.bars.forEach((bar, j) => {
      if (bar.value == null || !Number.isFinite(Number(bar.value))) return;
      const value = Math.min(100, Math.max(0, Number(bar.value)));
      const h = Math.max(1, plotH * value / 100);
      const bx = x0 + j * (barW + 3);
      out.push(`<rect x="${bx.toFixed(1)}" y="${(y(value)).toFixed(1)}" width="${barW.toFixed(1)}" height="${h.toFixed(1)}" fill="${bar.color}" rx="2"><title>${escapeHtml(bar.tip || `${bar.name || ''}: ${value.toFixed(1)}%`)}</title></rect>`);
      if (bar.showValue && barW >= 12) {
        out.push(`<text x="${(bx + barW / 2).toFixed(1)}" y="${(y(value) - 4).toFixed(1)}" text-anchor="middle" class="chart-value">${value.toFixed(1)}</text>`);
      }
    });
    const label = String(gr.label ?? '');
    const shown = label.length > 16 ? `${label.slice(0, 15)}…` : label;
    out.push(`<text x="${(g.L + groupW * i + groupW / 2).toFixed(1)}" y="${g.H - g.B + 16}" text-anchor="middle" class="chart-tick">${escapeHtml(shown)}</text>`);
    if (gr.sub) {
      out.push(`<text x="${(g.L + groupW * i + groupW / 2).toFixed(1)}" y="${g.H - g.B + 30}" text-anchor="middle" class="chart-tick chart-sub">${escapeHtml(gr.sub)}</text>`);
    }
  });
  out.push('</svg>');
  return out.join('');
}

function lineAxis(mode, series) {
  if (mode === 'correct') {
    let max = 0;
    for (const s of series || []) {
      for (const p of s.points || []) {
        const c = Math.round(p[1] * p[0] / 100);
        if (Number.isFinite(c)) max = Math.max(max, c);
      }
    }
    max = Math.max(1, max);
    const raw = max / 5;
    const mag = Math.pow(10, Math.floor(Math.log10(raw)));
    const norm = raw / mag;
    const step = Math.max(1, (norm <= 1 ? 1 : norm <= 2 ? 2 : norm <= 2.5 ? 2.5 : norm <= 5 ? 5 : 10) * mag);
    const top = Math.max(1, Math.ceil(max / step) * step);
    const ticks = [];
    for (let v = 0; v <= top + step * 1e-6; v += step) ticks.push(Math.round(v * 100) / 100);
    return {
      top, ticks,
      label: v => Math.round(v) === v ? String(v) : Number(v).toFixed(1),
      value: p => Math.round(p[1] * p[0] / 100),
    };
  }
  if (mode === 'time') {
    let max = 0;
    for (const s of series || []) {
      for (const p of s.points || []) {
        const t = s.timeAt ? Number(s.timeAt(p[0])) : 0;
        if (Number.isFinite(t)) max = Math.max(max, t);
      }
    }
    max = Math.max(1, max);
    const ticks = niceTicks(max, 5);
    const top = Math.max(max, ticks[ticks.length - 1] || 1);
    return {
      top, ticks,
      label: axisTimeLabel,
      value: (p, s) => {
        const t = s?.timeAt ? Number(s.timeAt(p[0])) : NaN;
        return Number.isFinite(t) ? Math.max(0, t) : 0;
      },
    };
  }
  return { top: 100, ticks: Y_TICKS, label: v => `${v}%`, value: p => p[1] };
}

// series: [{name, color, points: [[x, y], ...]}]; segments: [{start, end, label}]
export function lineChartSvg({ series, segments, xMax, height, mode = 'percent' }) {
  const g = { ...LINE_GEOM, H: height || LINE_GEOM.H };
  const axis = lineAxis(mode, series);
  const plotW = g.W - g.L - g.R;
  const plotH = g.H - g.T - g.B;
  const maxX = Math.max(1, Number(xMax) || 1);
  const x = v => g.L + plotW * (v / maxX);
  const y = v => g.T + plotH * (1 - Math.min(axis.top, Math.max(0, v)) / axis.top);
  const segs = (segments || []).filter(s => s.end > s.start);
  const aria = mode === 'correct' ? 'cumulative correct answers'
    : mode === 'time' ? 'cumulative elapsed time' : 'cumulative accuracy curve';
  const out = [`<svg class="chart-svg" viewBox="0 0 ${g.W} ${g.H}" role="img" aria-label="${aria}" preserveAspectRatio="xMidYMid meet">`];
  segs.forEach((seg, i) => {
    if (i % 2 === 1) {
      out.push(`<rect x="${x(seg.start).toFixed(1)}" y="${g.T}" width="${(x(seg.end) - x(seg.start)).toFixed(1)}" height="${plotH}" class="chart-band"/>`);
    }
  });
  for (const v of axis.ticks) {
    out.push(`<line x1="${g.L}" x2="${g.W - g.R}" y1="${y(v)}" y2="${y(v)}" class="chart-grid" stroke-width="1"/>`);
    out.push(`<text x="${g.L - 8}" y="${y(v) + 3}" text-anchor="end" class="chart-tick">${axis.label(v)}</text>`);
  }
  for (const t of niceTicks(maxX, 6)) {
    out.push(`<line x1="${x(t)}" x2="${x(t)}" y1="${g.T + plotH}" y2="${g.T + plotH + 4}" class="chart-axis-line" stroke-width="1"/>`);
    out.push(`<text x="${x(t)}" y="${g.T + plotH + 18}" text-anchor="middle" class="chart-tick">${t}</text>`);
  }
  out.push(`<text x="${g.L + plotW / 2}" y="${g.H - 4}" text-anchor="middle" class="chart-tick chart-axis">questions answered</text>`);
  segs.forEach((seg, i) => {
    const sx = x(seg.start);
    const ex = x(seg.end);
    if (i > 0 && seg.start > 0 && seg.start < maxX) {
      out.push(`<line x1="${sx.toFixed(1)}" x2="${sx.toFixed(1)}" y1="${g.T}" y2="${g.T + plotH}" class="chart-grid" stroke-dasharray="3 3" stroke-width="1"/>`);
    }
    const segTitle = [seg.full || seg.label || '', seg.desc || ''].filter(Boolean).join(' — ');
    out.push(`<g><title>${escapeHtml(segTitle)}</title><text x="${((sx + ex) / 2).toFixed(1)}" y="${g.T - 8}" text-anchor="middle" class="chart-tick chart-mark">${escapeHtml(seg.label || '')}</text></g>`);
  });
  out.push(`<line class="chart-guide" x1="0" x2="0" y1="${g.T}" y2="${g.T + plotH}" stroke-width="1" visibility="hidden"/>`);
  for (const s of series) {
    const pts = s.points || [];
    if (!pts.length) continue;
    const step = Math.max(1, Math.ceil(pts.length / 400));
    const sampled = [];
    for (let i = 0; i < pts.length; i += step) sampled.push(pts[i]);
    const last = pts[pts.length - 1];
    if (sampled[sampled.length - 1] !== last) sampled.push(last);
    const coords = sampled.map(p => `${x(p[0]).toFixed(1)},${y(axis.value(p, s)).toFixed(1)}`).join(' ');
    out.push(`<polyline fill="none" stroke="${s.color}" stroke-width="2" stroke-linejoin="round" points="${coords}"><title>${escapeHtml(s.name)}</title></polyline>`);
    out.push(`<circle cx="${x(last[0]).toFixed(1)}" cy="${y(axis.value(last, s)).toFixed(1)}" r="3" fill="${s.color}"/>`);
  }
  out.push('</svg>');
  return out.join('');
}

function axisTimeLabel(sec) {
  const v = Math.max(0, Number(sec) || 0);
  if (v < 60) return `${Math.round(v)}s`;
  if (v < 3600) return `${Math.round(v / 60)}m`;
  return `${(v / 3600).toFixed(1)}h`;
}

function durationText(sec) {
  const s = Math.max(0, Math.round(Number(sec) || 0));
  if (s < 60) return `${s}s`;
  const h = Math.floor(s / 3600);
  const m = Math.floor((s % 3600) / 60);
  const sec2 = s % 60;
  return h ? `${h}h ${m}m ${sec2}s` : `${m}m ${sec2}s`;
}

// Hover: a guide line and a tooltip with progress, elapsed time and per-benchmark detail.
export function attachLineHover(container, { series, xMax, segments, mode = 'percent' }) {
  if (!container) return;
  container.classList.add('chart-hover');
  let tip = container.querySelector('.chart-tooltip');
  if (!tip) {
    tip = document.createElement('div');
    tip.className = 'chart-tooltip';
    tip.hidden = true;
    container.appendChild(tip);
  }
  const g = LINE_GEOM;
  const plotW = g.W - g.L - g.R;
  const maxX = Math.max(1, Number(xMax) || 1);
  const nearestIndex = (pts, xv) => {
    let lo = 0, hi = pts.length - 1;
    while (lo < hi) {
      const mid = (lo + hi) >> 1;
      if (pts[mid][0] < xv) lo = mid + 1; else hi = mid;
    }
    if (lo > 0 && Math.abs(pts[lo - 1][0] - xv) <= Math.abs(pts[lo][0] - xv)) lo -= 1;
    return lo;
  };
  const pointAtOrBefore = (pts, xv) => {
    let lo = 0, hi = pts.length - 1, best = pts[0];
    while (lo <= hi) {
      const mid = (lo + hi) >> 1;
      if (pts[mid][0] <= xv) { best = pts[mid]; lo = mid + 1; }
      else hi = mid - 1;
    }
    return best;
  };
  const correctAt = (pts, xv) => {
    if (xv <= 0) return 0;
    const p = pointAtOrBefore(pts, xv);
    return Math.round(p[1] * p[0] / 100);
  };
  const renderAt = (ev) => {
    const svg = container.querySelector('svg');
    if (!svg) return;
    const rect = svg.getBoundingClientRect();
    if (!rect.width) return;
    const svgX = ((ev.clientX - rect.left) / rect.width) * g.W;
    const inside = svgX >= g.L && svgX <= g.W - g.R;
    const guide = container.querySelector('.chart-guide');
    tip.hidden = !inside || !series.some(s => (s.points || []).length);
    if (guide) guide.setAttribute('visibility', inside ? 'visible' : 'hidden');
    if (!inside) return;
    if (guide) { guide.setAttribute('x1', svgX.toFixed(1)); guide.setAttribute('x2', svgX.toFixed(1)); }
    const xv = Math.max(1, ((svgX - g.L) / plotW) * maxX);
    const segs = (segments || []).filter(s => s.end > s.start);
    const rows = [];
    let shownX = null;
    let primarySeg = null;
    for (const s of series) {
      const pts = s.points || [];
      if (!pts.length) continue;
      const pi = nearestIndex(pts, xv);
      const p = pts[pi];
      if (Math.abs(p[0] - xv) > Math.max(6, maxX * 0.03)) continue;
      shownX = shownX == null ? Math.round(p[0]) : shownX;
      const seg = segs.find(sg => p[0] > sg.start && p[0] <= sg.end) || segs[segs.length - 1] || null;
      if (!primarySeg && seg) primarySeg = seg;
      const correct = Math.round(p[1] * p[0] / 100);
      const elapsed = s.timeAt ? s.timeAt(p[0]) : (s.times ? s.times[pi] : null);
      const spent = Number.isFinite(Number(elapsed)) ? durationText(Number(elapsed)) : '';
      let sub = '';
      if (seg) {
        const total = Math.max(1, Number(seg.total) || Math.round(seg.end - seg.start));
        const benchAnswered = Math.max(0, Math.min(total, Math.ceil(p[0] - seg.start)));
        const benchCorrect = Math.max(0, correct - correctAt(pts, seg.start));
        const benchPct = benchAnswered ? (100 * benchCorrect / benchAnswered) : 0;
        const label = seg.label || seg.bench || 'bench';
        sub = `<div class="chart-tip-row chart-tip-row-sub"><span class="muted">${escapeHtml(label)}</span><b>${benchAnswered ? benchPct.toFixed(1) + '%' : '—'}</b><span class="muted">${benchAnswered ? `${benchCorrect}/${benchAnswered} correct` : '—'}</span></div>`;
      }
      const name = `<span class="chart-tip-name" title="${escapeHtml(s.name)}">${escapeHtml(s.name)}</span>`;
      if (mode === 'correct') {
        rows.push(`<div class="chart-tip-row"><span class="chart-swatch" style="background:${s.color}"></span>${name}<b>${correct}</b><span class="muted">correct total · ${p[0]} answered${spent ? ` · cumulative ${spent}` : ''}</span></div>${sub}`);
      } else if (mode === 'time') {
        rows.push(`<div class="chart-tip-row"><span class="chart-swatch" style="background:${s.color}"></span>${name}<b>${spent || '—'}</b><span class="muted">cumulative time · ${correct} correct · ${p[0]} answered</span></div>${sub}`);
      } else {
        rows.push(`<div class="chart-tip-row"><span class="chart-swatch" style="background:${s.color}"></span>${name}<b>${p[1].toFixed(1)}%</b><span class="muted">${correct}/${p[0]}${spent ? ` · cumulative ${spent}` : ''}</span></div>${sub}`);
      }
    }
    if (!rows.length) { tip.hidden = true; return; }
    let benchLine = '';
    let title = `progress · answered ${shownX}`;
    if (primarySeg) {
      const full = primarySeg.full && primarySeg.full !== primarySeg.label ? ` (${primarySeg.full})` : '';
      benchLine = `<div class="chart-tip-bench"><b>${escapeHtml(primarySeg.label || primarySeg.bench || '')}</b>${escapeHtml(full)}${primarySeg.desc ? `<br>${escapeHtml(primarySeg.desc)}` : ''}</div>`;
    }
    tip.innerHTML = `<div class="chart-tip-title">${escapeHtml(title)}</div>${benchLine}${rows.join('')}`;
    const hostRect = container.getBoundingClientRect();
    const left = ev.clientX - hostRect.left;
    const tipWidth = tip.offsetWidth || 320;
    tip.style.left = `${Math.min(Math.max(8, left - 10), Math.max(8, hostRect.width - tipWidth - 8))}px`;
    tip.style.top = '10px';
  };
  container.onmousemove = (ev) => {
    container._lastHover = { clientX: ev.clientX, clientY: ev.clientY };
    renderAt(ev);
  };
  container.onmouseleave = () => {
    container._lastHover = null;
    tip.hidden = true;
    const guide = container.querySelector('.chart-guide');
    if (guide) guide.setAttribute('visibility', 'hidden');
  };
  if (container._lastHover) renderAt(container._lastHover);
}
