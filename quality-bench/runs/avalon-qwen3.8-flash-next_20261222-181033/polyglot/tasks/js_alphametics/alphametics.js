export const solve = (puzzle) => {
  const text = String(puzzle).replace(/==/g, '=').replace(/\+/g, ' + ');
  const parts = text.split('=').map((part) => part.trim());
  const leftParts = parts[0]
    .split('+')
    .map((part) => part.trim())
    .filter((part) => part !== '');
  const rightPart = parts[1].trim();
  const words = [...leftParts, rightPart];

  const coefficients = {};
  for (const word of leftParts) {
    for (let index = 0; index < word.length; index += 1) {
      const power = word.length - 1 - index;
      coefficients[word[index]] = (coefficients[word[index]] || 0) + 10 ** power;
    }
  }
  for (let index = 0; index < rightPart.length; index += 1) {
    const power = rightPart.length - 1 - index;
    const letter = rightPart[index];
    coefficients[letter] = (coefficients[letter] || 0) - 10 ** power;
  }

  const letters = Object.keys(coefficients);
  if (letters.length > 10) return null;

  const leading = new Set();
  for (const word of words) {
    if (word.length > 1) leading.add(word[0]);
  }

  const used = new Array(10).fill(false);
  const digits = new Array(letters.length).fill(0);

  const search = (position) => {
    if (position === letters.length) {
      let total = 0;
      for (let index = 0; index < letters.length; index += 1) {
        total += coefficients[letters[index]] * digits[index];
      }
      return total === 0;
    }
    for (let digit = 0; digit <= 9; digit += 1) {
      if (used[digit]) continue;
      if (digit === 0 && leading.has(letters[position])) continue;
      used[digit] = true;
      digits[position] = digit;
      if (search(position + 1)) return true;
      used[digit] = false;
    }
    return false;
  };

  if (!search(0)) return null;
  const result = {};
  for (let index = 0; index < letters.length; index += 1) {
    result[letters[index]] = digits[index];
  }
  return result;
};
