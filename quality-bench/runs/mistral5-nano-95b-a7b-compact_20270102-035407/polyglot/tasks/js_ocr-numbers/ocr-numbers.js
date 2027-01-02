export const convert = (input) => {
  if (typeof input !== 'string' || input.length === 0) throw new Error('invalid input size');
  const groups = input.split(/\n[ \t]*\n/);
  const patterns = [
    ['0', ' _ ', '| |', '|_|'],
    ['1', '   ', '  |', '  |'],
    ['2', ' _ ', ' _|', '|_ '],
    ['3', ' _ ', ' _|', ' _|'],
    ['4', '   ', '|_|', '  |'],
    ['5', ' _ ', '|_ ', ' _|'],
    ['6', ' _ ', '|_ ', '|_|'],
    ['7', ' _ ', '  |', '  |'],
    ['8', ' _ ', '|_|', '|_|'],
    ['9', ' _ ', '|_|', ' _|'],
  ];
  const output = [];
  for (let group of groups) {
    if (group === '') continue;
    let rows = group.split('\n');
    while (rows.length && rows[rows.length - 1].trim() === '') rows.pop();
    if (rows.length !== 3) throw new Error('invalid input size');
    const width = Math.max(...rows.map(row => row.length));
    if (width === 0 || (width + 1) % 4 !== 0) throw new Error('invalid input size');
    const count = (width + 1) / 4;
    const padded = rows.map(row => row.padEnd(width, ' '));
    let decoded = '';
    for (let digit = 0; digit < count; digit++) {
      const start = digit * 4;
      const key = [0, 1, 2].map(row => padded[row].substring(start, start + 3));
      const match = patterns.find(pattern => pattern[1] === key[0] && pattern[2] === key[1] && pattern[3] === key[2]);
      decoded += match ? match[0] : '?';
    }
    output.push(decoded);
  }
  if (!output.length) throw new Error('invalid input size');
  return output.join(',');
};
