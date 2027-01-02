export class GoCounting {
  constructor(board) {
    this.board = board;
    this.height = board.length;
    this.width = this.height ? board[0].length : 0;
  }

  _region(x, y) {
    const region = [];
    const seen = new Set();
    const stack = [[x, y]];
    const owners = new Set();
    let neutral = false;
    seen.add(`${x},${y}`);
    while (stack.length) {
      const [cx, cy] = stack.pop();
      region.push([cx, cy]);
      if (cx === 0 || cy === 0 || cx === this.width - 1 || cy === this.height - 1) neutral = true;
      for (const [nx, ny] of [[cx-1,cy],[cx+1,cy],[cx,cy-1],[cx,cy+1]]) {
        if (nx < 0 || ny < 0 || nx >= this.width || ny >= this.height) {
          neutral = true;
          continue;
        }
        const cell = this.board[ny][nx];
        if (cell === 'B' || cell === 'W') owners.add(cell);
        else if (!seen.has(`${nx},${ny}`)) {
          seen.add(`${nx},${ny}`); stack.push([nx, ny]);
        }
      }
    }
    region.sort((a, b) => a[1] - b[1] || a[0] - b[0]);
    if (!neutral && owners.size === 1) return { owner: owners.has('B') ? 'BLACK' : 'WHITE', territory: region };
    return { owner: 'NONE', territory: region };
  }

  getTerritory(x, y) {
    if (!Number.isInteger(x) || !Number.isInteger(y) || x < 0 || y < 0 || x >= this.width || y >= this.height) throw new Error('Invalid coordinate');
    if (this.board[y][x] !== ' ') return { owner: 'NONE', territory: [] };
    return this._region(x, y);
  }

  getTerritories() {
    const result = { territoryBlack: [], territoryWhite: [], territoryNone: [] };
    const visited = new Set();
    for (let y = 0; y < this.height; y++) {
      for (let x = 0; x < this.width; x++) {
        if (this.board[y][x] !== ' ' || visited.has(`${x},${y}`)) continue;
        const region = this._region(x, y);
        for (const [cx, cy] of region.territory) visited.add(`${cx},${cy}`);
        // _region returns an empty territory for a neutral region only in the
        // Python API; here retain the complete neutral component.
        const coordinates = region.owner === 'NONE' ? this._neutralRegion(x, y) : region.territory;
        if (region.owner === 'BLACK') result.territoryBlack.push(...coordinates);
        else if (region.owner === 'WHITE') result.territoryWhite.push(...coordinates);
        else result.territoryNone.push(...coordinates);
      }
    }
    for (const key of Object.keys(result)) result[key].sort((a,b) => a[1]-b[1] || a[0]-b[0]);
    return result;
  }

  _neutralRegion(x, y) {
    const result = [], stack = [[x,y]], seen = new Set([`${x},${y}`]);
    while (stack.length) {
      const [cx,cy] = stack.pop(); result.push([cx,cy]);
      for (const [nx,ny] of [[cx-1,cy],[cx+1,cy],[cx,cy-1],[cx,cy+1]]) {
        if (nx >= 0 && ny >= 0 && nx < this.width && ny < this.height && this.board[ny][nx] === ' ' && !seen.has(`${nx},${ny}`)) {
          seen.add(`${nx},${ny}`); stack.push([nx,ny]);
        }
      }
    }
    return result;
  }
}
