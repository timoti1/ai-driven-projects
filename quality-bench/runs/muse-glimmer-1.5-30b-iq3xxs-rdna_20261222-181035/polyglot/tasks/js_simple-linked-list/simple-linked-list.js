
export class Element {
  constructor(value, next=null){ this._value=value; this._next=next; }
  get value(){ return this._value; }
  get next(){ return this._next; }
}
export class List {
  constructor(values=[]){ this._head=null; this._size=0; [...values].reverse().forEach(v=>this.push(v)); }
  get head(){ if(!this._head) throw new Error('List is empty'); return this._head; }
  get length(){ return this._size; }
  push(value){ this._head=new Element(value, this._head); this._size++; }
  pop(){ if(!this._head) throw new Error('List is empty'); const v=this._head.value; this._head=this._head.next; this._size--; return v; }
  reversed(){ const arr=[]; let cur=this._head; while(cur){ arr.push(cur.value); cur=cur.next; } return arr.reverse(); }
  [Symbol.iterator](){ let cur=this._head; return { next(){ if(!cur) return {done:true}; const v=cur.value; cur=cur.next; return {value:v, done:false}; } }; }
}
