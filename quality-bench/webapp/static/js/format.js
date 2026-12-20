// Display helpers shared by the views.
export function shortModel(value) {
  const text = String(value ?? '').trim();
  if (!text) return '—';
  return text.split(/[\\/]/).pop().replace(/\.gguf$/i, '');
}

export function formatWhen(value) {
  return String(value ?? '').replace('T', ' ').slice(0, 19) || '—';
}

export function formatSeconds(value) {
  if (value === null || value === undefined || value === '') return '—';
  const n = Number(value);
  return Number.isFinite(n) ? `${n.toFixed(1)}s` : '—';
}

export function formatContext(value) {
  if (value === null || value === undefined || value === '') return '—';
  const n = Number(String(value).replace(/[^\d]/g, ''));
  if (!Number.isFinite(n) || n <= 0) return String(value);
  if (n >= 1e6) return `${(n / 1e6).toFixed(1)}M`;
  return n >= 1000 ? `${Math.round(n / 1000)}k` : String(n);
}

export function formatElapsed(seconds) {
  const s = Math.max(0, Math.round(Number(seconds) || 0));
  return s >= 60 ? `${Math.floor(s / 60)}m ${s % 60}s` : `${s}s`;
}

export function statusBadge(status) {
  const kind = { complete: 'badge-success', partial: 'badge-warning', raw: 'badge-muted' }[status] || '';
  return { kind, text: status || '—' };
}
