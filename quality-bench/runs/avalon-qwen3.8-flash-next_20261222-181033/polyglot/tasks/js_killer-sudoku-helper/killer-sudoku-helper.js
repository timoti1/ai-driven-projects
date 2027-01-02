export const combinations = (cage) => {
  const sum = cage.sum;
  const size = cage.size;
  const results = [];

  if (size === 0) return sum === 0 ? [] : [];

  const search = (start, remaining, chosen) => {
    if (chosen.length === size) {
      if (remaining === 0) results.push(chosen.slice());
      return;
    }
    const needed = size - chosen.length;
    for (let digit = start; digit <= 9; digit += 1) {
      if (digit > remaining) break;
      // need enough digits left to fill the remaining slots
      if (9 - digit + 1 < needed) break;
      chosen.push(digit);
      search(digit + 1, remaining - digit, chosen);
      chosen.pop();
    }
  };

  search(1, sum, []);
  return results;
};
