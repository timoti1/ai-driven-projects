function gcd(a, b) {
  a = Math.abs(a);
  b = Math.abs(b);
  while (b) {
    const t = a % b;
    a = b;
    b = t;
  }
  return a;
}

export class Rational {
  constructor(numerator, denominator = 1) {
    if (denominator === 0) throw new Error('Denominator cannot be zero');
    this.numerator = numerator;
    this.denominator = denominator;
    this._reduce();
  }

  _reduce() {
    if (this.denominator < 0) {
      this.numerator = -this.numerator;
      this.denominator = -this.denominator;
    }
    const divisor = gcd(this.numerator, this.denominator) || 1;
    this.numerator /= divisor;
    this.denominator /= divisor;
  }

  add(other) {
    return new Rational(
      this.numerator * other.denominator + other.numerator * this.denominator,
      this.denominator * other.denominator,
    );
  }

  sub(other) {
    return new Rational(
      this.numerator * other.denominator - other.numerator * this.denominator,
      this.denominator * other.denominator,
    );
  }

  mul(other) {
    return new Rational(
      this.numerator * other.numerator,
      this.denominator * other.denominator,
    );
  }

  div(other) {
    return new Rational(
      this.numerator * other.denominator,
      this.denominator * other.numerator,
    );
  }

  abs() {
    return new Rational(Math.abs(this.numerator), Math.abs(this.denominator));
  }

  exprational(power) {
    return new Rational(this.numerator ** power, this.denominator ** power);
  }

  expreal(power) {
    const value = Math.pow(this.numerator / this.denominator, power);
    return Math.round(value * 1e9) / 1e9;
  }

  reduce() {
    this._reduce();
    return this;
  }
}
