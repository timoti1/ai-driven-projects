
export class Binary {
  constructor(bin){ this.bin=bin; }
  toDecimal(){ if(!/^[01]*$/.test(this.bin)) throw new Error('Invalid input'); return parseInt(this.bin||'0',2); }
}
