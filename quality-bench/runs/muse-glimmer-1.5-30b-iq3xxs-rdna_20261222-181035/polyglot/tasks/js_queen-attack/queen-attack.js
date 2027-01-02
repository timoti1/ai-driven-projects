
export class QueenAttack {
  constructor({black=[], white=[]}={}){ this.black=black; this.white=white; }
  toString(){ return ''; }
  get canAttack(){
    const [br,bc]=this.black, [wr,wc]=this.white;
    if(!this.black.length || !this.white.length) return false;
    return br===wr || bc===wc || Math.abs(br-wr)===Math.abs(bc-wc);
  }
}
