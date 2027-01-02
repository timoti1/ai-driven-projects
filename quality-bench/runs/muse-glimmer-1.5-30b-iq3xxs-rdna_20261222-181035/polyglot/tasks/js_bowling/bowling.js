
export class Bowling {
  constructor(){ this.rolls=[]; }
  roll(pins){ this.rolls.push(pins); }
  score(){
    let s=0, idx=0;
    for(let f=0; f<10; f++){
      if(f===9){ s+=this.rolls.slice(idx).reduce((a,b)=>a+b,0); break; }
      if(this.rolls[idx]===10){ s+=10+this.rolls[idx+1]+this.rolls[idx+2]; idx++; }
      else { s+=this.rolls[idx]+this.rolls[idx+1]; if(this.rolls[idx]+this.rolls[idx+1]===10) s+=this.rolls[idx+2]; idx+=2; }
    }
    return s;
  }
}
