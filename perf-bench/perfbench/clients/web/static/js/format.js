// Pure display helpers shared by the web views and testable under Node.
export function shortModel(value) {
  const text = String(value ?? '').trim();
  if (!text) return '—';
  const base = text.split(/[\\/]/).pop() || text;
  return base.replace(/\.gguf$/i, '');
}

export function shortLabel(label) {
  const parts = String(label ?? '').split(' | ').map(x => x.trim()).filter(x => x && x !== '-');
  if (!parts.length) return '—';
  return parts.map(p => (/[\\/]/.test(p) || /\.gguf$/i.test(p)) ? shortModel(p) : p).join(' · ');
}

export function formatWhen(value) {
  return String(value ?? '').replace('T', ' ').slice(0, 19) || '—';
}
