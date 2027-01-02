export class QueenAttack {
  constructor({ black: [blackRow, blackColumn] = [], white: [whiteRow, whiteColumn] = [] } = {}) {
    this.blackRow = blackRow ?? 7;
    this.blackColumn = blackColumn ?? 3;
    this.whiteRow = whiteRow ?? 0;
    this.whiteColumn = whiteColumn ?? 3;
    for (const [row, column] of [[this.blackRow, this.blackColumn], [this.whiteRow, this.whiteColumn]]) {
      if (!Number.isInteger(row) || !Number.isInteger(column) || row < 0 || row > 7 || column < 0 || column > 7) {
        throw new Error('Invalid queen position');
      }
    }
    if (this.blackRow === this.whiteRow && this.blackColumn === this.whiteColumn) {
      throw new Error('Queens cannot share a position');
    }
  }

  toString() {
    const cells = Array.from({ length: 8 }, () => Array(8).fill('_'));
    cells[this.blackRow][this.blackColumn] = 'B';
    cells[this.whiteRow][this.whiteColumn] = 'W';
    const lines = ['  a b c d e f g h'];
    for (let row = 0; row < 8; row++) {
      lines.push(`${8 - row} ${cells[row].join(' ')} ${8 - row}`);
    }
    lines.push('  a b c d e f g h');
    return lines.join('\n');
  }

  get canAttack() {
    return this.blackRow === this.whiteRow || this.blackColumn === this.whiteColumn ||
      Math.abs(this.blackRow - this.whiteRow) === Math.abs(this.blackColumn - this.whiteColumn);
  }
}
