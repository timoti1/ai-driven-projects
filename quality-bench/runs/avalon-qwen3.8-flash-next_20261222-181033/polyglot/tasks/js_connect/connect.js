export class Board {
  constructor(rows) {
    this.rows = rows.map((row) => row.split(' ').filter((cell) => cell !== ''));
  }

  winner() {
    if (this._connects('X')) return 1;
    if (this._connects('O')) return 2;
    return 0;
  }

  _connects(player) {
    const board = this.rows;
    const rows = board.length;
    if (rows === 0) return false;
    const cols = board[0].length;
    const neighbors = [
      [-1, 0],
      [-1, 1],
      [0, -1],
      [0, 1],
      [1, -1],
      [1, 0],
    ];
    const seen = new Set();
    const stack = [];
    if (player === 'O') {
      for (let c = 0; c < cols; c += 1) {
        if (board[0][c] === player) stack.push([0, c]);
      }
    } else {
      for (let r = 0; r < rows; r += 1) {
        if (board[r][0] === player) stack.push([r, 0]);
      }
    }
    while (stack.length > 0) {
      const [r, c] = stack.pop();
      const key = `${r},${c}`;
      if (seen.has(key)) continue;
      seen.add(key);
      if (player === 'O' && r === rows - 1) return true;
      if (player === 'X' && c === cols - 1) return true;
      for (const [dr, dc] of neighbors) {
        const nr = r + dr;
        const nc = c + dc;
        if (nr >= 0 && nr < rows && nc >= 0 && nc < board[nr].length) {
          if (board[nr][nc] === player && !seen.has(`${nr},${nc}`)) {
            stack.push([nr, nc]);
          }
        }
      }
    }
    return false;
  }
}
