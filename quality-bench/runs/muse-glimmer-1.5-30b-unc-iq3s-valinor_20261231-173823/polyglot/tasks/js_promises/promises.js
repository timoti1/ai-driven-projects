
export const promisify=(fn)=> (...args)=> new Promise((resolve,reject)=> fn(...args,(err,data)=> err?reject(err):resolve(data)));
export const all=(promises)=> new Promise((resolve,reject)=>{ const res=new Array(promises.length); let done=0; promises.forEach((p,i)=> Promise.resolve(p).then(v=>{res[i]=v; if(++done===promises.length) resolve(res);},reject)); if(!promises.length) resolve([]); });
export const allSettled=(promises)=> Promise.resolve(promises).then(ps=>Promise.resolve().then(()=> new Promise(resolve=>{ const res=[]; let d=0; ps.forEach((p,i)=> Promise.resolve(p).then(v=>{res[i]={status:'fulfilled',value:v}; if(++d===ps.length) resolve(res);},e=>{res[i]={status:'rejected',reason:e}; if(++d===ps.length) resolve(res);})); if(!ps.length) resolve([]); })));
export const race=(promises)=> new Promise((resolve,reject)=> promises.forEach(p=>Promise.resolve(p).then(resolve,reject)));
export const any=(promises)=> new Promise((resolve,reject)=>{ let errs=[]; promises.forEach(p=>Promise.resolve(p).then(resolve,e=>{errs.push(e); if(errs.length===promises.length) reject(new AggregateError(errs));})); if(!promises.length) reject(new AggregateError([])); });
