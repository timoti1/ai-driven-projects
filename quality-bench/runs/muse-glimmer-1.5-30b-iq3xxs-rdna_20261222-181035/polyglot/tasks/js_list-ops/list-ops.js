
export class List {
  constructor(arr=[]){ this.arr=arr; }
  append(other){ return new List([...this.arr, ...other.arr]); }
  concat(listOfLists){ let r=[]; listOfLists.forEach(l=>r.push(...l.arr)); return new List(r); }
  filter(fn){ return new List(this.arr.filter(fn)); }
  length(){ return this.arr.length; }
  map(fn){ return new List(this.arr.map(fn)); }
  foldl(fn, init){ let acc=init; for(const x of this.arr) acc=fn(acc,x); return acc; }
  foldr(fn, init){ let acc=init; for(let i=this.arr.length-1;i>=0;i--) acc=fn(this.arr[i], acc); return acc; }
  reverse(){ return new List([...this.arr].reverse()); }
  static fromArray(a){ return new List(a); }
  static fromIterable(it){ return new List([...it]); }
  toArray(){ return [...this.arr]; }
  [Symbol.iterator](){ return this.arr[Symbol.iterator](); }
}
