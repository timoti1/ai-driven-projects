export function count(input) {
  const grid = String(input).split("\n").map((r) => [...r]);
  const rows = grid.length;
  const cols = Math.max(0, ...grid.map((r) => r.length));

  const at = (r, c) => (grid[r] && grid[r][c]) || " ";
  const isPlus = (r, c) => at(r, c) === "+";

  let total = 0;
  for (let r1 = 0; r1 < rows; r1++) {
    for (let r2 = r1 + 1; r2 < rows; r2++) {
      for (let c1 = 0; c1 < cols; c1++) {
        for (let c2 = c1 + 1; c2 < cols; c2++) {
          if (!isPlus(r1, c1) || !isPlus(r1, c2) || !isPlus(r2, c1) || !isPlus(r2, c2)) continue;
          let ok = true;
          for (let c = c1 + 1; c < c2 && ok; c++) {
            const ch = at(r1, c);
            if (ch !== "-" && ch !== "+") ok = false;
          }
          for (let c = c1 + 1; c < c2 && ok; c++) {
            const ch = at(r2, c);
            if (ch !== "-" && ch !== "+") ok = false;
          }
          for (let r = r1 + 1; r < r2 && ok; r++) {
            const ch = at(r, c1);
            if (ch !== "|" && ch !== "+") ok = false;
          }
          for (let r = r1 + 1; r < r2 && ok; r++) {
            const ch = at(r, c2);
            if (ch !== "|" && ch !== "+") ok = false;
          }
          if (ok) total++;
        }
      }
    }
  }
  return total;
}