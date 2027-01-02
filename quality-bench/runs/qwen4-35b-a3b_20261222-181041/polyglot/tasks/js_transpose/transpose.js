export const transpose = (input) => {
  const lines = String(input).split("\n");
  const width = Math.max(0, ...lines.map((l) => l.length));
  const rows = [];
  for (let c = 0; c < width; c++) {
    let row = "";
    for (let r = 0; r < lines.length; r++) {
      row += lines[r][c] !== undefined ? lines[r][c] : " ";
    }
    rows.push(row.replace(/\s+$/, ""));
  }
  return rows.join("\n");
};