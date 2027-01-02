export const transpose = (text) => {
  const lines = text.split('\n');
  const width = Math.max(...lines.map(line => line.length));
  const padded = lines.map(line => line.padEnd(width, ' '));
  const output = [];
  for (let column = 0; column < width; column++) {
    let row = '';
    for (const line of padded) row += line[column];
    output.push(row.replace(/ +$/, ''));
  }
  return output.join('\n');
};
