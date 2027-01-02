export function count(input) {
  const grid = Array.isArray(input) ? input : String(input).split('\n');
  const rows = grid.length;
  const cols = rows === 0 ? 0 : Math.max(...grid.map((row) => row.length));
  const at = (r, c) => (grid[r] && grid[r][c] !== undefined ? grid[r][c] : ' ');

  let total = 0;
  for (let r1 = 0; r1 < rows; r1 += 1) {
    for (let r2 = r1 + 1; r2 < rows; r2 += 1) {
      for (let c1 = 0; c1 < cols; c1 += 1) {
        for (let c2 = c1 + 1; c2 < cols; c2 += 1) {
          if (
            at(r1, c1) === '+' &&
            at(r1, c2) === '+' &&
            at(r2, c1) === '+' &&
            at(r2, c2) === '+'
          ) {
            let ok = true;
            for (let c = c1 + 1; c < c2 && ok; c += 1) {
              if (at(r1, c) !== '-' && at(r1, c) !== '+') ok = false;
              if (at(r2, c) !== '-' && at(r2, c) !== '+') ok = false;
            }
            for (let r = r1 + 1; r < r2 && ok; r += 1) {
              if (at(r, c1) !== '|' && at(r, c1) !== '+') ok = false;
              if (at(r, c2) !== '|' && at(r, c2) !== '+') ok = false;
            }
            if (ok) total += 1;
          }
        }
      }
    }
  }
  return total;
}
