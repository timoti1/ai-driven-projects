export const clean = (phoneNumber) => {
  const digits = [];
  for (const char of String(phoneNumber)) {
    if (char >= '0' && char <= '9') digits.push(char);
    else if (' +-.()'.includes(char)) continue;
    else if (/[A-Za-z]/.test(char)) throw new Error('Letters not permitted');
    else throw new Error('Punctuations not permitted');
  }

  let number = digits.join('');
  if (number.length > 11) throw new Error('More than 11 digits');
  if (number.length < 10) throw new Error('Incorrect number of digits');
  if (number.length === 11) {
    if (number[0] !== '1') throw new Error('11 digits must start with 1');
    number = number.slice(1);
  }
  if (number[0] === '0') throw new Error('Area code cannot start with zero');
  if (number[0] === '1') throw new Error('Area code cannot start with one');
  if (number[3] === '0') throw new Error('Exchange code cannot start with zero');
  if (number[3] === '1') throw new Error('Exchange code cannot start with one');
  return number;
};
