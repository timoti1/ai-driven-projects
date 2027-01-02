
const words=['no','one','two','three','four','five','six','seven','eight','nine','ten'];
export const recite = (start, take=1) => {
  const out=[];
  for(let n=start; n>start-take; n--){
    const w=words[n], b=n===1?'bottle':'bottles';
    const nw=words[n-1], nb=n-1===1?'bottle':'bottles';
    out.push(`${w[0].toUpperCase()+w.slice(1)} green ${b} hanging on the wall,\n${w[0].toUpperCase()+w.slice(1)} green ${b} hanging on the wall,\nAnd if one green bottle should accidentally fall,\nThere'll be ${nw} green ${nb} hanging on the wall.`);
  }
  return out.join('\n\n');
};
