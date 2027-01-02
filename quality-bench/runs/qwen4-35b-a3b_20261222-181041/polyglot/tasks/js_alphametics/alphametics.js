export const solve = (puzzle) => {
  const [lhs, rhs] = puzzle.split("=");
  const terms = lhs.split("+").map((t) => t.trim());
  const target = rhs.trim();

  const letters = new Set();
  for (const ch of puzzle.replace(/[^A-Za-z]/g, "")) letters.add(ch);
  const unique = [...letters];

  const wordValue = (word, map) => {
    let value = 0;
    for (const ch of word) value = value * 10 + map[ch];
    return value;
  };

  const leadingZeros = (word, map) => word.length > 1 && map[word[0]] === 0;

  const digits = [0, 1, 2, 3, 4, 5, 6, 7, 8, 9];
  const used = new Array(10).fill(false);
  const map = {};

  // order words by length desc for pruning
  const words = [...terms, target].sort((a, b) => b.length - a.length);

  const rec = (idx) => {
    if (idx === unique.length) {
      const sum = terms.reduce((acc, w) => acc + wordValue(w, map), 0);
      if (sum === wordValue(target, map)) {
        return terms.map((w) => wordValue(w, map)).join(" + ") +
          " = " + wordValue(target, map);
      }
      return null;
    }
    const letter = unique[idx];
    for (let d = 0; d < 10; d++) {
      if (used[d]) continue;
      if (d === 0 && words.some((w) => w[0] === letter && w.length > 1)) continue;
      used[d] = true;
      map[letter] = d;
      const res = rec(idx + 1);
      if (res !== null) return res;
      used[d] = false;
      delete map[letter];
    }
    return null;
  };

  const result = rec(0);
  if (result === null) return null;
  return result;
};