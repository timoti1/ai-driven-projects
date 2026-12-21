// Hand-rolled SVG charts for live benchmark measurements (offline, no deps).
import { escapeHtml } from './table.js';

export const PALETTE = ['#2563eb', '#dc2626', '#059669', '#d97706', '#7c3aed',
  '#0891b2', '#db2777', '#65a30d'];

export function niceTicks(max, count = 5) {
  if (!(max > 0)) return [0];
  const raw = max / count;
  const mag = Math.pow(10, Math.floor(Math.log10(raw)));
  const norm = raw / mag;
  const step = (norm <= 1 ? 1 : norm <= 2 ? 2 : norm <= 2.5 ? 2.5 : norm <= 5 ? 5 : 10) * mag;
  const ticks = [];
  for (let v = 0; v <= max + step * 1e-6; v += step) ticks.push(Math.round(v * 1e6) / 1e6);
  return ticks;
}

const GEOM = { W: 960, H: 340 };
function svgSeed(w, h, extra = '') {
  return `<svg class="chart-svg" viewBox="0 0 ${w} ${h}" role="img" preserveAspectRatio="xMidYMid meet" ${extra}>`;
}

export function lineChartSvg({ series, xMax, xTicks = [0, 1], xFormat = v => String(v),
  yMax = 1, yTicks = null, yFormat = v => String(v),
  y2Max = 0, y2Ticks = null, y2Format = v => String(v),
  leftLabel = '', rightLabel = '', width = GEOM.W, height = GEOM.H }) {
  const W = width, H = height, L = 58, R = y2Max > 0 ? 58 : 16, T = 26, B = 48;
  const plotW = W - L - R, plotH = H - T - B;
  const maxX = Math.max(1, Number(xMax) || 1);
  const maxY = Math.max(1e-9, Number(yMax) || 1);
  const maxY2 = Math.max(1e-9, Number(y2Max) || 1);
  const x = v => L + plotW * Math.min(1, Math.max(0, v / maxX));
  const y = v => T + plotH * (1 - Math.min(1, Math.max(0, v / maxY)));
  const y2 = v => T + plotH * (1 - Math.min(1, Math.max(0, v / maxY2)));
  const yt = yTicks || niceTicks(maxY, 5);
  const out = [svgSeed(W, H, 'aria-label="benchmark line chart"')];
  for (const v of yt) {
    out.push(`<line x1="${L}" x2="${W - R}" y1="${y(v).toFixed(1)}" y2="${y(v).toFixed(1)}" class="chart-grid" stroke-width="1"/>`);
    out.push(`<text x="${L - 8}" y="${(y(v) + 3).toFixed(1)}" text-anchor="end" class="chart-tick">${escapeHtml(yFormat(v))}</text>`);
  }
  if (y2Max > 0) {
    const t2 = y2Ticks || niceTicks(maxY2, 5);
    for (const v of t2) {
      out.push(`<text x="${W - R + 8}" y="${(y2(v) + 3).toFixed(1)}" text-anchor="start" class="chart-tick">${escapeHtml(y2Format(v))}</text>`);
    }
  }
  for (const t of xTicks) {
    const tx = x(t);
    out.push(`<line x1="${tx.toFixed(1)}" x2="${tx.toFixed(1)}" y1="${T + plotH}" y2="${T + plotH + 4}" class="chart-axis-line" stroke-width="1"/>`);
    out.push(`<text x="${tx.toFixed(1)}" y="${T + plotH + 18}" text-anchor="middle" class="chart-tick">${escapeHtml(xFormat(t))}</text>`);
  }
  out.push(`<line x1="${L}" x2="${W - R}" y1="${T + plotH}" y2="${T + plotH}" class="chart-axis-line" stroke-width="1"/>`);
  if (leftLabel) out.push(`<text x="${L}" y="${12}" class="chart-tick chart-axis">${escapeHtml(leftLabel)}</text>`);
  if (rightLabel) out.push(`<text x="${W - R}" y="${12}" text-anchor="end" class="chart-tick chart-axis">${escapeHtml(rightLabel)}</text>`);
  out.push(`<line class="chart-guide" x1="0" x2="0" y1="${T}" y2="${T + plotH}" stroke-width="1" visibility="hidden"/>`);
  for (const s of series) {
    const pts = s.points || [];
    if (!pts.length) continue;
    const py = s.axis === 2 && y2Max > 0 ? y2 : y;
    const coords = pts.map(p => `${x(p[0]).toFixed(1)},${py(p[1]).toFixed(1)}`).join(' ');
    const dash = s.dash ? ` stroke-dasharray="${s.dash}"` : '';
    out.push(`<polyline fill="none" stroke="${s.color}" stroke-width="2" stroke-linejoin="round"${dash} points="${coords}"><title>${escapeHtml(s.name)}</title></polyline>`);
    const last = pts[pts.length - 1];
    out.push(`<circle cx="${x(last[0]).toFixed(1)}" cy="${py(last[1]).toFixed(1)}" r="3" fill="${s.color}"/>`);
  }
  out.push('</svg>');
  return out.join('');
}

