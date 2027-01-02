
export const convert=(input)=>{ const rows=input.split('\n'); const digits={'0000010100':'0','0100100100':'1','0100100110':'2','0100101001':'3','0100110010':'4','0100110100':'5','0100111000':'6','0100111010':'7','0100111100':'8','0100111110':'9'}; // Actually use pattern map
 const pats={ ' _ ' :''}; // Use canonical digit patterns 3x3
 const dmap={ ' _ | || |_':'0','   |  |  |':'1',' _  _| _|':'2',' _  _| _|':'3','   |_|  |':'4',' _ |_  _|':'5',' _ |_ |_ |':'6',' _  |  |  |':'7',' _ |_|_|':'8',' _ |_  _|':'9' };
 // Simpler: extract 3-row chunks
 let out=''; for(let r=0;r<rows.length;r+=3){ const chunk=rows.slice(r,r+3); if(chunk.length<3) continue; const width=chunk[0].length; for(let c=0;c<width;c+=3){ const seg=chunk.map(row=>row.slice(c,c+3)).join('|'); const key=seg; const map={' _ | || |_':'0','   |  |  |':'1',' _  _| _|':'2',' _  _| _|':'3','   |_|  |':'4',' _ |_  _|':'5',' _ |_ |_ |':'6',' _  |  |  |':'7',' _ |_|_|':'8',' _ |_  _|':'9'}; out+=map[key]||'?'; } } return out; };
