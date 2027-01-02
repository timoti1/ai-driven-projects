
export const combinations=(cage)=>{ const sum=cage.sum, len=cage.length; const out=[]; const used=new Set(); const cur=[]; const dfs=(start,rem)=>{ if(cur.length===len){ if(rem===0) out.push([...cur]); return; } if(rem<0) return; for(let d=start;d<=9;d++){ if(used.has(d)) continue; used.add(d); cur.push(d); dfs(d+1,rem-d); cur.pop(); used.delete(d);} }; dfs(1,sum); return out; };
