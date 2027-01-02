export class QueenAttack {
  constructor({
    black = [7, 3],
    white = [0, 3],
  } = {}) {
    const valid = ([r, c]) =>
      Array.isArray(r) === false &&
      Number.isInteger(r) && Number.isInteger(c) &&
      r >= 0 && r < 8 && c >= 0 && c < 8;
    if (!valid(black)) throw new Error("black queen is not placed on the board");
    if (!valid(white)) throw new Error("white queen is not placed on the board");
    if (black[0] === white[0] && black[1] === white[1]) {
      throw new Error("queens cannot share the same position");
    }
    this._black = black;
    this._white = white;
  }

  get canAttack() {
    const [br, bc] = this._black;
    const [wr, wc] = this._white;
    return br === wr || bc === wc || Math.abs(br - wr) === Math.abs(bc - wc);
  }

  toString() {
    const rows = [];
    for (let r = 7; r >= 0; r--) {
      let row = "";
      for (let c = 0; c < 8; c++) {
        if (r === this._black[0] && c === this._black[1]) row += "B ";
        else if (r === this._white[0] && c === this._white[1]) row += "W ";
        else row += "_ ";
      }
      rows.push(row.trimEnd());
    }
    return rows.join("\n");
  }
}