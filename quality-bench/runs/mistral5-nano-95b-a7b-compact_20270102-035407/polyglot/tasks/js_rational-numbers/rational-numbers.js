export class Rational {
  constructor(numerator, denominator = 1) {
    if (denominator === 0) throw new Error('denominator cannot be zero');
    if (denominator < 0) { numerator = -numerator; denominator = -denominator; }
    const gcd = (a, b) => {
      a = Math.abs(a); b = Math.abs(b);
      while (b) [a, b] = [b, a % b];
      return a || 1;
    };
    const divisor = gcd(numerator, denominator);
    this.numerator = numerator / divisor;
    this.denominator = denominator / divisor;
  }

  add(other) { return new Rational(this.numerator * other.denominator + other.numerator * this.denominator, this.denominator * other.denominator); }
  sub(other) { return new Rational(this.numerator * other.denominator - other.numerator * this.denominator, this.denominator * other.denominator); }
  mul(other) { return new Rational(this.numerator * other.numerator, this.denominator * other.denominator); }
  div(other) {
    if (other.numerator === 0) throw new Error('division by zero');
    return new Rational(this.numerator * other.denominator, this.denominator * other.numerator);
  }
  abs() { return new Rational(Math.abs(this.numerator), this.denominator); }

  exprational(exponent) {
    if (!Number.isInteger(exponent)) throw new Error('integer exponent required');
    if (exponent === 0) return new Rational(1, 1);
    if (this.numerator === 0 && exponent < 0) throw new Error('zero cannot be raised to a negative power');
    const power = Math.abs(exponent);
    if (exponent > 0) return new Rational(this.numerator ** power, this.denominator ** power);
    return new Rational(this.denominator ** power, this.numerator ** power);
  }

  expreal(exponent) {
    if (exponent instanceof Rational) {
      // A real base raised to a rational power, expressed as a root.
      const base = this.numerator / this.denominator;
      return Math.sign(base) * Math.pow(Math.abs(base), exponent.numerator / exponent.denominator);
    }
    return Math.pow(this.numerator / this.denominator, exponent);
  }

  reduce() { return new Rational(this.numerator, this.denominator); }
}
