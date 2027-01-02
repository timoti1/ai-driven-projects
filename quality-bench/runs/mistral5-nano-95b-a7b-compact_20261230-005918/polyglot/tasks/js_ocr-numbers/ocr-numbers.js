const glyphs = [
  [' _ ', '| |', '|_|', '   '],
  ['   ', '  |', '  |', '   '],
  [' _ ', '  |', '|_ ', '   '],
  [' _ ', ' _|', '  _', '   '],
  ['   ', '|_|', '  |', '   '],
  [' _ ', '|_ ', ' _|', '   '],
  [' _ ', '|_ ', '|_|', '   '],
  [' _ ', '  |', '  |', '   '],
  [' _ ', '|_|', '|_|', '   '],
  [' _ ', '|_|', ' _|', '   '],
];
const key = glyph => glyph.join('\n');
const glyphKeys = new Map(glyphs.map((glyph, digit) => [key(glyph), String(digit)]));

function convertGroup(rows) {
  if (rows.length !== 4 || rows.some(row => row.length !== rows[0].length) || rows[0].length % 3 !== 0) {
    throw new Error('Incorrect OCR input size');
  }
  const width = rows[0].length / 3;
  let output = '';
  for (let index = 0; index < width; index++) {
    const glyph = rows.map(row => row.substring(index * 3, index * 3 + 3));
    output += glyphKeys.get(key(glyph)) ?? '?';
  }
  return output;
}

function splitGroups(input) {
  const groups = [];
  let rows = [];
  for (const row of input.split('\n')) {
    if (row === '') {
      if (rows.length) groups.push(rows);
      rows = [];
    } else rows.push(row);
  }
  if (rows.length) groups.push(rows);
  return groups;
}

export const convert = (input) => {
  if (typeof input === 'string') {
    return splitGroups(input).map(group => convertGroup(group)).join(',');
  }
  if (!Array.isArray(input)) throw new Error('Incorrect OCR input size');
  if (input.some(item => typeof item === 'string' && item.includes('\n'))) {
    const groups = input.flatMap(item => typeof item === 'string' ? splitGroups(item) : [item]);
    return groups.map(group => convertGroup(group)).join(',');
  }
  return convertGroup(input);
};
