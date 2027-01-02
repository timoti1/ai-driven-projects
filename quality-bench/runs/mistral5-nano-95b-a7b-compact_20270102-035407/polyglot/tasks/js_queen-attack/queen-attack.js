export class QueenAttack {
  constructor({ black: [blackRow, blackColumn] = [], white: [whiteRow, whiteColumn] = [] } = {}) {
    this.black = blackRow === undefined ? [0, 3] : [blackRow, blackColumn];
    this.white = whiteRow === undefined ? [7, 3] : [whiteRow, whiteColumn];
    for (const [row, column] of [this.black, this.white]) {
      if (row < 0 || row > 7 || column < 0 || column > 7) throw new Error('invalid queen position');
    }
    if (this.black[0] === this.white[0] && this.black[1] === this.white[1]) throw new Error('queens cannot share a position');
  }

  toString() {
    const board = Array.from({ length: 8 }, () => Array(8).fill('_'));
    board[this.black[0]][this.black[1]] = 'B';
    board[this.white[0]][this.white[1]] = 'W';
    const lines = ['  a b c d e f g h'];
    for (let row = 0; row < 8; row++) {
      const label = 8 - row;
      lines.push(`${label} ${board[row].join(' ')} ${label}`);
    }
    lines.push('  a b c d e f g h');
    return lines.join('\n');
  }

  get canAttack() {
    const [br, bc] = this.black;
    const [wr, wc] = this.white;
    return br === wr || bc === wc || Math.abs(br - wr) === Math.abs(bc - wc);
  }
}
