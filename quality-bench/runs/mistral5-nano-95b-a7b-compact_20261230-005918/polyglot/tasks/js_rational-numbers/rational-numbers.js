const gcd = (a, b) => {
  a = Math.abs(a); b = Math.abs(b);
  while (b) [a, b] = [b, a % b];
  return a || 1;
};

export class Rational {
  constructor(numerator, denominator) {
    if (!Number.isInteger(numerator) || !Number.isInteger(denominator) || denominator === 0) {
      throw new Error('Invalid rational number');
    }
    if (denominator < 0) {
      numerator = -numerator;
      denominator = -denominator;
    }
    const divisor = gcd(numerator, denominator);
    this.numerator = numerator / divisor;
    this.denominator = denominator / divisor;
  }

  add(other) {
    return new Rational(this.numerator * other.denominator + other.numerator * this.denominator,
      this.denominator * other.denominator);
  }

  sub(other) {
    return new Rational(this.numerator * other.denominator - other.numerator * this.denominator,
      this.denominator * other.denominator);
  }

  mul(other) {
    return new Rational(this.numerator * other.numerator, this.denominator * other.denominator);
  }

  div(other) {
    if (other.numerator === 0) throw new Error('Cannot divide by zero');
    return new Rational(this.numerator * other.denominator, this.denominator * other.numerator);
  }

  abs() {
    return new Rational(Math.abs(this.numerator), this.denominator);
  }

  exprational(exponent) {
    if (exponent instanceof Rational) {
      return (this.numerator / this.denominator) ** (exponent.numerator / exponent.denominator);
    }
    if (!Number.isInteger(exponent)) throw new Error('Exponent must be an integer or Rational');
    if (exponent < 0 && this.numerator === 0) throw new Error('Zero cannot be raised to a negative power');
    const power = Math.abs(exponent);
    const numerator = this.numerator ** power;
    const denominator = this.denominator ** power;
    return exponent < 0 ? new Rational(denominator, numerator) : new Rational(numerator, denominator);
  }

  expreal(exponent) {
    if (exponent instanceof Rational) {
      return Math.pow(this.numerator / this.denominator, exponent.numerator / exponent.denominator);
    }
    return Math.pow(this.numerator / this.denominator, exponent);
  }

  reduce() {
    const divisor = gcd(this.numerator, this.denominator);
    this.numerator /= divisor;
    this.denominator /= divisor;
    return this;
  }

  static exprational(real, exponent) {
    return Math.pow(real, exponent.numerator / exponent.denominator);
  }

  static expreal(real, exponent) {
    return Math.pow(real, exponent.numerator / exponent.denominator);
  }
}
