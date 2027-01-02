
const gcd=(a,b)=>b?gcd(b,a%b):a;
export const encode=(phrase,key)=>{const[a,b]=key; if(gcd(a,26)!==1) throw new Error('a and m must be coprime.'); let s=''; for(const ch of phrase.toLowerCase()){ if(/[a-z]/.test(ch)) s+=String.fromCharCode((a*(ch.charCodeAt(0)-97)+b)%26+97); else if(/\d/.test(ch)) s+=ch;} return s.match(/.{1,5}/g)?.join(' ')||'';};
export const decode=(phrase,key)=>{const[a,b]=key; if(gcd(a,26)!==1) throw new Error('a and m must be coprime.'); let inv=1; while((a*inv)%26!==1) inv++; let s=''; for(const ch of phrase){ if(/[a-z]/.test(ch)) s+=String.fromCharCode(((inv*(ch.charCodeAt(0)-97-b))%26+26)%26+97); else if(/\d/.test(ch)) s+=ch;} return s;};
