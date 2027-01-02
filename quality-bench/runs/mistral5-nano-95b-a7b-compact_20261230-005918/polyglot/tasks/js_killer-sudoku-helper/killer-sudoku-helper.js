export const combinations = (cage) => {
  const sum = cage.sum;
  const size = cage.size ?? cage.length ?? cage.count ?? cage.cells?.length;
  const excluded = new Set(cage.excluded ?? cage.used ?? cage.forbidden ?? []);
  if (!Number.isInteger(sum) || !Number.isInteger(size) || size < 0) {
    throw new Error('Invalid cage');
  }
  const output = [];
  const chosen = [];
  function search(start, remaining, total) {
    if (remaining === 0) {
      if (total === sum) output.push(chosen.join(''));
      return;
    }
    for (let digit = start; digit <= 9; digit++) {
      if (excluded.has(digit) || total + digit > sum) continue;
      chosen.push(digit);
      search(digit + 1, remaining - 1, total + digit);
      chosen.pop();
    }
  }
  search(1, size, 0);
  return output.sort();
};
