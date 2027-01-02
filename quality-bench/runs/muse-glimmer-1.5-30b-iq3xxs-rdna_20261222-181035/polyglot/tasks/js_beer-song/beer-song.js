
export const recite = (start, take=1) => {
  const verse=n=>{
    if(n===0) return "No more bottles of beer on the wall, no more bottles of beer.\nGo to the store and buy some more, 99 bottles of beer on the wall.";
    const b=n===1?'bottle':'bottles';
    const nxt=n-1===0?'no more':String(n-1);
    const nb=n-1===1?'bottle':'bottles';
    return `${n} ${b} of beer on the wall, ${n} ${b} of beer.\nTake one down and pass it around, ${nxt} ${nb} of beer on the wall.`;
  };
  return Array.from({length:take},(_,i)=>verse(start-i)).join('\n\n');
};
