
export const translate=(text)=> text.split(' ').map(w=>{ if(/^[aeiou]/.test(w)||/^(xr|yt)/.test(w)) return w+'ay'; let i=0; while(i<w.length){ if(w[i]==='q'&&w[i+1]==='u') i+=2; else if(/[aeiou]/.test(w[i])) break; else i++; } return w.slice(i)+w.slice(0,i)+'ay'; }).join(' ');
