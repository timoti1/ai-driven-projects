export class QueenAttack {
  constructor({
    black: [blackRow, blackColumn] = [0, 3],
    white: [whiteRow, whiteColumn] = [7, 3],
  } = {}) {
    this.black = [blackRow, blackColumn];
    this.white = [whiteRow, whiteColumn];

    for (const [name, position] of [
      ['White', this.white],
      ['Black', this.black],
    ]) {
      if (position[0] < 0 || position[0] > 7 || position[1] < 0 || position[1] > 7) {
        throw new Error(`Queen must be placed on the board`);
      }
      void name;
    }
    if (this.black[0] === this.white[0] && this.black[1] === this.white[1]) {
      throw new Error('Queens cannot share the same space');
    }
  }

  toString() {
    const rows = [];
    for (let row = 0; row < 8; row += 1) {
      const cells = [];
      for (let column = 0; column < 8; column += 1) {
        if (this.black[0] === row && this.black[1] === column) cells.push('B');
        else if (this.white[0] === row && this.white[1] === column) cells.push('W');
        else cells.push('_');
      }
      rows.push(cells.join(' '));
    }
    return rows.join('\n');
  }

  get canAttack() {
    const [br, bc] = this.black;
    const [wr, wc] = this.white;
    if (br === wr || bc === wc) return true;
    return Math.abs(br - wr) === Math.abs(bc - wc);
  }
}
