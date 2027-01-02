export class Triangle {
  constructor(...sides) {
    this.sides = sides.map((side) => Number(side));
  }

  get valid() {
    const [a, b, c] = this.sides;
    if (this.sides.length !== 3) return false;
    if ([a, b, c].some((side) => !Number.isFinite(side) || side <= 0)) return false;
    return (
      a + b > c && a + c > b && b + c > a
    );
  }

  get isEquilateral() {
    const [a, b, c] = this.sides;
    if (!this.valid) return false;
    return a === b && b === c;
  }

  get isIsosceles() {
    const [a, b, c] = this.sides;
    if (!this.valid) return false;
    return a === b || a === c || b === c;
  }

  get isScalene() {
    const [a, b, c] = this.sides;
    if (!this.valid) return false;
    return a !== b && a !== c && b !== c;
  }
}
