
export class Zipper {
  constructor(tree, path=[]){ this.tree=tree; this.path=path; }
  static fromTree(tree){ return new Zipper(tree, []); }
  _node(){ let n=this.tree; for(const d of this.path) n=n[d]; return n; }
  toTree(){ return this.tree; }
  value(){ return this._node()[0]; }
  left(){ return this.path.length && this.path[this.path.length-1]===1 ? new Zipper(this.tree, [...this.path.slice(0,-1),0]) : null; }
  right(){ return this.path.length && this.path[this.path.length-1]===0 ? new Zipper(this.tree, [...this.path.slice(0,-1),1]) : null; }
  up(){ return this.path.length ? new Zipper(this.tree, this.path.slice(0,-1)) : null; }
  setValue(v){ const t=JSON.parse(JSON.stringify(this.tree)); let n=t; for(const d of this.path) n=n[d]; n[0]=v; return new Zipper(t, this.path); }
  setLeft(v){ const t=JSON.parse(JSON.stringify(this.tree)); let n=t; for(const d of this.path.slice(0,-1)) n=n[d]; n[this.path[this.path.length-1]]=v; return new Zipper(t, this.path); }
  setRight(v){ const t=JSON.parse(JSON.stringify(this.tree)); let n=t; for(const d of this.path.slice(0,-1)) n=n[d]; n[this.path[this.path.length-1]]=v; return new Zipper(t, this.path); }
}
