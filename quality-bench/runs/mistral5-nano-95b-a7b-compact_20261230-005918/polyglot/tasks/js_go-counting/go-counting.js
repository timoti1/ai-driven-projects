export class GoCounting {
  constructor(board) {
    this.board = board;
    this.width = board[0]?.length || 0;
    this.height = board.length;
  }

  component(start) {
    const seen = new Set([start.join(',')]);
    const stack = [start];
    const adjacent = new Set();
    while (stack.length) {
      const [x, y] = stack.pop();
      for (const [nx, ny] of [[x - 1, y], [x + 1, y], [x, y - 1], [x, y + 1]]) {
        if (nx < 0 || nx >= this.width || ny < 0 || ny >= this.height) continue;
        const value = this.board[ny][nx];
        if (value === ' ') {
          const key = `${nx},${ny}`;
          if (!seen.has(key)) {
            seen.add(key);
            stack.push([nx, ny]);
          }
        } else if (value === 'B' || value === 'W') adjacent.add(value);
      }
    }
    const territory = [...seen].map(key => key.split(',').map(Number));
    territory.sort((a, b) => a[1] - b[1] || a[0] - b[0]);
    return { territory, adjacent };
  }

  getTerritory(x, y) {
    if (!Number.isInteger(x) || !Number.isInteger(y) || x < 0 || x >= this.width || y < 0 || y >= this.height) {
      throw new Error('Invalid coordinate');
    }
    if (this.board[y][x] !== ' ') return { owner: 'NONE', territory: [] };
    const { territory, adjacent } = this.component([x, y]);
    if (adjacent.size === 1) {
      const owner = adjacent.has('B') ? 'BLACK' : 'WHITE';
      return { owner, territory };
    }
    return { owner: 'NONE', territory };
  }

  getTerritories() {
    const result = { territoryBlack: [], territoryWhite: [], territoryNone: [] };
    const unseen = new Set();
    for (let y = 0; y < this.height; y++) {
      for (let x = 0; x < this.width; x++) if (this.board[y][x] === ' ') unseen.add(`${x},${y}`);
    }
    while (unseen.size) {
      const start = unseen.values().next().value.split(',');
      const { territory, adjacent } = this.component(start.map(Number));
      for (const [x, y] of territory) unseen.delete(`${x},${y}`);
      const key = adjacent.size === 1 ? (adjacent.has('B') ? 'territoryBlack' : 'territoryWhite') : 'territoryNone';
      result[key].push(...territory);
    }
    return result;
  }
}
