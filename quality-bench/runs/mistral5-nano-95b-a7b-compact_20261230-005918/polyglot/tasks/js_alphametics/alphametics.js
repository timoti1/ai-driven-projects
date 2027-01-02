export const solve = (puzzle) => {
  const match = /^([A-Z]+(?: \+ [A-Z]+)*) = ([A-Z]+)$/.exec(puzzle);
  if (!match) throw new Error('Invalid alphametic puzzle');
  const addends = match[1].split(' + ');
  const result = match[2];
  const words = [...addends, result];
  const leading = new Set(words.filter(word => word.length > 1).map(word => word[0]));
  const width = Math.max(...words.map(word => word.length));
  const assignment = {};
  const used = new Set();

  function searchColumn(column, carry) {
    if (column === width) return carry === 0 ? { ...assignment } : null;
    const cells = [];
    for (const word of words) {
      const index = word.length - 1 - column;
      if (index >= 0) cells.push(word[index]);
    }
    const missing = [...new Set(cells.filter(letter => !(letter in assignment)))];

    function assign(index) {
      if (index < missing.length) {
        const letter = missing[index];
        for (let digit = 0; digit <= 9; digit++) {
          if (used.has(digit) || (digit === 0 && leading.has(letter))) continue;
          assignment[letter] = digit;
          used.add(digit);
          const solved = assign(index + 1);
          if (solved) return solved;
          used.delete(digit);
          delete assignment[letter];
        }
        return null;
      }
      let sum = carry;
      for (const word of addends) {
        const index = word.length - 1 - column;
        if (index >= 0) sum += assignment[word[index]];
      }
      const resultIndex = result.length - 1 - column;
      const resultDigit = resultIndex >= 0 ? assignment[result[resultIndex]] : 0;
      if ((sum - resultDigit) % 10 !== 0) return null;
      const nextCarry = (sum - resultDigit) / 10;
      if (column === width - 1 && nextCarry !== 0) return null;
      return searchColumn(column + 1, nextCarry);
    }
    return assign(0);
  }

  return searchColumn(0, 0);
};
