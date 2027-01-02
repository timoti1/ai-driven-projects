export class Triangle {
  constructor(...sides) {
    this.sides = sides.length === 1 && Array.isArray(sides[0]) ? sides[0] : sides;
    if (this.sides.length !== 3 || this.sides.some(side => typeof side !== 'number' || side <= 0)) throw new Error('invalid triangle');
    const [a,b,c] = this.sides;
    if (a + b < c || b + c < a || a + c < b) throw new Error('invalid triangle');
  }
  get isEquilateral() { return this.sides[0] === this.sides[1] && this.sides[1] === this.sides[2]; }
  get isIsosceles() { return this.sides[0] === this.sides[1] || this.sides[1] === this.sides[2] || this.sides[0] === this.sides[2]; }
  get isScalene() { return !this.isIsosceles; }
}
