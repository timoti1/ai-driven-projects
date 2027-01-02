export function count(diagram) {
  const grid = typeof diagram === 'string' ? diagram.split('\n') : diagram;
  if (!grid.length) return 0;
  const rows = grid.length;
  const columns = grid[0].length;
  let result = 0;
  for (let top = 0; top < rows; top++) {
    for (let bottom = top + 1; bottom < rows; bottom++) {
      for (let left = 0; left < columns; left++) {
        for (let right = left + 1; right < columns; right++) {
          if (grid[top][left] !== '+' || grid[top][right] !== '+' || grid[bottom][left] !== '+' || grid[bottom][right] !== '+') continue;
          let valid = true;
          for (let c = left; c <= right; c++) {
            if (!'+-'.includes(grid[top][c]) || !'+-'.includes(grid[bottom][c])) { valid = false; break; }
          }
          if (!valid) continue;
          for (let r = top; r <= bottom; r++) {
            if (!'+|'.includes(grid[r][left]) || !'+|'.includes(grid[r][right])) { valid = false; break; }
          }
          if (valid) result++;
        }
      }
    }
  }
  return result;
}
