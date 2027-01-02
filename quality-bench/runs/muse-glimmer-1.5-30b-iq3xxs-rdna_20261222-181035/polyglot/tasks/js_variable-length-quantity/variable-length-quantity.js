
export const encode = (n) => {
  if(n===0) return [0];
  const bytes=[];
  let v=n;
  while(v>0){ let b=v%128; v=Math.floor(v/128); if(v>0) b|=128; bytes.unshift(b); }
  return bytes;
};
export const decode = (bytes) => {
  let result=0;
  for(const b of bytes){ result=(result<<7)|(b&127); if(!(b&128)) break; }
  return result;
};
