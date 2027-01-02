export class GoCounting {
  constructor(board) {
    this._board = board;
    this._size = board.length;
  }

  _empty(x, y) {
    return this._board[y][x] === " ";
  }

  _neighbors(x, y) {
    const out = [];
    for (const [dx, dy] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) {
      const nx = x + dx;
      const ny = y + dy;
      if (nx >= 0 && nx < this._size && ny >= 0 && ny < this._size) out.push([nx, ny]);
    }
    return out;
  }

  getTerritory(x, y) {
    if (this._board[y][x] !== " ") {
      return { owner: this._board[y][x] === "B" ? "BLACK" : "WHITE", territory: [] };
    }
    const seen = new Set();
    const stack = [[x, y]];
    const region = [];
    const owners = new Set();
    while (stack.length) {
      const [cx, cy] = stack.pop();
      const key = `${cx},${cy}`;
      if (seen.has(key)) continue;
      seen.add(key);
      region.push([cx, cy]);
      for (const [nx, ny] of this._neighbors(cx, cy)) {
        const cell = this._board[ny][nx];
        if (cell === " ") stack.push([nx, ny]);
        else owners.add(cell);
      }
    }
    let owner = "NONE";
    if (owners.size === 1) {
      owner = [...owners][0] === "B" ? "BLACK" : "WHITE";
    }
    return { owner, territory: region };
  }

  getTerritories() {
    const black = [];
    const white = [];
    const none = [];
    const seen = new Set();
    for (let y = 0; y < this._size; y++) {
      for (let x = 0; x < this._size; x++) {
        if (this._board[y][x] === " " && !seen.has(`${x},${y}`)) {
          const { owner, territory } = this.getTerritory(x, y);
          for (const [tx, ty] of territory) seen.add(`${tx},${ty}`);
          if (owner === "BLACK") black.push(...territory);
          else if (owner === "WHITE") white.push(...territory);
          else none.push(...territory);
        }
      }
    }
    return { territoryBlack: black, territoryWhite: white, territoryNone: none };
  }
}