export const clean = (number) => {
  for (const char of number) {
    if (/[A-Za-z]/.test(char)) throw new Error('Letters not permitted');
    if (!/\d/.test(char) && !' ()-.+'.includes(char)) throw new Error('Punctuations not permitted');
  }
  let digits = number.replace(/\D/g, '');
  if (digits.length < 10) throw new Error('Must not be fewer than 10 digits');
  if (digits.length > 11) throw new Error('Must not be greater than 11 digits');
  if (digits.length === 11) {
    if (digits[0] !== '1') throw new Error('11 digits must start with 1');
    digits = digits.slice(1);
  }
  if (digits[0] === '0') throw new Error('Area code cannot start with zero');
  if (digits[0] === '1') throw new Error('Area code cannot start with one');
  if (digits[3] === '0') throw new Error('Exchange code cannot start with zero');
  if (digits[3] === '1') throw new Error('Exchange code cannot start with one');
  return digits;
};
