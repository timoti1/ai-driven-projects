
const used=new Set();
export class Robot{ constructor(){ this._name=null; } get name(){ if(!this._name){ do{ this._name='ABCDEFGHIJKLMNOPQRSTUVWXYZ'[Math.floor(Math.random()*26)]+'ABCDEFGHIJKLMNOPQRSTUVWXYZ'[Math.floor(Math.random()*26)]+String(Math.floor(Math.random()*1000)).padStart(3,'0'); }while(used.has(this._name)); used.add(this._name); } return this._name; } reset(){ used.delete(this._name); this._name=null; } }
Robot.releaseNames=()=>{ used.clear(); };
