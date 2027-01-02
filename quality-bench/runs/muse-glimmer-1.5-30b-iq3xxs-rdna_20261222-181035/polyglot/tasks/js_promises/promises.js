
export const promisify = (fn) => (...args) => new Promise((resolve, reject) => {
  fn(...args, (err, data) => err ? reject(err) : resolve(data));
});
export const all = (promises) => new Promise((resolve, reject) => {
  if(!promises.length) return resolve([]);
  const results=new Array(promises.length); let done=0;
  promises.forEach((p,i)=>Promise.resolve(p).then(v=>{results[i]=v; if(++done===promises.length) resolve(results);}, reject));
});
export const allSettled = (promises) => Promise.all(promises.map(p=>Promise.resolve(p).then(v=>({status:'fulfilled',value:v}), r=>({status:'rejected',reason:r}))));
export const race = (promises) => new Promise((resolve,reject)=>promises.forEach(p=>Promise.resolve(p).then(resolve,reject)));
export const any = (promises) => new Promise((resolve,reject)=>{
  let errors=[]; let remaining=promises.length;
  if(!remaining) return reject(new AggregateError([], 'All promises were rejected'));
  promises.forEach(p=>Promise.resolve(p).then(resolve, e=>{ errors.push(e); if(--remaining===0) reject(new AggregateError(errors,'All promises were rejected')); }));
});
