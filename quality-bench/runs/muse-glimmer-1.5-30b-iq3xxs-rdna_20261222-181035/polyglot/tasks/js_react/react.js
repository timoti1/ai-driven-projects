
export class InputCell {
  constructor(value){ this._value=value; this._dependents=[]; }
  get value(){ return this._value; }
  setValue(v){ if(this._value!==v){ this._value=v; this._dependents.forEach(c=>c._update()); } }
}
export class ComputeCell {
  constructor(inputs, fn){ this.inputs=inputs; this.fn=fn; this._callbacks=[]; this._value=this.fn(...inputs.map(i=>i.value)); inputs.forEach(i=>i._dependents.push(this)); }
  get value(){ return this._value; }
  _update(){ const newVal=this.fn(...this.inputs.map(i=>i.value)); if(newVal!==this._value){ this._value=newVal; this._callbacks.forEach(cb=>cb(newVal)); this._dependents.forEach(c=>c._update()); } }
  addCallback(cb){ this._callbacks.push(cb); }
  removeCallback(cb){ this._callbacks=this._callbacks.filter(c=>c!==cb); }
  get _dependents(){ if(!this._deps) this._deps=[]; return this._deps; }
  set _dependents(v){ this._deps=v; }
}
