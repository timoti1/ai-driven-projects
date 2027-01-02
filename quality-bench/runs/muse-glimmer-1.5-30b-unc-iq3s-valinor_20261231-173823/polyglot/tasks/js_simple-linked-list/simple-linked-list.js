
export class Element{ constructor(value,next){ this._value=value; this._next=next||null; } get value(){return this._value;} get next(){return this._next;} }
export class List{ constructor(arr){ this._head=null; if(arr) [...arr].reverse().forEach(v=>this.add(v)); } add(v){ this._head=new Element(v,this._head); } get length(){ let n=0,c=this._head; while(c){n++; c=c.next;} return n; } get head(){ return this._head; } toArray(){ const out=[]; let c=this._head; while(c){out.push(c.value); c=c.next;} return out; } reverse(){ return new List(this.toArray().reverse()); } }
