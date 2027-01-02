export const solve = (puzzle) => {
  const sides = puzzle.split('=');
  if (sides.length !== 2) return null;
  const lhs = sides[0].split('+').map(word => word.trim());
  const rhs = sides[1].trim();
  const words = [...lhs, rhs];
  const letters = [...new Set(words.join('').replace(/[^A-Z]/g, ''))];
  if (letters.length > 10) return null;
  const leading = new Set(words.filter(word => word.length > 1).map(word => word[0]));
  const assignment = {};
  const used = new Set();

  const valueOf = word => Number([...word].map(letter => assignment[letter]).join(''));
  const search = index => {
    if (index === letters.length) {
      const total = lhs.reduce((sum, word) => sum + valueOf(word), 0);
      return total === valueOf(rhs) ? { ...assignment } : null;
    }
    const letter = letters[index];
    for (let digit = 0; digit <= 9; digit++) {
      if (used.has(digit) || (digit === 0 && leading.has(letter))) continue;
      assignment[letter] = digit;
      used.add(digit);
      const result = search(index + 1);
      if (result) return result;
      used.delete(digit);
      delete assignment[letter];
    }
    return null;
  };
  return search(0);
};