export function barChartSvg({ groups, yMax = 1, yTicks = null, yFormat = v => String(v),
  width = GEOM.W, height = 260, title = '' }) {
  const W = width, H = height, L = 58, R = 16, T = 26, B = 48;
  const plotW = W - L - R, plotH = H - T - B;
  const maxY = Math.max(1e-9, Number(yMax) || 1);
  const y = v => T + plotH * (1 - Math.min(1, Math.max(0, v / maxY)));
  const yt = yTicks || niceTicks(maxY, 5);
  const out = [svgSeed(W, H, `aria-label="${escapeHtml(title || 'benchmark bar chart')}"`)];
  groups.forEach((_, i) => {
    if (i % 2 === 1) {
      const bw = plotW / Math.max(1, groups.length);
      out.push(`<rect x="${(L + bw * i).toFixed(1)}" y="${T}" width="${bw.toFixed(1)}" height="${plotH}" class="chart-band"/>`);
    }
  });
  for (const v of yt) {
    out.push(`<line x1="${L}" x2="${W - R}" y1="${y(v).toFixed(1)}" y2="${y(v).toFixed(1)}" class="chart-grid" stroke-width="1"/>`);
    out.push(`<text x="${L - 8}" y="${(y(v) + 3).toFixed(1)}" text-anchor="end" class="chart-tick">${escapeHtml(yFormat(v))}</text>`);
  }
  const n = Math.max(1, groups.length);
  const groupW = plotW / n;
  const maxBars = Math.max(1, ...groups.map(g => (g.bars || []).length));
  const barW = Math.max(5, Math.min(36, (groupW * 0.75 - (maxBars - 1) * 4) / maxBars));
  groups.forEach((g, i) => {
    const bars = g.bars || [];
    const totalW = barW * bars.length + 4 * Math.max(0, bars.length - 1);
    const x0 = L + groupW * i + (groupW - totalW) / 2;
    bars.forEach((b, j) => {
      const val = Math.max(0, Number(b.value) || 0);
      const h = Math.max(1, plotH * val / maxY);
      const bx = x0 + j * (barW + 4);
      out.push(`<rect x="${bx.toFixed(1)}" y="${y(val).toFixed(1)}" width="${barW.toFixed(1)}" height="${h.toFixed(1)}" fill="${b.color}"${b.opacity ? ` fill-opacity="${b.opacity}"` : ''} rx="2"><title>${escapeHtml(b.tip || `${b.name || ''}: ${yFormat(val)}`)}</title></rect>`);
    });
    const label = String(g.label ?? '');
    const shown = label.length > 16 ? `${label.slice(0, 15)}…` : label;
    out.push(`<text x="${(L + groupW * i + groupW / 2).toFixed(1)}" y="${T + plotH + 18}" text-anchor="middle" class="chart-tick"><title>${escapeHtml(label)}</title>${escapeHtml(shown)}</text>`);
    if (g.sub) out.push(`<text x="${(L + groupW * i + groupW / 2).toFixed(1)}" y="${T + plotH + 34}" text-anchor="middle" class="chart-tick chart-sub">${escapeHtml(g.sub)}</text>`);
  });
  out.push('</svg>');
  return out.join('');
}

export function attachLineHover(container, { series, xMax, width = GEOM.W, xFormat, formatX, formatValue }) {
  if (!container) return;
  let tip = container.querySelector('.chart-tooltip');
  if (!tip) {
    tip = document.createElement('div');
    tip.className = 'chart-tooltip';
    tip.hidden = true;
    container.appendChild(tip);
  }
  const guide = container.querySelector('.chart-guide');
  const svg = container.querySelector('svg');
  container.onmousemove = (ev) => {
    if (!svg) return;
    const rect = svg.getBoundingClientRect();
    if (!rect.width) return;
    const W = Math.max(1, Number(width) || GEOM.W);
    const localX = (ev.clientX - rect.left) * (W / rect.width);
    const maxX = Math.max(1, Number(xMax) || 1);
    const L = 58, R = container.dataset.rightAxis === '1' ? 58 : 16;
    const xv = ((localX - L) / (W - L - R)) * maxX;
    const inside = localX >= L && localX <= W - R;
    tip.hidden = !inside || !series.some(s => (s.points || []).length);
    if (guide) {
      guide.setAttribute('visibility', inside ? 'visible' : 'hidden');
      if (inside) {
        const x = Math.min(W - R, Math.max(L, localX));
        guide.setAttribute('x1', x.toFixed(1));
        guide.setAttribute('x2', x.toFixed(1));
      }
    }
    if (!inside) return;
    const rows = [];
    for (const s of series) {
      const pts = s.points || [];
      if (!pts.length) continue;
      let best = pts[0];
      for (const p of pts) if (Math.abs(p[0] - xv) < Math.abs(best[0] - xv)) best = p;
      rows.push(`<div class="chart-tip-row"><span class="chart-swatch" style="background:${s.color}"></span>${escapeHtml(s.name)} <b>${escapeHtml(formatValue ? formatValue(s, best[1]) : String(best[1]))}</b></div>`);
    }
    tip.innerHTML = `<div class="chart-tip-title">${escapeHtml(formatX ? formatX(xv) : String(Math.round(xv * 10) / 10))}</div>${rows.join('')}`;
    const hostRect = container.getBoundingClientRect();
    const left = ev.clientX - hostRect.left + 14;
    tip.style.left = `${Math.min(left, Math.max(4, hostRect.width - 330))}px`;
    tip.style.top = `${Math.max(4, ev.clientY - hostRect.top - 12)}px`;
  };
  container.onmouseleave = () => { tip.hidden = true; if (guide) guide.setAttribute('visibility', 'hidden'); };
}
