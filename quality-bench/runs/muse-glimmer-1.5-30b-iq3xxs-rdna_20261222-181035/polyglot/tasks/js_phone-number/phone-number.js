
export const clean = (number) => {
  if(/[^0-9 +().-]/.test(number)) throw new Error('invalid');
  const digits=number.replace(/\D/g,'');
  if(digits.length<10) throw new Error('must not be fewer than 10 digits');
  if(digits.length>11) throw new Error('must not be greater than 11 digits');
  if(digits.length===11 && digits[0]!=='1') throw new Error('11 digits must start with 1');
  const d=digits.length===11?digits.slice(1):digits;
  if(d[0]==='0') throw new Error('area code cannot start with zero');
  if(d[0]==='1') throw new Error('area code cannot start with one');
  if(d[3]==='0') throw new Error('exchange code cannot start with zero');
  if(d[3]==='1') throw new Error('exchange code cannot start with one');
  return d;
};
