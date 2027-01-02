
export const sum=(level,divisors)=>{ const s=new Set(); divisors.forEach(d=>{ for(let m=d;m<level;m+=d) s.add(m); }); return [...s].reduce((a,b)=>a+b,0); };
