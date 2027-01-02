
export class Palindromes {
  static generate(min, max){
    const pairs=[];
    for(let i=min;i<=max;i++) for(let j=i;j<=max;j++){ const p=i*j; if(String(p)===String(p).split('').reverse().join('')) pairs.push([p,[i,j]]); }
    if(!pairs.length) return { largest: null, smallest: null };
    const smallest=Math.min(...pairs.map(p=>p[0])), largest=Math.max(...pairs.map(p=>p[0]));
    return {
      smallest: { value: smallest, factors: pairs.filter(p=>p[0]===smallest).map(p=>p[1]) },
      largest: { value: largest, factors: pairs.filter(p=>p[0]===largest).map(p=>p[1]) }
    };
  }
}
