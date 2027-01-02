export const transpose = (input) => {
  const rows = typeof input === 'string' ? input.replace(/\n$/, '').split('\n') : [...input];
  const width = Math.max(0, ...rows.map(row => row.length));
  const output = [];
  for (let column = 0; column < width; column++) {
    let lastRow = -1;
    for (let row = 0; row < rows.length; row++) {
      if (column < rows[row].length) lastRow = row;
    }
    let line = '';
    for (let row = 0; row <= lastRow; row++) {
      line += column < rows[row].length ? rows[row][column] : ' ';
    }
    output.push(line);
  }
  return output.join('\n');
};
