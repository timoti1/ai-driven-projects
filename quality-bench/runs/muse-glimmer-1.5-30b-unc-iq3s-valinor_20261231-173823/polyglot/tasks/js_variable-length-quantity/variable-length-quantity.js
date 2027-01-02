
export const encode=(numbers)=>{ let out=[]; for(const n of numbers){ if(n<0) throw new Error('negative'); const bytes=[]; let v=n; do{ bytes.unshift(v&127); v>>=7; }while(v); bytes.forEach((b,i)=>out.push(i<bytes.length-1? b|128:b)); } return out; };
export const decode=(bytes)=>{ let out=[],val=0; for(const b of bytes){ val=(val<<7)|(b&127); if(!(b&128)) { out.push(val); val=0; } } if(bytes.length&&bytes.at(-1)&128) throw new Error('incomplete'); return out; };
