export const combinations = (cage, ...args) => {
  let sum, size, excluded = [];
  if (typeof cage === 'number') {
    sum = cage; size = args[0]; excluded = args[1] || [];
  } else if (Array.isArray(cage)) {
    [sum, size, excluded = []] = cage;
  } else {
    sum = cage.sum;
    size = cage.size ?? cage.length ?? cage.cells?.length;
    excluded = cage.excluded ?? cage.excludedDigits ?? cage.forbidden ?? [];
  }
  if (!Number.isInteger(sum) || !Number.isInteger(size) || size < 1 || size > 9) return [];
  const blocked = new Set(excluded);
  const result = [];
  const current = [];
  const search = (start, remaining) => {
    if (remaining === 0) {
      if (sum === 0) result.push(current.slice());
      return;
    }
    for (let digit = start; digit <= 9; digit++) {
      if (blocked.has(digit) || digit > remaining) continue;
      current.push(digit);
      search(digit + 1, remaining - digit);
      current.pop();
    }
  };
  // Prune by requiring the remaining sum to be attainable with distinct digits.
  const searchSum = (start, left, needed) => {
    if (left === 0) {
      if (needed === 0) result.push(current.slice());
      return;
    }
    for (let digit = start; digit <= 9; digit++) {
      if (blocked.has(digit) || digit > needed) continue;
      current.push(digit);
      searchSum(digit + 1, left - 1, needed - digit);
      current.pop();
    }
  };
  searchSum(1, size, sum);
  result.sort((a, b) => {
    for (let i = 0; i < a.length; i++) if (a[i] !== b[i]) return a[i] - b[i];
    return 0;
  });
  return result;
};
