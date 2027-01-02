
const gifts=[
 "a Partridge in a Pear Tree",
 "two Turtle Doves",
 "three French Hens",
 "four Calling Birds",
 "five Gold Rings",
 "six Geese-a-Laying",
 "seven Swans a-Swimming",
 "eight Maids-a-Milking",
 "nine Ladies Dancing",
 "ten Lords-a-Leaping",
 "eleven Pipers Piping",
 "twelve Drummers Drumming",
];
export const recite = (start, end) => {
  const out=[];
  for(let n=start; n<=end; n++){
    let verse=`On the ${['','first','second','third','fourth','fifth','sixth','seventh','eighth','ninth','tenth','eleventh','twelfth'][n]} day of Christmas my true love gave to me:`;
    for(let i=n;i>=1;i--){ verse+=` ${i===1?'and':''} ${gifts[i-1]}${i===1?'':','}`; }
    // Actually format: "On the first day...: a Partridge in a Pear Tree."
    // Build correctly:
    const parts=[];
    for(let i=n;i>=1;i--) parts.push(`${gifts[i-1]}${i===1?'.':''}`);
    // join with ", " except last preceded by " and "
    verse=`On the ${['','first','second','third','fourth','fifth','sixth','seventh','eighth','ninth','tenth','eleventh','twelfth'][n]} day of Christmas my true love gave to me: ` + parts.map((p,i)=> i===parts.length-1 && parts.length>1 ? 'and '+p : p).join(', ');
    out.push(verse);
  }
  return out.join('\n');
};
