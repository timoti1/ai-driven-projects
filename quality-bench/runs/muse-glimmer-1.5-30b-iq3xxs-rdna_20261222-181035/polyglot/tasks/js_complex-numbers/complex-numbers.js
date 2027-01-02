
export class ComplexNumber {
  constructor(real=0, imag=0){ this._r=real; this._i=imag; }
  get real(){ return this._r; }
  get imag(){ return this._i; }
  add(o){ return new ComplexNumber(this._r+o.real, this._i+o.imag); }
  sub(o){ return new ComplexNumber(this._r-o.real, this._i-o.imag); }
  mul(o){ return new ComplexNumber(this._r*o.real-this._i*o.imag, this._r*o.imag+this._i*o.real); }
  div(o){ const d=o.real*o.real+o.imag*o.imag; return new ComplexNumber((this._r*o.real+this._i*o.imag)/d, (this._i*o.real-this._r*o.imag)/d); }
  get abs(){ return Math.hypot(this._r, this._i); }
  get conj(){ return new ComplexNumber(this._r, -this._i); }
  get exp(){ return new ComplexNumber(Math.exp(this._r)*Math.cos(this._i), Math.exp(this._r)*Math.sin(this._i)); }
}
