
export const tournamentTally = (results) => {
  const teams={};
  const ensure=t=>teams[t]||={name:t, mp:0, w:0, d:0, l:0, pts:0};
  results.split('\n').filter(Boolean).forEach(line=>{
    const [a,b,res]=line.split(';'); const A=ensure(a), B=ensure(b); A.mp++; B.mp++;
    if(res==='win'){ A.w++; A.pts+=2; B.l++; }
    else if(res==='loss'){ B.w++; B.pts+=2; A.l++; }
    else { A.d++; B.d++; A.pts++; B.pts++; }
  });
  return Object.values(teams).sort((a,b)=>b.pts-a.pts||a.name.localeCompare(b.name)).map(t=>`${t.name}: ${t.pts} MP, ${t.w} W, ${t.d} D, ${t.l} L (${t.mp} ${t.mp===1?'Match':'Matches'})`);
};
