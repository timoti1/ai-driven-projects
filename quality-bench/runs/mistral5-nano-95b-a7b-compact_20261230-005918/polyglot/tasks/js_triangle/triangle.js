export class Triangle {
  constructor(...sides) {
    if (sides.length === 1 && Array.isArray(sides[0])) sides = [...sides[0]];
    if (sides.length !== 3 || sides.some(side => typeof side !== 'number' || !Number.isFinite(side) || side <= 0)) {
      throw new Error('A triangle needs three positive sides');
    }
    const [a, b, c] = sides;
    if (a + b < c || b + c < a || a + c < b) throw new Error('Invalid triangle inequality');
    this.sides = sides;
  }

  get isEquilateral() {
    return this.sides[0] === this.sides[1] && this.sides[1] === this.sides[2];
  }

  get isIsosceles() {
    return this.sides[0] === this.sides[1] || this.sides[1] === this.sides[2] || this.sides[0] === this.sides[2];
  }

  get isScalene() {
    return !this.isIsosceles;
  }
}
