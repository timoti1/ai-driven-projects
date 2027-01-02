export class Board {
  constructor(board) {
    this._rows = board
      .split("\n")
      .filter((row) => row.trim() !== "")
      .map((row) => row.replace(/ /g, ""));
    this._rowsCount = this._rows.length;
    this._colsCount = this._rowsCount ? this._rows[0].length : 0;
  }

  _neighbors(r, c) {
    const out = [];
    for (const [dr, dc] of [[-1, -1], [-1, 0], [0, -1], [0, 1], [1, 0], [1, 1]]) {
      const nr = r + dr;
      const nc = c + dc;
      if (nr >= 0 && nr < this._rowsCount && nc >= 0 && nc < this._colsCount) {
        out.push([nr, nc]);
      }
    }
    return out;
  }

  _connects(player) {
    const start = [];
    for (let r = 0; r < this._rowsCount; r++) {
      for (let c = 0; c < this._colsCount; c++) {
        if (this._rows[r][c] === player) {
          if (player === "O" && r === 0) start.push([r, c]);
          if (player === "X" && c === 0) start.push([r, c]);
        }
      }
    }
    const seen = new Set(start.map(([r, c]) => `${r},${c}`));
    const queue = [...start];
    while (queue.length) {
      const [r, c] = queue.shift();
      if (player === "O" && r === this._rowsCount - 1) return true;
      if (player === "X" && c === this._colsCount - 1) return true;
      for (const [nr, nc] of this._neighbors(r, c)) {
        const key = `${nr},${nc}`;
        if (!seen.has(key) && this._rows[nr][nc] === player) {
          seen.add(key);
          queue.push([nr, nc]);
        }
      }
    }
    return false;
  }

  winner() {
    if (this._connects("O")) return "O";
    if (this._connects("X")) return "X";
    return "";
  }
}