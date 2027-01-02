
export const solve = (puzzle) => {
  // parse sum: "A + B = C" etc, letters unique
  const parts = puzzle.split('=').map(s=>s.trim());
  const lhs = parts[0].split('+').map(s=>s.trim());
  const rhs = parts[1].trim();
  const letters = [...new Set((lhs.join('')+rhs).replace(/[^A-Z]/g,''))];
  const leading = new Set([...lhs, rhs].map(w=>w[0]));
  function val(word, map){ return [...word].reduce((a,c,i)=>a+map[c]*10**(word.length-1-i),0); }
  let result=null;
  function permute(assign, used){
    if(assign.size===letters.length){
      if(lhs.reduce((a,w)=>a+val(w,assign),0)===val(rhs,assign)) result={...Object.fromEntries(assign)};
      return;
    }
    for(let d=0; d<=9; d++){
      if(used.has(d)) continue;
      // assign next letter
      const letter=letters.find(l=>!assign.has(l));
      // if leading, skip 0
      if(letter && leading.has(letter) && d===0) continue;
      assign.set(letter,d); used.add(d); permute(assign,used); assign.delete(letter); used.delete(d);
    }
  }
  permute(new Map(), new Set());
  return result;
};
