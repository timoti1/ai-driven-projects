
export const transpose=(text)=>{ const lines=text.split('\n'); const max=Math.max(...lines.map(l=>l.length)); const out=[]; for(let i=0;i<max;i++){ let row=''; for(const line of lines){ if(i<line.length) row+=line[i]; else if(row) row+=' '; } out.push(row.trimEnd()); } return out.join('\n'); };
