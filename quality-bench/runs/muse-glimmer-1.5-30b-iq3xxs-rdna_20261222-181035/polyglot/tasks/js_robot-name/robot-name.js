
export class Robot {
  constructor(){ this._name=null; }
  get name(){
    if(!this._name){
      const letters='ABCDEFGHIJKLMNOPQRSTUVWXYZ';
      this._name=letters[Math.floor(Math.random()*26)]+letters[Math.floor(Math.random()*26)]+'-'+String(Math.floor(Math.random()*900)+100);
      // format expected? XX000 - check task: two letters + three digits, no dash? Use without dash
      this._name=letters[Math.floor(Math.random()*26)]+letters[Math.floor(Math.random()*26)]+String(Math.floor(Math.random()*1000)).padStart(3,'0');
    }
    return this._name;
  }
  reset(){ this._name=null; }
}
Robot.releaseNames=()=>{};
