const gcd = (a, b) => {
  a = Math.abs(a);
  b = Math.abs(b);
  while (b) {
    [a, b] = [b, a % b];
  }
  return a || 1;
};

const root = (p, q) => {
  if (q === 0) throw new Error("root: zero denominator");
  if (p < 0) {
    if (q % 2 === 0) return NaN;
    return -Math.pow(-p, 1 / q);
  }
  return Math.pow(p, 1 / q);
};

export class Rational {
  constructor(numerator = 0, denominator = 1) {
    if (denominator === 0) throw new Error("denominator is zero");
    const g = gcd(numerator, denominator);
    if (denominator < 0) {
      this.numerator = -numerator / g;
      this.denominator = -denominator / g;
    } else {
      this.numerator = numerator / g;
      this.denominator = denominator / g;
    }
  }

  add(other) {
    return new Rational(
      this.numerator * other.denominator + other.numerator * this.denominator,
      this.denominator * other.denominator
    );
  }

  sub(other) {
    return new Rational(
      this.numerator * other.denominator - other.numerator * this.denominator,
      this.denominator * other.denominator
    );
  }

  mul(other) {
    return new Rational(
      this.numerator * other.numerator,
      this.denominator * other.denominator
    );
  }

  div(other) {
    if (other.numerator === 0) throw new Error("divide by zero");
    return new Rational(
      this.numerator * other.denominator,
      this.denominator * other.numerator
    );
  }

  abs() {
    return new Rational(Math.abs(this.numerator), this.denominator);
  }

  exprational(n) {
    if (n === 0) return new Rational(1, 1);
    if (n > 0) {
      return new Rational(
        Math.pow(this.numerator, n),
        Math.pow(this.denominator, n)
      );
    }
    const m = -n;
    return new Rational(
      Math.pow(this.denominator, m),
      Math.pow(this.numerator, m)
    );
  }

  expreal(x) {
    if (typeof x === "number") {
      // x^(a/b) = root(x^a, b)
      return root(
        Math.pow(x, this.numerator),
        this.denominator
      );
    }
    throw new Error("expreal expects a real exponent");
  }

  static root(p, q) {
    return root(p, q);
  }

  reduce() {
    const g = gcd(this.numerator, this.denominator);
    return new Rational(this.numerator / g, this.denominator / g);
  }
}