
export const translate = (text) => text.split(/\s+/).map(w=>{
  if(/^xr|^yt|^[aeiou]/.test(w)) return w+'ay';
  let m=w.match(/^([^aeiou]*qu)(.*)$/); if(m) return m[2]+m[1]+'ay';
  m=w.match(/^([^aeiou]+y)(.*)$/); if(m && m[1].length>1) return m[2]+m[1]+'ay';
  m=w.match(/^([^aeiou]+)(.*)$/); if(m) return m[2]+m[1]+'ay';
  return w+'ay';
}).join(' ');
