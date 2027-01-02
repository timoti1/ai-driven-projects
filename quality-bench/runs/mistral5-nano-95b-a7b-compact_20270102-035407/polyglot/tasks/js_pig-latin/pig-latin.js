export const translate = (text) => {
  const vowels = new Set(['a', 'e', 'i', 'o', 'u']);
  const convert = word => {
    const lower = word.toLowerCase();
    if (vowels.has(lower[0]) || lower.startsWith('xr') || lower.startsWith('yt')) return word + 'ay';
    const qu = lower.indexOf('qu');
    if (qu >= 0 && [...lower.slice(0, qu)].every(char => !vowels.has(char))) return word.slice(qu + 2) + word.slice(0, qu + 2) + 'ay';
    const y = lower.indexOf('y');
    if (y > 0 && [...lower.slice(0, y)].every(char => !vowels.has(char))) return word.slice(y) + word.slice(0, y) + 'ay';
    let index = 0;
    while (index < lower.length && !vowels.has(lower[index])) index++;
    return word.slice(index) + word.slice(0, index) + 'ay';
  };
  return text.split(/\s+/).filter(Boolean).map(convert).join(' ');
};
