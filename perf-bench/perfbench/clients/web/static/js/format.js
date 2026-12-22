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

export function parseDetailAttrs(text) {
  const out = {};
  for (const m of String(text ?? '').matchAll(/(?:^|\s)([A-Za-z0-9_.-]+)=([^\s]+)/g)) {
    out[m[1]] = m[2];
  }
  return out;
}

export function sortCompareKeys(keys, field, order) {
  const dir = order === 'desc' ? -1 : 1;
  const value = (k) => {
    if (field === 'depth') return Number(k.depth) || 0;
    if (field === 'phase') return String(k.phase || '');
    if (field === 'metric') return `${k.metric || ''}|${k.test || ''}|${k.phase || ''}|${k.depth || ''}`;
    return `${k.test || ''}|${k.phase || ''}|${k.depth || ''}`;
  };
  return [...keys].sort((a, b) => {
    const av = value(a), bv = value(b);
    if (av < bv) return -1 * dir;
    if (av > bv) return 1 * dir;
    return 0;
  });
}
