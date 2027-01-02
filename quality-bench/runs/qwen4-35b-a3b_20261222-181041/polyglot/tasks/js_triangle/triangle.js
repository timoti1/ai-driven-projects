export class Triangle {
  constructor(...sides) {
    const [a, b, c] = sides;
    if (sides.length !== 3) throw new Error("expected three sides");
    if ([a, b, c].some((s) => typeof s !== "number" || s <= 0)) {
      throw new Error("invalid sides");
    }
    if (a + b < c || b + c < a || a + c < b) {
      throw new Error("invalid triangle");
    }
    this._sides = [a, b, c];
  }

  get isEquilateral() {
    const [a, b, c] = this._sides;
    return a === b && b === c;
  }

  get isIsosceles() {
    const [a, b, c] = this._sides;
    return a === b || b === c || a === c;
  }

  get isScalene() {
    const [a, b, c] = this._sides;
    return a !== b && b !== c && a !== c;
  }
}