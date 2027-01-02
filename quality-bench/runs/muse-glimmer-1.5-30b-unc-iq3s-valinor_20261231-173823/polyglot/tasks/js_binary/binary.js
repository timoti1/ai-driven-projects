
export class Binary{ constructor(s){ if(!/^[01]*$/.test(s)) throw new Error('invalid'); this.s=s; } toDecimal(){ return parseInt(this.s||'0',2); } }
