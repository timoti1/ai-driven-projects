export class Board {
  constructor(board) {
    this.board = board.map(row => row.trim());
  }

  winner() {
    const rows = this.board.length;
    if (!rows) return '';
    const width = this.board[0].length;
    for (const player of ['O', 'X']) {
      const starts = player === 'O'
        ? [...this.board[0]].map((cell, c) => cell === player ? c : -1).filter(c => c >= 0).map(c => [0, c])
        : this.board.map((row, r) => row[0] === player ? r : -1).filter(r => r >= 0).map(r => [r, 0]);
      const seen = new Set(starts.map(([r, c]) => `${r},${c}`));
      const stack = [...starts];
      while (stack.length) {
        const [r, c] = stack.pop();
        if (player === 'O' && r === rows - 1) return 'O';
        if (player === 'X' && c === width - 1) return 'X';
        const neighbors = [[r,c-1],[r,c+1],[r-1,c],[r-1,c+1],[r+1,c],[r+1,c-1]];
        for (const [nr, nc] of neighbors) {
          const key = `${nr},${nc}`;
          if (nr >= 0 && nr < rows && nc >= 0 && nc < this.board[nr].length
              && this.board[nr][nc] === player && !seen.has(key)) {
            seen.add(key); stack.push([nr, nc]);
          }
        }
      }
    }
    return '';
  }
}
