export const transpose = (rows = []) => {
  const lines = Array.isArray(rows) ? rows : String(rows).split('\n');
  const maxLen = lines.reduce((max, line) => Math.max(max, line.length), 0);
  if (lines.length === 0) return [];
  const result = [];
  for (let column = 0; column < maxLen; column += 1) {
    let out = '';
    for (let row = 0; row < lines.length; row += 1) {
      const line = lines[row];
      const charIndex = column + row;
      if (line.length > column) {
        const char = line[column];
        if (charIndex === 0 && char === ' ') break;
        out += char;
      }
    }
    result.push(out);
  }
  return result;
};
