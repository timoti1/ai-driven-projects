
export const cost = (books) => {
  const price={1:8,2:12.8,3:24,4:51.2,5:60};
  const counts={};
  books.forEach(b=>counts[b]=(counts[b]||0)+1);
  let arr=Object.values(counts).sort((a,b)=>b-a);
  // DP on sorted tuple
  const memo=new Map();
  function dp(a){
    const key=a.join(',');
    if(memo.has(key)) return memo.get(key);
    if(a.length===0) return 0;
    let best=Infinity;
    const maxk=Math.min(5, a.filter(x=>x>0).length);
    for(let k=1;k<=maxk;k++){
      const na=a.slice();
      let c=0; for(let i=0;i<na.length && c<k;i++){ if(na[i]>0){na[i]--; c++;} }
      best=Math.min(best, price[k]+dp(na.filter(x=>x>0).sort((x,y)=>y-x)));
    }
    memo.set(key,best); return best;
  }
  return dp(arr);
};
