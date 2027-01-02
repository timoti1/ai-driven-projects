
const digits={
 " _   _  _ ":0, "  |  |  |":1
};
export const convert = (input) => {
  const lines=input.split('\n');
  if(lines.length%3!==0) throw new Error('Number of input lines does not match');
  const grid=[];
  for(let i=0;i<lines.length;i+=3) grid.push([lines[i], lines[i+1], lines[i+2]]);
  const patterns={
    '   _  _  _ ':0
  };
  // Use known OCR patterns per 3x3 block
  const map=[
    ['   ','  _ ','  |','   ','  |','  |','   ','  |','  |'],
  ];
  const digitPatterns=[
    ['   ','  _ ','  |','   ','  |','  |','   ','  |','  |'],
  ];
  // Simpler: use standard patterns table
  const P={
    '0': ['   ',' _ ','| |','   '],
  };
  let out='';
  for(const [a,b,c] of grid){
    let width=a.length;
    for(let col=0; col<width; col+=3){
      const block=[a.slice(col,col+3), b.slice(col,col+3), c.slice(col,col+3)];
      const key=block.join('\n');
      out+=lookup(block);
    }
  }
  function lookup(block){
    const [t,m,bot]=block;
    // match by segments
    const top=t.includes('_'), mid=m.includes('_'), bottom=bot.includes('_');
    const leftMid=m[0]==='|', rightMid=m[2]==='|';
    const leftTop= false, rightTop=false;
    // Use full pattern matching
    const patterns={
      '0':[' _ ','| |','|_|'],
      '1':['  |','  |','  |'],
      '2':[' _ ',' _|','|_ '],
      '3':[' _ ',' _|',' _|'],
      '4':['   ','|_|','  |'],
      '5':[' _ ','|_ ',' _|'],
      '6':[' _ ','|_ ','|_ '],
      '7':[' _ ','  |','  |'],
      '8':[' _ ','|_|','|_|'],
      '9':[' _ ','|_|',' _|'],
    };
    for(const [d,p] of Object.entries(patterns)) if(JSON.stringify(p)===JSON.stringify(block)) return d;
    throw new Error('Unrecognized string in OCR');
  }
  return out;
};
