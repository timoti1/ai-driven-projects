export const translate = (text) => text.split(' ').map(word => {
  if (!word) return '';
  const lower = word.toLowerCase();
  if (lower.startsWith('xr') || lower.startsWith('yt') || 'aeiou'.includes(lower[0])) return word + 'ay';
  for (let index = 0; index < lower.length - 1; index++) {
    if (lower.startsWith('qu', index) && [...lower.slice(0, index)].every(char => !'aeiouy'.includes(char))) {
      return word.slice(index + 2) + word.slice(0, index + 2) + 'ay';
    }
  }
  let index = 0;
  while (index < lower.length) {
    const char = lower[index];
    if ('aeiou'.includes(char) || (char === 'y' && index > 0)) break;
    index++;
  }
  if (index === lower.length) return word + 'ay';
  return word.slice(index) + word.slice(0, index) + 'ay';
}).join(' ');
