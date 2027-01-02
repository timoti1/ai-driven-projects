export class ComplexNumber {
  constructor(real, imag) {
    this._real = real;
    this._imag = imag;
  }

  get real() { return this._real; }
  get imag() { return this._imag; }

  add(other) {
    return new ComplexNumber(this.real + other.real, this.imag + other.imag);
  }

  sub(other) {
    return new ComplexNumber(this.real - other.real, this.imag - other.imag);
  }

  div(other) {
    const denominator = other.real ** 2 + other.imag ** 2;
    if (denominator === 0) throw new Error('Cannot divide by zero');
    return new ComplexNumber(
      (this.real * other.real + this.imag * other.imag) / denominator,
      (this.imag * other.real - this.real * other.imag) / denominator,
    );
  }

  mul(other) {
    return new ComplexNumber(
      this.real * other.real - this.imag * other.imag,
      this.imag * other.real + this.real * other.imag,
    );
  }

  get abs() { return Math.hypot(this.real, this.imag); }

  get conj() { return new ComplexNumber(this.real, -this.imag); }

  get exp() {
    const magnitude = Math.exp(this.real);
    return new ComplexNumber(magnitude * Math.cos(this.imag), magnitude * Math.sin(this.imag));
  }
}
