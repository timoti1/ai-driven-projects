const PATTERNS = {
  ' _ | ||_|   ': '0',
  '     |  |   ': '1',
  ' _  _||_    ': '2',
  ' _  _| _|   ': '3',
  '   |_|  |   ': '4',
  ' _ |_  _|   ': '5',
  ' _ |_ |_|   ': '6',
  ' _   |  |   ': '7',
  ' _ |_||_|   ': '8',
  ' _ |_| _|   ': '9',
};

export const convert = (input) => {
  const lines = Array.isArray(input) ? input : String(input).split('\n');
  if (lines.length % 4 !== 0) {
    throw new Error('Number of rows is not a multiple of 4.');
  }
  for (const line of lines) {
    if (line.length % 3 !== 0) {
      throw new Error('Number of columns is not a multiple of 3.');
    }
  }

  const results = [];
  for (let row = 0; row < lines.length; row += 4) {
    let digits = '';
    const width = lines[row].length;
    for (let column = 0; column < width; column += 3) {
      let pattern = '';
      for (let offset = 0; offset < 4; offset += 1) {
        pattern += lines[row + offset].slice(column, column + 3);
      }
      digits += PATTERNS[pattern] === undefined ? '?' : PATTERNS[pattern];
    }
    results.push(digits);
  }
  return results.join(',');
};
