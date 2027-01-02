
export class InputCell{ constructor(value){ this.value=value; this.observers=[]; } setValue(v){ if(v===this.value) return; this.value=v; this.observers.forEach(o=>o._update()); } }
export class ComputeCell{ constructor(inputs,fn){ this.inputs=inputs; this.fn=fn; this.callbacks=[]; this.observers=[]; this.value=fn(inputs.map(i=>i.value)); inputs.forEach(i=>i.observers.push(this)); } addCallback(cb){ this.callbacks.push(cb); } removeCallback(cb){ this.callbacks=this.callbacks.filter(c=>c!==cb); } _update(){ const newVal=this.fn(this.inputs.map(i=>i.value)); if(newVal!==this.value){ this.value=newVal; this.callbacks.forEach(cb=>cb(newVal)); this.observers.forEach(o=>o._update()); } } }
export class CallbackCell{ constructor(fn){ this.fn=fn; } }
