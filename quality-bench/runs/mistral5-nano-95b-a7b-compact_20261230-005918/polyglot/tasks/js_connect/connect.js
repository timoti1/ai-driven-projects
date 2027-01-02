export class Board {
  constructor(board) {
    this.board = board;
  }

  winner() {
    const rows = this.board;
    if (!rows.length || !rows[0].length) return null;

    function neighbors(row, col) {
      const result = [[row, col - 1], [row, col + 1]];
      if (row % 2 === 0) {
        result.push([row - 1, col - 1], [row - 1, col], [row + 1, col - 1], [row + 1, col]);
      } else {
        result.push([row - 1, col], [row - 1, col + 1], [row + 1, col], [row + 1, col + 1]);
      }
      return result.filter(([r, c]) => r >= 0 && r < rows.length && c >= 0 && c < rows[r].length);
    }

    function connected(player, sources, targets) {
      const seen = new Set(sources.map(([r, c]) => `${r},${c}`));
      const stack = [...sources];
      const targetKeys = new Set(targets.map(([r, c]) => `${r},${c}`));
      while (stack.length) {
        const cell = stack.pop();
        if (targetKeys.has(`${cell[0]},${cell[1]}`)) return true;
        for (const [r, c] of neighbors(cell[0], cell[1])) {
          const key = `${r},${c}`;
          if (!seen.has(key) && rows[r][c] === player) {
            seen.add(key);
            stack.push([r, c]);
          }
        }
      }
      return false;
    }

    const oSources = [];
    for (let c = 0; c < rows[0].length; c++) if (rows[0][c] === 'O') oSources.push([0, c]);
    const oTargets = [];
    for (let c = 0; c < rows.at(-1).length; c++) if (rows.at(-1)[c] === 'O') oTargets.push([rows.length - 1, c]);
    if (oSources.length && connected('O', oSources, oTargets)) return 'O';

    const xSources = [];
    const xTargets = [];
    for (let r = 0; r < rows.length; r++) {
      if (rows[r][0] === 'X') xSources.push([r, 0]);
      if (rows[r].at(-1) === 'X') xTargets.push([r, rows[r].length - 1]);
    }
    if (xSources.length && connected('X', xSources, xTargets)) return 'X';
    return null;
  }
}
