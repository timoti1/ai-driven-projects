export class ComplexNumber {
  constructor(real = 0, imag = 0) {
    this._real = real;
    this._imag = imag;
  }

  get real() {
    return this._real;
  }

  get imag() {
    return this._imag;
  }

  add(other) {
    return new ComplexNumber(this._real + other.real, this._imag + other.imag);
  }

  sub(other) {
    return new ComplexNumber(this._real - other.real, this._imag - other.imag);
  }

  mul(other) {
    const a = this._real;
    const b = this._imag;
    const c = other.real;
    const d = other.imag;
    return new ComplexNumber(a * c - b * d, a * d + b * c);
  }

  div(other) {
    const a = this._real;
    const b = this._imag;
    const c = other.real;
    const d = other.imag;
    const denom = c * c + d * d;
    return new ComplexNumber((a * c + b * d) / denom, (b * c - a * d) / denom);
  }

  get abs() {
    return Math.sqrt(this._real * this._real + this._imag * this._imag);
  }

  get conj() {
    return new ComplexNumber(this._real, this._imag === 0 ? 0 : -this._imag);
  }

  get exp() {
    const r = Math.exp(this._real);
    return new ComplexNumber(
      r * Math.cos(this._imag),
      r * Math.sin(this._imag),
    );
  }
}
