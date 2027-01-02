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
    return new ComplexNumber(
      this._real * other.real - this._imag * other.imag,
      this._imag * other.real + this._real * other.imag
    );
  }

  div(other) {
    const denom = other.real * other.real + other.imag * other.imag;
    return new ComplexNumber(
      (this._real * other.real + this._imag * other.imag) / denom,
      (this._imag * other.real - this._real * other.imag) / denom
    );
  }

  get abs() {
    return Math.sqrt(this._real * this._real + this._imag * this._imag);
  }

  get conj() {
    return new ComplexNumber(this._real, -this._imag);
  }

  get exp() {
    const e = Math.exp(this._real);
    return new ComplexNumber(e * Math.cos(this._imag), e * Math.sin(this._imag));
  }
}