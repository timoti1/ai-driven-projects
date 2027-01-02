
export const transpose = (text) => {
  const lines=text.split('\n');
  const max=Math.max(...lines.map(l=>l.length));
  const out=[];
  for(let i=0;i<max;i++) out.push(lines.map(l=>l[i]||' ').join('').trimEnd());
  return out.join('\n');
};
