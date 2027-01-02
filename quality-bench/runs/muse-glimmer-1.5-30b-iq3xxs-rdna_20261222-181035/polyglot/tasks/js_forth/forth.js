
export class Forth {
  constructor(){ this._stack=[]; this._defs={}; }
  evaluate(input){
    const tokens=input.split(/\s+/).filter(Boolean);
    let idx=0;
    const exec=(toks)=>{
      for(const tok of toks){
        const up=tok.toUpperCase();
        if(/^-?\d+$/.test(tok)) this._stack.push(parseInt(tok));
        else if(up==='+'){ if(this._stack.length<2) throw new Error('stack underflow'); const b=this._stack.pop(), a=this._stack.pop(); this._stack.push(a+b); }
        else if(up==='-'){ if(this._stack.length<2) throw new Error('stack underflow'); const b=this._stack.pop(), a=this._stack.pop(); this._stack.push(a-b); }
        else if(up==='*'){ if(this._stack.length<2) throw new Error('stack underflow'); const b=this._stack.pop(), a=this._stack.pop(); this._stack.push(a*b); }
        else if(up==='/'){ if(this._stack.length<2) throw new Error('stack underflow'); const b=this._stack.pop(), a=this._stack.pop(); if(b===0) throw new Error('divide by zero'); this._stack.push(Math.trunc(a/b)); }
        else if(up==='DUP'){ if(!this._stack.length) throw new Error('stack underflow'); this._stack.push(this._stack[this._stack.length-1]); }
        else if(up==='DROP'){ if(!this._stack.length) throw new Error('stack underflow'); this._stack.pop(); }
        else if(up==='SWAP'){ if(this._stack.length<2) throw new Error('stack underflow'); const t=this._stack[this._stack.length-1]; this._stack[this._stack.length-1]=this._stack[this._stack.length-2]; this._stack[this._stack.length-2]=t; }
        else if(up==='OVER'){ if(this._stack.length<2) throw new Error('stack underflow'); this._stack.push(this._stack[this._stack.length-2]); }
        else if(up in this._defs) exec(this._defs[up]);
        else throw new Error('undefined operation');
      }
    };
    while(idx<tokens.length){
      if(tokens[idx]===':'){
        const name=tokens[idx+1].toUpperCase(); const body=[]; let j=idx+2;
        while(j<tokens.length && tokens[j]!==';'){ body.push(tokens[j]); j++; }
        this._defs[name]=body; idx=j+1;
      } else { exec([tokens[idx]]); idx++; }
    }
    return this._stack;
  }
  get stack(){ return this._stack; }
}
