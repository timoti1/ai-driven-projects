const COST = [0, 800, 1520, 2160, 2560, 3000];

export const cost = (books) => {
  const counts = new Map();
  for (const book of books) {
    counts.set(book, (counts.get(book) || 0) + 1);
  }

  const start = Array.from(counts.values()).sort((a, b) => b - a);
  const cache = new Map();

  const best = (state) => {
    const sorted = state.filter((value) => value > 0).sort((a, b) => b - a);
    if (sorted.length === 0) return 0;
    const key = sorted.join(',');
    if (cache.has(key)) return cache.get(key);

    let result = Infinity;
    for (let size = 1; size <= sorted.length; size += 1) {
      const next = sorted.slice();
      for (let index = 0; index < size; index += 1) next[index] -= 1;
      result = Math.min(result, COST[size] + best(next));
    }
    cache.set(key, result);
    return result;
  };

  return best(start);
};
