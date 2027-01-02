
export const clean=(s)=>{ let d=s.replace(/\D/g,''); if(d.length===11&&d[0]==='1') d=d.slice(1); if(d.length!==10) throw new Error('invalid'); return d; };
