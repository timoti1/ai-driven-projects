export const clean = (number) => {
  if (typeof number !== 'string') throw new Error('invalid phone number');
  if (/[A-Za-z]/.test(number)) throw new Error('letters not permitted');
  if (/[^0-9\s().+-]/.test(number) || (number.includes('+') && (!number.startsWith('+') || number.indexOf('+') !== 0))) throw new Error('punctuations not permitted');
  let digits = number.replace(/\D/g, '');
  if (digits.length < 10) throw new Error('must not be fewer than 10 digits');
  if (digits.length > 11) throw new Error('must not be greater than 11 digits');
  if (digits.length === 11) {
    if (digits[0] !== '1') throw new Error('11 digits must start with 1');
    digits = digits.slice(1);
  }
  if (digits[0] === '0') throw new Error('area code cannot start with zero');
  if (digits[0] === '1') throw new Error('area code cannot start with one');
  if (digits[3] === '0') throw new Error('exchange code cannot start with zero');
  if (digits[3] === '1') throw new Error('exchange code cannot start with one');
  return digits;
};
