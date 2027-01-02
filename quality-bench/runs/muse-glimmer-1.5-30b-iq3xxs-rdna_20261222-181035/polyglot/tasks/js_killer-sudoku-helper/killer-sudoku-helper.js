
export const combinations = (cage) => {
  const [sum, size] = cage;
  const res=[];
  function rec(start, left, cur){
    if(left===0){ if(cur.reduce((a,b)=>a+b,0)===sum) res.push([...cur]); return; }
    for(let d=start; d<=9; d++){ cur.push(d); rec(d+1, left-1, cur); cur.pop(); }
  }
  rec(1, size, []); return res;
};
