
export class Rational {
  constructor(n, d=1){
    if(d===0) throw new Error('Division by zero');
    const g=gcd(Math.abs(n), Math.abs(d));
    let num=n/g, den=d/g;
    if(den<0){ den=-den; num=-num; }
    this._num=num; this._den=den;
  }
  get numer(){ return this._num; }
  get denom(){ return this._den; }
  add(o){ return new Rational(this._num*o.denom + o.numer*this._den, this._den*o.denom); }
  sub(o){ return new Rational(this._num*o.denom - o.numer*this._den, this._den*o.denom); }
  mul(o){ return new Rational(this._num*o.numer, this._den*o.denom); }
  div(o){ return new Rational(this._num*o.denom, this._den*o.numer); }
  equals(o){ return this._num===o.numer && this._den===o.denom; }
  get inverse(){ if(this._num===0) throw new Error('Division by zero'); return new Rational(this._den, this._num); }
  abs(){ return new Rational(Math.abs(this._num), this._den); }
  get real(){ return this; }
  toString(){ return `${this._num}/${this._den}`; }
}
function gcd(a,b){ return b?gcd(b,a%b):a; }
