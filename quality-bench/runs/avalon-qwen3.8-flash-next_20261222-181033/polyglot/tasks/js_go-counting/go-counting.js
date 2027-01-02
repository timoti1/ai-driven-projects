export class GoCounting {
  constructor(board) {
    this.board = board;
    this.rows = board.length;
    this.cols = board.length > 0 ? board[0].length : 0;
  }

  _inBounds(x, y) {
    return y >= 0 && y < this.rows && x >= 0 && x < this.cols;
  }

  _region(x, y) {
    const seen = new Set();
    const stack = [[x, y]];
    const territory = [];
    const owners = new Set();
    while (stack.length > 0) {
      const [cx, cy] = stack.pop();
      const key = `${cx},${cy}`;
      if (seen.has(key)) continue;
      seen.add(key);
      const cell = this.board[cy][cx];
      if (cell !== ' ') {
        owners.add(cell);
        continue;
      }
      territory.push([cx, cy]);
      for (const [dx, dy] of [
        [1, 0],
        [-1, 0],
        [0, 1],
        [0, -1],
      ]) {
        const nx = cx + dx;
        const ny = cy + dy;
        if (this._inBounds(nx, ny) && !seen.has(`${nx},${ny}`)) {
          stack.push([nx, ny]);
        }
      }
    }
    return { territory, owners };
  }

  getTerritory(x, y) {
    if (!this._inBounds(x, y)) {
      return { owner: 'INVALID', territory: [] };
    }
    const cell = this.board[y][x];
    if (cell !== ' ') {
      return { owner: 'INVALID', territory: [] };
    }
    const { territory, owners } = this._region(x, y);
    let owner = 'NONE';
    if (owners.size === 1) owner = owners.has('B') ? 'BLACK' : 'WHITE';
    return { owner, territory };
  }

  getTerritories() {
    const result = { territoryBlack: [], territoryWhite: [], territoryNone: [] };
    const seen = new Set();
    for (let y = 0; y < this.rows; y += 1) {
      for (let x = 0; x < this.cols; x += 1) {
        if (this.board[y][x] !== ' ' || seen.has(`${x},${y}`)) continue;
        const { territory, owners } = this._region(x, y);
        for (const coord of territory) seen.add(`${coord[0]},${coord[1]}`);
        if (owners.size === 1) {
          if (owners.has('B')) result.territoryBlack.push(...territory);
          else result.territoryWhite.push(...territory);
        } else {
          result.territoryNone.push(...territory);
        }
      }
    }
    return result;
  }
}
